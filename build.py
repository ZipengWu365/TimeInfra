"""Build and check the public TimeInfra site offline."""
import argparse
import hashlib
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET

import portal


ROOT = Path(__file__).resolve().parent
BASE = 'https://timeinfra.tech/'
STATIC = ('fev.js', 'industry/index.html', 'language.js', 'neurotime.css',
          'og-cover.png', 'robots.txt', 'sitemap.xml')
PROJECT_META = (
    '<title>NeuroTime · TimeInfra</title>'
    '<meta name="description" content="An fMRI connectivity analysis project in preparation.">'
    f'<link rel="canonical" href="{BASE}neurotime/">'
    f'<meta property="og:url" content="{BASE}neurotime/">'
    '<meta property="og:title" content="NeuroTime · TimeInfra">'
    f'<meta property="og:image" content="{BASE}og-cover.png">'
)
# Match whole URL segments, so names like Prior-Labs still work.
RESTRICTED = re.compile(
    rb'''(?:^|[/"'=>(])(?:labs|survey|covers)(?:/|\.html|[?#"'<)]|$)'''
    rb'|/(?:Volumes|Users|rds/projects)/|\b(?:gh[pousr]_|github_pat_|hf_)[a-zA-Z0-9_]{22,}'
    rb'|BEGIN (?:OPENSSH |RSA |EC )?PRIVATE KEY|data-edition="private"|private[-_]dist',
    re.I,
)


def validate_path(name):
    if (Path(name).is_absolute() or '\\' in name or RESTRICTED.search(name.encode())
            or any(not part or part.startswith('.') for part in name.split('/'))):
        raise ValueError('Unexpected output path: ' + name)


def validate(files):
    for name, data in files.items():
        validate_path(name)
        # A reference can be a survey paper. Ignore just this JSON classification
        # in the two literature exports, retaining all path and link checks.
        if name in ('echotime/assets/literature.json',
                    'echotime/references/time-series-similarity-literature.json'):
            data = data.replace(b'"source_type": "survey"', b'"source_type": "paper"')
        if Path(name).suffix.lower() in {
            '.html', '.md', '.css', '.js', '.svg', '.xml', '.atom', '.json', '.txt', '.py'
        } and RESTRICTED.search(data):
            raise ValueError('Review content before publishing: ' + name)


def add_documents(files, folder):
    if folder.is_symlink():
        raise ValueError('Expected a local documentation directory')
    manifest = json.loads((ROOT / 'portal/documents.json').read_bytes())
    for name, checksum in manifest.items():
        validate_path(name)
        path = folder / name
        if not name.startswith(('detime/', 'echotime/')) or path.resolve() != path:
            raise ValueError('Unexpected document path: ' + name)
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != checksum:
            raise ValueError('Document changed: ' + name)
        files[name] = data


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError('Expected a single occurrence of ' + old)
    return text.replace(old, new)


def assemble(include_docs=True, community=False):
    pages = portal.render(community)
    if community:
        return {name: text.encode() for name, text in pages.items()}

    for name, metadata in json.loads((ROOT / 'portal/metadata.json').read_bytes()).items():
        text = pages[name]
        pages[name] = text[:text.index('<title>')] + metadata + text[text.index('<link rel="icon"'):]
    footer = '<div class="wrap utility">'
    for name in pages:
        if name.endswith('.html'):
            pages[name] = replace_once(pages[name], footer,
                footer + '<a href="https://github.com/ZipengWu365/TimeInfra">GitHub</a>')
    pages['index.html'] = replace_once(
        pages['index.html'], 'href="applications.html#healthcare">NeuroTime',
        'href="neurotime/">NeuroTime')
    project = (ROOT / 'projects/neurotime/index.html').read_text(encoding='utf8')
    pages['neurotime/index.html'] = replace_once(project, '@@META@@', PROJECT_META)
    files = {name: text.encode() for name, text in pages.items()}
    for name in STATIC:
        files[name] = (ROOT / 'portal/static' / name).read_bytes()
    sitemap = replace_once(files['sitemap.xml'].decode(), '</urlset>',
                           f'  <url><loc>{BASE}neurotime/</loc></url>\n</urlset>')
    ET.fromstring(sitemap)
    files['sitemap.xml'] = sitemap.encode()
    folder = ROOT / 'deployment-docs'
    if include_docs and folder.exists():
        add_documents(files, folder)
    return files


def write(site, files, check=False):
    """Check all paths before writing. Never remove unrelated content."""
    validate(files)
    if site.is_symlink() or (site.exists() and not site.is_dir()):
        raise ValueError('Expected an output directory')
    directories = {p for name in files for p in Path(name).parents}
    for path in site.rglob('*'):
        relative = path.relative_to(site)
        if (path.is_symlink() or not (
                (path.is_dir() and relative in directories)
                or (path.is_file() and relative.as_posix() in files and path.stat().st_nlink == 1))):
            raise ValueError('Unexpected output, use a fresh --site: ' + str(path))
    for name, data in files.items():
        path = site / name
        if path.is_file() and path.read_bytes() == data:
            continue
        if check:
            raise ValueError('Stale or missing: ' + name)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--site', type=Path, default=ROOT / 'build')
    cli.add_argument('--check', action='store_true', help='Check an existing build without changing it')
    cli.add_argument('--no-docs', action='store_true', help='Skip locally supplied project documentation')
    cli.add_argument('--community-only', action='store_true', help='Check the catalog without affiliated projects')
    args = cli.parse_args()
    if args.community_only and not args.check and args.site.is_dir() and any(args.site.iterdir()):
        cli.error('Build the community test into an empty directory')
    files = assemble(include_docs=not args.no_docs, community=args.community_only)
    write(args.site, files, args.check)
    print('Verified' if args.check else 'Built', len(files), 'files in', args.site)


if __name__ == '__main__':
    main()
