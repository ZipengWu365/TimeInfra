# Maintaining TimeInfra

Run the commands below from the repository root. The optional checks in this guide contact external services.

## Edit source records

- data/catalog_v3.json defines the seven tasks, five applications, tool guide and resource registry. Keep id and resource_id identical and stable. The test fixture in tests/legacy_ids.json preserves earlier resource IDs.
- Give each record a year, release_date, date_basis and date_source. Keep the precision of the source. A collection date, repository creation date or live snapshot must be labelled accordingly. Distinguish derived study protocols from upstream evaluations.
- Maintain both sides of task and application membership. Each listed path needs benchmarks, model families and toolkits. Include datasets for applications. Keep a single main version per family and list the corresponding variants. Verify each version's interface, terms and dated provenance. Separate training lengths, example windows and supported limits.
- timeline.py renders the two timelines and the directory. Navigation, filtering, comparison and chronological sorting use the local scripts in assets.
- data/protocols_atlas.json pairs evidence with individual fields. Preserve links to immutable source lines where available. Mark inferred values as derived and leave uncertain cases unknown. A matching name or horizon alone is insufficient to pool results.
- data/blueprints_recipes.json defines the form, presets, reference results and rule fixtures. Maintain the corresponding Python files in recipes and the rule engine in assets. Reproduce a baseline in a clean environment before changing its test status.
- The HTML templates and assets directory contain the site presentation and the existing Sphere artwork. Keep release approvals, private infrastructure, credentials, model files, archives, environments and review outputs outside this source tree.

Use only official public sources. The seven optional adapters require separate upstream environments and locally verified snapshots. They are drafts. No model is loaded by the builder or by the browser. See GOVERNANCE.md and CONTRIBUTING.md for disclosures and correction review.

## Weekly

```sh
python3 -B weekly.py --end 2026-12-13 --sources pypi github hf
```

This separate command uses network access and prints review candidates for the seven UTC days ending on the requested date. Omitting --sources selects PyPI. The PyPI scan uses earliest non-yanked files for numeric versions. GitHub checks up to 100 releases per repository. Hugging Face checks the current revision against the pinned revision. It cannot reconstruct every historical change. A failed request interrupts collection.

Deduplicate by resource and version, verify release notes and test the affected setting. Edit issues.json to add the reviewed issue with its dates, check count, upstream links, impact, parameter and reproduction advice. Use Routine for quiet entries. The offline build regenerates weekly.html and weekly.atom together. No schedule or publishing action is attached to this command.

## Specialist models in Real-World Applications

Open `applications.html#healthcare` or `applications.html#wearables`. Keep the sensor, expected input order, sampling rate, example or supported window and output on the card. Identify trained classifiers separately from encoders. Use a model's official file listing and documentation to check the input and licence. A dataset linked for illustration can still require preprocessing.

Each signal in `data/catalog_v3.json` names an example dataset, search terms and two or three models to compare. Record each released variant once, even when it accepts several signals. `model_refs.py` requires distinct files from the same family and revision when a repository is shared. Link to the pinned directory without requesting a weight file. The discovery and weekly checks query that repository once. Discovery also checks the latest commit for GitHub-hosted models that publish files without a release tag.

## Model discovery

Run `python3 -B discover_models.py` separately from the offline build. The default private report is `../timeinfra-model-reviews/review.md`. Read `latest.json` for changes, unresolved sources and recoveries. Use `--wide` to repeat the weekly discovery pass. Use `python3 -B tests/test_discovery.py` to run the offline regression suite.

Each run scans the publisher and family queries in `model_sources.py`, checks the remaining Hub pins individually, and tracks public GitHub releases referenced by the model records plus three associated PyPI packages. The first GitHub scan sets a baseline. Each repository contributes up to 100 recent GitHub releases. On first use and every seven days the scanner also searches recent Hub repositories tagged for time series, forecasting or classification. The time window starts 14 days before the last successful tag check. Untagged projects and publishers outside the watch list can still be missed.

Review candidates in order of urgency. Check changes to access and terms, modified revisions, new releases from known publishers and then unfamiliar publishers. Verify the original repository, weight identity, version, task, configuration, forecast horizon, history length and licence. A new commit may only edit a README. For matching repository names across publishers, the scanner compares published hashes at fixed revisions where available. It checks at most 24 new hash references per scan and reuses previous comparisons. A match alone cannot establish authorship or runtime equivalence. Keep a verified framework variant or official mirror on the existing entry. Record a deferred repository with a reason and an exact revision in `data/discovery_decisions.json`. A changed revision reopens review. Accepted entries belong in the reviewed catalog. Review the generated pages before requesting a release.

Keep the state file, history, lock and reports private. A partial scan exits with an error, preserves previous observations and reports failed sources. The reviewer can replay a saved snapshot with `reconcile` in the offline tests. The scanner never runs upstream code, loads model files, modifies the catalog, builds the site or publishes a change.
