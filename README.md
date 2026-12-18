# TimeInfra

**Open infrastructure for time series research**

[Explore TimeInfra](https://timeinfra.tech/) · [Model Zoo](https://timeinfra.tech/resources.html#type=model) · [Applications](https://timeinfra.tech/applications.html) · [Weekly](https://timeinfra.tech/weekly.html)

Start with a question about your data. Find a tool, check what a model expects, or see whether two benchmark results can be compared. Every entry points to something you can use or inspect. We leave out paper lists and citation rankings.

## Try it

| Your question | Where to start |
| --- | --- |
| Can I compare two forecasting scores? | [Benchmark Atlas](https://timeinfra.tech/atlas.html) shows the forecast horizon, split and metric side by side. |
| Did my test data leak into training? | [Experiment Checker](https://timeinfra.tech/lab.html) flags choices such as splitting overlapping windows at random. |
| How do I get a first result on my own machine? | Choose a [starter recipe](https://timeinfra.tech/lab.html#recipes), review its inputs and download the example. |
| Which models work with wrist muscle signals? | [Wearables and human activity](https://timeinfra.tech/applications.html#wearables-semg) links models, datasets and gesture recognition tasks. |

## Build locally

Use Python 3.11. The static site builds offline with the standard library.

```sh
python3 -B build.py
python3 -B build.py --check
python3 -B tests/offline.py
python3 -B tests/test_discovery.py
```

Open `build/index.html` in your browser. The build uses the reviewed catalog in this repository. It downloads no model weights and publishes nothing. Project documentation and live services are maintained separately. The preview leaves out deployment settings and site ownership checks.

To check the catalog with all affiliated projects removed, build into an empty directory.

```sh
python3 -B build.py --community-only --site build-community
python3 -B build.py --community-only --site build-community --check
```

Optional checks use Node.js or Python Playwright with Chromium installed.

```sh
node tests/rules.cjs
python3 -B tests/preview.py build
python3 -B tests/signals.py build
python3 -B tests/wrist_emg.py build
```

## Work on the catalog

The [catalog](data/catalog_v3.json) connects each resource to its tasks and applications. The [protocols](data/protocols_atlas.json) record which settings matter for a comparison. [Recipes](recipes/) have their own dependencies.

To suggest a correction, include the resource ID, the field to change and a link to the official release. Disclose any connection to the project. The same review rules apply to every submission.

[Contributing](CONTRIBUTING.md) · [Review policy](GOVERNANCE.md) · [Maintainer guide](docs/maintaining.md)

Linked software, datasets and models retain their upstream terms.
