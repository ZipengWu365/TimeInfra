"""Per-test scores for the Atlas model picker, taken from archived FEV-Bench and TIME results.

Each score is a model's error divided by the seasonal naive error on the same test. FEV-Bench and TIME use
different error measures, so nothing here combines the two.
"""
import json
import math
import re

SCALE = 1000  # Ratios travel as whole thousandths of their natural logarithm.
MIN_SOURCES = 3
NEAR_TOP = 8  # families
BOARDS = (
    ('FEV', 'FEV-Bench', 'scaled quantile loss (SQL)',
     'https://github.com/autogluon/fev/tree/{}/benchmarks/fev_bench'),
    ('TIME', 'TIME', 'normalised CRPS, estimated from quantiles',
     'https://huggingface.co/datasets/Real-TSF/TIME-Output/tree/{}/results'),
)
FIELDS = [('energy', 'Energy'), ('mobility', 'Transport'), ('retail', 'Retail and sales'),
          ('health', 'Health'), ('climate', 'Weather and environment'), ('systems', 'Machines and IT'),
          ('other', 'Economy and other')]
RATES = [('minutes', 'Every few minutes'), ('hourly', 'Hourly'), ('daily', 'Daily'), ('weekly', 'Weekly'),
         ('monthly', 'Monthly or slower')]
AHEAD = [('short', 'Up to 24 steps'), ('medium', '25 to 96 steps'), ('long', 'More than 96 steps')]

# The archive files these query logs from Amazon Redshift, a cloud database, under energy.
FIELD_FIXES = {'redset': 'systems'}
# Cadences that neither the test name nor the season length gives away.
CADENCES = {'ecdc_ili': 'W', 'hermes': 'W', 'walmart': 'W', 'fred_md': 'M', 'fred_qd': 'Q',
            'world_co2_emissions': 'Y', 'world_life_expectancy': 'Y', 'world_tourism': 'Y'}
SEASONS = {1440: '1T', 288: '5T', 144: '10T', 96: '15T', 72: '20T', 48: '30T', 24: 'H', 12: 'M', 7: 'D', 4: 'Q'}
WORDS = {'H': 'hourly', 'D': 'daily', 'B': 'every working day', 'W': 'weekly', 'M': 'monthly', 'Q': 'quarterly', 'Y': 'yearly'}

NAMES = {
    'autoarima': 'AutoARIMA', 'autoets': 'AutoETS', 'autotheta': 'AutoTheta', 'catboost': 'CatBoost', 'lightgbm': 'LightGBM',
    'deepar': 'DeepAR', 'patchtst': 'PatchTST', 'tft': 'Temporal Fusion Transformer', 'drift': 'Drift', 'naive': 'Last value',
    'stat_ensemble': 'Statistical ensemble', 'citras-fm': 'Citras-FM', 'dwabi': 'DWABI', 'iamtime': 'iAmTime Base',
    'lingjiang2_api': 'LingJiang 2', 'pathfm-125m': 'PathFM 125M', 'pathfm-300m': 'PathFM 300M', 'tabpfn-ts': 'TabPFN-TS · TabPFN 2',
    'tabpfn-ts-3': 'TabPFN-TS · TabPFN 3', 'tafsut-fev': 'Tafsut-FEV', 'timeh2o-v1': 'TimeH2O v1', 'timeh2o-v1-tiny': 'TimeH2O v1 Tiny',
    'ci-proto': 'CI-Proto', 'litespecformer': 'LiteSpecFormer 36M', 'visiontspp_base': 'VisionTS++ Base', 't0_beta': 't0-beta',
    't0_gamma': 't0-gamma', 'tsfm-1-4m': 'TSFM-1 4M', 'tsfm-1-10m': 'TSFM-1 10M', 'tsfm-1-28m': 'TSFM-1 28M',
    'tsfm-1-120m': 'TSFM-1 120M', 'tsfm-1-224m': 'TSFM-1 224M',
}
LICENCES = {'apache-2.0': 'Apache 2.0', 'mit': 'MIT', 'cc-by-nc-4.0': 'Non-commercial', 'nx-ai-community-license': 'NX-AI licence',
            'timesfm-non-commercial-license-v1.0': 'Non-commercial', 'other': 'Own licence'}


def slug(key):
    return re.sub(r'[^a-z0-9]', '', re.sub(r'_api$', '', key.lower()))


def cadence(task):
    info = task['info']
    if info.get('freq'):
        return info['freq']
    hit = re.search(r'_(\d*)([TDHWMQY])(?=/|$)', task['id'])
    if hit:
        return (hit[1] if hit[2] == 'T' else '')+hit[2]
    if task['source'] in CADENCES:
        return CADENCES[task['source']]
    return SEASONS[int(info['seasonality'])]


def describe(task):
    rate = cadence(task)
    steps = int(task['info']['horizon'])
    if rate.endswith('T'):
        group, words = 'minutes', 'every minute' if rate == '1T' else f'every {rate[:-1]} minutes'
    else:
        words = WORDS[rate]
        group = {'H': 'hourly', 'D': 'daily', 'B': 'daily', 'W': 'weekly'}.get(rate, 'monthly')
    return [task['id'], task['source'], FIELD_FIXES.get(task['source'], task['domain']), group,
            'short' if steps <= 24 else 'medium' if steps <= 96 else 'long', steps, words]


def ratios(board, key):
    """Log error ratio for every model and test, by the benchmark's own rules."""
    rows = {m['key']: m['values'] for m in board['models']}
    base = [v[0] for v in rows['seasonal_naive']]
    out = {}
    for name, values in rows.items():
        logs, replaced, missing = [], [], []
        for i, (raw, second) in enumerate(values):
            if key == 'FEV':
                if second:  # trained on this data, so FEV-Bench uses the Chronos-Bolt score
                    raw = rows['chronos-bolt'][i][0]
                    replaced.append(i)
                if raw is None:
                    missing.append(i)
                ratio = 1 if raw is None else min(100, max(.01, raw/base[i]))
            else:
                ratio = raw/base[i]
            logs.append(round(math.log(ratio)*SCALE))
        out[name] = logs, replaced, missing
    return out


def build(archive, by, pages):
    """pages: size and licence of models that the Hub doesn't list, read from their public model pages."""
    hub, extra = {}, {k.lower(): v for k, v in pages['models'].items()}
    for r in by.values():
        if r['type'] == 'model' and r.get('repo'):
            hub.setdefault(r['repo'].lower(), r)
    models, index, boards = [], {}, []
    for key, name, metric, link in BOARDS:
        board = archive['boards'][key]
        rows = []
        for m, (label, (logs, replaced, missing)) in zip(board['models'], ratios(board, key).items()):
            if label == 'seasonal_naive':
                continue
            url = m['url'] or ''
            repo = url.replace('https://huggingface.co/', '').lower() if 'huggingface.co/' in url else ''
            known = index.get(repo) if repo else None
            if known is None:
                known = index.get(slug(label))
                # The same short name can point at two different checkpoints.
                if known is not None and repo and models[known]['repo'] and models[known]['repo'] != repo:
                    known = None
            if known is None:
                r, page = hub.get(repo), extra.get(repo, {})
                known = len(models)
                models.append({'name': r['name'] if r else NAMES.get(label, label), 'repo': repo, 'url': url,
                               'hub': r['name'] if r else '', 'org': r.get('org', '') if r else '',
                               'licence': LICENCES.get(r['license'], r['license']) if r else page.get('licence', ''),
                               'size': r.get('reported', '') if r else page.get('size', ''), 'open': bool(repo or 'github' in url or 'nixtla' in url) and page.get('weights', True)})
                index.setdefault(slug(label), known)
            if repo:
                index[repo] = known
            row = models[known]
            if key == 'TIME' and not row['hub'] and label not in NAMES and row['name'] not in NAMES.values():
                row['name'] = label  # TIME keeps the capitals that FEV-Bench drops
            if m['kind'] == 'closed-api':
                row['open'] = False
            tag = {'statistical': 'Classic method', 'task-specific': 'Trained on each dataset', 'system': 'Combined system'}.get(
                m['kind'], 'Not zero-shot' if m['zero'] == 'false' else '')
            rows.append({'m': known, 'r': logs, **({'t': tag} if tag else {}), **({'o': replaced} if replaced else {}), **({'x': missing} if missing else {})})
        if len({r['m'] for r in rows}) != len(rows):
            raise ValueError('Two submissions share one model in '+key)
        boards.append({'id': key, 'name': name, 'metric': metric, 'url': link.format(board['revision']),
                       'tests': [describe(t) for t in board['tasks']], 'models': rows})
    for m in models:
        m['family'] = re.split(r'[\s-]', re.sub(r'^Granite ', '', m['name']))[0].lower()
        del m['repo']
        m['open'] = int(m['open'])
    return {'date': archive['frozen'], 'min': MIN_SOURCES, 'near': NEAR_TOP, 'models': models, 'boards': boards}


def rank(data, board, tests, usable=True):
    """Models from lowest to highest average error on the chosen tests."""
    rows = [(sum(r['r'][i] for i in tests)/len(tests), r['m']) for r in board['models']
            if not usable or data['models'][r['m']]['open']]
    return sorted(rows)


def saving(value):
    """Percent less error than seasonal naive."""
    return 100*(1-math.exp(value/SCALE))


def places(data, rows):
    """How many other families come before each model."""
    seen, out = [], {}
    for _, m in rows:
        family = data['models'][m]['family']
        out[m] = len(seen)-(family in seen)
        if family not in seen:
            seen.append(family)
    return out


def picks(data, ranked):
    """Up to three models, one per family, that sit in the top families of every ranked benchmark."""
    if not ranked:
        return []
    place = [places(data, rows) for rows in ranked]
    shared = [m for _, m in ranked[0] if all(p.get(m, NEAR_TOP) < NEAR_TOP for p in place)]
    if len(ranked) > 1:
        shared.sort(key=lambda m: (max(p[m] for p in place), sum(p[m] for p in place)))
    out, seen = [], set()
    for m in shared:
        if data['models'][m]['family'] not in seen:
            seen.add(data['models'][m]['family'])
            out.append(m)
    return out[:3]
