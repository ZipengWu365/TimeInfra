# Maintaining TimeInfra

Run commands from the repository root. Start with the [local build and checks](../README.md#build-and-preview). The site builds offline. The separate Weekly and model discovery commands below contact external services.

## Find the source for a page

| Page | Main inputs | What to check |
| --- | --- | --- |
| Home | `home.template.html`, `art.py`, `data/opening_chart.json` | Drag the forecast boundary across the hourly counts. Check the date labels and source credit. |
| Tasks, applications and resources | `portal.py`, `timeline.py`, `data/catalog_v3.json`, `assets/` | Open a task, follow a dataset link and compare two model versions. Check sorting in both directions. |
| Benchmark Atlas at `/atlas.html` | `atlas_page.py`, `atlas_scores.py`, `data/atlas_boards.json`, `data/atlas_models.json`, `data/protocols_atlas.json`, `data/catalog_v3.json` | Filter benchmarks by task, application, or keyword, check protocol citations, and verify the archived forecasting leaderboards. |
| Leakage & Contamination Guide at `/lab.html` | `lab.py`, `data/atlas_boards.json`, `data/protocols_atlas.json`, `data/blueprints_recipes.json`, `recipes/` | Filter model–benchmark overlap rows, filter anti-leakage pitfalls, and inspect runnable reference scripts. |
| Weekly and Atom feed | `issues.json`, `weekly.template.html`, `community.py` | Follow each new feed entry to its section on the page. |
| NeuroTime at `/neurotime/` | `projects/neurotime/index.html` | Check the English and Chinese text, the return link and the original `index.html#neurotime` anchor. |
| Industry Quant Live at `/industry/` | `portal/static/industry/index.html` | Review the schedule and download a practice template. The preview accepts no submissions. |

The home page uses 192 hourly rental counts for Washington, D.C., from 3 to 10 December 2012. They come from H. Fanaee-T’s [Bike Sharing dataset at UCI](https://doi.org/10.24432/C5W894), distributed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Keep the source link with the chart.

The Atlas compares each model’s error with the seasonal naive baseline for the same test. FEV-Bench and TIME use different metrics. Keep their results separate. When refreshing the data, record the snapshot date and upstream revisions, preserve task order across every model’s scores and verify any changes to missing values or substitutions.

## Edit a catalog record

- Keep `id` and `resource_id` identical and stable. The fixture in `tests/legacy_ids.json` preserves earlier IDs.
- Give each record a `year`, `release_date`, `date_basis` and `date_source`. Preserve the source’s precision and identify dates that describe a collection, repository creation or snapshot.
- Update both sides of task and application membership. Each path needs benchmarks, model families and tools. Applications also need datasets. Select one main version per family and keep its variants available for comparison.
- Verify model interfaces, terms and source revisions. Distinguish training lengths, example windows and supported limits. For specialist models, check sensor type, input order, sampling rate, window and output. Identify classifiers and encoders separately.
- In `data/protocols_atlas.json`, link each field to immutable source lines when available. Mark inferred settings as derived. Leave uncertain values unknown. Verify splits and metrics before comparing results.
- Keep presets, rule fixtures and Python examples in sync. Reproduce a baseline in a clean environment before changing its test status. Optional adapters require their own upstream environments and verified snapshots.

Follow the [review policy](../GOVERNANCE.md) and [correction process](../CONTRIBUTING.md). Keep credentials, model weights and local review outputs out of version control.

## Verify the site

1. Build into a fresh directory. To use a different directory, pass the same `--site` value to the build and to `--check`. Keep the full site and the community catalog in separate directories.
2. Run the [offline checks](../README.md#check-a-change). Review the rendered pages and the changes to the catalog, source links and attributions.
3. Check the titles and descriptions in `portal/metadata.json` and the generated sitemap. Confirm that each listed URL has a destination in the intended deployment.
4. If you include local copies of the DeTime and EchoTime documentation, place them under `deployment-docs/detime/` and `deployment-docs/echotime/`. The build checks these files against `portal/documents.json`. For a build without these copies, pass `--no-docs` to both the build and its check.
5. Preserve the existing documentation URLs, domain binding and ownership verification files during deployment. The preview does not supply deployment settings.

With Python Playwright and Chromium installed, these optional checks exercise the local pages at several screen sizes.

```sh
python3 -B tests/preview.py build
python3 -B tests/signals.py build
python3 -B tests/wrist_emg.py build
```

## Prepare a Weekly issue

Choose the final UTC date of the seven-day period to review.

```sh
python3 -B weekly.py --end 2026-12-13 --sources pypi github hf
```

The command lists candidates. Omitting `--sources` selects PyPI. The GitHub check reads up to 100 releases per repository. The Hugging Face check compares current and pinned revisions, so it may miss intermediate changes.

Deduplicate by resource and version, verify release notes and test the affected setting. Add reviewed entries to `issues.json` with dates, check count, upstream links, impact, parameter and reproduction advice. The next offline build regenerates `weekly.html` and `weekly.atom` together.

## Review model changes

On a Unix system, run `python3 -B discover_models.py` separately from the site build. The default report is `../timeinfra-model-reviews/review.md`. Use `--out` to choose another directory outside the source tree. Keep the state, history, lock and reports there.

The first scan establishes a baseline. Subsequent scans compare model metadata, releases and pinned revisions. Use `--wide` to repeat the weekly tag search. A failed source appears in `latest.json` and the scan exits with an error. Review failures and recoveries before acting on the results.

Check changes to access and terms, revised checkpoints and new releases against the original publisher. A new commit may change only documentation. Record any deferral in `data/discovery_decisions.json` with a reason and an exact revision. A revision change reopens review. Add accepted entries to the catalog and run the local checks again.
