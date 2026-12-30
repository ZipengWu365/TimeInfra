"""Offline checks for public routes, document overlays and output isolation."""
from pathlib import Path
import sys
import tempfile
import unittest
from xml.etree import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build


class PublicSite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = build.assemble(include_docs=False)

    def test_routes(self):
        build.validate(self.files)
        self.assertIn(b'href="neurotime/"', self.files['index.html'])
        self.assertIn(b'rel="canonical"', self.files['index.html'])
        for path in ('index.html', 'resources.html', 'atlas.html', 'lab.html'):
            self.assertEqual(self.files[path].count(b'href="https://github.com/ZipengWu365/TimeInfra"'), 1)
        project = self.files['neurotime/index.html']
        for asset in ('neurotime.css', 'language.js', 'Sphere.svg', 'Sphere-Small.svg'):
            self.assertIn(('../' + asset).encode(), project)
            self.assertIn(asset, self.files)
        sitemap = ET.fromstring(self.files['sitemap.xml'])
        urls = [el.text for el in sitemap.iterfind('.//{*}loc')]
        for path in ('', 'neurotime/', 'atlas.html', 'lab.html', 'weekly.html'):
            self.assertEqual(urls.count(build.BASE + path), 1)
            self.assertIn(path + 'index.html' if not path or path.endswith('/') else path, self.files)

    def test_literature_classification_and_restricted_links(self):
        record = b'{"source_type": "survey"}'
        for name in ('echotime/assets/literature.json',
                     'echotime/references/time-series-similarity-literature.json'):
            files = {name: record}
            build.validate(files)
            self.assertEqual(files[name], record)
            with self.assertRaises(ValueError):
                build.validate({name: b'{"source_type": "survey", "href": "/survey' b'/"}'})
        with self.assertRaises(ValueError):
            build.validate({'other.json': record})

    def test_community_subset(self):
        community = build.assemble(community=True)
        build.validate(community)
        self.assertNotIn('neurotime/index.html', community)
        self.assertIn('resources.html', community)

    def test_unpublished_routes(self):
        for section in ('labs', 'survey', 'covers'):
            with self.subTest(section=section):
                with self.assertRaises(ValueError):
                    build.validate({section + '/index.html': b''})
                with self.assertRaises(ValueError):
                    build.validate({'index.html': f'<a href="../{section}/">'.encode()})

    def test_stale_output_and_links(self):
        with tempfile.TemporaryDirectory() as temp:
            site = Path(temp) / 'site'
            build.write(site, self.files)
            build.write(site, self.files, check=True)
            index = site / 'index.html'
            index.write_bytes(b'stale')
            with self.assertRaises(ValueError):
                build.write(site, self.files, check=True)
            other = site / 'extra.html'
            other.write_bytes(b'unrelated')
            with self.assertRaises(ValueError):
                build.write(site, self.files)
            self.assertEqual(index.read_bytes(), b'stale')
            self.assertEqual(other.read_bytes(), b'unrelated')
            index.unlink()
            other.unlink()
            index.symlink_to(site / 'lab.html')
            with self.assertRaises(ValueError):
                build.write(site, self.files)


if __name__ == '__main__':
    unittest.main()
