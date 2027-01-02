# Contributing to TimeInfra

Thanks for helping keep TimeInfra accurate and useful. Pick whichever path is easiest for you — **no coding required** to suggest a resource or fix a mistake.

## 3 ways to contribute

1. **No code (1 minute) — Open a GitHub form**
   - [Suggest a model, tool, benchmark, or dataset](https://github.com/ZipengWu365/TimeInfra/issues/new?template=suggest-resource.yml)
   - [Fix a wrong number, broken link, or outdated entry](https://github.com/ZipengWu365/TimeInfra/issues/new?template=fix-entry.yml)
   - [Flag a Weekly release or collaborate on UI, guides, or translations](https://github.com/ZipengWu365/TimeInfra/issues/new?template=collaborate.yml)
2. **Developers (2 minutes) — Edit one file and open a PR**
   - Resource entries & task/application links: `data/catalog_v3.json`
   - Split/metric comparison protocols: `data/protocols_atlas.json`
   - Weekly release notes: `issues.json`
   - Starter recipes: `recipes/` and `data/blueprints_recipes.json`
   - Run the offline checks before opening a PR:
     ```sh
     python3 -B build.py
     python3 -B build.py --check
     python3 -B tests/test_public.py
     python3 -B tests/offline.py
     node tests/rules.cjs
     ```
   - See [`docs/maintaining.md`](docs/maintaining.md) for maintenance details.
3. **No GitHub account — Email directly**
   - Email `zxw365@student.bham.ac.uk` with the official HTTPS link, what to add or fix, and your relationship to the project.
   - Prefer a structured patch? Use [timeinfra.tech/correction.html](https://timeinfra.tech/correction.html) to generate a JSON Patch (keeping its `test` operations intact) and send the saved file via email. The page sends nothing by itself.

## What belongs in TimeInfra

Usable **software**, **released model weights/configurations**, **datasets**, and **evaluation protocols/benchmarks** with public HTTPS sources. Standalone papers, citation rankings, pay-for-placement, and mirrored weights are out of scope (see [`GOVERNANCE.md`](GOVERNANCE.md)).

## Review & credit

Disclose any relationship to a project; contributors cannot approve their own change. One independent reviewer verifies source, version, scope, and example (two independent reviews for contested decisions, protocol judgements, or affiliated recommendations). Submissions are reviewed alongside TimeInfra Weekly with no automated publishing. Merged contributors are credited on the PR/issue (and optionally in the site credits).

## Maintainer checks

Verify evidence and field types, handle dependent metadata together, run offline checks, and inspect the diff. A revision change requires rechecking linked config and licence URLs. Never run code from a submission. Keep private records, credentials, model binaries, papers, and personal data out of the registry.
