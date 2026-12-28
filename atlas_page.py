"""Benchmark Atlas: choose what your data looks like, see which models did best on similar public tests."""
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
GROUPS = [
    ('Classification and activity', ('ucr-classification-archive', 'time-series-archive', 'multiverse',
                                     'human-activity-recognition-using-smartphones', 'wristharbench', 'ptb-xl')),
    ('Wrist EMG', ('meta-gestures', 'meta-handwriting', 'meta-wrist', 'emg2pose', 'emg2qwerty')),
    ('Anomaly detection and decomposition', ('tsb-ad', 'tsdecompose-benchmark')),
]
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
    minutes = steps*unit
    if minutes % 1440 == 0:
        return count(minutes//1440, 'day')
    return count(minutes/60, 'hour')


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
        ratio = longest/shared
        gap = (f'{winner} looks {ratio:g}× as far' if ratio >= 2
               else f'{winner} looks {ahead(longest-shared, cadence, all(known))} further')
        tone = ''
        answer = 'No. They ask for different forecast lengths and score them differently.'
    metrics = [METRICS[f['value']] for f in fields['Metric']]
    windows = [f['value'] for f in fields['Windows']]
    if windows[1] != 'Length dependent, up to 20':
        raise ValueError('Reword the GIFT-Eval windows for '+r['id'])
    # Show the length in time only where the cadence is confirmed.
    full = [f'{span} ({count(n, "step")})' if span != count(n, 'step') else span for n, span in zip(steps, spans)]
    also = ''
    if r['name'] in LONGER:
        if steps[0] in (steps[1]*10, steps[1]*15):
            raise ValueError('A longer GIFT-Eval task matches '+r['id'])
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
<h3>How to compare two models fairly</h3>{steps_list(r['action'])}<p>{anchor('lab.html#bike', 'Check your own design →')}</p></div>
<div><h3>Settings and sources</h3><table><thead><tr><th>Setting</th><th>FEV-Bench</th><th>GIFT-Eval · short</th></tr></thead><tbody>{rows}</tbody></table>
<p class="fine">{'Not confirmed for either: '+', '.join(unknown)+'. ' if unknown else ''}{more}</p>{paper(r)}</div></div></details>"""


def reference(r, group, by):
    key = r['id']
    if r.get('application_path'):
        action = anchor('applications.html#'+r['application_path'], 'All wrist EMG tests →')
    else:
        action = anchor('lab.html#'+GOALS.get(key, 'recipes'), 'Check your own design →')
    facts = ''
    for label, values in r['fields'].items():
        facts += f'<dt>{e(label)}</dt>' + ''.join(f'<dd>{e(f["value"])}{source(f)}</dd>' for f in values)
    star = ('<span class="affiliation" title="Affiliated with TimeInfra"><span aria-hidden="true">★</span> Affiliated</span>'
            if by[r['left']]['affiliated'] else '')
    heading = 'Example' if key == 'meta-gestures' else 'Before you compare'
    find = ' '.join([r['name'], key, key.replace('-', ' '), group, *by[r['left']].get('aliases', [])])
    return f"""<details class="protocol rule" id="{key}" data-find="{e(find.lower())}">
<summary><span class="who"><strong>{e(r['name'])}</strong>{star}</span><span class="gist">{e(RULES.get(key, r['verdict']))}</span></summary>
<div class="detail"><div><h3>Test settings</h3><dl>{facts}</dl></div>
<div><h3>{heading}</h3><p>{e(r['action'])}</p><p>{action}</p>{paper(r)}</div></div></details>"""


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
        out += anchor('resources.html#type=model&q='+quote(m['hub']), 'Model details →')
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
        other, tested = ranked[1-i]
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
    sources = ' and '.join(anchor(b['url'], b['name']+' ↗') for b in data['boards'])
    methods = ''.join(f'<li>{e(b["name"])} measures error with {e(b["metric"])}.</li>' for b in data['boards'])
    return f"""<h1>Benchmark <em>Atlas</em></h1>
<p class="lead">Which forecasting model should you try on your data? Say what your data looks like and see which models did best on similar public tests.</p>
<form class="picker js-only" id="picker">{choice('data', 'What is your data about?', atlas_scores.FIELDS, data, 2)}
{choice('every', 'How often is it recorded?', atlas_scores.RATES, data, 3)}
{choice('ahead', 'How far ahead do you need to predict?', atlas_scores.AHEAD, data, 4)}
<div class="picker-foot"><label><input type="checkbox" name="open" checked> Only models with public weights or code</label><button type="reset">Start over</button></div></form>
<section class="answer-box" aria-live="polite"><h2 id="answer">Start with these</h2><p id="why">They rank near the top on both benchmarks, across all {total} tests. Less error means less than repeating the last season, a simple baseline.</p><div class="picks" id="picks">{cards}</div><p class="absent" id="absent">{e(absent(data, ranked))}</p></section>
<div class="boards" id="boards">{boards}</div>
<details class="method"><summary>How these results are worked out</summary><ul>
<li>Every test compares a model with seasonal naive, a baseline that repeats the last season. “40% less error” means the model’s error was 40% lower than that baseline’s.</li>
<li>The percentage is a geometric average, and each test counts once. A dataset with many tests counts more.</li>
{methods}<li>The two error measures differ, so don’t average the two lists or compare a percentage in one with a percentage in the other.</li>
<li>If a model was trained on a test’s data, FEV-Bench swaps in the score of Chronos-Bolt. If a result is missing, it counts as equal to the baseline.</li>
<li>“Too close to call” means the lead over that model could disappear with a slightly different set of datasets. We check by resampling the datasets 400 times.</li>
<li>We suggest a model when it is among the best {atlas_scores.NEAR_TOP} model families on every benchmark that has at least {atlas_scores.MIN_SOURCES} datasets like yours. We show one model per family.</li>
<li>Results archived on {when} from {sources}. Later results are not included.</li></ul></details>
<p class="next">Public tests only narrow the choice. Try two or three models on your own history before you decide. {anchor('lab.html#bike', 'Set up a fair test →')}</p>"""


def render(records, by, shell, data):
    pairs = [r for r in records if r['left'] != r['right']]
    others = {r['id']: r for r in records if r['left'] == r['right']}
    if any((r['left'], r['right']) != ('fev', 'gift-eval') for r in pairs):
        raise ValueError('The Atlas compares FEV-Bench with GIFT-Eval only')
    if set(others) - {key for _, keys in GROUPS for key in keys}:
        raise ValueError('Give every reference protocol a group')
    matching = sum(len({f['value'] for f in r['fields']['Horizon']}) == 1 for r in pairs)
    rows = ''.join(html for _, html in sorted(pair(r) for r in pairs))
    rules = ''
    for heading, keys in GROUPS:
        items = ''.join(reference(others[k], heading, by) for k in keys if k in others)
        if items:
            rules += f'<section class="group"><h3>{heading}</h3>{items}</section>'
    return shell('Benchmark Atlas', picker(data)+f"""
<section class="rules" id="other-tasks"><h2>Not forecasting?</h2><p>We don’t have results for each test here yet, so we can’t rank models. These are the settings to check before you compare results.</p>{rules}</section>
<details class="settings" id="fev-gift"><summary><span><strong>Comparing a FEV-Bench score with a GIFT-Eval score?</strong><small>They share {len(pairs)} dataset versions, but only {matching} predicts the same number of steps. Look yours up.</small></span></summary>
<form class="lookup js-only" role="search"><label for="find">Dataset</label><div class="finder"><input type="search" id="find" placeholder="ETTh1, Jena Weather, hourly…" maxlength="80" autocomplete="off"></div>
<div class="table-copy"><span>Copy as a table</span><button type="button" data-table="md">Markdown</button><button type="button" data-table="tex">LaTeX</button></div></form>
<p class="found" id="found" role="status"></p>
<div class="key" aria-hidden="true"><span>Both predict this</span><span class="extra">Only one does</span></div>{rows}
<p class="fine">The bars show GIFT-Eval’s short test. <a href="protocols_atlas.json" download>Download all settings (JSON) ↓</a></p></details><output id="notice" class="toast"></output>""", ['atlas_scores', 'atlas'])
