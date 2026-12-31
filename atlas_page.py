"""Benchmark Atlas: task-first directory of all time series benchmarks, plus archived forecasting leaderboards."""
from datetime import date
from html import escape as e
from urllib.parse import quote
import json
import re

import atlas_scores

# Names people search for. The benchmark's own spelling stays searchable and in the details.
DATASETS = {
    'bizitobs_l2c': 'BizITObs L2C', 'ett1': 'ETT1', 'ett2': 'ETT2', 'hierarchical_sales': 'Hierarchical Sales',
    'hospital': 'Hospital', 'jena_weather': 'Jena Weather', 'loop_seattle': 'Loop Seattle', 'm_dense': 'M-DENSE',
    'restaurant': 'Restaurant', 'solar': 'Solar', 'sz_taxi': 'SZ-Taxi',
}
COMMON = {'ett1/H': 'ETTh1', 'ett2/H': 'ETTh2', 'ett1/15T': 'ETTm1', 'ett2/15T': 'ETTm2'}
# Reading of each cadence: label, minutes per step or calendar unit.
CADENCE = {'5T': ('every 5 minutes', 5), '10T': ('every 10 minutes', 10), '15T': ('every 15 minutes', 15),
           'H': ('hourly', 60), 'D': ('daily', 'day'), 'W': ('weekly', 'week'), 'M': ('monthly', 'month')}
# Pairs where GIFT-Eval also publishes medium and long tasks (10 and 15 times the short length), read from
# results/Seasonal_Naive/all_results.csv at the pinned commit. None matches the FEV-Bench length.
LONGER = {'bizitobs_l2c/5T', 'bizitobs_l2c/H', 'ett1/15T', 'ett1/H', 'ett2/15T', 'ett2/H',
          'jena_weather/10T', 'jena_weather/H', 'loop_seattle/5T', 'loop_seattle/H', 'm_dense/H', 'sz_taxi/15T'}
METRICS = {'SQL': 'scaled quantile loss (SQL)', 'CRPS proxy · weighted quantile loss': 'weighted quantile loss, a stand-in for CRPS'}

# One rule per reference protocol. Wrist EMG entries already have one as their verdict.
RULES = {
    'multiverse': 'The core has 65 tasks. Older lists have 66.',
    'ptb-xl': 'Train on patient folds 1–8, validate on 9, test on 10.',
    'human-activity-recognition-using-smartphones': 'Keep the official 70/30 split by volunteer.',
    'wristharbench': 'Keep all of one person’s windows on the same side of the split.',
    'tsdecompose-benchmark': 'Say which average you report: per scenario or balanced by tier.',
    'tsb-ad': 'Fix the scoring method and buffer settings before you compare VUS-PR.',
    'ucr-classification-archive': 'Don’t mix default splits with pooled resamples.',
    'time-series-archive': 'Don’t mix default splits with pooled resamples.',
}
# Map each standalone reference protocol ID to its primary benchmark record in catalog_v3.json.
PROTOCOL_OWNER = {
    'multiverse': 'multiverse',
    'ptb-xl': 'ptb-protocol',
    'human-activity-recognition-using-smartphones': 'uci-har-split',
    'wristharbench': 'wristharbench',
    'tsdecompose-benchmark': 'tsdecompose-benchmark',
    'tsb-ad': 'tsb-ad',
    'ucr-classification-archive': 'ucr-classification-archive',
    'time-series-archive': 'time-series-archive',
    'meta-gestures': 'meta-gestures',
    'meta-handwriting': 'meta-handwriting',
    'meta-wrist': 'meta-wrist',
    'emg2pose': 'emg2pose',
    'emg2qwerty': 'emg2qwerty',
}
GOALS = {'ptb-xl': 'patient', 'human-activity-recognition-using-smartphones': 'har', 'wristharbench': 'har',
         'tsdecompose-benchmark': 'signal', 'tsb-ad': 'stream'}


def title(r):
    data, cadence = r['name'].rsplit('/', 1)
    return COMMON.get(r['name'], DATASETS[data]), CADENCE[cadence][0]


def count(n, unit):
    return f'{n:g} {unit}{"" if n == 1 else "s"}'


def ahead(steps, cadence, confirmed=True):
    """Turn a number of steps into a length of time people can picture."""
    if not confirmed:
        return count(steps, 'step')
    unit = CADENCE[cadence][1]
    if isinstance(unit, str):
        return count(steps, unit)
    minutes = steps * unit
    if minutes % 1440 == 0:
        return count(minutes // 1440, 'day')
    return count(minutes / 60, 'hour')


def anchor(url, label, title=''):
    return f'<a href="{e(url)}"{f" title={chr(34)}{e(title)}{chr(34)}" if title else ""}>{e(label)}</a>'


def source(field):
    url = field['upstream_url_with_commit_and_line']
    if not url:
        return '<small>Not confirmed</small>'
    where = url.split('#')[-1] if '#' in url else ''
    inferred = ' · our reading' if field['evidence_type'] == 'derived' else ''
    return f'<small>{anchor(url, "Source ↗", where)}{inferred}</small>'


def paper(r):
    return f"""<h3>For your paper</h3><p class="note">{e(r['note'])}</p>
<div class="buttons js-only"><button data-copy="md">Copy Markdown</button><button data-copy="tex">Copy LaTeX</button><button data-copy="save">Save note ↓</button></div>"""


def steps_list(text):
    parts = re.split(r'(?<=[.]) (?=[A-Z])', text)
    return '<ol>' + ''.join(f'<li>{e(p)}</li>' for p in parts) + '</ol>'


def pair(r):
    data, cadence = r['name'].rsplit('/', 1)
    name, rate = title(r)
    fields = r['fields']
    steps = [int(f['value'].split()[0]) for f in fields['Horizon']]
    known = [f['evidence_type'] != 'unknown' for f in fields['Frequency']]
    spans = [ahead(n, cadence, ok) for n, ok in zip(steps, known)]
    longest, shared = max(steps), min(steps)
    bars = ''
    for label, n, span in zip(('FEV', 'GIFT'), steps, spans):
        extra = f'<i class="extra" style="width:{(n-shared)*100/longest:.2f}%"></i>' if n > shared else ''
        bars += (f'<span class="bar"><b>{label}</b><span class="track"><i style="width:{shared*100/longest:.2f}%"></i>{extra}</span>'
                 f'<span class="span">{span}</span></span>')
    if steps[0] == steps[1]:
        gap, tone = 'Same number of steps', ' same'
        answer = 'Not yet. The forecast length matches, but other settings are not confirmed.'
    else:
        winner = 'FEV' if steps[0] > steps[1] else 'GIFT'
        ratio = longest / shared
        gap = (f'{winner} looks {ratio:g}× as far' if ratio >= 2
               else f'{winner} looks {ahead(longest-shared, cadence, all(known))} further')
        tone = ''
        answer = 'No. They ask for different forecast lengths and score them differently.'
    metrics = [METRICS[f['value']] for f in fields['Metric']]
    windows = [f['value'] for f in fields['Windows']]
    if windows[1] != 'Length dependent, up to 20':
        raise ValueError('Reword the GIFT-Eval windows for ' + r['id'])
    full = [f'{span} ({count(n, "step")})' if span != count(n, 'step') else span for n, span in zip(steps, spans)]
    also = ''
    if r['name'] in LONGER:
        if steps[0] in (steps[1] * 10, steps[1] * 15):
            raise ValueError('A longer GIFT-Eval task matches ' + r['id'])
        also = f'<li>GIFT-Eval also has longer tests of {steps[1]*10} and {steps[1]*15} steps. Neither matches FEV-Bench.</li>'
    rows = ''
    unknown = []
    for label, values in fields.items():
        if all(f['evidence_type'] == 'unknown' for f in values):
            unknown.append(label.lower())
            continue
        rows += (f'<tr><th scope="row">{e(label)}</th>'
                 + ''.join(f'<td data-label="{b}">{e(f["value"])}{source(f)}</td>' for b, f in zip(('FEV-Bench', 'GIFT-Eval'), values)) + '</tr>')
    more = ' '.join(anchor(u, f'GIFT-Eval length rule {i} ↗', u.split('#')[-1]) for i, u in enumerate(r['additional'], 1))
    find = ' '.join([name, DATASETS[data], data.replace('_', ' '), r['name'], r['id'], rate, 'fev gift-eval forecasting'])
    row = json.dumps([name, rate, steps[0], windows[0], steps[1], 'up to 20'], ensure_ascii=False)
    return (list(DATASETS).index(data), list(CADENCE).index(cadence)), f"""<details class="protocol pair" id="{r['id']}" data-find="{e(find.lower())}" data-row="{e(row)}">
<summary><span class="who"><strong>{e(name)}</strong><small>{rate}</small></span><span class="bars">{bars}</span><span class="gap{tone}">{e(gap)}</span></summary>
<div class="detail"><div><h3>Can you compare the published scores?</h3><p class="answer">{answer}</p>
<ul><li>FEV-Bench predicts {full[0]} ahead. GIFT-Eval’s short test predicts {full[1]}.</li>{also}
<li>FEV-Bench uses {metrics[0]}. GIFT-Eval uses {metrics[1]}.</li>
<li>FEV-Bench tests {count(int(windows[0]), 'window')}. GIFT-Eval tests up to 20, depending on how long each series is.</li></ul>
<h3>How to compare two models fairly</h3>{steps_list(r['action'])}<p>{anchor('lab.html#contamination', 'Read the leakage & contamination guide →')}</p></div>
<div><h3>Settings and sources</h3><table><thead><tr><th>Setting</th><th>FEV-Bench</th><th>GIFT-Eval · short</th></tr></thead><tbody>{rows}</tbody></table>
<p class="fine">{'Not confirmed for either: '+', '.join(unknown)+'. ' if unknown else ''}{more}</p>{paper(r)}</div></div></details>"""


def reference_protocol(r, by):
    key = r['id']
    if r.get('application_path'):
        action = anchor('applications.html#' + r['application_path'], 'All wrist EMG tests →')
    else:
        action = anchor('lab.html#' + GOALS.get(key, 'playbook'), 'See leakage & split pitfalls →')
    facts = ''
    for label, values in r['fields'].items():
        facts += f'<dt>{e(label)}</dt>' + ''.join(f'<dd>{e(f["value"])}{source(f)}</dd>' for f in values)
    heading = 'Example' if key == 'meta-gestures' else 'Before you compare'
    find = ' '.join([r['name'], key, key.replace('-', ' '), *by[r['left']].get('aliases', [])])
    return f"""<details class="protocol rule" id="{key}" data-find="{e(find.lower())}">
<summary><span class="who"><strong>Protocol details · {e(r['name'])}</strong></span><span class="gist">{e(RULES.get(key, r['verdict']))}</span></summary>
<div class="detail"><div><h3>Test settings</h3><dl>{facts}</dl></div>
<div><h3>{heading}</h3><p>{e(r['action'])}</p><p>{action}</p>{paper(r)}</div></div></details>"""


def benchmark_card(b, tasks_meta, apps_meta, by, proto):
    tags = []
    search_terms = [b['id'], b['name'], b['summary'], b.get('format', ''), b.get('metric', ''),
                    b.get('official_split', ''), b.get('benchmark_signal', ''), *b.get('aliases', [])]
    for t in b['tasks']:
        if t in tasks_meta:
            name = tasks_meta[t]['name']
            tags.append(f'<button type="button" class="scope-tag" data-pick-scope="task:{t}">{e(name)}</button>')
            search_terms.extend([t, name])
    for a in b['applications']:
        if a in apps_meta:
            name = apps_meta[a]['name']
            tags.append(f'<button type="button" class="scope-tag app" data-pick-scope="app:{a}">{e(name)}</button>')
            search_terms.extend([a, name])
    if b.get('dataset') and b['dataset'] in by:
        search_terms.append(by[b['dataset']]['name'])
    if proto:
        search_terms.extend([proto['id'], proto['name'], proto['verdict'], RULES.get(proto['id'], '')])
    meta_bits = []
    if b.get('format'):
        meta_bits.append(e(b['format']))
    meta_bits.append(str(b['year']))
    affiliated = ('<span class="affiliation" title="Affiliated with TimeInfra"><span aria-hidden="true">★</span> Affiliated</span>'
                  if b['affiliated'] else '')
    marker = ' data-affiliated' if b['affiliated'] else ''
    score_line = ''
    if b.get('metric') or b.get('official_split'):
        items = ''
        if b.get('metric'):
            items += f'<span><b>Score</b> {e(b["metric"])}</span>'
        if b.get('official_split'):
            items += f'<span><b>Split</b> {e(b["official_split"])}</span>'
        score_line = f'<div class="benchmark-score">{items}</div>'
    links = [anchor(b['url'], 'Official benchmark ↗')]
    if b['id'] in ('fev', 'gift-eval'):
        links.append(anchor('#forecasting-boards', 'Forecasting leaderboards ↓'))
        links.append(anchor('#fev-gift', 'FEV vs GIFT settings ↓'))
    elif b['id'] == 'multiverse-clusters' and 'multiverse' in by:
        links.append(anchor('#multiverse', 'See Multiverse protocol →'))
    for t in b['tasks']:
        if t in tasks_meta:
            links.append(anchor('tasks.html#' + t, tasks_meta[t]['name'] + ' →'))
    for a in b['applications']:
        if a in apps_meta:
            dest = a + '-' + b['benchmark_signal'] if b.get('benchmark_signal') else a
            links.append(anchor('applications.html#' + dest, apps_meta[a]['name'] + ' →'))
    if b.get('trained_models'):
        ids = b['trained_models']
        if len(ids) == 1:
            links.append(anchor('resources.html#type=model&q=' + ids[0], 'Trained model →'))
        else:
            links.append(anchor('resources.html#type=model&topic=' + b['benchmark_signal'] + '&compare=' + ','.join(ids),
                                'Compare trained models →'))
    proto_html = reference_protocol(proto, by) if proto else ''
    scopes = ' '.join([f'task:{t}' for t in b['tasks']] + [f'app:{a}' for a in b['applications']])
    return (
        f'<article class="bench-card"{marker} data-entry="{e(b["id"])}" data-scopes="{e(scopes)}" '
        f'data-find="{e(" ".join(x for x in search_terms if x).lower())}">'
        f'<div class="bench-head"><div class="bench-tags">{"".join(tags)}</div>'
        f'<div class="bench-meta">{" · ".join(meta_bits)}{affiliated}</div></div>'
        f'<h3>{anchor(b["url"], b["name"] + " ↗")}</h3>'
        f'<p class="bench-summary">{e(b["summary"])}</p>'
        f'{score_line}'
        f'<div class="bench-links">{"".join(links)}</div>'
        f'{proto_html}</article>'
    )


def directory(by, data_catalog, others):
    benchmarks = sorted([r for r in by.values() if r['type'] == 'benchmark'],
                        key=lambda r: (r['release_date'], r['name']), reverse=True)
    tasks_meta = data_catalog['tasks']
    apps_meta = data_catalog['applications']
    owner_to_proto = {}
    for proto_id, proto in others.items():
        owner = PROTOCOL_OWNER.get(proto_id)
        if not owner or owner not in by:
            raise ValueError('Unmapped reference protocol ' + proto_id)
        owner_to_proto[owner] = proto
    task_chips = [f'<button type="button" data-scope="" aria-pressed="true">All benchmarks <small>{len(benchmarks)}</small></button>']
    for slug, info in tasks_meta.items():
        n = sum(slug in b['tasks'] for b in benchmarks)
        if n:
            task_chips.append(f'<button type="button" data-scope="task:{slug}" aria-pressed="false">{e(info["name"])} <small>{n}</small></button>')
    app_chips = []
    for slug, info in apps_meta.items():
        n = sum(slug in b['applications'] for b in benchmarks)
        if n:
            app_chips.append(f'<button type="button" data-scope="app:{slug}" aria-pressed="false">{e(info["name"])} <small>{n}</small></button>')
    cards = ''.join(benchmark_card(b, tasks_meta, apps_meta, by, owner_to_proto.get(b['id'])) for b in benchmarks)
    return f"""<div class="eyebrow">All tasks &amp; real-world applications</div>
<h1>Benchmark <em>Atlas</em></h1>
<p class="lead">Start from the research task or real-world domain you want to benchmark. Search all {len(benchmarks)} catalogued benchmarks by keyword, inspect metrics and split protocols, or jump to the archived forecasting leaderboards below.</p>
<section class="bench-explorer" id="directory" aria-label="Benchmark search and task filter">
  <form class="bench-search-row js-only" id="bench-search-form" role="search">
    <div class="finder">
      <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="10.5" cy="10.5" r="7"/><path d="m16 16 5 5"/></svg>
      <input type="search" id="bench-query" aria-label="Search benchmarks by name, task, dataset, or metric" placeholder="Search by task, dataset, or metric (e.g. ECG, EMG, anomaly, LargeST, UCR)…" maxlength="100" autocomplete="off">
    </div>
    <button type="button" class="text-btn" id="bench-reset" hidden>Reset</button>
    <span id="bench-status" role="status">Showing all {len(benchmarks)} benchmarks</span>
  </form>
  <div class="scope-group js-only" role="group" aria-label="Filter by Core Task">
    <span class="scope-label">Core Tasks</span>
    <div class="scope-chips">{''.join(task_chips)}</div>
  </div>
  <div class="scope-group js-only" role="group" aria-label="Filter by Real-World Application">
    <span class="scope-label">Real-World Applications</span>
    <div class="scope-chips">{''.join(app_chips)}</div>
  </div>
  <div class="forecast-callout js-only" id="forecast-callout" hidden>
    <strong>Forecasting per-test leaderboards &amp; protocol diffs</strong>
    <span>Compare archived model scores across 198 FEV-Bench and TIME tests, or inspect 26 shared FEV-Bench vs GIFT-Eval datasets.</span>
    <a href="#forecasting-boards">Forecasting leaderboards ↓</a>
    <a href="#fev-gift">FEV vs GIFT diff ↓</a>
  </div>
</section>
<div class="bench-list" id="bench-list">{cards}</div>
<p class="empty-track" id="bench-empty" hidden></p>"""


def choice(name, legend, options, data, column):
    tests = [t for b in data['boards'] for t in b['tests']]
    buttons = f'<label><input type="radio" name="{name}" value="" checked><span>Any <small>{len(tests)}</small></span></label>'
    for key, text in options:
        n = sum(t[column] == key for t in tests)
        buttons += f'<label><input type="radio" name="{name}" value="{key}"><span>{e(text)} <small>{n}</small></span></label>'
    return f'<fieldset><legend>{legend}</legend><div class="options">{buttons}</div></fieldset>'


def model_links(m):
    out = ''
    if m['hub']:
        out += anchor('resources.html#type=model&q=' + quote(m['hub']), 'Model details →')
    if m['url']:
        text = 'Weights ↗' if 'huggingface.co' in m['url'] else 'Code ↗' if m['open'] else 'Project page ↗'
        out += anchor(m['url'], text)
    return out


def facts(m, tag=''):
    return ''.join(f'<small>{e(x)}</small>' for x in (m['size'], m['licence'], tag, '' if m['open'] else 'No public weights') if x)


def fewer(value):
    n = round(atlas_scores.saving(value))
    return f'{abs(n)}% {"less" if n >= 0 else "more"} error'


def standing(data, board, rows, limit=8):
    """The default list. atlas.js draws the same markup after a choice."""
    tags = {r['m']: r.get('t', '') for r in board['models']}
    out = ''
    for i, (value, m) in enumerate(rows[:limit], 1):
        model = data['models'][m]
        out += f"""<li><details data-model="{m}"><summary><b>{i}</b><span class="who"><strong>{e(model['name'])}</strong>{facts(model, tags[m])}</span><span class="span">{fewer(value)}</span></summary><div class="more"><p class="links">{model_links(model)}</p></div></details></li>"""
    return out


def card(data, m, ranked):
    model = data['models'][m]
    tag = next((r['t'] for b in data['boards'] for r in b['models'] if r['m'] == m and 't' in r), '')
    lines = ''.join(f'<li><b>{fewer(next(v for v, x in rows if x == m))}</b> on {e(name)}</li>' for name, rows in ranked)
    return f"""<article class="pick"><h3>{e(model['name'])}</h3><p class="facts">{facts(model, tag)}</p><ul>{lines}</ul><p class="links">{model_links(model)}</p></article>"""


def absent(data, ranked):
    """Name a benchmark's leader when the other benchmark never tested it."""
    for i, (name, rows) in enumerate(ranked):
        other, tested = ranked[1 - i]
        if rows[0][1] not in {m for _, m in tested}:
            return f"{data['models'][rows[0][1]]['name']} leads {name}, but {other} has no result for it."
    return ''


def picker(data):
    ranked = [(b['name'], atlas_scores.rank(data, b, range(len(b['tests'])))) for b in data['boards']]
    cards = ''.join(card(data, m, ranked) for m in atlas_scores.picks(data, [rows for _, rows in ranked]))
    boards = ''
    for b, (_, rows) in zip(data['boards'], ranked):
        n = len({t[1] for t in b['tests']})
        boards += f"""<section class="board" id="board-{b['id'].lower()}"><h3>{e(b['name'])}</h3><p class="basis">{len(b['tests'])} tests from {n} datasets</p>
<ol class="standing">{standing(data, b, rows)}</ol><p class="board-foot"></p></section>"""
    total = sum(len(b['tests']) for b in data['boards'])
    d = date.fromisoformat(data['date'])
    when = f'{d.day} {d:%B %Y}'
    sources = ' and '.join(anchor(b['url'], b['name'] + ' ↗') for b in data['boards'])
    methods = ''.join(f'<li>{e(b["name"])} measures error with {e(b["metric"])}.</li>' for b in data['boards'])
    return f"""<div class="field-divider"><span>Forecasting leaderboards &amp; protocol comparison</span></div>
<section class="forecast-module" id="forecasting-boards" aria-labelledby="forecast-boards-heading">
<h2 id="forecast-boards-heading">Forecasting Leaderboards · FEV-Bench &amp; TIME</h2>
<p class="lead">For <strong>Forecasting</strong> tasks, filter {total} archived tests by domain, sampling frequency, and horizon to see which models did best relative to seasonal naive.</p>
<form class="picker js-only" id="picker">{choice('data', 'Domain', atlas_scores.FIELDS, data, 2)}
{choice('every', 'Sampling frequency', atlas_scores.RATES, data, 3)}
{choice('ahead', 'Forecast horizon', atlas_scores.AHEAD, data, 4)}
<div class="picker-foot"><label><input type="checkbox" name="open" checked> Only models with public weights or code</label><button type="reset">Start over</button></div></form>
<section class="answer-box" aria-live="polite"><h3 id="answer">Start with these</h3><p id="why">They rank near the top on both benchmarks, across all {total} tests. Less error means less than repeating the last season, a simple baseline.</p><div class="picks" id="picks">{cards}</div><p class="absent" id="absent">{e(absent(data, ranked))}</p></section>
<div class="boards" id="boards">{boards}</div>
<details class="method"><summary>How these results are worked out</summary><ul>
<li>Every test compares a model with seasonal naive, a baseline that repeats the last season. “40% less error” means the model’s error was 40% lower than that baseline’s.</li>
<li>The percentage is a geometric average, and each test counts once. A dataset with many tests counts more.</li>
{methods}<li>The two error measures differ, so don’t average the two lists or compare a percentage in one with a percentage in the other.</li>
<li>If a model was trained on a test’s data, FEV-Bench swaps in the score of Chronos-Bolt. If a result is missing, it counts as equal to the baseline.</li>
<li>“Too close to call” means the lead over that model could disappear with a slightly different set of datasets. We check by resampling the datasets 400 times.</li>
<li>We suggest a model when it is among the best {atlas_scores.NEAR_TOP} model families on every benchmark that has at least {atlas_scores.MIN_SOURCES} datasets like yours. We show one model per family.</li>
<li>Results archived on {when} from {sources}. Later results are not included.</li></ul></details>
<p class="next">Public tests only narrow the choice. Check which models have training-data overlap with these benchmarks before comparing zero-shot scores. {anchor('lab.html#contamination', 'See contamination & leakage guide →')}</p>
</section>"""


def render(records, by, shell, data, data_catalog):
    pairs = [r for r in records if r['left'] != r['right']]
    others = {r['id']: r for r in records if r['left'] == r['right']}
    if any((r['left'], r['right']) != ('fev', 'gift-eval') for r in pairs):
        raise ValueError('The Atlas compares FEV-Bench with GIFT-Eval only')
    if set(others) - set(PROTOCOL_OWNER):
        raise ValueError('Give every reference protocol an owner benchmark')
    matching = sum(len({f['value'] for f in r['fields']['Horizon']}) == 1 for r in pairs)
    rows = ''.join(html for _, html in sorted(pair(r) for r in pairs))
    body = directory(by, data_catalog, others) + picker(data) + f"""
<details class="settings" id="fev-gift"><summary><span><strong>Comparing a FEV-Bench score with a GIFT-Eval score?</strong><small>They share {len(pairs)} dataset versions, but only {matching} predicts the same number of steps. Look yours up.</small></span></summary>
<form class="lookup js-only" role="search"><label for="find">Dataset</label><div class="finder"><input type="search" id="find" placeholder="ETTh1, Jena Weather, hourly…" maxlength="80" autocomplete="off"></div>
<div class="table-copy"><span>Copy as a table</span><button type="button" data-table="md">Markdown</button><button type="button" data-table="tex">LaTeX</button></div></form>
<p class="found" id="found" role="status"></p>
<div class="key" aria-hidden="true"><span>Both predict this</span><span class="extra">Only one does</span></div>{rows}
<p class="fine">The bars show GIFT-Eval’s short test. <a href="protocols_atlas.json" download>Download all settings (JSON) ↓</a></p></details><output id="notice" class="toast"></output>"""
    return shell('Benchmark Atlas', body, ['atlas_scores', 'atlas'])
