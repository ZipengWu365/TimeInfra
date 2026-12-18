"""Generate the two browse paths and the version-aware directory as complete HTML."""
from html import escape as e
from urllib.parse import quote
from collections import defaultdict
import re

GROUPS = {'benchmarks':'Benchmarks & Leaderboards', 'models':'Hugging Face Foundation Models',
          'tools':'Neural Architectures & Open-Source Toolkits', 'datasets':'Datasets & Collections'}
KINDS = {'models':'model','tools':'software','benchmarks':'benchmark','datasets':'dataset'}
CATEGORIES = {'tasks':'Core Tasks', 'applications':'Real-World Applications'}
# Each miniature shows a specific operation on the same sequence of observations.
GLYPHS = {
 'forecasting':'<path d="M2 26L12 20 21 24 30 11 39 15 50 7 58 12"/><path stroke-dasharray="3 4" d="M58 12L67 18 75 10 86 14 95 4"/><path opacity=".15" fill="currentColor" d="M58 12L67 12 75 5 86 6 95 1V13L86 22 75 17 67 22Z"/>',
 'classification':'<path d="M2 21H12L18 5 25 27 33 13 40 21H49M56 25Q65 5 73 17T93 10"/><path opacity=".35" d="M2 32H46M56 32H93"/>',
 'clustering':'<g fill="currentColor" stroke="none">'+''.join(f'<circle cx="{x}" cy="{y}" r="3" opacity="{o}"/>' for x,y,o in [(9,19,1),(20,15,.7),(13,9,.6),(25,7,1),(36,28,.45),(52,25,1),(43,21,.7),(64,9,.5),(71,17,.8),(79,6,1),(87,13,.6)])+'</g>',
 'anomaly-detection':'<path d="M2 23L14 18 25 24 35 20 44 24 54 6 63 23 73 20 83 24 94 19"/><circle cx="54" cy="6" r="5" fill="white"/><circle cx="54" cy="6" r="1.4" fill="currentColor"/>',
 'imputation':'<path d="M2 24L12 16 22 25 33 18M64 15L75 9 86 17 95 5"/><path stroke-dasharray="2 4" d="M33 18L45 9 55 22 64 15"/><circle cx="45" cy="9" r="3" fill="white"/><circle cx="55" cy="22" r="3" fill="white"/>',
 'similarity-search':'<path opacity=".16" fill="currentColor" d="M9 3H34V30H9ZM58 3H83V30H58Z"/><path d="M2 21H11L19 7 25 25 32 17 43 21 51 16 60 21 68 7 74 25 81 17 94 21"/>',
 'exploratory-analysis':'<path d="M2 24Q10 8 18 19T34 16 50 13 66 11 82 10L94 4"/><path stroke-dasharray="4 4" opacity=".55" d="M2 30L94 14"/>',
 'wearables':'<path d="M3 18H20L28 12 34 23 43 3 52 30 60 14 68 18H93"/>',
 'energy':'<path d="M2 28H13L20 17 26 23 34 7 44 9 52 21 60 13 68 28H94"/><path opacity=".45" d="M2 29Q44 -20 93 28"/>',
 'traffic':'<path d="M3 25L30 9 57 24 87 8M3 12L26 23 50 6 90 26"/><g fill="white"><circle cx="30" cy="9" r="4"/><circle cx="57" cy="24" r="4"/><circle cx="50" cy="6" r="4"/></g>',
 'healthcare':'<path d="M2 10H16L21 5 26 15 30 8 39 11H50L56 5 60 16 66 8H94M2 24Q10 13 18 24T34 24 50 24 66 24 82 24L92 22"/>',
 'finance':'<path d="M2 28L14 21 24 25 31 12 41 17 49 15 59 24 70 9 80 17 94 3"/><path opacity=".35" d="M14 13V29M31 5V18M49 9V21M70 3V17M80 11V24"/>',
}


def mini(key):
    return f'<svg class="wave" viewBox="0 0 98 34" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{GLYPHS[key]}</svg>'


def nav(page, data):
    def item(name, url):
        current = ' aria-current="page"' if page==url.split('#')[0] else ''
        return f'<a href="{url}"{current}>{e(name)}</a>'
    links = item('Start Here','index.html#start')
    for category, title in CATEGORIES.items():
        items=''.join(f'<a href="{category}.html#{slug}">{e(p["name"])}</a>' for slug,p in data[category].items())
        active=' active' if page==category+'.html' else ''
        links+=f'<details class="dropdown{active}" name="navigation"><summary>{title} <span aria-hidden="true">▾</span></summary><div>{items}</div></details>'
    links+=item('Model & Architecture Hub','resources.html')+item('Benchmark Atlas','atlas.html')+item('Weekly','weekly.html')
    logo='<img src="Sphere.svg" width="36" height="36" alt="">'
    if page=='explore.html':
        logo='<picture><source media="screen and (prefers-reduced-motion: no-preference)" srcset="Sphere-Live.svg">'+logo+'</picture>'
    return f'<header class="topnav"><div class="wrap mast"><a href="index.html" class="wordmark">{logo}TimeInfra</a><nav aria-label="Main">{links}</nav></div></header>'


def github_star(r):
    """Open a public repository. GitHub handles sign-in and the actual Star action."""
    repo=r.get('code',r['url'])
    if not (r['affiliated'] and r.get('local') and re.fullmatch(r'https://github\.com/[\w.-]+/[\w.-]+/?',repo)):
        return ''
    hint=e('Open '+r['name']+' on GitHub, then click Star')
    return (f'<a class="github-star" href="{e(repo)}" target="_blank" rel="noopener noreferrer" '
            f'title="{hint}" aria-label="{hint} (opens in a new tab)">'
            '<svg aria-hidden="true" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linejoin="round">'
            '<path d="m12 2 3.1 6.4 7 1-5.1 5 1.2 7-6.2-3.3-6.2 3.3 1.2-7-5.1-5 7-1Z"/></svg>'
            'Star on GitHub <span aria-hidden="true">↗</span></a>')


def home(data, by, template, community):
    for category in CATEGORIES:
        cards=''
        for slug,p in data[category].items():
            sentence=''
            if category=='applications':
                guard={'wearables':'Explore motion sensors and wrist EMG gesture tests.', 'energy':'Use forecasts available at gate closure.', 'traffic':'Keep the target’s components out of inputs.', 'healthcare':'Find models for brain scans, heart signals and sleep.', 'finance':'Step forward using only data available then.'}
                sentence=f'<p>{e(guard[slug])}</p>'
            cards+=f"""<a href="{category}.html#{slug}" class="path-card {slug}"><div>{mini(slug)}<span aria-hidden="true">↗</span></div>
<h3>{e(p['name'])}</h3>{sentence}<small>{e(' · '.join(p['tags']))}</small></a>"""
        template=template.replace('@@'+category+'@@',cards)
    if community:
        return template.split('<!-- affiliation index -->')[0]+'</main></body></html>'
    projects=''
    for r in by.values():
        if not r.get('local'):
            continue
        key=r['local']
        url=r['url'] if key!='neurotime' else 'applications.html#healthcare'
        extra='<a href="explore.html#forecast" id="sample"><span id="chart">Forecast</span> <span id="truth">playground →</span></a>' if key=='ziptime' else ''
        name=e(r['name'])
        if key=='wisp':
            name='<span id="pulse"><span id="step">WISP</span></span>'
        if key=='neurotime':
            name+=' · in preparation'
        if r.get('documentation'):
            name+=' docs'
        projects+=f'<li id="{key}"><a href="{e(url)}">{name} ↗</a>{extra}{github_star(r)}</li>'
    return template.replace('@@projects@@',projects)


def order():
    return """<div class="order js-only" role="group" aria-label="Timeline order">
<button data-sort="desc" aria-pressed="true">Newest → Classic</button>
<button data-sort="asc" aria-pressed="false">Classic → 2026</button></div>"""


def by_date(records):
    return sorted(records,key=lambda r:r['release_date'],reverse=True)


def stamp(r):
    return f'<time datetime="{r["release_date"]}" title="{e(r["date_basis"])}">{r["release_date"][:7].replace("-",".")}</time>'


def link(url,label):
    return f'<a href="{e(url)}">{e(label)}</a>'


def facts(r):
    fields=[('Date',link(r['date_source'],r['date_basis']+' · '+r['release_date']+' ↗'))]
    for k,title in [('frequency','Frequency'),('timezone','Time zone'),('group_key','Group by'),('official_split','Split'),('metric','Score'),('caution','Caution'),('stronghold','Primary use'),('secondary','Other use'),('runner_input','Runner input'),('runner_output','Runner output')]:
        if r.get(k):
            fields.append((title,e(str(r[k]))))
    if r.get('stronghold'):
        fields.append(('Input',e(r['tensor_contract']['input'])))
        if r['id'] in ('aeon','tslearn'):
            fields.append(('Axis view','<code>y = np.swapaxes(x, 1, 2)<br>assert np.shares_memory(x, y)<br>np.testing.assert_equal(y.swapaxes(1, 2), x)</code>'))
    if r['type']=='model':
        if r.get('checkpoint'):
            if r.get('package_name'):
                fields.append(('Release package',e(r['package_name'])))
            fields.append(('Task or setting' if r.get('package_name') else 'Model file','<code>'+e(r['checkpoint'])+'</code>'))
            fields.append(('Access',e(r['access'])))
            fields.append(('Edition',e(r['model_detail'])))
            if r.get('github_revision'):
                fields.append(('Revision',link(r['url']+'/tree/'+r['github_revision'],r['github_revision']+' ↗')))
        else:fields.append(('Use',e(r['summary'])))
        if r.get('stored'):
            fields.append(('Stored parameters',f"{r['stored']:,}"))
        if r.get('context_source'):
            fields.append(('Window limit',link(r['context_source'],'Implementation ↗')))
        if r.get('alternatives'):
            fields.append(('Other sources',' · '.join(link(a['url'],a['label']+' ↗') for a in r['alternatives'])))
    if r.get('license'):
        fields.append(('Terms',link(r.get('license_source',r['url']),r.get('license_name',r['license'])+' ↗')))
    for k,name in [('spec_source','Model interface'),('config_source','Configuration')]:
        if r.get(k):
            if k=='spec_source' and r.get('benchmark_signal'):
                name='Scoring code' if r['type']=='benchmark' else 'Data guide'
            fields.append((name,link(r[k],'Upstream ↗')))
    if r.get('revision'):
        fields.append(('Revision',link(r['url']+'/tree/'+r['revision'],r['revision']+' ↗')))
    if r.get('runner'):
        fields.append(('Draft runner',link('recipes/open_runners/'+r['runner'],r['runner_api']+' · Python ↓')))
    if r.get('smoke_version'):
        fields.append(('CPU smoke test',link('lab.html#guide-'+r['smoke_recipe'],r['name']+' '+r['smoke_version']+' →')))
    if r.get('examples'):
        fields.append(('Examples',' · '.join(link(u,t+' ↗') for t,u in r['examples'].items())))
    listing=''.join(f'<dt>{label}</dt><dd>{value}</dd>' for label,value in fields)
    return f'<details class="sources"><summary>Details &amp; sources</summary><dl>{listing}</dl><a href="correction.html#{r["id"]}">Suggest field correction →</a></details>'


def walkthrough_links(model, include_data=True):
    demo=model['walkthrough']
    parts=[(demo['url'],demo['label']), (model['checkpoint_url'],demo['weights']),
           (demo['alternate_url'],demo['alternate_label'])]
    if include_data:
        parts.append((demo['data_url'],demo['data_label']))
    return ''.join(link(url,label+' ↗') for url,label in parts)


def application_example(app,info,by):
    example=info.get('walkthrough')
    if not example:return ''
    model=by[example['model']]
    anchor=app+'-'+example['anchor']
    return f"""<section id="{anchor}" class="signal-guide application-example">
<h3>{e(example['question'])}</h3><p>{e(example['note'])}</p>
<div class="links-row">{link('resources.html#type=model&q='+model['id'],model['name']+' →')}{walkthrough_links(model)}</div></section>"""


def signal_menu(app,info,by):
    """Keep the examples and all checkpoint links readable without scripting."""
    if not info.get('signals'):return ''
    choices=''
    guides=''
    for slug,s in info['signals'].items():
        key=app+'-'+slug
        count=len({by[i]['family'] for i in info['models'] if slug in by[i].get('signals',[])})
        dataset=by[s['dataset']]
        demo=walkthrough_links(by[s['example_model']],False) if s.get('example_model') else ''
        model_url='resources.html#type=model&topic='+slug
        compare=model_url+'&compare='+','.join(s['compare'])
        choices+=f"""<a data-filter-signal="{slug}" href="#{key}"><strong>{e(s['name'])}<span aria-hidden="true">↘</span></strong>
<span>{e(s['caption'])}</span><small>{e(s['example'])}</small></a>"""
        guides+=f"""<div class="signal-guide" data-signal="{slug}" id="{key}">
<h3>{e(s['question'])}</h3><p>{e(s['note'])}</p>
<div class="links-row"><a class="js-only" href="{e(compare)}">Compare inputs →</a>
<a href="{e(model_url)}">{count} {'family' if count==1 else 'families'} in Model Zoo →</a>{demo}
<a href="{e(dataset['url'])}">Example data · {e(dataset['name'])} ↗</a></div></div>"""
    for slug,s in info.get('benchmark_paths',{}).items():
        key=app+'-'+slug
        test=by[s['featured']]
        dataset=by[test['dataset']]
        models=''
        if s.get('compare'):
            count=sum(slug in by[i].get('signals',[]) for i in info['models'])
            models=link('resources.html#type=model&topic='+slug,f'{count} trained models →')
            models+=link(by[test['trained_models'][0]]['checkpoint_url'],'Get the gesture model ↗')
        choices+=f'''<a data-filter-signal="{slug}" href="#{key}"><strong>{e(s['name'])}<span aria-hidden="true">↘</span></strong>
<span>{e(s['caption'])}</span><small>{e(s['example'])}</small></a>'''
        guides+=f'''<div class="signal-guide" data-signal="{slug}" id="{key}">
<h3>{e(s['question'])}</h3><p>{e(s['note'])}</p>
<div class="links-row">{models}{link('atlas.html#'+test['atlas'],'How the gesture test works →')}
{link(test['url'],'Evaluation notebook ↗')}{link(dataset['examples']['Data instructions'],'Get the data ↗')}</div></div>'''
    title='What did you record?' if app=='wearables' else 'Which signal do you have?'
    return f"""<section class="signal-menu" aria-labelledby="{app}-choose">
<div class="signal-heading"><h2 id="{app}-choose">{title}</h2><a class="js-only" href="#{app}" data-filter-signal="">Show all</a></div>
<div class="signal-options">{choices}</div><div aria-live="polite">{guides}</div></section>"""


def specialized_listing(app,records):
    specific=[r for r in records if r.get('signals')]
    general=[r for r in records if not r.get('signals')]
    noun='activity recognition' if app=='wearables' else 'physiology and brain signals'
    return (f'<div class="signal-models">{group("models",specific)}</div>'
            f'<div class="general-models"><h3 class="subgroup">General models to try for {noun}</h3>'
            '<p class="explain">Use these as baselines. Check how they handle your channels and sampling rate.</p>'
            +group('models',general)+'</div>')


def signal_card(r):
    hub=bool(r.get('revision'))
    location='Hugging Face' if hub else 'GitHub'
    course=r['applications'][0]
    categories={'fmri':'fMRI','eeg':'EEG','sleep':'Sleep / PSG','ecg':'ECG','accelerometer':'Accelerometer','imu':'Multi-sensor IMU','semg':'Wrist EMG'}
    badges=' · '.join(link('applications.html#'+course+'-'+k,categories[k]) for k in r.get('signals',[]))
    if not badges:
        badges=link('applications.html#'+r['walkthrough']['path'],r['walkthrough']['topic'])
    extra=link(r['code'],'Code ↗') if hub and r.get('code') else ''
    if task:=r.get('task_release'):
        extra=link(task['url'],task['label']+' ↗')+extra
    files_label=location+' files ↗'
    if r.get('benchmark_id'):
        files_label='Official model instructions ↗' if r.get('package_name') else 'Official model files ↗'
        extra=link('atlas.html#'+r['benchmark_id'],'See the benchmark →')
    actions=walkthrough_links(r) if r.get('walkthrough') else link(r['checkpoint_url'],files_label)+extra
    fields=[('Input',r['signal_input'])]
    if r.get('sampling'):fields.append(('Sampling',r['sampling']))
    fields.extend([('Window',r['context_note']),('Output',r['output_head'])])
    contract=''.join(f'<span><b>{label}</b> {e(value)}</span>' for label,value in fields)
    return f"""<div class="identity-line">{badges} · {e(r['model_role'])} · {e(r['org'])} · {e(r.get('license_name',r['license']))}</div>
<div class="headline"><h4>{link(r['url'],r['name'])}</h4><span class="pill">{e(r['reported'])}</span></div>
<div class="contract">{contract}</div>
<p class="signal-tip">{e(r['summary'])}</p>
<div class="resource-actions"><label class="pick js-only"><input type="checkbox" data-model="{r['id']}" aria-label="Compare {e(r['name'])}"> Compare</label>
{actions}{facts(r)}</div>"""



def model_body(r):
    if r.get('signals') or r.get('walkthrough'):return signal_card(r)
    label='Hugging Face ↗' if r.get('revision') else 'GitHub release ↗' if r['id']=='units' else 'Hosted Preview ↗'
    extra=link(r['code'],'Code ↗') if r.get('code') else ''
    if r['id']=='zip-5m':extra=link('explore.html#forecast','Playground →')+github_star(r)
    licence=e(r.get('license_name',r['license']))
    sampling=f'<span class="sampling"><b>Sampling</b> {e(r["sampling"])}</span>' if r.get('sampling') else ''
    return f"""<div class="identity-line"><span>{e(r['org'])}</span> · {e(r['access'])} · {licence}</div>
<div class="headline"><h4>{link(r['url'],r['name'])}</h4><span class="pill">{e(r['reported'])}</span></div>
<div class="contract"><span><b>Context</b> {e(r['context_note'])}</span><span><b>Output</b> {e(r['output_head'])}</span>
<span><b>Past inputs</b> {e(r['past_covariates'])}</span><span><b>Known future</b> {e(r['future_covariates'])}</span>{sampling}</div>
<div class="resource-actions"><label class="pick js-only"><input type="checkbox" data-model="{r['id']}" aria-label="Compare {e(r['name'])}"> Compare</label>
{link(r['url'],label)}{extra}{facts(r)}</div>"""


def card(r,versions=()):
    key=r['id']
    affiliated='<span class="affiliation" title="Affiliated with TimeInfra"><span aria-hidden="true">★</span> Affiliated</span>' if r['affiliated'] else ''
    marker=' data-affiliated' if r['affiliated'] else ''
    if r['type']=='model':
        others=[v for v in versions if v['id']!=key]
        contents=model_body(r)
        if others:
            chips=''.join(f'<span class="pill" data-version="{v["id"]}" title="{e(v["name"])}">{e(v["reported"])}</span>' for v in others)
            variants=''.join(f'<div class="variant" data-entry="{v["id"]}">{stamp(v)}{model_body(v)}</div>' for v in others)
            if len(others)>6:
                chips=''
            contents+=f'<details class="variants"><summary>All {len(versions)} versions <span class="chips">{chips}</span></summary>{variants}</details>'
    else:
        kind=r.get('format',r['type'].title())
        if r.get('version'):kind+=' · '+r['version']
        actions=''
        if r.get('example_model'):
            actions+=link('resources.html#type=model&q='+r['example_model'],'See the model →')
        if r.get('metric') and r.get('atlas'):
            actions+=link('atlas.html#'+r['atlas'],'Scoring and split →')
            if r.get('trained_models'):
                ids=r['trained_models']
                if len(ids)==1:
                    actions+=link('resources.html#type=model&q='+ids[0],'Trained model →')
                else:
                    actions+=link('resources.html#type=model&topic='+r['benchmark_signal']+'&compare='+','.join(ids),'Compare trained models →')
            actions+=link(r['examples']['Data and split'],'Dataset ↗')
        elif r.get('atlas'):actions+=link('atlas.html#'+r['atlas'],'Compare protocol in Atlas →')
        if r.get('recipe'):actions+=link('lab.html#guide-'+r['recipe'],'Runnable baseline recipe →')
        if r.get('package_url'):actions+=link(r['package_url'],'PyPI ↗')
        star=github_star(r)
        if star:actions+=star
        elif r.get('code') and r['url']!=r['code']:actions+=link(r['code'],'GitHub ↗')
        title=r['name']+(' docs' if r.get('documentation') else '')+' ↗'
        methods=f'<p class="methods">{e(r["algorithms"])}</p>' if r.get('algorithms') else ''
        if r.get('metric'):
            methods=f'<div class="benchmark-score"><span><b>Score</b> {e(r["metric"])}</span><span><b>Split</b> {e(r["official_split"])}</span></div>'
        contents=f"""<div class="identity-line">{e(kind)}</div><h4>{link(r['url'],title)}</h4>
<p>{e(r['summary'])}</p>{methods}<div class="resource-actions">{actions}{facts(r)}</div>"""
    return f"""<article class="resource"{marker} data-entry="{key}" data-date="{r['release_date']}"><div class="when">{stamp(r)}{affiliated}</div><div>{contents}</div></article>"""


def group(section,records):
    families=defaultdict(list)
    ordered=by_date(records)
    for r in ordered:
        if r['type']=='model':
            families[r['family']].append(r)
    cards=[card(r,families.get(r.get('family'),[])) for r in ordered if r.get('main',True)]
    return '<div class="records" data-group="'+section+'">'+''.join(cards)+'</div>'


TRAY="""<div class="tray" hidden><span id="trayCount" role="status"></span>
<button id="clear">Clear</button><button id="compare" class="ink-btn">Compare →</button></div>"""


def path_page(category,paths,by,shell,protocols):
    jump=''.join(f'<a href="#{key}">{e(p["name"])}</a>' for key,p in paths.items())
    body=f'<div class="path-layout"><aside class="path-side"><div class="eyebrow">{CATEGORIES[category]}</div>{jump}</aside><div class="paths">'
    for key,info in paths.items():
        actions=''
        if info['recipe']:
            actions+=link('lab.html#'+info['recipe'],'Check design & download recipe →')
        if info['action']:
            url=info['action']
            actions+=link(url,{'tools':'Open tool guide →','lab':'Check experiment design →','atlas':'Compare protocol in Atlas →'}[url.split('.')[0]])
        parts=''
        toc=''
        sequence=('models','benchmarks','tools','datasets') if info.get('signals') else GROUPS
        for section in sequence:
            title=GROUPS[section]
            records=[by[i] for i in info[section] if i in by]
            if not records:continue
            if section=='models':
                if key in ['exploratory-analysis','similarity-search','clustering']:
                    title='Pretrained Embedding Models'
                elif key=='imputation':title='Foundation Models & Reference Checkpoints'
            tag=key+'-'+section
            toc+=link('#'+tag,section.capitalize())
            extra=''
            if section=='benchmarks' and key=='forecasting':
                choices=''.join(f'<option value="{r["id"]}" {"selected" if r["id"]=="jena_weather-H-short" else ""}>{e(r["name"])}</option>' for r in protocols if r['left']=='fev' and r['right']=='gift-eval')
                extra=f"""<div class="inline-atlas"><b>FEV vs GIFT-Eval</b><span>25 of 26 pairs differ in horizon.</span>
<select class="js-only" aria-label="Forecast protocol pair" id="pair">{choices}</select><span id="pair-note">24 vs 48 steps · SQL vs CRPS proxy</span>
<a id="pair-link" href="atlas.html#jena_weather-H-short">Compare protocol in Atlas →</a></div>"""
            if section=='models':
                note={'exploratory-analysis':'Inspect changes in window embeddings alongside trend and seasonal estimates. These encoders do not estimate trend components directly.',
                      'similarity-search':'Embed fixed windows, then search by cosine similarity. Verify neighbours against the original waveforms.',
                      'clustering':'Pool embeddings for each series and fit K-Means or spectral clustering. Keep labels out of representation selection.',
                      'anomaly-detection':'Use reconstruction error or score forecast residuals. Fix the alert threshold before testing.',
                      'imputation':'Check which values are masked. The BRITS checkpoint is a third-party PyPOTS example. SAITS and CSDI training recipes are in TSI-Bench.',
                      'classification':'Compare a frozen encoder and a trained classifier on the same folds.',
                      'healthcare':'Check sensor modality and patient separation before transferring a general-purpose encoder.'}.get(key)
                if note:extra=f'<p class="explain">{e(note)}</p>'
            if section=='models' and info.get('signals'):
                title='Models for your signal' if key=='healthcare' else 'Activity recognition models'
                extra=''
                listing=specialized_listing(key,records)
            else:
                listing=group(section,records)
            if section=='tools' and info.get('tool_groups'):
                listing=''.join('<h3 class="subgroup">'+e(label)+'</h3>'+group(section,[by[i] for i in ids])
                                for label,ids in info['tool_groups'].items())
            if section=='tools' and info.get('featured'):
                lead=by[info['featured']]
                extra='<p class="explain">Start with '+link(lead.get('code',lead['url']),lead['name']+' ↗')+' · '+e(lead['algorithms'])+'</p>'
            parts+=f'<div class="track" id="{tag}"><h2>{e(title)}</h2>{extra}{listing}</div>'
        guide=card(by[info['resource_guide']]) if info.get('resource_guide') else ''
        body+=f"""<div class="path {key}" id="{key}"><div class="path-title"><h1>{e(info['name'])}</h1>{mini(key)}</div>
<p class="definition">{e(info['summary'])}</p>{application_example(key,info,by)}{signal_menu(key,info,by)}<div class="guard"><b>Before you start</b> {e(info['guard'])}</div><div class="links-row">{actions}</div>
{guide}<div class="path-controls"><div>{toc}</div>{order()}</div>{parts}</div>"""
    return shell(CATEGORIES[category],body+'</div></div>'+TRAY,['registry','portal'])


def directory(by,template):
    cards=''
    for section,kind in KINDS.items():
        entries=[r for r in by.values() if r['type']==kind or (kind=='dataset' and r['type']=='project')]
        title='Model Zoo' if kind=='model' else GROUPS[section]
        cards+=f'<div class="hub-group" data-kind="{kind}"><h2>{e(title)}</h2>{group(section,entries)}</div>'
    return template.replace('@@CARDS@@',cards).replace('@@ORDER@@',order()).replace('@@TRAY@@',TRAY)

