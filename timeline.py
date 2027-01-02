"""Generate the two browse paths and the version-aware directory as complete HTML."""
from html import escape as e
from urllib.parse import quote
from collections import defaultdict
import re

from art import drawing, opening_chart, release_dots

GROUPS = {'benchmarks':'Benchmarks & Leaderboards', 'models':'Hugging Face Foundation Models',
          'tools':'Neural Architectures & Open-Source Toolkits', 'datasets':'Datasets & Collections'}
KINDS = {'models':'model','tools':'software','benchmarks':'benchmark','datasets':'dataset'}
CATEGORIES = {'tasks':'Core Tasks', 'applications':'Real-World Applications'}


def nav(page, data):
    def item(name, url):
        current = ' aria-current="page"' if page==url.split('#')[0] else ''
        return f'<a href="{url}"{current}>{label(name)}</a>'
    def label(name):
        # Phones drop the first words so that every section still fits.
        for words in ('Core ','Real-World ','& Architecture ','Benchmark '):
            if words in name:
                before,after=name.split(words)
                return f'<span class="label">{e(before)}<span class="wide">{e(words)}</span>{e(after)}</span>'
        return e(name)
    links = item('Start Here','index.html#start')
    for category, title in CATEGORIES.items():
        items=''.join(f'<a href="{category}.html#{slug}">{e(p["name"])}</a>' for slug,p in data[category].items())
        active=' active' if page==category+'.html' else ''
        links+=f'<details class="dropdown{active}" name="navigation"><summary>{label(title)} <span class="caret" aria-hidden="true"></span></summary><div>{items}</div></details>'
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
                guard={'wearables':'Recognise activities from motion, or hand gestures from wrist muscle signals.', 'energy':'Forecast demand, prices, and wind or solar output.', 'traffic':'Forecast road speed, traffic flow and bike rentals.', 'healthcare':'Find models for brain scans, heart signals and sleep.', 'finance':'Forecast market swings and server metrics.'}
                sentence=f'<p>{e(guard[slug])}</p>'
            cards+=f"""<a href="{category}.html#{slug}" class="path-card {slug}"><div class="art">{drawing(slug,520 if slug=='forecasting' else 240)}<span aria-hidden="true">→</span></div>
<h3>{e(p['name'])}</h3>{sentence}<small>{''.join(f'<span>{e(tag)}</span>' for tag in p['tags'])}</small></a>"""
        template=template.replace('@@'+category+'@@',cards)
    template=template.replace('@@chart@@',opening_chart())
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
<button data-sort="desc" aria-pressed="true">Newest first</button>
<button data-sort="asc" aria-pressed="false">Oldest first</button></div>"""


MONTHS='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()


def by_date(records):
    return sorted(records,key=lambda r:r['release_date'],reverse=True)


def stamp(r):
    year,*rest=r['release_date'].split('-')
    month=f'<span>{MONTHS[int(rest[0])-1]}</span> ' if rest else ''
    return f'<time datetime="{r["release_date"]}" title="{e(r["date_basis"])}">{month}<b>{year}</b></time>'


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
        if r.get('training_source'):
            fields.append(('Training data',link(r['training_source'],r['training_data']+' ↗')))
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


def plural(n, singular, plural_word=None):
    word = singular if n == 1 else (plural_word or singular + 's')
    return f'{n} {word}'


def app_categories(info, by):
    """Unify signals, benchmark paths, and dataset types into one ordered category list."""
    cats = []
    for slug, s in info.get('signals', {}).items():
        datasets = [i for i in s.get('datasets', []) if i in by]
        benchmarks = [i for i in s.get('benchmarks', []) if i in by]
        model_families = len({by[i]['family'] for i in info['models'] if i in by and slug in by[i].get('signals', [])})
        cats.append({
            'slug': slug, 'kind': 'signal', 'name': s['name'], 'caption': s['caption'],
            'question': s['question'], 'note': s['note'], 'datasets': datasets,
            'benchmarks': benchmarks, 'model_families': model_families, 'raw': s,
        })
    for slug, s in info.get('benchmark_paths', {}).items():
        datasets = [i for i in info['datasets'] if i in by and by[i].get('benchmark_signal') == slug]
        benchmarks = [i for i in info['benchmarks'] if i in by and by[i].get('benchmark_signal') == slug]
        model_families = len({by[i]['family'] for i in info['models'] if i in by and slug in by[i].get('signals', [])})
        model_versions = sum(slug in by[i].get('signals', []) for i in info['models'] if i in by)
        cats.append({
            'slug': slug, 'kind': 'benchmark_path', 'name': s['name'], 'caption': s['caption'],
            'question': s['question'], 'note': s['note'], 'datasets': datasets,
            'benchmarks': benchmarks, 'model_families': model_families,
            'model_versions': model_versions, 'raw': s,
        })
    for slug, s in info.get('data_types', {}).items():
        datasets = [i for i in s.get('datasets', []) if i in by]
        benchmarks = [i for i in s.get('benchmarks', []) if i in by]
        model_ids = [i for i in s.get('models', []) if i in by]
        model_families = len({by[i]['family'] for i in model_ids})
        cats.append({
            'slug': slug, 'kind': 'data_type', 'name': s['name'], 'caption': s['caption'],
            'question': s['question'], 'note': s['note'], 'datasets': datasets,
            'benchmarks': benchmarks, 'models': model_ids, 'model_families': model_families, 'raw': s,
        })
    return cats


def category_count_line(cat):
    parts = []
    if cat['datasets']:
        parts.append(plural(len(cat['datasets']), 'dataset'))
    if cat['benchmarks']:
        parts.append(plural(len(cat['benchmarks']), 'benchmark'))
    if cat['model_families']:
        parts.append(plural(cat['model_families'], 'model family', 'model families'))
    return ' · '.join(parts)


def category_maps(cats, info, by):
    """Map dataset, benchmark, and category-specific model IDs to their (slug, name) list."""
    ds_map = defaultdict(list)
    bm_map = defaultdict(list)
    model_map = defaultdict(list)
    family_cats = defaultdict(list)
    for cat in cats:
        pair = (cat['slug'], cat['name'])
        for i in cat['datasets']:
            if pair not in ds_map[i]:
                ds_map[i].append(pair)
        for i in cat['benchmarks']:
            if pair not in bm_map[i]:
                bm_map[i].append(pair)
        for i in cat.get('models', []):
            fam = by[i]['family']
            if pair not in family_cats[fam]:
                family_cats[fam].append(pair)
    by_slug = {c['slug']: c['name'] for c in cats}
    for i in info['models']:
        if i not in by:
            continue
        r = by[i]
        for s in r.get('signals', []):
            if s in by_slug:
                pair = (s, by_slug[s])
                if pair not in model_map[i]:
                    model_map[i].append(pair)
        for pair in family_cats.get(r['family'], []):
            if pair not in model_map[i]:
                model_map[i].append(pair)
    return ds_map, bm_map, model_map


def dataset_type_menu(app, info, by, cats):
    """Render the interactive dataset-type chooser and no-JS overview panels."""
    if not cats:
        return ''
    choices = ''
    guides = ''
    for cat in cats:
        slug = cat['slug']
        s = cat['raw']
        key = app + '-' + slug
        counts = category_count_line(cat)
        choices += (
            f'<a data-filter-signal="{slug}" href="#{key}">'
            f'<strong>{e(cat["name"])}<span aria-hidden="true">↘</span></strong>'
            f'<span>{e(cat["caption"])}</span><small>{e(counts)}</small></a>'
        )
        links = ''
        if cat['kind'] == 'signal':
            dataset = by[s['dataset']]
            demo = walkthrough_links(by[s['example_model']], False) if s.get('example_model') else ''
            model_url = 'resources.html#type=model&topic=' + slug
            compare = model_url + '&compare=' + ','.join(s['compare'])
            n_fam = cat['model_families']
            links += f'<a class="js-only" href="{e(compare)}">Compare inputs →</a>'
            links += f'<a href="{e(model_url)}">{plural(n_fam, "family", "families")} in Model Zoo →</a>{demo}'
            links += f'<a href="{e(dataset["url"])}">Example data · {e(dataset["name"])} ↗</a>'
        elif cat['kind'] == 'benchmark_path':
            test = by[s['featured']]
            dataset = by[test['dataset']]
            if s.get('compare'):
                links += link('resources.html#type=model&topic=' + slug, f'{cat["model_versions"]} trained models →')
                links += link(by[test['trained_models'][0]]['checkpoint_url'], 'Get the gesture model ↗')
            links += link('atlas.html#' + test['atlas'], 'How the gesture test works →')
            links += link(test['url'], 'Evaluation notebook ↗')
            links += link(dataset['examples']['Data instructions'], 'Get the data ↗')
        else:
            if cat['datasets']:
                links += f'<a data-jump-track="datasets" href="#{app}-datasets">See {plural(len(cat["datasets"]), "dataset")} ↓</a>'
            if cat['benchmarks']:
                links += f'<a data-jump-track="benchmarks" href="#{app}-benchmarks">See {plural(len(cat["benchmarks"]), "benchmark")} ↓</a>'
            if s.get('atlas'):
                links += link('atlas.html#' + s['atlas'], (s.get('atlas_label') or 'Compare settings in Atlas') + ' →')
            if s.get('recipe'):
                links += link('lab.html#' + s['recipe'], (s.get('recipe_label') or 'Try starter recipe') + ' →')
            if cat['model_families']:
                links += f'<a data-jump-track="models" href="#{app}-models">See domain weights ↓</a>'
        attrs = ''
        if s.get('dataset_note'):
            attrs += f' data-dataset-note="{e(s["dataset_note"])}"'
        if s.get('benchmark_note'):
            attrs += f' data-benchmark-note="{e(s["benchmark_note"])}"'
        guides += (
            f'<div class="signal-guide" data-signal="{slug}" data-name="{e(cat["name"])}" id="{key}"{attrs}>'
            f'<h3>{e(cat["question"])}</h3><p>{e(cat["note"])}</p>'
            f'<div class="links-row">{links}</div></div>'
        )
    return (
        f'<section class="signal-menu" aria-labelledby="{app}-choose">'
        f'<div class="signal-heading"><h2 id="{app}-choose">Explore by dataset type</h2>'
        f'<a class="js-only" href="#{app}" data-filter-signal="">Show all</a></div>'
        f'<div class="signal-options" data-count="{len(cats)}">{choices}</div>'
        f'<div aria-live="polite">{guides}</div></section>'
    )


def specialized_listing(app, app_name, records, model_map):
    specific = [r for r in records if model_map.get(r['id'])]
    general = [r for r in records if not model_map.get(r['id'])]
    # Keep single-group listing unless both specific and general groups have at least 2 main entries.
    if (sum(r.get('main', True) for r in specific) < 2
            or sum(r.get('main', True) for r in general) < 2):
        return group('models', records, model_map, app)
    return (
        '<div class="signal-models">'
        '<h3 class="subgroup" data-default-title="Domain-specific pretrained weights">Domain-specific pretrained weights</h3>'
        + group('models', specific, model_map, app)
        + '</div>'
        f'<div class="general-models"><h3 class="subgroup">General foundation models for {e(app_name)}</h3>'
        f'<p class="explain">General-purpose time series models applicable across {e(app_name)} tasks. '
        'Check channel handling and sampling rates before fine-tuning.</p>'
        + group('models', general) + '</div>'
    )


def application_updates(app, info, by, issues):
    """Render research notes, curated guides, interactive examples, and Weekly software updates."""
    blocks = [f'<div class="guard"><b>Before you start</b> {e(info["guard"])}</div>']
    actions = ''
    if info.get('recipe'):
        actions += link('lab.html#' + info['recipe'], 'See leakage pitfalls & starter code →')
    if info.get('action'):
        url = info['action']
        actions += link(url, {'tools': 'Open tool guide →', 'lab': 'Leakage & split pitfalls →',
                              'atlas': 'Compare test settings in Atlas →'}[url.split('.')[0]])
    actions += link('resources.html#type=all&topic=' + app, f'All {info["name"]} entries in Hub →')
    actions += link('weekly.html', 'TimeInfra Weekly →')
    actions += link('contribute.html', 'Add a resource or fix an entry →')
    blocks.append(f'<div class="links-row">{actions}</div>')
    if info.get('resource_guide') and info['resource_guide'] in by:
        blocks.append(
            '<div class="guide-feature"><h3 class="subgroup">Curated field guide</h3>'
            + card(by[info['resource_guide']], place=' first last') + '</div>'
        )
    walk = application_example(app, info, by)
    if walk:
        blocks.append(walk)
    releases = []
    for issue in issues:
        for rel in issue.get('releases', []):
            if rel.get('impact') == 'Routine':
                continue
            rid = rel['id']
            if rid in by and app in by[rid].get('applications', []):
                releases.append(rel)
    if releases:
        items = ''
        for rel in releases:
            res = by[rel['id']]
            items += (
                f'<li><time datetime="{e(rel["date"])}">{e(rel["date"])}</time>'
                f'<div><strong>{link("weekly.html#" + rel["id"] + "-" + rel["version"], res["name"] + " " + rel["version"] + " · " + rel["title"] + " →")}</strong>'
                f'<p>{e(rel["change"])}</p></div></li>'
            )
        blocks.append(
            '<div class="update-box"><h3 class="subgroup">Recent software &amp; field updates</h3>'
            f'<ul class="update-list">{items}</ul></div>'
        )
    else:
        blocks.append(
            '<div class="update-box"><h3 class="subgroup">Field news &amp; release tracking</h3>'
            '<p class="explain">Track package releases, breaking parameter fixes, and reproduction checks across time series libraries in '
            + link('weekly.html', 'TimeInfra Weekly →') + '</p></div>'
        )
    return f'<div class="track field-updates" id="{app}-updates"><h2>Guides, Research Notes &amp; Updates</h2>{"".join(blocks)}</div>'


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
    training=''
    if r.get('training_peer'):
        synth=r['training_data']=='Synthetic data only'
        versions=(r['training_peer'],r['id']) if synth else (r['id'],r['training_peer'])
        target='resources.html#type=model&amp;q=Chronos-3&amp;compare='+','.join(versions)
        action='Compare with Chronos-3' if synth else 'Compare with Synth'
        tone='synth' if synth else 'mixed'
        training=f'<span class="training-data {tone}">Trained on {e(r["training_data"].lower())}</span>'
        extra=f'<a class="compare-training js-only" href="{target}">{action} {e(r["reported"])} →</a>'+extra
    return f"""<div class="identity-line"><span>{e(r['org'])}</span> · {e(r['access'])} · {licence}</div>
<div class="headline"><h4>{link(r['url'],r['name'])}</h4><span class="pill">{e(r['reported'])}</span>{training}</div>
<div class="contract"><span><b>Context</b> {e(r['context_note'])}</span><span><b>Output</b> {e(r['output_head'])}</span>
<span><b>Past inputs</b> {e(r['past_covariates'])}</span><span><b>Known future</b> {e(r['future_covariates'])}</span>{sampling}</div>
<div class="resource-actions"><label class="pick js-only"><input type="checkbox" data-model="{r['id']}" aria-label="Compare {e(r['name'])}"> Compare</label>
{link(r['url'],label)}{extra}{facts(r)}</div>"""


def card(r,versions=(),place='',cats=(),app_slug=''):
    key=r['id']
    affiliated='<span class="affiliation" title="Affiliated with TimeInfra"><span aria-hidden="true">★</span> Affiliated</span>' if r['affiliated'] else ''
    marker=' data-affiliated' if r['affiliated'] else ''
    cat_attr=' data-categories="'+' '.join(slug for slug,_ in cats)+'"' if cats else ''
    if r['type']=='model':
        others=[v for v in versions if v['id']!=key]
        contents=model_body(r)
        if others:
            chips=''.join(f'<span class="pill" data-version="{v["id"]}" title="{e(v["name"])}">{e(v["reported"])}</span>' for v in others)
            members={v['id']:v for v in versions}
            variants=''
            seen={key}
            # Pair neighbours share a sorting date, while each visible date stays accurate.
            for v in [r,*others]:
                peer=members.get(v.get('training_peer'))
                pair=[v] if not peer else sorted([v,peer],key=lambda item:item['training_data']=='Synthetic data only')
                for item in pair:
                    vid=item['id']
                    if vid in seen:continue
                    seen.add(vid)
                    group_date=max(x['release_date'] for x in pair)
                    order=f' data-pair-date="{group_date}"' if peer else ''
                    variants+=f'<div class="variant" data-entry="{vid}"{order}>{stamp(item)}{model_body(item)}</div>'
            if len(others)>6:
                chips=''
            contents+=f'<details class="variants"><summary>All {len(versions)} versions <span class="chips">{chips}</span></summary>{variants}</details>'
    else:
        kind=r.get('format',r['type'].title())
        if r.get('version'):kind+=' · '+r['version']
        cat_links=' · '.join(link('#'+app_slug+'-'+slug,name) for slug,name in cats) if cats and app_slug else ''
        identity=(cat_links+' · '+e(kind)) if cat_links else e(kind)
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
        elif r.get('atlas'):actions+=link('atlas.html#'+r['atlas'],'Compare test settings in Atlas →')
        if r.get('recipe'):actions+=link('lab.html#guide-'+r['recipe'],'Runnable baseline recipe →')
        if key=='pypots':actions+=link('lab.html#pypots','Check results from 2.0 or 2.1 →')
        if r.get('package_url'):actions+=link(r['package_url'],'PyPI ↗')
        star=github_star(r)
        if star:actions+=star
        elif r.get('code') and r['url']!=r['code']:actions+=link(r['code'],'GitHub ↗')
        title=r['name']+(' docs' if r.get('documentation') else '')+' ↗'
        methods=f'<p class="methods">{e(r["algorithms"])}</p>' if r.get('algorithms') else ''
        if r.get('metric'):
            methods=f'<div class="benchmark-score"><span><b>Score</b> {e(r["metric"])}</span><span><b>Split</b> {e(r["official_split"])}</span></div>'
        contents=f"""<div class="identity-line">{identity}</div><h4>{link(r['url'],title)}</h4>
<p>{e(r['summary'])}</p>{methods}<div class="resource-actions">{actions}{facts(r)}</div>"""
    return f"""<article class="resource{place}"{marker}{cat_attr} data-entry="{key}" data-date="{r['release_date']}"><div class="when">{stamp(r)}{affiliated}</div><div>{contents}</div></article>"""


def group(section,records,cat_map=None,app_slug=''):
    families=defaultdict(list)
    ordered=by_date(records)
    for r in ordered:
        if r['type']=='model':
            families[r['family']].append(r)
    # Mark both ends and the first entry of each year. portal.js repeats this after sorting.
    rows=[r for r in ordered if r.get('main',True)]
    cards=[]
    for i,r in enumerate(rows):
        place=' first' if i==0 else ''
        if i==0 or rows[i-1]['release_date'][:4]!=r['release_date'][:4]:place+=' turn'
        if i==len(rows)-1:place+=' last'
        cats=cat_map.get(r['id'],()) if cat_map else ()
        cards.append(card(r,families.get(r.get('family'),[]),place,cats,app_slug))
    return '<div class="records" data-group="'+section+'">'+''.join(cards)+'</div>'


TRAY="""<div class="tray" hidden><span id="trayCount" role="status"></span>
<button id="clear">Clear</button><button id="compare" class="ink-btn">Compare →</button></div>"""


def application_path(key,info,by,issues):
    cats=app_categories(info,by)
    ds_map,bm_map,model_map=category_maps(cats,info,by)
    sections=[
        ('datasets','Datasets','Datasets & Collections',ds_map),
        ('benchmarks','Benchmarks','Benchmarks & Leaderboards',bm_map),
        ('models','Model weights','Model Weights & Foundation Models',model_map),
        ('tools','Methods & toolkits','Methods & Open-Source Toolkits',None),
    ]
    toc=''
    parts=''
    for section,toc_label,title,cmap in sections:
        records=[by[i] for i in info[section] if i in by]
        if not records:
            continue
        tag=key+'-'+section
        toc+=link('#'+tag,toc_label)
        if section=='models':
            parts+=f'<div class="field-divider"><span>Models, methods &amp; updates in {e(info["name"])}</span></div>'
            listing=specialized_listing(key,info['name'],records,model_map)
            parts+=f'<div class="track" id="{tag}"><h2>{e(title)}</h2>{listing}</div>'
        elif section in ('datasets','benchmarks'):
            listing=group(section,records,cmap,key)
            parts+=f'<div class="track" id="{tag}"><h2>{e(title)}</h2><p class="empty-track" hidden></p>{listing}</div>'
        else:
            listing=group(section,records)
            parts+=f'<div class="track" id="{tag}"><h2>{e(title)}</h2>{listing}</div>'
    toc+=link('#'+key+'-updates','Guides & updates')
    parts+=application_updates(key,info,by,issues)
    return (
        f'<div class="path {key}" id="{key}"><div class="path-title"><h1>{e(info["name"])}</h1>{drawing(key)}</div>'
        f'<p class="definition">{e(info["summary"])}</p>{dataset_type_menu(key,info,by,cats)}'
        f'<div class="path-controls"><div>{toc}</div>{order()}</div>{parts}</div>'
    )


def path_page(category,paths,by,shell,protocols,issues=()):
    jump=''.join(f'<a href="#{key}">{e(p["name"])}</a>' for key,p in paths.items())
    body=f'<div class="path-layout"><aside class="path-side"><div class="eyebrow">{CATEGORIES[category]}</div>{jump}</aside><div class="paths">'
    for key,info in paths.items():
        if category=='applications':
            body+=application_path(key,info,by,issues)
            continue
        actions=''
        if info['recipe']:
            actions+=link('lab.html#'+info['recipe'],'See leakage pitfalls & starter code →')
        if info['action']:
            url=info['action']
            actions+=link(url,{'tools':'Open tool guide →','lab':'Leakage & split pitfalls →','atlas':'Compare test settings in Atlas →'}[url.split('.')[0]])
        if key in ('imputation','classification'):
            actions+=link('lab.html#pypots','Check older PyPOTS scores →')
        parts=''
        toc=''
        for section in GROUPS:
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
                extra='''<div class="inline-atlas"><b>Compare forecasting models &amp; protocols</b><span>Explore archived FEV-Bench and TIME scores or inspect 26 shared FEV-Bench vs GIFT-Eval datasets.</span>
<a href="atlas.html#forecasting-boards">Forecasting leaderboards →</a><a href="atlas.html#fev-gift">FEV vs GIFT-Eval settings →</a></div>'''
            if section=='models':
                note={'exploratory-analysis':'These models turn each window into a set of features (an embedding). Look at how it changes over time next to your trend and seasonal estimates. The models don’t estimate a trend themselves.',
                      'similarity-search':'Turn windows of a fixed length into embeddings, then search by cosine similarity. Check each match against the original signal.',
                      'clustering':'Combine the embeddings of each series into one, then run K-Means or spectral clustering. Don’t use labels to choose the embedding.',
                      'anomaly-detection':'Score each point by how far the model’s reconstruction or forecast is from the real value. Fix the alert threshold before testing.',
                      'imputation':'Check which values the model treats as missing. The BRITS checkpoint is a third-party PyPOTS example. TSI-Bench has recipes for training SAITS and CSDI.',
                      'classification':'Compare two approaches on the same data folds. One adds a classifier to a frozen pretrained model, the other is trained for the task.'}.get(key)
                if note:extra=f'<p class="explain">{e(note)}</p>'
            listing=group(section,records)
            if section=='tools' and info.get('tool_groups'):
                listing=''.join('<h3 class="subgroup">'+e(label)+'</h3>'+group(section,[by[i] for i in ids])
                                for label,ids in info['tool_groups'].items())
            if section=='tools' and info.get('featured'):
                lead=by[info['featured']]
                extra='<p class="explain">Start with '+link(lead.get('code',lead['url']),lead['name']+' ↗')+' · '+e(lead['algorithms'])+'</p>'
            parts+=f'<div class="track" id="{tag}"><h2>{e(title)}</h2>{extra}{listing}</div>'
        guide=card(by[info['resource_guide']]) if info.get('resource_guide') else ''
        body+=f"""<div class="path {key}" id="{key}"><div class="path-title"><h1>{e(info['name'])}</h1>{drawing(key)}</div>
<p class="definition">{e(info['summary'])}</p><div class="guard"><b>Before you start</b> {e(info['guard'])}</div><div class="links-row">{actions}{link('contribute.html', 'Add a resource →')}</div>
{guide}<div class="path-controls"><div>{toc}</div>{order()}</div>{parts}</div>"""
    return shell(CATEGORIES[category],body+'</div></div>'+TRAY,['registry','portal'])


def directory(by,template):
    cards=''
    for section,kind in KINDS.items():
        entries=[r for r in by.values() if r['type']==kind or (kind=='dataset' and r['type']=='project')]
        title='Model Zoo' if kind=='model' else GROUPS[section]
        cards+=f'<div class="hub-group" data-kind="{kind}"><h2>{e(title)}</h2>{group(section,entries)}</div>'
    releases=release_dots([r for r in by.values() if r['type']=='model'])
    return template.replace('@@RELEASES@@',releases).replace('@@CARDS@@',cards).replace('@@ORDER@@',order()).replace('@@TRAY@@',TRAY)

