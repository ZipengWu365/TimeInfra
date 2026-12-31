"""Leakage & Contamination Guide: benchmark training overlaps, anti-leakage playbook, and reference scripts."""
from collections import Counter
from datetime import date
from html import escape as e

import atlas_scores


PLAYBOOK = [
    {
        'id': 'bike',
        'group': 'features',
        'group_label': 'Target & feature leakage',
        'title': 'Target components & derived covariates',
        'where': [('Bike Sharing', 'applications.html#traffic-mobility'), ('Traffic & Mobility', 'applications.html#traffic')],
        'why': 'Some public datasets include columns that sum directly to the prediction target or are recorded at the same timestamp as the label.',
        'avoid': 'Feeding same-hour casual and registered rental counts into a model predicting total hourly bike rentals (cnt = casual + registered).',
        'do': 'Drop all contemporaneous target components before training. Only keep lagged values that were already published prior to the forecast origin.',
        'snippet': 'cols = [c for c in df.columns if c not in ("casual", "registered")]  # keep past lags only',
    },
    {
        'id': 'energy',
        'group': 'temporal',
        'group_label': 'Temporal lookahead',
        'title': 'Future observed covariates & market gate closure',
        'where': [('Energy & Power', 'applications.html#energy'), ('EPFtoolbox', 'atlas.html#fev-gift')],
        'why': 'Using realised future weather, demand, or prices as "known future inputs" leaks information that did not exist when a forecast or market bid had to be submitted.',
        'avoid': 'Passing actual next-day measured temperature or wind speed into a day-ahead electricity price or load forecast.',
        'do': 'Restrict known future inputs strictly to deterministic calendar fields or historical weather forecasts archived before market gate closure. Preserve 23- and 25-hour daylight-saving days.',
        'snippet': 'assert covariates["issued_at"].max() <= forecast_origin  # never use realised post-origin weather',
    },
    {
        'id': 'signal',
        'group': 'temporal',
        'group_label': 'Temporal lookahead',
        'title': 'Global smoothing, STL decomposition & full-series scaling',
        'where': [('Exploratory Analysis', 'tasks.html#exploratory-analysis'), ('Forecasting', 'tasks.html#forecasting')],
        'why': 'Centred moving averages, standard STL/SSA decompositions, and full-series scalers read points on both sides of each timestamp, smuggling future trends and peaks back into the training window.',
        'avoid': 'Running STL, z-score normalisation, missing-value imputation, or quantile binning once over the entire series before creating train/test splits.',
        'do': 'Keep global STL/SSA strictly for offline exploratory analysis. For forecasting, refit scalers and filters inside each training prefix or use strictly causal filters; test invariance by perturbing future values.',
        'snippet': 'scaler.fit(series[:cutoff])  # refit at every rolling origin; changing series[cutoff:] must not alter inputs',
    },
    {
        'id': 'har',
        'group': 'groups',
        'group_label': 'Group & window splits',
        'title': 'Overlapping sliding windows & volunteer leakage',
        'where': [('UCI HAR', 'atlas.html#human-activity-recognition-using-smartphones'), ('Wearables & HAR', 'applications.html#wearables')],
        'why': 'Activity datasets segment continuous streams into overlapping windows (50% overlap in UCI HAR). A random window split places near-duplicate neighbouring frames from the same person in both train and test.',
        'avoid': 'Calling train_test_split on windowed arrays, or mixing personalised fine-tuning results with unseen-user generalisation.',
        'do': 'Split by participant_id before cutting windows. Verify zero shared subjects across splits, and report cross-user scores separately from personalised fine-tuning (e.g. emg2qwerty, emg2pose).',
        'snippet': 'assert set(train_ids).isdisjoint(test_ids)  # split by subject BEFORE creating overlapping windows',
    },
    {
        'id': 'patient',
        'group': 'groups',
        'group_label': 'Group & window splits',
        'title': 'Patient-level splits, multi-night PSG & clinical missingness',
        'where': [('PTB-XL', 'atlas.html#ptb-xl'), ('Healthcare & Brain', 'applications.html#healthcare')],
        'why': 'A single patient contributes multiple hospital visits, ECG recordings, fMRI scans, or sleep nights. Splitting by record lets a model memorise patient identity instead of clinical pathology.',
        'avoid': 'Randomly splitting recordings across folds, or forward-filling irregular ICU measurements without preserving observation timestamps and missingness masks.',
        'do': 'Keep every visit, scan, and night from one person on the same side of the split (for PTB-XL, use official patient strat_fold 1–8 train, 9 val, 10 test). Keep missingness masks explicit in ICU cohorts.',
        'snippet': 'train = meta[meta.strat_fold <= 8]; val = meta[meta.strat_fold == 9]; test = meta[meta.strat_fold == 10]',
    },
    {
        'id': 'stream',
        'group': 'temporal',
        'group_label': 'Temporal lookahead',
        'title': 'Walk-forward cutoffs, alert thresholds & survivorship bias',
        'where': [('Finance & Cloud Telemetry', 'applications.html#finance'), ('TSB-AD', 'atlas.html#tsb-ad')],
        'why': 'Tuning anomaly alert thresholds or asset selection on the full timeline overstates real-time detection and trading performance.',
        'avoid': 'Picking an anomaly threshold on the test period, or backtesting only assets that survived to the end of the dataset.',
        'do': 'Evaluate via walk-forward rolling origins or timestamped live submissions. Fix the asset universe, alert threshold, and scaling rules strictly on earlier data before scoring each window.',
        'snippet': 'threshold = np.quantile(val_scores, 0.99)  # freeze threshold before evaluating test stream',
    },
    {
        'id': 'axes',
        'group': 'protocol',
        'group_label': 'Protocol & implementation',
        'title': 'Axis scrambling (NCL vs NLC), road graphs & protocol mismatches',
        'where': [('Classification', 'tasks.html#classification'), ('Traffic & Mobility', 'applications.html#traffic')],
        'why': 'Silent shape bugs and inconsistent benchmark protocols invalidate comparisons even when splits are clean. For example, aeon stores (N, C, L) while tslearn stores (N, L, C).',
        'avoid': 'Calling x.reshape(N, L, C) to move between libraries (which interleaves channels and time), building traffic adjacency graphs on the full dataset, or averaging FEV-Bench and GIFT-Eval scores.',
        'do': 'Transpose axes explicitly with np.swapaxes(x, 1, 2) and assert round-trip equality. Construct road graphs from training splits only, and never merge scores across differing horizons or metrics.',
        'snippet': 'y = np.swapaxes(x, 1, 2); assert np.shares_memory(x, y); np.testing.assert_equal(y.swapaxes(1, 2), x)',
    },
]


def contamination_report(archive, protocols, by):
    """Build verified model-benchmark overlap and protocol mismatch tables from archived metadata."""
    frozen = date.fromisoformat(archive['frozen'])
    when = f'{frozen.day} {frozen:%B %Y}'
    fev = archive['boards']['FEV']
    time_b = archive['boards']['TIME']
    fev_rev = fev['revision']
    time_rev = time_b['revision']
    fev_url = f'https://github.com/autogluon/fev/tree/{fev_rev}/benchmarks/fev_bench'
    time_url = f'https://huggingface.co/datasets/Real-TSF/TIME-Output/tree/{time_rev}/results'

    hub_by_repo = {r['repo'].lower(): r for r in by.values() if r['type'] == 'model' and r.get('repo')}
    overlaps = []
    ds_counts = Counter()
    missing_rows = []
    for m in fev['models']:
        key = m['key']
        url = m.get('url') or ''
        repo = url.replace('https://huggingface.co/', '').lower() if 'huggingface.co/' in url else ''
        rec = hub_by_repo.get(repo)
        label = rec['name'] if rec else atlas_scores.NAMES.get(key, key)
        ov_tasks = [fev['tasks'][i]['source'] for i, v in enumerate(m['values']) if v[1]]
        miss_tasks = [fev['tasks'][i]['source'] for i, v in enumerate(m['values']) if v[0] is None and not v[1]]
        if ov_tasks:
            unique_ds = sorted(set(ov_tasks))
            for ds in unique_ds:
                ds_counts[ds] += 1
            overlaps.append((len(ov_tasks), label, url, rec['id'] if rec else '', unique_ds))
        if miss_tasks:
            missing_rows.append((len(miss_tasks), label, sorted(set(miss_tasks))))
    overlaps.sort(key=lambda item: (-item[0], item[1]))
    missing_rows.sort(key=lambda item: (-item[0], item[1]))

    rows_html = ''
    for n_tasks, label, url, hub_id, unique_ds in overlaps:
        name_html = f'<a href="{e(url)}">{e(label)} ↗</a>' if url else e(label)
        if hub_id:
            name_html += f' <a class="small-link" href="resources.html#type=model&amp;q={e(hub_id)}">Hub →</a>'
        chips = ''.join(f'<code>{e(ds)}</code>' for ds in unique_ds)
        find = ' '.join([label, *unique_ds, 'fev-bench overlap contamination']).lower()
        rows_html += (
            f'<tr data-leak-row data-find="{e(find)}">'
            f'<th scope="row">{name_html}</th>'
            f'<td data-label="Overlapping tasks">{n_tasks} / {len(fev["tasks"])} tasks<br><small>{len(unique_ds)} {"dataset" if len(unique_ds)==1 else "datasets"}</small></td>'
            f'<td data-label="Affected datasets" class="ds-chips">{chips}</td>'
            f'<td data-label="Benchmark handling">Score replaced by Chronos-Bolt in FEV-Bench</td></tr>'
        )

    hot_ds = ''.join(
        f'<button type="button" class="ds-pill" data-leak-filter="{e(ds)}"><code>{e(ds)}</code> <small>{cnt} {"model" if cnt==1 else "models"}</small></button>'
        for ds, cnt in ds_counts.most_common(10)
    )

    non_zs = [m for m in time_b['models'] if m.get('zero') == 'false' or m.get('kind') == 'task-specific']
    non_zs_items = ''.join(
        f'<li><strong>{e(atlas_scores.NAMES.get(m["key"], m["key"]))}</strong> — flagged <code>zero-shot: false</code> in archived TIME results</li>'
        for m in non_zs
    )

    pairs = [r for r in protocols if r['left'] == 'fev' and r['right'] == 'gift-eval']
    matching = sum(len({f['value'] for f in r['fields']['Horizon']}) == 1 for r in pairs)

    synth_note = ''
    if 'chronos-3-base' in by and 'chronos-3-synth-base' in by:
        synth_note = (
            '<div class="well-sub"><h3>Synthetic-only pretraining as a contamination control</h3>'
            '<p>Comparing a model trained on real and synthetic corpora against a same-size checkpoint trained strictly on synthetic data helps separate memorisation from generalisation. '
            '<a href="resources.html#type=model&amp;q=Chronos-3&amp;compare=chronos-3-base,chronos-3-synth-base">Compare Chronos-3 Base vs. Chronos-3-Synth Base →</a></p></div>'
        )

    missing_summary = ', '.join(f'{label} ({n} missing)' for n, label, _ in missing_rows)

    return f"""<section class="guide-section" id="contamination" aria-labelledby="contamination-heading">
  <h2 id="contamination-heading">Benchmark Contamination &amp; Dataset Overlap Report</h2>
  <p class="section-lead">Zero-shot forecasting leaderboards only measure generalisation when evaluation series were excluded from pretraining. The tables below are compiled directly from archived benchmark metadata (snapshot {e(when)}: <a href="{e(fev_url)}">FEV-Bench ↗</a> and <a href="{e(time_url)}">TIME ↗</a>).</p>
  <div class="leak-controls js-only">
    <form class="finder" id="leak-search-form" role="search">
      <svg viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="10.5" cy="10.5" r="7"/><path d="m16 16 5 5"/></svg>
      <input type="search" id="leak-query" aria-label="Filter contamination report by model or dataset" placeholder="Filter by model or dataset (e.g. Moirai, ETT, kdd_cup_2022, TimesFM)…" maxlength="80" autocomplete="off">
    </form>
    <button type="button" class="text-btn" id="leak-reset" hidden>Show all</button>
    <span id="leak-status" role="status">{len(overlaps)} models with flagged FEV-Bench training overlaps across {len(ds_counts)} datasets</span>
  </div>
  <div class="hot-datasets js-only" aria-label="Most frequently overlapping datasets">
    <span class="scope-label">Most frequently overlapping datasets</span>
    <div class="ds-pill-row">{hot_ds}</div>
  </div>
  <div class="scroll-table leak-table-wrap">
    <table aria-label="Models with training data overlap on FEV-Bench">
      <thead><tr><th scope="col">Model</th><th scope="col">Overlapping tasks</th><th scope="col">Affected datasets</th><th scope="col">Benchmark handling</th></tr></thead>
      <tbody id="leak-tbody">{rows_html}</tbody>
    </table>
  </div>
  <p class="empty-track" id="leak-empty" hidden>No flagged FEV-Bench overlap matches this filter. Clear the filter or check the cross-benchmark protocol notes below.</p>
  <div class="contamination-notes">
    <div class="well-sub">
      <h3>Non-zero-shot entries on TIME ({len(non_zs)} models)</h3>
      <p>The archived <a href="{e(time_url)}">TIME results ↗</a> mark these submissions as not strictly zero-shot; avoid comparing them directly against zero-shot foundation models without noting task exposure:</p>
      <ul>{non_zs_items}</ul>
    </div>
    <div class="well-sub">
      <h3>Cross-benchmark dataset overlap · FEV-Bench vs. GIFT-Eval</h3>
      <p>FEV-Bench and GIFT-Eval share <strong>{len(pairs)} dataset versions</strong> (including ETT, Jena Weather, Loop Seattle, Solar, Hospital, and SZ-Taxi), yet only <strong>{matching} of {len(pairs)}</strong> predicts the same number of steps — and they use different error metrics and rolling-window rules. Never copy published scores across the two leaderboards. <a href="atlas.html#fev-gift">Inspect all {len(pairs)} pairs in Benchmark Atlas →</a></p>
    </div>
    {synth_note}
  </div>
</section>""", missing_summary


def playbook_section():
    chips = [
        ('<button type="button" data-pitfall="" aria-pressed="true">All pitfalls</button>'),
        ('<button type="button" data-pitfall="temporal" aria-pressed="false">Temporal lookahead</button>'),
        ('<button type="button" data-pitfall="features" aria-pressed="false">Target &amp; features</button>'),
        ('<button type="button" data-pitfall="groups" aria-pressed="false">Group &amp; window splits</button>'),
        ('<button type="button" data-pitfall="protocol" aria-pressed="false">Protocol &amp; axes</button>'),
    ]
    cards = ''
    for item in PLAYBOOK:
        refs = ' · '.join(f'<a href="{e(url)}">{e(label)} →</a>' for label, url in item['where'])
        cards += f"""<article class="pitfall-card" id="{e(item['id'])}" data-pitfall-group="{e(item['group'])}">
  <div class="pitfall-meta"><span class="pitfall-tag">{e(item['group_label'])}</span><span class="pitfall-refs">{refs}</span></div>
  <h3>{e(item['title'])}</h3>
  <p class="pitfall-why">{e(item['why'])}</p>
  <div class="pitfall-compare">
    <div class="pitfall-bad"><b>Avoid (leaks)</b><p>{e(item['avoid'])}</p></div>
    <div class="pitfall-good"><b>Do instead</b><p>{e(item['do'])}</p></div>
  </div>
  <pre><code>{e(item['snippet'])}</code></pre>
</article>"""
    return f"""<div class="field-divider"><span>Practical anti-leakage techniques</span></div>
<section class="guide-section" id="playbook" aria-labelledby="playbook-heading">
  <h2 id="playbook-heading">Anti-Leakage Playbook for Time Series</h2>
  <p class="section-lead">Common leakage modes that inflate offline scores across forecasting, classification, healthcare, wearables, and streaming benchmarks — with concrete leak-free patterns to use instead.</p>
  <div class="scope-chips js-only" role="group" aria-label="Filter pitfalls by category">{''.join(chips)}</div>
  <div class="pitfall-grid">{cards}</div>
</section>"""


def pages(by, config, read, shell, js, link, archive, protocols):
    contents = {'requirements.txt': read('recipes/requirements.txt')}
    cards = ''
    for r in config['recipes']:
        script = r['script']
        contents[script] = read('recipes/' + script)
        sources = ' · '.join(link(by[i]['url'], by[i]['name'] + ' ↗') for i in r['resource_ids'])
        archive_link = link(r['url'], 'Official data archive ↗') if r['url'] else 'Generated locally'
        cmd = 'python ' + script + (' ' + r['id'] + '.zip' if r['url'] else '')
        cards += f"""<article id="guide-{r['id']}" class="well recipe-card">
        <div class="eyebrow">{e(r['status'])} · Python 3.11</div>
        <h3>{e(r['title'])}</h3><p class="recipe-sub">{e(r['baseline'])}</p><p>{e(r['steps'])}</p>
        <p class="tip"><b>Leakage counterexample</b> {e(r['negative'])}</p><p>{sources}</p>
        <div class="buttons"><a href="#{r['id']}">Related leakage rule ↑</a>{archive_link}
        <a href="recipes/{script}" download>Python ↓</a><a href="recipes/requirements.txt" download>Version lock ↓</a></div>
        <pre>python -m pip install -r requirements.txt\n{cmd}\n{e(js(r['output']))}</pre>
        <details><summary>View reference code</summary><pre>{e(contents[script])}</pre></details></article>"""
    for r in by.values():
        if 'runner' in r:
            name = 'open_runners/' + r['runner']
            contents[name] = read('recipes/' + name)

    contamination_html, missing_summary = contamination_report(archive, protocols, by)
    missing_note = (
        f'In the archived FEV-Bench results, missing tasks occur for {e(missing_summary)} — each missing task is substituted with the baseline score (1.0).'
        if missing_summary else ''
    )

    markup = f"""<div class="eyebrow">Evaluation integrity &amp; methodology</div>
    <h1>Leakage &amp; <em>Contamination</em> Guide</h1>
    <p class="lead">Check which models overlap with public forecasting benchmarks, review practical anti-leakage patterns for time series splits and preprocessing, and inspect runnable leak-free reference code.</p>
    <div class="links-row guide-jump">
      <a href="#contamination">Contamination report ↓</a>
      <a href="#playbook">Anti-leakage playbook ↓</a>
      <a href="#pypots">PyPOTS 2.0 and 2.1 ↓</a>
      <a href="#missing-scores">Missing-score bias ↓</a>
      <a href="#recipes">Reference scripts ↓</a>
    </div>
    {contamination_html}
    {playbook_section()}
    <section class="guide-section" id="pypots" aria-labelledby="pypots-heading">
      <h2 id="pypots-heading">Do I need to rerun my PyPOTS benchmark?</h2>
      <p class="section-lead">If you used <code>pypots-cli benchmark</code> in PyPOTS 2.0 or 2.1, rerun it with 2.2 or later before reporting your scores.</p>
      <div class="contamination-notes">
        <div class="well-sub">
          <h3>Filling in missing values</h3>
          <p>Without an <code>indicating_mask</code>, the tool counted values you never hid. In the maintainers’ example, 10% of values were hidden. The tool reported a mean absolute error of <b>0.04</b>. Scoring only the hidden values gave <b>0.37</b>.</p>
        </div>
        <div class="well-sub">
          <h3>Three or more classes</h3>
          <p>Suppose you asked a model to tell walking, sitting and running apart. The old tool could score those predictions incorrectly. Recalculate the scores on the same test split.</p>
        </div>
        <div class="well-sub">
          <h3>When to retrain CSDI</h3>
          <p>Did you train CSDI to fill gaps in HDF5 data with <code>target_strategy</code> set to <code>hist</code> or <code>mix</code>? The model could see values that <code>for_pattern_mask</code> should have hidden. Retrain with PyPOTS 2.2 or later.</p>
        </div>
      </div>
      <div class="links-row">
        <a href="https://github.com/WenjieDu/PyPOTS/releases/tag/v2.2">PyPOTS 2.2 release notes ↗</a>
        <a href="https://pypi.org/project/pypots/2.2/">PyPOTS 2.2 on PyPI ↗</a>
      </div>
    </section>
    <section class="guide-section" id="missing-scores" aria-labelledby="missing-heading">
      <div class="well">
        <div class="eyebrow">Scoring bias · worked example</div>
        <h2 id="missing-heading">How missing benchmark results distort rankings</h2>
        <p>{missing_note} Suppose Models A and B are scored on two tasks. A achieves a relative error of 0.5 on task 1 and has no result on task 2. B achieves 0.6 on both. Using skill = 1 − geometric mean of relative errors (higher is better), filling the missing task reverses the ranking:</p>
        <div class="scroll-table missing-table"><table>
          <thead><tr><th>Aggregation rule</th><th>Model A</th><th>Model B</th><th>Coverage</th></tr></thead>
          <tbody>
            <tr><td>Shared task only</td><td>50.00%</td><td>40.00%</td><td>1 / 2 tasks</td></tr>
            <tr><td>Fill missing task with baseline (1.0)</td><td>29.29%</td><td>40.00%</td><td>2 / 2 tasks · 1 filled</td></tr>
          </tbody>
        </table></div>
        <p class="fine">Always report expected task count, observed coverage, and how missing runs were handled instead of silently averaging partial subsets.</p>
      </div>
    </section>
    <div class="field-divider"><span>Runnable leak-free baselines</span></div>
    <section class="guide-section" id="recipes" aria-labelledby="recipes-heading">
      <h2 id="recipes-heading">Leak-Free Reference Scripts</h2>
      <p class="section-lead">Three minimal, CPU-tested Python baselines demonstrating subject splits, rolling forecast origins, and causal prefix filtering alongside explicit leakage counterexamples.</p>
      {cards}
    </section>"""

    files = {'recipes/' + name: text for name, text in contents.items()}
    files['lab.html'] = shell('Leakage & Contamination Guide', markup, ['lab'])
    return files
