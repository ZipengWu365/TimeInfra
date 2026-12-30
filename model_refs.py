"""Shared validation for reviewed model files and public repository references."""
import re
from pathlib import PurePosixPath


def add_pin(seen, row, kind):
    """One repository may have several distinct files at the same reviewed revision."""
    name=row['repo']
    key=name.casefold()
    sha=row.get('revision') or row.get('github_revision','')
    checkpoint=row.get('checkpoint')
    if (not re.fullmatch(r'[\w.-]+/[\w.-]+',name,re.ASCII) or '..' in name or
            not re.fullmatch('[a-f0-9]{40}',sha)):
        raise ValueError('Invalid pinned repository '+name)
    if checkpoint and (not re.fullmatch(r'[\w./-]+',checkpoint,re.ASCII) or
            PurePosixPath(checkpoint).is_absolute() or '..' in checkpoint or
            str(PurePosixPath(checkpoint))!=checkpoint):
        raise ValueError('Invalid file in '+name)
    files=seen.setdefault(key, {})
    if files and (kind!='model' or not checkpoint or None in files or checkpoint in files
                  or any(item!=(kind,sha,row.get('family')) for item in files.values())):
        raise ValueError('Conflicting revision or duplicate file in '+name)
    files[checkpoint]=(kind,sha,row.get('family'))


def validate_signal(row,apps):
    sha=row.get('revision') or row.get('github_revision')
    host='https://huggingface.co/' if row.get('revision') else 'https://github.com/'
    name=row['id']
    for field in ('signal_input','sampling','model_role','checkpoint','context_unit','checkpoint_url'):
        if not row.get(field):raise ValueError(f'Missing {field} for {name}')
    directory=PurePosixPath(row['checkpoint']).parent
    link=host+row['repo']+'/tree/'+sha
    if directory!=PurePosixPath('.'):link+='/'+str(directory)
    if task:=row.get('task_release'):
        prefix=host+row['repo']+'/tree/'+sha+'/'
        if not task.get('label') or not re.fullmatch(re.escape(prefix)+r'[\w-]+(?:/[\w-]+)*',task.get('url','')):
            raise ValueError('Unpinned task release for '+name)
    if row.get('package_name'):
        # Externally hosted archives are referenced through the publisher's pinned instructions.
        guide=host+row['repo']+'/blob/'+sha+'/README.md'
        if (not row.get('github_revision') or not re.fullmatch(r'[\w.-]+\.tar(?:\.gz)?',row['package_name'])
                or row.get('package_bytes',0)<=0 or not re.fullmatch(re.escape(guide)+r'#L\d+-L\d+',row['checkpoint_url'])):
            raise ValueError('Invalid upstream package for '+name)
        link=row['checkpoint_url']
    if row['url']!=host+row['repo'] or row['checkpoint_url']!=link:
        raise ValueError('Unpinned model directory for '+name)
    if len(row['applications'])!=1:raise ValueError('Expected one application for '+name)
    app=apps[row['applications'][0]]
    routes=set(app.get('signals',{}))|{k for k,v in app.get('benchmark_paths',{}).items() if v.get('compare')}
    if not set(row['signals'])<=routes or name not in app['models']:
        raise ValueError('Invalid signal assignment for '+name)


def validate_walkthroughs(apps, by):
    """Each example needs a runnable guide and two pinned choices of weights."""
    for key,app in apps.items():
        routes=[(s['example_model'],s['dataset']) for s in app.get('signals',{}).values() if s.get('example_model')]
        example=app.get('walkthrough')
        if example:
            name=example['model']
            item=by[name]['walkthrough']
            if item.get('path')!=key+'-'+example['anchor'] or not item.get('topic'):
                raise ValueError('Invalid application link for '+name)
            routes.append((name,item['dataset']))
        for name,dataset in routes:
            r=by[name]
            w=r['walkthrough']
            if (name not in app['models'] or dataset not in app['datasets'] or
                    by[dataset]['type']!='dataset' or w['dataset']!=dataset or w['data_url']!=by[dataset]['url']
                    or by[dataset].get('example_model')!=name):
                raise ValueError('Incorrect example data for '+name)
            rev=r.get('revision') or r['github_revision']
            prefix=r['url']+'/tree/'
            if (not re.fullmatch(re.escape(prefix+rev)+r'(?:/[\w.-]+)*',r['checkpoint_url'])
                    or not re.fullmatch(re.escape(prefix)+r'[a-f0-9]{40}(?:/[\w.-]+)*',w['alternate_url'])
                    or w['alternate_url']==r['checkpoint_url']
                    or not re.fullmatch(re.escape(r['code'])+r'/blob/[a-f0-9]{40}/[^ ]+',w['url'])):
                raise ValueError('Unverified example link for '+name)


def validate_training_pairs(by):
    """A comparison must name two different checkpoints of the same size."""
    for row in by.values():
        if 'training_peer' not in row:
            continue
        other=by.get(row['training_peer'],{})
        scores=row.get('reported_skill',{})
        if (row['type']!='model' or other.get('training_peer')!=row['id']
                or any(row.get(k)!=other.get(k) for k in ('family','reported','stored','tasks','applications'))
                or {row.get('training_data'),other.get('training_data')}!={'Synthetic data only','Real and synthetic data'}
                or row.get('training_source')!=row['url']+'/blob/'+row['revision']+'/README.md'):
            raise ValueError('Invalid training data pair for '+row['id'])
        synth=row if row['training_data']=='Synthetic data only' else other
        if (scores.get('source')!=synth.get('training_source','')+'#benchmark-results'
                or any(type(scores.get(k)) not in (int,float) or not -float('inf')<scores[k]<=100
                       for k in ('fev_sql','gift_wql','time_wql'))):
            raise ValueError('Invalid reported skill for '+row['id'])


def validate_routes(apps,by):
    validate_training_pairs(by)
    validate_walkthroughs(apps,by)
    keys=set()
    for app_slug,app in apps.items():
        covered_datasets,covered_benchmarks=set(),set()
        for key,route in app.get('signals',{}).items():
            ids=route['compare']
            if (not re.fullmatch('[a-z-]+',key) or key in keys or route['dataset'] not in app['datasets']
                    or len(set(ids))!=len(ids) or not 2<=len(ids)<=3 or any(
                        i not in app['models'] or key not in by[i].get('signals',[]) for i in ids)):
                raise ValueError('Broken signal route '+key)
            ds=route.get('datasets',[])
            bm=route.get('benchmarks',[])
            if not set(ds)<=set(app['datasets']) or not set(bm)<=set(app['benchmarks']):
                raise ValueError('Invalid dataset or benchmark list for '+key)
            covered_datasets.update(ds)
            covered_benchmarks.update(bm)
            keys.add(key)
        for key,path in app.get('benchmark_paths',{}).items():
            ids=path.get('compare',[])
            if key in keys or not re.fullmatch('[a-z-]+',key):
                raise ValueError('Invalid benchmark signal '+key)
            keys.add(key)
            covered_datasets.update(i for i in app['datasets'] if by[i].get('benchmark_signal')==key)
            covered_benchmarks.update(i for i in app['benchmarks'] if by[i].get('benchmark_signal')==key)
            if not ids:continue
            if (not 2<=len(ids)<=3 or len(set(ids))!=len(ids) or
                any(i not in app['models'] or key not in by[i]['signals'] for i in ids) or
                len({by[i]['benchmark_id'] for i in ids})!=1):
                raise ValueError('Comparison must use the same wrist task')
            for test in app['benchmarks']:
                b=by[test]
                if b.get('benchmark_signal')!=key:continue
                actual={i for i in app['models'] if by[i].get('benchmark_id')==test and key in by[i]['signals']}
                if not actual or actual!=set(b['trained_models']):
                    raise ValueError('Invalid model links for '+test)
        for key,dt in app.get('data_types',{}).items():
            if key in keys or not re.fullmatch('[a-z-]+',key):
                raise ValueError('Invalid data type '+key)
            ds=dt.get('datasets',[])
            bm=dt.get('benchmarks',[])
            ms=dt.get('models',[])
            if (not set(ds)<=set(app['datasets']) or not set(bm)<=set(app['benchmarks'])
                    or not set(ms)<=set(app['models'])):
                raise ValueError('Invalid dataset type membership for '+key)
            covered_datasets.update(ds)
            covered_benchmarks.update(bm)
            keys.add(key)
        if covered_datasets!=set(app['datasets']) or covered_benchmarks!=set(app['benchmarks']):
            raise ValueError('Uncovered datasets or benchmarks on '+app_slug)
        for model in app['models']:
            r=by[model]
            if r.get('signals') and not any(by[m]['main'] and r['family']==by[m]['family']
                     and set(r['signals'])<=set(by[m].get('signals',[])) for m in app['models']):
                raise ValueError('Hidden signal variant '+model)
