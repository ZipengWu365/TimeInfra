"""Offline build. Inputs are confined to the reviewed public source tree."""
import argparse
import json
import re
from datetime import date
from html import escape as e
from pathlib import Path
from urllib.parse import urlsplit
from string import Template

import guide
import timeline
from model_refs import add_pin, validate_signal, validate_routes
import lab
import community as publishing

ROOT = Path(__file__).resolve().parent
def read(name):
    p = (ROOT / name).resolve()
    if ROOT not in p.parents:
        raise ValueError(name)
    return p.read_text(encoding='utf-8')


def validate(x):
    if isinstance(x, dict):
        for k, v in x.items():
            if k in {'url','repo_url','date_source','spec_source','config_source','code','package_url','notes','license_source','context_source','checkpoint_url','upstream_url_with_commit_and_line','overview'} and v and not v.startswith(('https://','index.html#')):
                raise ValueError('Invalid URL: '+v)
            validate(v)
    elif isinstance(x, list):
        for v in x:
            validate(v)
    elif isinstance(x,str):
        if x.startswith('https://'):
            u=urlsplit(x)
            if not u.hostname or u.username or u.password or re.search(r'arxiv\.|doi\.org|/papers?/|/resolve/|\.(pt|bin|safetensors|ckpt)$',u.netloc+u.path,re.I):
                raise ValueError(x)
        if re.search(r'^(file:|javascript:|/Volumes/|/Users/|/rds/|http:)',x,re.I):
            raise ValueError(x)


def load(name):
    obj=json.loads(read(name+'.json'))
    validate(obj)
    return obj


def js(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',',':')).replace('<','\\u003c')


def link(url,text):
    return f'<a href="{e(url)}">{e(text)}</a>'


def shell(title,content,scripts=()):
    scripts=''.join(f'<script defer src="{x}.js"></script>' for x in scripts)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)} · TimeInfra</title><link rel="icon" href="Sphere-Small.svg">
<link rel="stylesheet" href="home.css"><link rel="stylesheet" href="portal.css">{scripts}</head>
<body id="top"><a class="skip" href="#main">Skip to content</a><header></header>
<main class="wrap sheet" id="main">{content}</main><footer class="wrap"><a href="index.html">TimeInfra</a><a href="#top">Back to top ↑</a></footer></body></html>"""


def atlas(records):
    choices=''
    pages=''
    for r in records:
        key=r['id']
        goal={'ptb-xl':'patient','human-activity-recognition-using-smartphones':'har','wristharbench':'har','tsdecompose-benchmark':'signal','tsb-ad':'stream'}.get(key)
        action_link='lab.html#'+goal if goal else ('lab.html#bike' if r['left']!=r['right'] else 'lab.html#recipes')
        if r.get('application_path'):
            action_link='applications.html#'+r['application_path']
        action_label='All wrist EMG tests →' if r.get('application_path') else 'Check a design →'
        choices+=f'<option value="{key}">{e(r["name"])}</option>'
        rows=''
        for label,values in r['fields'].items():
            cells=''
            for f in values:
                url=f['upstream_url_with_commit_and_line']
                if not url and f['evidence_type']!='unknown':
                    raise ValueError(key)
                loc=url.split('#')[-1] if url and '#' in url else 'Source'
                cells+='<td>'+e(f['value'])+'<small>'+(link(url,loc+' ↗') if url else 'Evidence needed')+(' · '+e(f['evidence_type'].replace('_',' ')) if url else '')+'</small></td>'
            rows+='<tr><th scope="row">'+e(label)+'</th>'+cells+'</tr>'
        cols='<th>FEV-Bench</th><th>GIFT-Eval · short</th>' if r['left']!=r['right'] else '<th>Reference</th>'
        refs=' '.join(link(u,'Horizon '+u.split('#')[-1]+' ↗') for u in r['additional'])
        mode=' data-section="wrist"' if r.get('application_path') else ''
        note_label='Sample methods text' if mode else 'Protocol note'
        action_heading='Example' if key=='meta-gestures' else 'How to compare' if mode else 'Resolution'
        pages+=f"""<article class="protocol" id="{key}"{mode}><div><div class="eyebrow">{e(r['basis'])}</div><h2>{e(r['name'])}</h2>
<table><thead><tr><th>Condition</th>{cols}</tr></thead><tbody>{rows}</tbody></table><small>{refs}</small></div>
<aside><div class="eyebrow">01 · Finding</div><h3>{e(r['verdict'])}</h3>
<div class="eyebrow">02 · {action_heading}</div><p>{e(r['action'])}</p>
<div class="eyebrow">03 · {note_label}</div><p class="note">{e(r['note'])}</p>
<div class="buttons js-only"><button data-copy="md">Copy Markdown</button><button data-copy="tex">Copy LaTeX</button><button data-copy="save">Save note ↓</button></div>
<a href="{action_link}">{action_label}</a></aside></article>"""
    return shell('Benchmark Atlas',f"""<div class="eyebrow">Evaluation protocols</div><h1>Benchmark <em>Atlas</em></h1>
<p id="atlas-overview">26 candidate pairs across FEV and GIFT-Eval short. 25 differ in horizon. Matching names alone cannot establish sample identity.</p>
<div class="switchbar js-only"><label>Protocol <select id="protocol">{choices}</select></label>
<a href="#jena_weather-H-short">Jena weather</a><a href="#hospital-M-short">Hospital</a><a href="#multiverse">Multiverse</a><a href="#meta-gestures">Wrist gestures</a>
<a href="protocols_atlas.json" download>JSON ↓</a><output id="notice"></output></div>{pages}""",['atlas'])

def weekly(rows,by):
    html=''
    for issue in rows:
        releases=issue['releases']
        start,end=issue['start'],issue['end']
        if (date.fromisoformat(end)-date.fromisoformat(start)).days!=6:
            raise ValueError('Week range')
        html+=f'<div class="issue" id="week-{end}"><div class="issue-title"><h2>{start} – {end}</h2><span>{len(releases)} releases · {issue["checked"]} source checks</span></div>'
        quiet=[]
        for r in releases:
            if r.get('impact')=='Routine':
                quiet.append(r)
                continue
            key,ver=r['id'],r['version']
            if key not in by or not start<=r['date']<=end or not re.fullmatch(r'\d+(\.\d+)*',ver):
                raise ValueError(key)
            name=by[key]['name']
            release_url=r['notes'] if r.get('source')=='github' else by[key].get('package_url',by[key]['url'])+ver+'/'
            html+=f"""<article class="release" id="{key}-{ver}"><div><time>{r['date']}</time>
<h3>{link(release_url,name+' '+ver+' ↗')}</h3>{link(r['notes'],'Release notes ↗')}</div>
<div><div class="eyebrow">{e(publishing.topic(by[key]))} · {e(r.get('impact','Review'))} · {e(r['parameter'])}</div>
<h4>{e(r['title'])}</h4><p>{e(r['change'])}</p><p class="action-note"><b>Try this</b> {e(r['check'])}</p></div></article>"""
        if quiet:
            html+='<details><summary>Routine updates</summary>'+''.join(link(r['notes'],r['id']+' '+r['version']) for r in quiet)+'</details>'
        html+='</div>'
    return Template(read('weekly.template.html')).substitute(issues=html)


def render(community=False):
    data=load('data/catalog_v3')
    protocols=load('data/protocols_atlas')
    config=load('data/blueprints_recipes')
    issues=load('issues')
    rows=data['resources']
    by={r['id']:r for r in rows}
    if len(by)!=len(rows) or len(data['tasks'])!=7 or len(data['applications'])!=5:
        raise ValueError('Incomplete or duplicate records')
    hubs,github_pins={},{}
    leads={}
    for key,r in by.items():
        if not re.fullmatch('[A-Za-z0-9_.-]+',key) or key!=r['resource_id'] or not isinstance(r['affiliated'],bool):
            raise ValueError(key)
        stamp=r['release_date']
        if not re.fullmatch(r'\d{4}(?:-\d\d(?:-\d\d)?)?',stamp) or int(stamp[:4])!=r['year'] or not r['date_source']:
            raise ValueError('Date missing for '+key)
        date.fromisoformat(stamp+'-01'*(2-stamp.count('-')))
        if 'revision' in r and (r['url']!='https://huggingface.co/'+r['repo'] or not re.fullmatch('[a-f0-9]{40}',r['revision'])):
            raise ValueError(key)
        if r.get('runner') and (r['runner']!=key+'.py' or not r.get('revision')):
            raise ValueError('Invalid runner '+key)
        if r['type']=='model':
            leads.setdefault(r['family'],[]).extend([key] if r['main'] else [])
            if r.get('signals'):
                validate_signal(r,data['applications'])
            if r.get('github_revision'):
                add_pin(github_pins,r,'model')
            if r.get('config_source') and not re.search(r'/blob/[a-f0-9]{40}/',r['config_source']):
                raise ValueError('Unpinned configuration for '+key)
            if r.get('config_source','').startswith('https://huggingface.co/') and r['revision'] not in r['config_source']:
                raise ValueError('Inconsistent configuration for '+key)
            if r.get('revision'):
                add_pin(hubs,r,'model')
            for source in r.get('alternatives',[]):
                add_pin(hubs,source,'alternative')
                if source['url']!='https://huggingface.co/'+source['repo']+'/tree/'+source['revision']:
                    raise ValueError('Unpinned alternative for '+key)
            for field in ('context','context_note','past_covariates','future_covariates','reported','spec_source','license','output_head'):
                if not r.get(field) or re.search('unknown|unlisted',str(r[field]),re.I):
                    raise ValueError(f'{key} / {field}')
        if not (r['tasks'] or r['applications']):
            raise ValueError('Missing task or application for '+key)
    if any(len(items)!=1 for items in leads.values()):
        raise ValueError('Expected one lead model per family')
    for category in timeline.CATEGORIES:
        for slug,p in data[category].items():
            ids=p['models']
            if len(ids)!=len(set(ids)) or any(leads[by[i]['family']][0] not in ids for i in ids):
                raise ValueError('Duplicate or hidden model on '+slug)
            if not re.fullmatch('[a-z-]+',slug):raise ValueError(slug)
            if 'resource_guide' in p and slug not in by[p['resource_guide']][category]:
                raise ValueError('Invalid resource guide for '+slug)
            for group in timeline.GROUPS:
                for key in p[group]:
                    if slug not in by[key][category]:raise ValueError((key,slug))
    validate_routes(data['applications'],by)
    catalog=data['guide']
    if community:
        by={i:r for i,r in by.items() if not r['affiliated']}
        data['resources']=list(by.values())
        catalog['tools']={k:v for k,v in catalog['tools'].items() if v['resource_id'] in by}
        for t in catalog['tasks']:
            t['choices']={k:v for k,v in t['choices'].items() if k in catalog['tools']}
        for category in timeline.CATEGORIES:
            for p in data[category].values():
                if p.get('resource_guide') not in by:
                    p.pop('resource_guide',None)
                for group in timeline.GROUPS:
                    p[group]=[i for i in p[group] if i in by]
                for label,ids in p.get('tool_groups',{}).items():
                    p['tool_groups'][label]=[i for i in ids if i in by]
                p['tags']=[tag for tag in p['tags'] if tag not in {'EchoTime','DeTime','TSDecompose','WristHARBench','WISP','Industry Quant Live'}]
        protocols=[r for r in protocols if r['left'] in by and r['right'] in by]
        for issue in issues:
            issue['releases']=[r for r in issue['releases'] if r['id'] in by]
    if any(t['resource_id'] not in by for t in catalog['tools'].values()):
        raise ValueError('Tool reference')
    if len({r['id'] for r in protocols})!=len(protocols) or any(r[k] not in by for r in protocols for k in ('left','right')):
        raise ValueError('Atlas references')
    for r in protocols:
        if not re.fullmatch(r'[A-Za-z0-9_.-]+',r['id']):raise ValueError('Invalid protocol ID')
        for row in r['fields'].values():
            if len(row)!=(1 if r['left']==r['right'] else 2) or any(f['evidence_type'] not in {'upstream_pinned','derived','tested','unknown'} for f in row):
                raise ValueError('Invalid field evidence for '+r['id'])
    # A benchmark path can have data and a scoring protocol without any model entry.
    indexed={r['id']:r for r in protocols}
    for slug,app in data['applications'].items():
        for key,path in app.get('benchmark_paths',{}).items():
            tests=[by[i] for i in app['benchmarks'] if by[i].get('benchmark_signal')==key]
            if key in app.get('signals',{}) or path['featured'] not in {t['id'] for t in tests}:
                raise ValueError('Invalid benchmark path '+key)
            for t in tests:
                ds=t.get('dataset')
                spec=indexed.get(t.get('atlas'),{})
                if (ds not in app['datasets'] or by[ds].get('benchmark_signal')!=key
                        or t['type']!='benchmark' or by[ds]['type']!='dataset'
                        or not t.get('metric') or not t.get('official_split')
                        or spec.get('application_path')!=slug+'-'+key
                        or spec.get('left')!=t['id'] or spec.get('right')!=t['id']):
                    raise ValueError('Broken benchmark or dataset link for '+t['id'])
    for r in config['recipes']:
        if not re.fullmatch(r'[a-z0-9_]+\.py',r['script']) or r['id'] not in config['presets']:
            raise ValueError('Invalid recipe reference')

    assets='Sphere.svg Sphere-Small.svg Sphere-Live.svg home.css portal.css stack.css site.css tools.css timeline.css home.js portal.js stack.js tools.js lab.js rules_engine.js correction.js atlas.js'.split()
    if not community:assets.extend(['examples.js','app.js','echo.svg','de.svg','neuro.svg'])
    files={name:read('assets/'+name) for name in assets}
    if not community:files['explore.html']=read('explore.template.html')
    home=timeline.home(data,by,read('home.template.html'),community)
    registry={k:v for k,v in data.items() if k!='guide'}
    registry['pairs']={p['id']:[v['value'].split()[0] for v in p['fields']['Horizon']] for p in protocols if p['left']=='fev'}
    files.update({'index.html':home,'resources.html':timeline.directory(by,read('resources.template.html')),
                  'tools.html':guide.render(catalog,home,read('tools.template.html'),by),
                  'weekly.html':weekly(issues,by),'weekly.atom':publishing.feed(issues,by),
                  'registry.js':'window.TI = '+js(registry)+';\n','atlas.html':atlas(protocols),
                  'protocols_atlas.json':js(protocols)+'\n','catalog_v3.json':js(data)+'\n',
                  'blueprints_recipes.json':read('data/blueprints_recipes.json')})
    for category in timeline.CATEGORIES:
        files[category+'.html']=timeline.path_page(category,data[category],by,shell,protocols)
    # The old domain URLs remain usable on disk, including without JavaScript.
    for name,slug in {'domains':'','wearables':'wearables','energy':'energy','physiology':'healthcare','streams':'finance'}.items():
        target='applications.html'+('#'+slug if slug else '')
        title=data['applications'][slug]['name'] if slug else 'Real-World Applications'
        files[name+'.html']=shell(title,'<h1>'+e(title)+'</h1><p>'+link(target,'Open timeline →')+'</p>').replace('</head>','<meta http-equiv="refresh" content="0;url='+target+'"></head>')
    files.update(lab.pages(by,config,read,shell,js,link))
    files.update(publishing.pages(by, read, shell, link))
    for key,v in list(files.items()):
        if not key.endswith('.html'):continue
        v=re.sub('<header>.*?</header>',lambda m:timeline.nav(key,data),v,flags=re.S)
        v=v.replace('</head>','<link rel="stylesheet" href="stack.css"><link rel="stylesheet" href="timeline.css"><script defer src="stack.js"></script></head>')
        links='<div class="wrap utility"><a href="tools.html">Tool guide</a><a href="lab.html">Experiment checker</a><a href="correction.html">Suggest field correction</a><a href="GOVERNANCE.md">Governance</a><a href="CONTRIBUTING.md">Contributing</a><a href="weekly.atom">Atom feed</a><a href="catalog_v3.json" download>Catalog ↓</a></div>'
        files[key]=v.replace('</body>',links+'</body>')
    return files



def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('--site', type=Path, default=ROOT/'build')
    cli.add_argument('--check',action='store_true')
    cli.add_argument('--community-only',action='store_true')
    args=cli.parse_args()
    if args.community_only and not args.check and args.site.exists() and any(args.site.iterdir()):
        cli.error('Build the community test into an empty directory')
    files=render(args.community_only)
    for name,content in files.items():
        path=args.site/name
        blob=content.encode('utf-8')
        if args.check:
            if not path.exists() or path.read_bytes()!=blob:
                raise SystemExit('Out of date: '+name)
        else:
            path.parent.mkdir(parents=True,exist_ok=True)
            if not path.is_file() or path.read_bytes()!=blob:
                path.write_bytes(blob)
    print('Checked' if args.check else 'Built',len(files),'files')


if __name__=='__main__':
    main()

