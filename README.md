# TimeInfra

**Open infrastructure for time series research**

[Explore TimeInfra](https://timeinfra.tech/) · [Model Zoo](https://timeinfra.tech/resources.html#type=model) · [Applications](https://timeinfra.tech/applications.html) · [Weekly](https://timeinfra.tech/weekly.html)

TimeInfra helps you find models, datasets and tools for your data, check an experiment design and compare published benchmark results. Each catalog entry links to its sources.

## Try it

| Your question | Where to start |
| --- | --- |
| Which benchmark fits my task? | In [Benchmark Atlas](https://timeinfra.tech/atlas.html), browse all 46 benchmarks by task or domain, compare candidates side by side, check official protocols, and explore archived forecasting leaderboards. |
| Which models overlap with public benchmarks? | [Leakage & Contamination Guide](https://timeinfra.tech/lab.html) reports archived pretraining overlaps across benchmarks and practical anti-leakage patterns. |
| How can I run a leak-free baseline? | Choose a [reference script](https://timeinfra.tech/lab.html#recipes), check its leakage counterexample and download the Python example. |
| Which models work with wrist muscle signals? | [Wearables and human activity](https://timeinfra.tech/applications.html#wearables-semg) connects models and datasets to gesture recognition tasks. |

## Build and preview

The static site builds offline with Python 3.11 or later and the standard library. Run these commands from the repository root.

```sh
python3 -B build.py
python3 -B build.py --check
python3 -m http.server 8770 --bind 127.0.0.1 --directory build
```

Open [the home page](http://127.0.0.1:8770/), [NeuroTime](http://127.0.0.1:8770/neurotime/) or [Industry Quant Live](http://127.0.0.1:8770/industry/). The server exposes only the generated site on your computer. Press Ctrl+C to stop it.

The build uses the reviewed data in this repository. It downloads no model weights and publishes nothing. The [maintenance guide](docs/maintaining.md) covers optional DeTime and EchoTime documentation, browser tests and release checks.

## Check a change

```sh
python3 -B tests/test_public.py
python3 -B tests/offline.py
python3 -B tests/test_discovery.py
node tests/rules.cjs
```

The discovery tests use the Unix `fcntl` module. The last command uses Node.js to check the rules behind the Experiment Checker.

To review the catalog with affiliated projects excluded, use a new or empty output directory.

```sh
python3 -B build.py --community-only --site build-community
python3 -B build.py --community-only --site build-community --check
```

## Contribute

The [catalog](data/catalog_v3.json) connects resources to tasks and applications. The [protocols](data/protocols_atlas.json) document which settings affect a comparison. The [recipes](recipes/) list their own dependencies.

To suggest a correction, include the resource ID, the field to change and a link to the official release. Disclose any connection to the project. The same review rules apply to every submission.

[Contributing](CONTRIBUTING.md) · [Review policy](GOVERNANCE.md) · [Maintainer guide](docs/maintaining.md)

[Zipeng Wu](https://zipengwu.me/) leads TimeInfra. See the [contributors](https://timeinfra.tech/#people) for project roles. Linked software, datasets and models retain their upstream terms.
