"""Run with standard Python in the guide directory. No browser, socket or weights."""
from html.parser import HTMLParser
import gzip
import hashlib
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import portal

legacy = {
    'weekly': 'top main week-2026-12-13 aeon-1.7.0 wfdb-6.3.0 prophet-1.6.0 pyts-0.14.2 wfdb-6.2.0',
    'index': 'top main query motion pause infrastructure software infra-heading echotime detime models forecasting models-heading ziptime sample chart truth applications resources apps-heading wisp pulse step neurotime wearable benchmarks bench-heading tsdecompose wristharbench quantlive people people-heading zipeng-wu jiajun-chen',
    'resources': 'top main title query types model-intro comparison topic access licence reset status trayCount clear compare shortcuts results coverage',
    'tools': 'results classification similarity clustering decomposition features changes forecasting all count clear empty index policy',
    'explore': 'main forecast cases download custom history send message results chartTitle mode actualKey baseKey plot chart tip lookback actions baseline reveal score chartDesc',
}


class Document(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.ids, self.links, self.assets = set(), set(), set()
        self.words = []
        self.feed(html)

    def handle_data(self, data):
        self.words.append(data)

    def handle_starttag(self, tag, pairs):
        attrs = dict(pairs)
        if 'id' in attrs:
            assert attrs['id'] not in self.ids, attrs['id']
            self.ids.add(attrs['id'])
        for key in ('aria-label','alt','placeholder','title'):
            if key in attrs:self.words.append(attrs[key])
        for key in ('href','src','srcset','action'):
            if key not in attrs:
                continue
            url = attrs[key]
            if tag in ('link','img','source','script') and attrs.get('rel')!='alternate':
                assert not urlsplit(url).netloc, url
                self.assets.add(url)
            self.links.add(url)



JARGON = re.compile(r'\b(?:(?<!Timer-)(?<!Timer )S1(?:\.\d+)?|S[2-4](?:\.\d+)?|X0|[GACTP]0[12]|Unknown|Unlisted)\b',re.I)


def verify(community):
    files = portal.render(community)
    assert files == portal.render(community)
    items = json.loads(files['catalog_v3.json'])
    rows = items['resources']
    by = {r['id']:r for r in rows}
    models = [r for r in rows if r['type']=='model']
    sizes={'tiny','mini','small','base','large'}
    assert {m['id'] for m in models if m['id'].startswith('chronos-3-')}=={
        prefix+s for s in sizes for prefix in ('chronos-3-','chronos-3-synth-')}
    for size in sizes:
        regular,synth=by['chronos-3-'+size],by['chronos-3-synth-'+size]
        assert regular['training_data']=='Real and synthetic data'
        assert synth['training_data']=='Synthetic data only' and not synth['main']
        assert regular['training_peer']==synth['id'] and synth['training_peer']==regular['id']
        assert regular['revision']!=synth['revision'] and synth['repo']=='amazon/'+synth['id']
        assert synth['context']==regular['context']==32768 and synth['stored']==regular['stored']
        for group in ('tasks','applications'):
            for key in regular[group]:
                ids=items[group][key]['models']
                assert ids[ids.index(regular['id'])+1]==synth['id']
        for model in (regular,synth):
            assert model['reported_skill']['source']==synth['training_source']+'#benchmark-results'
            assert model['training_source'].endswith('/'+model['revision']+'/README.md')
    assert by['timesfm-3-0']['license']=='timesfm-non-commercial-license-v1.0'
    assert by['timesfm-3-0']['context']==15360 and by['chronos-3-base']['context']==32768
    if not community:
        assert by['zip-5m']['context']==8192 and 'hour' not in by['zip-5m']['context_note']
        assert 'hosted CSV' in by['zip-5m']['sampling']
    cross = json.loads(files['protocols_atlas.json'])
    config = json.loads(files['blueprints_recipes.json'])
    docs = {n:Document(body) for n,body in files.items() if n.endswith('.html')}
    assert len(items['tasks'])==7 and len(items['applications'])==5
    assert not JARGON.search(files['catalog_v3.json'])
    for r in rows:
        assert 1980<=r['year']<=2026 and r['date_source'] and r['date_basis']
        if r['type']=='software':assert r['version']
        if r['type']=='model':
            assert r['context'] and r['context_note'] and r['spec_source'] and r['reported'] and r['license']
            if r.get('runner'):assert r['revision'] in files['recipes/open_runners/'+r['runner']]
    for family in {m['family'] for m in models}:
        assert sum(m['main'] for m in models if m['family']==family)==1
    for section in ('tasks','applications'):
        for key,p in items[section].items():
            for group in ('benchmarks','models','tools')+(('datasets',) if section=='applications' else ()):
                entries=[by[k] for k in p[group] if by[k].get('main',True)]
                assert len(entries)>=2,(key,group)
                assert all(key in r[section] for r in entries)
    taskmap=items['tasks']
    for key in ['forecasting','imputation','classification','anomaly-detection']:
        assert 'time-series-library' in taskmap[key]['tools']
    for key in ['classification','clustering','anomaly-detection','imputation']:
        assert 'pypots' in taskmap[key]['tools']
    for key in ['classification','clustering','anomaly-detection','imputation','forecasting']:
        assert 'moment-1-large' in taskmap[key]['models']
    assert 'pypots' in items['applications']['healthcare']['tools']
    assert {'energy-arena','ts-arena','boom','tsi-bench','benchpots','largest','time-series-archive','mantis-8m','mantis-v2','units','tabpfn-ts','kshape-python','mass-ts'}<=set(by)
    if community:
        assert not any(r['affiliated'] for r in rows)
        for name,body in files.items():
            assert not re.search(r'ziptime|zip-5m|echotime|detime|wristharbench|tsdecompose|neurotime|\bwisp\b|quantlive',body,re.I),name
    else:
        original=portal.load('tests/legacy_ids')['resources']
        assert {r['id'] for r in original} | {'fev','multiverse','wearable','neurotime'} <= set(by)
        assert len({r['id'] for r in original if r['type']=='model'} & {m['id'] for m in models})==34
        for name,ids in legacy.items():
            assert set(ids.split()) <= docs[name+'.html'].ids,(name,set(ids.split())-docs[name+'.html'].ids)
        people = files['index.html'].split('<details id="people">', 1)[1].split('</details>', 1)[0]
        assert re.findall(r'<li id="([^"]+)"><a [^>]+>([^<]+)</a> [^<]+</li>', people) == [
            ('zipeng-wu', 'Zipeng Wu'), ('jiajun-chen', 'Jiajun Chen'),
            ('fabian-spill', 'Fabian Spill'), ('james-andrews', 'James Andrews')]
        assert people.count('<li') == 4
        assert '<li id="zipeng-wu"><a href="https://zipengwu.me/">' in people
        note = files['index.html'].split('<details id="affiliated">', 1)[1].split('<ul>', 1)[0]
        assert 'href="GOVERNANCE.md"' in note and 'href="https://zipengwu.me/software.html"' in note
        site = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', portal.load('portal/metadata')['index.html'])[1])
        assert site['@id'] == 'https://timeinfra.tech/#website' and site['creator']['@id'] == 'https://zipengwu.me/#person'
    for src,doc in docs.items():
        assert files[src].count('Led by <a href="https://zipengwu.me/">Zipeng Wu</a>') == 1, src
        assert not JARGON.search(' '.join(doc.words)),(src,JARGON.findall(' '.join(doc.words)))
        for url in doc.links:
            u=urlsplit(url)
            if u.scheme:
                assert u.scheme in ('https','mailto'),url
                continue
            target=u.path or src
            assert target in files,(src,url)
            if not u.fragment or u.fragment in docs[target].ids:continue
            if target=='resources.html' and '=' in u.fragment:continue
            if target=='correction.html' and u.fragment in by:continue
            if target=='lab.html' and u.fragment in config['presets']:continue
            raise ValueError((src,url))
    pairs=[r for r in cross if r['left']=='fev' and r['right']=='gift-eval']
    assert len(pairs)==26
    assert [r['id'] for r in pairs if len({v['value'] for v in r['fields']['Horizon']})==1]==['hospital-M-short']
    # Every drawn length and dot stands for the real settings.
    atlas=files['atlas.html']
    assert set(re.findall(r'<details class="protocol (?:pair|rule)" id="([^"]+)"',atlas))=={r['id'] for r in cross}
    for r in pairs:
        row=atlas.split(f'id="{r["id"]}"',1)[1].split('</summary>',1)[0]
        steps=[int(v['value'].split()[0]) for v in r['fields']['Horizon']]
        widths=[sum(map(float,re.findall(r'width:([\d.]+)%',bar))) for bar in row.split('class="bar"')[1:]]
        assert len(widths)==2 and all(abs(w-n*100/max(steps))<.02 for w,n in zip(widths,steps)),r['id']
    for key,text in {'loop_seattle-5T-short':('1 day','4 hours'),'ett1-H-short':('7 days','2 days'),'jena_weather-10T-short':('1 day','8 hours'),
                     'solar-W-short':('13 weeks','8 weeks'),'restaurant-D-short':('28 steps','30 days'),'hospital-M-short':('12 steps','12 months')}.items():
        row=atlas.split(f'id="{key}"',1)[1].split('</summary>',1)[0]
        assert tuple(re.findall(r'class="span">([^<]+)<',row))==text,key
    scores=json.loads(files['atlas_scores.js'][len('window.ATLAS = '):-2])
    assert [(b['id'],len(b['tests']),len(b['models'])) for b in scores['boards']]==[('FEV',100,68),('TIME',98,50)]
    assert all(len(m['r'])==len(b['tests']) for b in scores['boards'] for m in b['models'])
    assert {t[1] for b in scores['boards'] for t in b['tests'] if t[2]=='energy'}.isdisjoint({'redset'})
    assert not next(m for m in scores['models'] if m['name']=='QiYao-M')['open']
    assert sorted(re.findall(r'data-dot="([^"]+)"',files['resources.html']))==sorted(m['id'] for m in models)
    for r in cross:
        for row in r['fields'].values():
            for cell in row:
                if cell['evidence_type']=='upstream_pinned':
                    assert re.search(r'/[0-9a-f]{40}/.*#L\d+',cell['upstream_url_with_commit_and_line']),r['id']
    for path,body in files.items():
        if path.endswith('.py'):compile(body,path,'exec')
        assert not re.search(r'/(?:Volumes/|Users/|rds/projects/)|BEGIN (?:RSA |OPENSSH )?PRIVATE KEY',body),path
    for entry in ET.fromstring(files['weekly.atom']).findall('{*}entry'):
        assert urlsplit(entry.findtext('{*}id')).fragment in docs['weekly.html'].ids
    names=docs['index.html'].assets | {'index.html'}
    size=sum(len(gzip.compress(files[name].encode(),mtime=0)) for name in names)
    assert size <= 150000
    digest=hashlib.sha256()
    for name in sorted(files):
        digest.update(name.encode()+b'\0'+files[name].encode()+b'\0')
    print('Community' if community else 'Full',len(by),'resources,',len(files),'files,',size,'gzip bytes,',digest.hexdigest())


if __name__=='__main__':
    verify(False)
    verify(True)
