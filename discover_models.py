#!/usr/bin/env python3
"""Review public model metadata. Never build, publish, or retrieve model artifacts."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from pathlib import Path
import fcntl
import json
import os
import re
import tempfile

from model_refs import add_pin
from model_sources import WATCH, inspect_github_tip, inspect_group, inspect_pin, inspect_github, inspect_pkg, inspect_hashes

ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent/'timeinfra-model-reviews'
TAGS=('time-series-forecasting','time-series','time-series-classification')
PACKAGES={'timesfm','chronos-forecasting','autogluon.timeseries'}


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def references(data,decisions):
    if data.get('schema')!='timeinfra/catalog/3':
        raise ValueError('Unexpected catalog schema')
    refs,seen={},{}
    def add(row,kind):
        key=row['repo'].casefold()
        add_pin(seen,row,kind)
        refs[key]=dict(repo=row['repo'],revision=row['revision'],kind=kind)
    for r in data['resources']:
        if r['type']!='model':continue
        if r.get('revision'):add(r,'model')
        for source in r.get('alternatives',[]):add(source,'alternative')
    for r in decisions:
        if not r['reason'].strip():raise ValueError('Review reason required')
        add(r,'deferred')
        refs[r['repo'].casefold()]['reason']=r['reason']
    if not refs:raise ValueError('Empty catalog')
    return refs


def collect(data,refs,state,now,wide=False):
    sources,errors={},{}
    jobs=[('family:'+a+'/'+b,inspect_group,(a,b)) for a,b in WATCH]
    # A full scan of named families also catches older repos made public today.
    for tag in TAGS:
        key='tag:'+tag
        stamp=state.get('last_success',{}).get(key)
        last=datetime.fromisoformat(stamp) if stamp else now
        if wide or not stamp or (now.date()-last.date()).days>=7:
            jobs.append((key,inspect_group,(None,tag,last.date()-timedelta(days=14))))
    upstream=set()
    github_pins={}
    for r in data['resources']:
        if r.get('pypi') in PACKAGES:
            jobs.append(('pypi:'+r['pypi'],inspect_pkg,(r['pypi'],)))
        if r['type']=='model':
            if r.get('github_revision'):
                github_pins[r['repo']]=r['github_revision']
            code=r.get('code',r['url'])
            if code.startswith('https://github.com/'):
                upstream.add(code[len('https://github.com/'):].rstrip('/'))
    jobs.extend(('commit:'+repo,inspect_github_tip,(repo,sha)) for repo,sha in sorted(github_pins.items()))
    jobs.extend(('github:'+repo,inspect_github,(repo,)) for repo in sorted(upstream))

    def run(job):
        key,fn,args=job
        try:return key,fn(*args),None
        except Exception as exc:return key,None,type(exc).__name__+' '+str(exc)[:160]

    def batch(requests):
        with ThreadPoolExecutor(max_workers=4) as pool:
            for key,result,error in pool.map(run,requests):
                if error:errors[key]=error
                else:sources[key]=result
    batch(jobs)
    seen={x['repo'].casefold() for s in sources.values() for x in s.get('records',[])}
    batch([('repo:'+r['repo'],inspect_pin,(r['repo'],)) for k,r in refs.items() if k not in seen])
    # Same repository name across publishers is a lead, never sufficient evidence of a mirror.
    known={k.split('/')[1]:r for k,r in refs.items() if r['kind']=='model'}
    new={r['repo'].casefold():r for s in sources.values() for r in s.get('records',[])}
    comparisons={}
    checks={}
    for repo,item in sorted(new.items()):
        link=known.get(repo.split('/')[1])
        if not link or repo in refs or item['gated'] is not False:continue
        cached=state.get('hub',{}).get(repo,{}).get('comparison',{})
        pair=[item['repo']+'@'+item['revision'],link['repo']+'@'+link['revision']]
        if pair==cached.get('pair'):
            comparisons[repo]=cached
        elif len(checks)<24:
            comparisons[repo]={'pair':pair}
            for name in pair:checks[name]=('hash:'+name,inspect_hashes,tuple(name.split('@')))
    batch(list(checks.values()))
    for repo,c in comparisons.items():
        if 'result' in c:continue
        a,b=(sources.get('hash:'+name,{}).get('hashes',[]) for name in c['pair'])
        if a and b:c['result']='same weight hashes' if a==b else 'different weight hashes'
        elif all('hash:'+n in sources for n in c['pair']):c['result']='incomplete hash metadata'
    return dict(utc=now.isoformat(),sources=sources,errors=errors,comparisons=comparisons)


def review_flags(row):
    name=row['repo'].casefold()
    flags=[]
    if row['gated'] is not False:flags.append('access')
    if not row['license_tags'] or 'other' in row['license_tags']:flags.append('licence')
    if not row.get('stored'):flags.append('verify files')
    if re.search(r'flax|jax|transformers|onnx|gguf|autogluon/chronos',name):flags.append('check format or mirror')
    if re.search(r'gift.?eval|fevbench|experimental|synth|agent|kvcache|lora|fine.?tun',name):flags.append('check scope')
    return flags


def reconcile(data,refs,previous,snapshot):
    state=deepcopy(previous)
    ledger=state.setdefault('hub',{})
    successes=state.setdefault('last_success',{})
    last=state.setdefault('releases',{})
    changes=[]
    stamp=snapshot['utc']
    errors=dict(snapshot['errors'])
    rows,seen_by={},{}
    packages={r['pypi']:r['version'] for r in data['resources'] if r.get('pypi')}
    for key,source in snapshot['sources'].items():
        successes[key]=stamp
        for row in source.get('records',[]):
            repo=row['repo'].casefold()
            if repo in rows and rows[repo]!=row:errors['conflict:'+repo]='Inconsistent Hub responses'
            rows[repo]=row
            seen_by.setdefault(repo,[]).append(key)
        if 'package' in source:
            pkg=source['package']
            current=[source['latest'],source['review'],packages[pkg]]
            if (current[0]!=current[2] or current[1]) and current!=last.get(key):
                changes.append(dict(kind='package',repo=pkg,version=current[0],url='https://pypi.org/project/'+pkg+'/'))
            last[key]=current
        if 'head_sha' in source:
            current=[source['head_sha'],source['catalog_pin']]
            if current[0]!=current[1] and current!=last.get(key):
                changes.append(dict(kind='code revision',repo=key[7:],version=current[0],url=source['url']))
            last[key]=current
        if 'releases' in source:
            before=last.get(key)
            for release in source['releases']:
                if before is not None and release['id'] not in before:
                    changes.append(dict(kind='release',repo=key[7:],version=release['tag'],url=release['url']))
            last[key]=[r['id'] for r in source['releases']]
    trusted={a.casefold() for a,_ in WATCH}|{k.split('/')[0] for k in refs}
    for repo,row in sorted(rows.items()):
        if 'conflict:'+repo in errors:
            for src in seen_by[repo]:
                if src in previous.get('last_success',{}):successes[src]=previous['last_success'][src]
                else:successes.pop(src,None)
            continue
        ref=refs.get(repo)
        old=ledger.get(repo,{})
        current=[row['gated'],row['license_tags']]
        same_pin=ref and row['revision']==ref['revision']
        # Preserve a change of terms even if a repository owner leaves the SHA unchanged.
        if old.get('revision')==row['revision']:
            terms=old['initial_terms']
        else:
            terms=current
        if not ref:kind='candidate' if repo.split('/')[0] in trusted else 'verify publisher'
        elif not same_pin:kind='revisit' if ref['kind']=='deferred' else 'revision'
        elif current!=terms:kind='terms'
        else:kind=ref['kind']
        flags=review_flags(row)
        if old and current!=[old['gated'],old['license_tags']]:flags.append('terms changed')
        record=dict(row,kind=kind,initial_terms=terms,last_seen=stamp,flags=flags,
                    catalog_pin=ref['revision'] if ref else None)
        comparison=snapshot.get('comparisons',{}).get(repo,{})
        if comparison.get('result'):
            record['comparison']=comparison
            flags.append(comparison['result']+' vs '+comparison['pair'][1].split('@')[0])
        if ref and 'reason' in ref:record['reason']=ref['reason']
        ledger[repo]=record
        fields=('revision','kind','gated','license_tags','catalog_pin')
        if any(record.get(k)!=old.get(k) for k in fields):
            if kind not in {'model','alternative','deferred'} or old.get('kind')=='terms':
                changes.append(dict(kind=kind if kind!='model' else 'terms restored',repo=row['repo'],
                                    version=row['revision'],url=row['card'],flags=flags))
    unknown=sorted(k for k in refs if k not in rows or 'conflict:'+k in errors)
    for key in unknown:errors.setdefault('unknown:'+key,'Not verified on this scan')
    # Keep unresolved candidates visible after network failures and between weekly sweeps.
    pending=[r for k,r in sorted(ledger.items()) if r['kind'] not in {'model','alternative','deferred'}]
    stats=dict(queries=len(snapshot['sources']),family_scans=sum(k.startswith('family:') for k in snapshot['sources']),
               tag_scans=sum(k.startswith('tag:') for k in snapshot['sources']),
               references=dict(Counter(r['kind'] for r in refs.values())),
               verified=len(refs)-len(unknown),pending=dict(Counter(r['kind'] for r in pending)),
               new_events=dict(Counter(r['kind'] for r in changes)),errors=len(errors))
    previous_errors=set(previous.get('errors',{}))
    state.update(errors=errors,last_run=stamp)
    report=dict(utc=stamp,stats=stats,changes=changes,errors=errors,unknown=unknown,pending=pending,
                new_errors=sorted(set(errors)-previous_errors),recovered=sorted(previous_errors-set(errors)))
    return state,report


def markdown(report):
    s=report['stats']
    lines=['# Model Zoo review · '+report['utc'][:10],'',
           f"Verified {s['verified']} of {sum(s['references'].values())} Hub references. "
           f"{s['errors']} unresolved source checks. No catalog or website changes.",'',
           '## Changes since the previous check','']
    for item in report['changes']:
        lines.append(f"- {item['kind']} · [{item['repo']}]({item['url']}) · {item['version'][:12]}")
    if not report['changes']:lines.append('No changes detected in the sources that responded.')
    if report['errors']:
        lines.extend(['','## Check these sources',''])
        lines.extend(f'- {key} · {v}' for key,v in report['errors'].items())
    for group in ['revision','terms','revisit','candidate','verify publisher']:
        entries=[r for r in report['pending'] if r['kind']==group]
        if not entries:continue
        lines.extend(['','## '+group.capitalize()+f' ({len(entries)})',''])
        if group=='verify publisher':
            publishers={r['repo'].split('/')[0] for r in entries}
            same=sum(r.get('comparison',{}).get('result')=='same weight hashes' for r in entries)
            lines.extend([f"{len(publishers)} publishers. {same} repositories match the weight hashes of a listed model. A weight match alone does not establish authorship or equivalent code.",''])
        previous=None
        for r in entries:
            publisher=r['repo'].split('/')[0]
            if group=='verify publisher' and previous!=publisher:
                lines.extend(['','### '+publisher,''])
                previous=publisher
            note=' · '.join(filter(None,[', '.join(r['flags']),r.get('reason')]))
            lines.append(f"- [{r['repo']}]({r['card']}) · {r['revision'][:9]} · last seen {r['last_seen'][:10]}"+(' · '+note if note else ''))
    lines.extend(['','Verify the publisher, data window, access, licence, and intended task before inclusion. A new revision can be a README edit.',''])
    return '\n'.join(lines)


def write(path,content):
    if not isinstance(content,str):content=json.dumps(content,indent=2,sort_keys=True,ensure_ascii=False)+'\n'
    with tempfile.NamedTemporaryFile('w',dir=path.parent,encoding='utf-8',delete=False) as tmp:
        tmp.write(content)
    os.replace(tmp.name,path)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,default=OUT)
    p.add_argument('--wide',action='store_true',help='Include the weekly tag sweep now')
    args=p.parse_args()
    out=args.out.resolve()
    if ROOT in [out,*out.parents] or out in ROOT.parents:
        p.error('Choose a private report directory outside the source and site')
    data=read(ROOT/'data/catalog_v3.json')
    refs=references(data,read(ROOT/'data/discovery_decisions.json'))
    out.mkdir(mode=0o700,parents=True,exist_ok=True)
    with (out/'.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        path=out/'state.json'
        previous=read(path) if path.exists() else {}
        now=datetime.now(timezone.utc)
        snapshot=collect(data,refs,previous,now,args.wide)
        state,report=reconcile(data,refs,previous,snapshot)
        log=out/'history'
        log.mkdir(mode=0o700,exist_ok=True)
        write(log/(now.strftime('%Y%m%dT%H%M%S.%fZ')+'.json'),dict(snapshot=snapshot,changes=report['changes']))
        write(out/'latest.json',report)
        write(out/'review.md',markdown(report))
        write(path,state)
        print(json.dumps(report['stats'],ensure_ascii=False))
        print(out/'review.md')
        if report['errors']:raise SystemExit('Partial scan. Failed checks remain unresolved.')


if __name__=='__main__':main()
