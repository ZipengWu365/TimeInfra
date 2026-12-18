"""Read public release metadata. Candidates go to stdout, never into the build."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
import json
from pathlib import Path
import re
from urllib.request import Request, urlopen

ROOT=Path(__file__).resolve().parent


def parse_date(value):
    return datetime.strptime(value, '%Y-%m-%d').date()


def fetch(url):
    req=Request(url,headers={'User-Agent':'TimeInfra-release-check/2.0'})
    with urlopen(req,timeout=20) as r:
        raw=r.read(12_000_001)
        if len(raw)>12_000_000:
            raise ValueError('Metadata too large')
        return json.loads(raw)


def events(package):
    if not re.fullmatch('[a-zA-Z0-9_.-]+', package):
        raise ValueError(package)
    payload=fetch('https://pypi.org/pypi/'+package+'/json')
    for version, files in payload['releases'].items():
        if not re.fullmatch(r'\d+(\.\d+)*', version):
            continue
        times=[f['upload_time_iso_8601'] for f in files if not f['yanked']]
        if times:
            yield version,min(times)


def metadata(job):
    source, name, r = job
    if source=='pypi':
        yield from events(name)
    elif source=='github':
        for release in fetch('https://api.github.com/repos/'+name+'/releases?per_page=100'):
            if not release['draft'] and not release['prerelease'] and release.get('published_at'):
                yield release['tag_name'],release['published_at']
    else:
        # Revision metadata only. No /resolve/ endpoint and no model loading.
        payload=fetch('https://huggingface.co/api/models/'+name)
        if payload['sha']!=r['revision']:
            yield payload['sha'],payload['lastModified']


def collect(end, sources=('pypi',)):
    start=end-timedelta(days=6)
    data=json.loads((ROOT/'data/catalog_v3.json').read_text())
    releases=[]
    jobs=[]
    seen=set()
    seen_models=set()
    github={t['resource_id']:t['repo'] for t in data['guide']['tools'].values()}
    impact={(r['id'],r['version']):r for issue in json.loads((ROOT/'issues.json').read_text()) for r in issue['releases']}
    for r in data['resources']:
        if 'pypi' in sources and r.get('pypi'):
            jobs.append(('pypi',r['pypi'],r))
        if 'hf' in sources and r.get('revision') and re.fullmatch(r'[\w.-]+/[\w.-]+',r['repo']):
            key=r['repo'].casefold()
            if key not in seen_models:
                seen_models.add(key)
                jobs.append(('hf',r['repo'],r))
        if 'github' in sources:
            match=re.fullmatch(r'https://github.com/([\w.-]+/[\w.-]+)/?',r.get('code',github.get(r['id'],r['url'])))
            if match and match[1].lower() not in seen:
                seen.add(match[1].lower())
                jobs.append(('github',match[1],r))

    def check(job):
        source,name,r=job
        try:
            result=[]
            for version,ts in metadata(job):
                if start<=parse_date(ts[:10])<=end:
                    row=impact.get((r['id'],version.lstrip('v')),{})
                    result.append(dict(id=r['id'],source=source,version=version,date=ts[:10],utc=ts,
                                       topics=r['tasks']+r['applications'],impact=row.get('impact','Review required'),
                                       parameter=row.get('parameter','Review release notes'),action=row.get('check','Verify upstream notes')))
            return result
        except Exception as error:
            raise RuntimeError('Incomplete release check for '+name) from error

    with ThreadPoolExecutor(4) as pool:
        for result in pool.map(check,jobs):
            releases.extend(result)
    releases.sort(key=lambda r:(r['utc'],r['id']),reverse=True)
    return dict(start=str(start),end=str(end),checked=len(jobs),releases=releases)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--end',type=parse_date,required=True)
    cli.add_argument('--sources',nargs='+',choices=['pypi','github','hf'],default=['pypi'])
    args=cli.parse_args()
    print(json.dumps(collect(args.end,args.sources),indent=2))

