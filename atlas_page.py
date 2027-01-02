"""Benchmark Atlas: 3-mode evaluation hub — explore & compare benchmarks, archived leaderboards, and protocol diffs."""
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
CADENCE = {'5T': ('every 5 minutes', 5), '10T': ('every 10 minutes', 10), '15T': ('every 15 minutes', 15),
           'H': ('hourly', 60), 'D': ('daily', 'day'), 'W': ('weekly', 'week'), 'M': ('monthly', 'month')}
LONGER = {'bizitobs_l2c/5T', 'bizitobs_l2c/H', 'ett1/15T', 'ett1/H', 'ett2/15T', 'ett2/H',
          'jena_weather/10T', 'jena_weather/H', 'loop_seattle/5T', 'loop_seattle/H', 'm_dense/H', 'sz_taxi/15T'}
METRICS = {'SQL': 'scaled quantile loss (SQL)', 'CRPS proxy · weighted quantile loss': 'weighted quantile loss, a stand-in for CRPS'}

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
GROUPS = [
    ('Classification and activity', ('ucr-classification-archive', 'time-series-archive', 'multiverse',
                                     'human-activity-recognition-using-smartphones', 'wristharbench', 'ptb-xl')),
    ('Wrist EMG', ('meta-gestures', 'meta-handwriting', 'meta-wrist', 'emg2pose', 'emg2qwerty')),
    ('Anomaly detection and decomposition', ('tsb-ad', 'tsdecompose-benchmark')),
]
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

QUICK_COMPARES = [
    ('FEV-Bench vs GIFT-Eval vs TIME', ('fev', 'gift-eval', 'time-benchmark')),
    ('UCR vs UEA vs Multiverse', ('ucr-classification-archive', 'time-series-archive', 'multiverse')),
    ('TSB-AD vs TimeEval vs NAB', ('tsb-ad', 'timeeval', 'numenta-anomaly-benchmark')),
    ('UCI HAR vs WISDM vs Meta EMG', ('uci-har-split', 'wisdm-split', 'meta-gestures')),
]


def title(r):
    data, cadence = r['name'].rsplit('/', 1)
    return COMMON.get(r['name'], DATASETS[data]), CADENCE[cadence][0]


def count(n, unit):
    return f'{n:g} {unit}{"" if n == 1 else "s"}'


def ahead(steps, cadence, confirmed=True):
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


def reference_protocol(r, group, by):
    key = r['id']
    if r.get('application_path'):
        action = anchor('applications.html#' + r['application_path'], 'All wrist EMG tests →')
    else:
        action = anchor('lab.html#' + GOALS.get(key, 'playbook'), 'See leakage & split pitfalls →')
    facts = ''
    for label, values in r['fields'].items():
        facts += f'<dt>{e(label)}</dt>' + ''.join(f'<dd>{e(f["value"])}{source(f)}</dd>' for f in values)
    star = ('<span class="affiliation" title="Affiliated with TimeInfra"><span aria-hidden="true">★</span> Affiliated</span>'
            if by[r['left']]['affiliated'] else '')
    heading = 'Example' if key == 'meta-gestures' else 'Before you compare'
    find = ' '.join([r['name'], key, key.replace('-', ' '), group, RULES.get(key, ''), r.get('verdict', ''), *by[r['left']].get('aliases', [])])
    return f"""<details class="protocol rule" id="{key}" data-find="{e(find.lower())}">
<summary><span class="who"><strong>{e(r['name'])}</strong>{star}</span><span class="gist">{e(RULES.get(key, r['verdict']))}</span></summary>
<div class="detail"><div><h3>Test settings</h3><dl>{facts}</dl></div>
<div><h3>{heading}</h3><p>{e(r['action'])}</p><p>{action}</p>{paper(r)}</div></div></details>"""


def compare_record(b, tasks_meta, apps_meta, proto, scores):
    """Build strictly verified comparison metadata for a single benchmark."""
    boards_info = {bd['id']: bd for bd in scores['boards']}
    metric, metric_src = '', ''
    split, split_src = '', ''
    board_text = ''
    protocol_id, protocol_rule = '', ''

    if b['id'] == 'fev':
        bd = boards_info['FEV']
        board_text = f"{len(bd['tests'])} tests · {len(bd['models'])} models in Atlas"
        metric, metric_src = 'Scaled quantile loss (SQL) vs. seasonal naive', bd['url']
        split, split_src = 'Rolling windows across 100 tasks; horizons vary per task', bd['url']
        protocol_id = 'fev-gift'
        protocol_rule = 'Shares 26 dataset versions with GIFT-Eval; horizons match on 1 of 26.'
    elif b['id'] == 'time-benchmark':
        bd = boards_info['TIME']
        board_text = f"{len(bd['tests'])} tests · {len(bd['models'])} models in Atlas"
        metric, metric_src = 'Normalised CRPS (from quantiles) vs. seasonal naive', bd['url']
        split, split_src = '98 real-world forecasting tasks (archived results snapshot)', bd['url']
        protocol_rule = 'Includes 3 non-zero-shot models flagged in the Contamination Guide.'
    elif b['id'] == 'gift-eval':
        board_text = 'Protocol settings archived (26 shared pairs with FEV-Bench)'
        metric, metric_src = 'Weighted quantile loss (WQL · CRPS proxy)', b['url']
        split, split_src = 'Up to 20 rolling windows; short, medium, and long horizons', b['url']
        protocol_id = 'fev-gift'
        protocol_rule = 'Shares 26 dataset versions with FEV-Bench; metrics and window counts differ.'

    if b.get('metric'):
        metric = b['metric']
        metric_src = b.get('spec_source', b['url'])
    if b.get('official_split'):
        split = b['official_split']
        split_src = b.get('spec_source', b['url'])

    if proto:
        protocol_id = proto['id']
        protocol_rule = RULES.get(proto['id'], proto['verdict'])
        pfields = proto['fields']
        if not metric:
            for fname in ('Metric', 'Score'):
                if fname in pfields and pfields[fname][0]['evidence_type'] != 'unknown':
                    metric = pfields[fname][0]['value']
                    metric_src = pfields[fname][0]['upstream_url_with_commit_and_line']
                    break
        if not split:
            for fname in ('Split', 'Windows', 'Scope', 'Current', 'Aggregation', 'Horizon'):
                if fname in pfields and pfields[fname][0]['evidence_type'] != 'unknown':
                    split = pfields[fname][0]['value']
                    split_src = pfields[fname][0]['upstream_url_with_commit_and_line']
                    break

    return {
        'id': b['id'],
        'name': b['name'],
        'url': b['url'],
        'code': b.get('code', ''),
        'year': b['year'],
        'release_date': b['release_date'],
        'date_basis': b['date_basis'],
        'date_source': b['date_source'],
        'format': b.get('format', 'Benchmark'),
        'affiliated': b['affiliated'],
        'tasks': [tasks_meta[t]['name'] for t in b['tasks'] if t in tasks_meta],
        'apps': [apps_meta[a]['name'] for a in b['applications'] if a in apps_meta],
        'summary': b['summary'],
        'board': board_text,
        'metric': metric,
        'metric_source': metric_src,
        'split': split,
        'split_source': split_src,
        'protocol_id': protocol_id,
        'protocol_rule': protocol_rule,
        'license': b.get('license', ''),
        'license_source': b.get('license_source', ''),
    }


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
    if b.get('metric') or b.get('official_split') or proto:
        items = ''
        if b.get('metric'):
            items += f'<span><b>Score</b> {e(b["metric"])}</span>'
        if b.get('official_split'):
            items += f'<span><b>Split</b> {e(b["official_split"])}</span>'
        elif proto:
            items += f'<span><b>Key rule</b> {e(RULES.get(proto["id"], proto["verdict"]))}</span>'
        score_line = f'<div class="benchmark-score">{items}</div>'
    links = [f'<label class="pick js-only"><input type="checkbox" data-bench="{e(b["id"])}" aria-label="Compare {e(b["name"])}"> Compare</label>',
             anchor(b['url'], 'Official benchmark ↗')]
    if b['id'] in ('fev', 'time-benchmark'):
        links.append(anchor('#forecasting-boards', 'View model scores →'))
    if b['id'] in ('fev', 'gift-eval'):
        links.append(anchor('#fev-gift', 'FEV vs GIFT protocol diff →'))
    if proto:
        links.append(anchor('#' + proto['id'], 'Protocol details →'))
    elif b['id'] == 'multiverse-clusters' and 'multiverse' in by:
        links.append(anchor('#multiverse', 'Protocol details →'))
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
    scopes = ' '.join([f'task:{t}' for t in b['tasks']] + [f'app:{a}' for a in b['applications']])
    return (
        f'<article class="bench-card"{marker} data-entry="{e(b["id"])}" data-scopes="{e(scopes)}" '
        f'data-find="{e(" ".join(x for x in search_terms if x).lower())}">'
        f'<div class="bench-head"><div class="bench-tags">{"".join(tags)}</div>'
        f'<div class="bench-meta">{" · ".join(meta_bits)}{affiliated}</div></div>'
        f'<h3>{anchor(b["url"], b["name"] + " ↗")}</h3>'
        f'<p class="bench-summary">{e(b["summary"])}</p>'
        f'{score_line}'
        f'<div class="bench-links">{"".join(links)}</div></article>'
    )


def explore_panel(benchmarks, by, data_catalog, others, scores):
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
    quick = ''
    for label, ids in QUICK_COMPARES:
        if all(i in by for i in ids):
            quick += f'<button type="button" class="quick-cmp" data-quick-compare="{",".join(ids)}">{e(label)} →</button>'
    cards = ''.join(benchmark_card(b, tasks_meta, apps_meta, by, owner_to_proto.get(b['id'])) for b in benchmarks)
    records = {b['id']: compare_record(b, tasks_meta, apps_meta, owner_to_proto.get(b['id']), scores) for b in benchmarks}
    bench_json = json.dumps(records, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
    return f"""<section class="atlas-view" id="view-explore" role="tabpanel" aria-labelledby="tab-explore">
<div class="bench-explorer" id="directory" aria-label="Benchmark search and task filter">
  <form class="bench-search-row js-only" id="bench-search-form" role="search">
    <div class="finder">
      <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="10.5" cy="10.5" r="7"/><path d="m16 16 5 5"/></svg>
      <input type="search" id="bench-query" aria-label="Search benchmarks by name, task, dataset, or metric" placeholder="Search by task, dataset, or metric (e.g. FEV, ECG, EMG, anomaly, LargeST, UCR)…" maxlength="100" autocomplete="off">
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
  <div class="quick-compare-bar js-only">
    <span class="scope-label">Quick compare</span>
    <div class="quick-compare-list">{quick}</div>
  </div>
  <div class="forecast-callout js-only" id="forecast-callout" hidden>
    <strong>Archived Forecasting model scores &amp; protocol diffs</strong>
    <span>Compare models across 198 FEV-Bench and TIME tests, or inspect 26 shared FEV-Bench vs GIFT-Eval datasets.</span>
    <a href="#forecasting-boards">Open Model Leaderboards →</a>
    <a href="#fev-gift">Compare FEV vs GIFT →</a>
  </div>
</div>
<section id="bench-comparison" class="bench-comparison" hidden tabindex="-1" aria-live="polite"></section>
<div class="bench-list" id="bench-list">{cards}</div>
<p class="empty-track" id="bench-empty" hidden></p>
<div class="tray" id="bench-tray" hidden><span id="bench-tray-count" role="status"></span>
<button type="button" id="bench-clear">Clear</button><button type="button" id="bench-compare" class="ink-btn">Compare benchmarks →</button></div>
<script id="atlas-bench-data" type="application/json">{bench_json}</script>
</section>"""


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


def rel_score(value):
    """Return (delta_label, rel_pct, is_worse) against Seasonal Naive = 100."""
    saving = atlas_scores.saving(value)
    n = round(saving)
    rel = max(1, round(100 - saving))
    if n >= 0:
        return f'−{n}%', rel, False
    return f'+{abs(n)}%', rel, True


def standing(data, board, rows, limit=8):
    """The default list. atlas.js draws the same markup after a choice."""
    meta = {r['m']: r for r in board['models']}
    out = ''
    for i, (value, m) in enumerate(rows[:limit], 1):
        model = data['models'][m]
        row = meta[m]
        delta, rel, worse = rel_score(value)
        badges = facts(model, row.get('t', ''))
        if row.get('o'):
            badges += f'<small class="trust-warn">{len(row["o"])} overlap{"" if len(row["o"])==1 else "s"}</small>'
        if row.get('x'):
            badges += f'<small class="trust-muted">{len(row["x"])} missing</small>'
        out += (
            f'<li><details data-model="{m}"><summary><b>{i}</b>'
            f'<span class="who"><strong>{e(model["name"])}</strong>{badges}</span>'
            f'<span class="score-cell"><strong class="span{" worse" if worse else ""}">{delta}</strong>'
            f'<small class="rel-sub">{rel} vs 100</small></span></summary>'
            f'<div class="more"><p class="links">{model_links(model)}</p></div></details></li>'
        )
    return out


def pick_card(data, m, ranked):
    model = data['models'][m]
    tag = next((r['t'] for b in data['boards'] for r in b['models'] if r['m'] == m and 't' in r), '')
    bars = ''
    for board, rows in ranked:
        val = next(v for v, x in rows if x == m)
        delta, rel, worse = rel_score(val)
        width = min(100, max(4, rel))
        bars += (
            f'<div class="pick-board"><div class="pick-board-head"><span>{e(board["name"])}</span>'
            f'<strong class="{"worse" if worse else ""}">{delta}</strong></div>'
            f'<div class="rel-bars" aria-label="Seasonal Naive 100, {e(model["name"])} {rel}">'
            f'<div class="rel-row"><span>Baseline</span><i><em style="width:100%"></em></i><b>100</b></div>'
            f'<div class="rel-row"><span>Model</span><i><em class="model{" worse" if worse else ""}" style="width:{width}%"></em></i><b>{rel}</b></div>'
            f'</div><small class="pick-scope">{len(board["tests"])} tests · {e(board["metric"])}</small></div>'
        )
    return f"""<article class="pick"><h3>{e(model['name'])}</h3><p class="facts">{facts(model, tag)}</p><div class="pick-boards">{bars}</div><p class="links">{model_links(model)}</p></article>"""


def absent(data, ranked):
    for i, (board, rows) in enumerate(ranked):
        other_board, tested = ranked[1 - i]
        if rows[0][1] not in {m for _, m in tested}:
            return f"{data['models'][rows[0][1]]['name']} leads {board['name']}, but {other_board['name']} has no result for it."
    return ''


def scores_panel(data):
    ranked = [(b, atlas_scores.rank(data, b, range(len(b['tests'])))) for b in data['boards']]
    cards = ''.join(pick_card(data, m, ranked) for m in atlas_scores.picks(data, [rows for _, rows in ranked]))
    boards = ''
    for b, rows in ranked:
        n = len({t[1] for t in b['tests']})
        boards += f"""<section class="board" id="board-{b['id'].lower()}"><h3>{e(b['name'])}</h3><p class="basis">{len(b['tests'])} tests from {n} datasets · {e(b['metric'])}</p>
<ol class="standing">{standing(data, b, rows)}</ol><p class="board-foot"></p></section>"""
    total = sum(len(b['tests']) for b in data['boards'])
    d = date.fromisoformat(data['date'])
    when = f'{d.day} {d:%B %Y}'
    sources = ' and '.join(anchor(b['url'], b['name'] + ' ↗') for b in data['boards'])
    methods = ''.join(f'<li>{e(b["name"])} measures error with {e(b["metric"])}.</li>' for b in data['boards'])
    return f"""<section class="atlas-view forecast-module" id="view-scores" role="tabpanel" aria-labelledby="tab-scores">
<div class="view-head" id="forecasting-boards">
  <h2>Forecasting Model Leaderboards · FEV-Bench &amp; TIME</h2>
  <p class="view-sub">Archived per-test scores are currently available for <strong>Forecasting</strong> ({total} tests archived {when}). Filter by domain, sampling frequency, and horizon to see which models reduce error relative to repeating the last season.</p>
</div>
<div class="scale-banner"><b>How to read scores</b> Seasonal Naive baseline = <strong>100</strong>. A score of <strong>−54%</strong> means the model’s geometric-mean relative error is <strong>46</strong> instead of 100 (lower is better). Training overlaps and missing tasks are flagged inline on each row.</div>
<form class="picker js-only" id="picker">{choice('data', 'Domain', atlas_scores.FIELDS, data, 2)}
{choice('every', 'Sampling frequency', atlas_scores.RATES, data, 3)}
{choice('ahead', 'Forecast horizon', atlas_scores.AHEAD, data, 4)}
<div class="picker-foot"><label><input type="checkbox" name="open" checked> Only models with public weights or code</label><button type="reset">Start over</button></div></form>
<section class="answer-box" aria-live="polite"><h3 id="answer">Start with these</h3><p id="why">They rank near the top on both benchmarks, across all {total} tests. Relative error compares each model against Seasonal Naive (100).</p><div class="picks" id="picks">{cards}</div><p class="absent" id="absent">{e(absent(data, ranked))}</p></section>
<div class="board-mode-bar js-only">
  <div class="order" role="group" aria-label="Leaderboard layout">
    <button type="button" data-board-mode="boards" aria-pressed="true">Side-by-side boards</button>
    <button type="button" data-board-mode="matrix" aria-pressed="false">Cross-benchmark matrix</button>
  </div>
  <label id="matrix-both-wrap" hidden><input type="checkbox" id="matrix-both"> Tested on both boards only</label>
</div>
<div class="boards" id="boards">{boards}</div>
<section class="matrix-section" id="score-matrix" hidden aria-live="polite">
  <p class="matrix-note">Each column uses its own metric and scale relative to Seasonal Naive (100). Cell shading reflects improvement <strong>within that column only</strong> — do not average FEV-Bench (SQL) and TIME (normalised CRPS) scores across columns.</p>
  <div class="matrix-legend" aria-hidden="true"><span>Lower improvement</span><i class="l1"></i><i class="l2"></i><i class="l3"></i><i class="l4"></i><span>Higher improvement</span><i class="l-bad"></i><span>Worse than baseline</span><i class="l-na"></i><span>Not tested</span></div>
  <div class="scroll-table matrix-wrap"><table aria-label="Cross-benchmark forecasting performance matrix">
    <thead><tr><th scope="col">Model</th><th scope="col">FEV-Bench · SQL<small id="matrix-fev-meta"></small></th><th scope="col">TIME · Normalised CRPS<small id="matrix-time-meta"></small></th></tr></thead>
    <tbody id="matrix-body"></tbody>
  </table></div>
</section>
<details class="method"><summary>Full methodology &amp; sources</summary><ul>
<li>Every test compares a model with seasonal naive, a baseline that repeats the last season. “−40% (60 vs 100)” means the model’s error was 40% lower than that baseline’s.</li>
<li>The percentage is a geometric average, and each test counts once. A dataset with many tests counts more.</li>
{methods}<li>The two error measures differ, so don’t average the two lists or compare a percentage in one with a percentage in the other.</li>
<li>If a model was trained on a test’s data, FEV-Bench swaps in the score of Chronos-Bolt. If a result is missing, it counts as equal to the baseline.</li>
<li>“Too close to call” means the lead over that model could disappear with a slightly different set of datasets. We check by resampling the datasets 400 times.</li>
<li>We suggest a model when it is among the best {atlas_scores.NEAR_TOP} model families on every benchmark that has at least {atlas_scores.MIN_SOURCES} datasets like yours. We show one model per family.</li>
<li>Results archived on {when} from {sources}. Later results are not included.</li></ul></details>
<p class="next">Check which models overlap with FEV-Bench training sets or are flagged non-zero-shot on TIME before quoting leaderboard numbers. {anchor('lab.html#contamination', 'Open Leakage & Contamination Guide →')}</p>
</section>"""


def protocols_panel(pairs, others, by):
    matching = sum(len({f['value'] for f in r['fields']['Horizon']}) == 1 for r in pairs)
    rows = ''.join(html for _, html in sorted(pair(r) for r in pairs))
    rules = ''
    for heading, keys in GROUPS:
        items = ''.join(reference_protocol(others[k], heading, by) for k in keys if k in others)
        if items:
            rules += f'<section class="group"><h3>{heading}</h3>{items}</section>'
    return f"""<section class="atlas-view" id="view-protocols" role="tabpanel" aria-labelledby="tab-protocols">
<div class="view-head">
  <h2>Benchmark Protocols &amp; Comparability Checks</h2>
  <p class="view-sub">Before putting two published numbers in the same table, verify whether horizon length, rolling windows, patient/subject splits, and scoring metrics actually match.</p>
</div>
<details class="settings" id="fev-gift" open><summary><span><strong>Comparing a FEV-Bench score with a GIFT-Eval score?</strong><small>They share {len(pairs)} dataset versions, but only {matching} predicts the same number of steps. Look yours up.</small></span></summary>
<form class="lookup js-only" role="search"><label for="find">Dataset</label><div class="finder"><input type="search" id="find" placeholder="ETTh1, Jena Weather, hourly…" maxlength="80" autocomplete="off"></div>
<div class="table-copy"><span>Copy as a table</span><button type="button" data-table="md">Markdown</button><button type="button" data-table="tex">LaTeX</button></div></form>
<p class="found" id="found" role="status"></p>
<div class="key" aria-hidden="true"><span>Both predict this</span><span class="extra">Only one does</span></div>{rows}
<p class="fine">The bars show GIFT-Eval’s short test. <a href="protocols_atlas.json" download>Download all settings (JSON) ↓</a></p></details>
<section class="rules" id="other-tasks">
  <div class="rules-head">
    <div><h2>Official split &amp; scoring rules ({len(others)} reference benchmarks)</h2>
    <p>Pinned upstream rules for classification, activity recognition, wrist EMG, anomaly detection, and decomposition benchmarks.</p></div>
    <form class="finder js-only" id="rule-search-form" role="search">
      <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="10.5" cy="10.5" r="7"/><path d="m16 16 5 5"/></svg>
      <input type="search" id="rule-find" aria-label="Filter reference protocols" placeholder="Filter rules (e.g. PTB-XL, EMG, UCR, TSB-AD)…" maxlength="80" autocomplete="off">
    </form>
  </div>
  {rules}
</section>
</section>"""


def render(records, by, shell, data, data_catalog):
    pairs = [r for r in records if r['left'] != r['right']]
    others = {r['id']: r for r in records if r['left'] == r['right']}
    if any((r['left'], r['right']) != ('fev', 'gift-eval') for r in pairs):
        raise ValueError('The Atlas compares FEV-Bench with GIFT-Eval only')
    if set(others) - set(PROTOCOL_OWNER):
        raise ValueError('Give every reference protocol an owner benchmark')
    benchmarks = sorted([r for r in by.values() if r['type'] == 'benchmark'],
                        key=lambda r: (r['release_date'], r['name']), reverse=True)
    total_tests = sum(len(b['tests']) for b in data['boards'])
    header = f"""<div class="eyebrow">Evaluation &amp; benchmarks</div>
<h1>Benchmark <em>Atlas</em></h1>
<p class="lead">Choose what you want to do: pick and compare benchmarks for your task, inspect archived forecasting leaderboards, or verify whether two benchmark protocols are comparable.</p>
<div class="atlas-modes js-only" role="tablist" aria-label="Benchmark Atlas workspaces">
  <button type="button" role="tab" id="tab-explore" data-view="explore" aria-selected="true" aria-controls="view-explore">
    <strong>1. Find &amp; Compare Benchmarks</strong>
    <span>Pick the right benchmark for your task or domain and compare candidates side by side.</span>
    <small>{len(benchmarks)} benchmarks · 7 tasks · 5 domains</small>
  </button>
  <button type="button" role="tab" id="tab-scores" data-view="scores" aria-selected="false" aria-controls="view-scores">
    <strong>2. Model Leaderboards</strong>
    <span>See which forecasting models perform best on archived tests, or compare them in a matrix.</span>
    <small>{total_tests} tests · FEV-Bench &amp; TIME</small>
  </button>
  <button type="button" role="tab" id="tab-protocols" data-view="protocols" aria-selected="false" aria-controls="view-protocols">
    <strong>3. Compare Protocols</strong>
    <span>Check whether two benchmarks can be compared directly and inspect official split rules.</span>
    <small>{len(pairs)} FEV vs GIFT pairs · {len(others)} reference rules</small>
  </button>
</div>"""
    body = (header
            + explore_panel(benchmarks, by, data_catalog, others, data)
            + scores_panel(data)
            + protocols_panel(pairs, others, by)
            + '<output id="notice" class="toast"></output>')
    return shell('Benchmark Atlas', body, ['atlas_scores', 'atlas'])
