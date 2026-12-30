# Animated time-series similarity methods

137 individual explanations cover the existing 10 EchoTime report components and 127 imported atlas entries. Each has a GIF, static image, four calculation stages, limitations, primary definition links and a downloadable numerical trace.


**Scope:** small deterministic teaching examples. `Checked against EchoTime` identifies actual implementation checks; `Reference-formula demonstration` specifies a mathematical variant; `Specified illustrative protocol` explains a concrete encoder/model choice. These examples do not implement all atlas methods as public APIs and provide no performance ranking.

**Read on the website:** [Methods Atlas](https://timeinfra.tech/echotime/guide/methods.html#method-animations). The existing page offers search, English descriptions, and click-to-play controls; all animations are static until requested.

| Family | Entries |
|---|---:|
| [EchoTime comparison layer](native.md) | 10 |
| [Aligned, pointwise comparison](lock-step.md) | 34 |
| [Shifts and lead–lag relationships](sliding.md) | 12 |
| [Elastic alignment and edit operations](elastic.md) | 24 |
| [Kernel constructions](kernel.md) | 10 |
| [Explicit features](feature-based.md) | 18 |
| [Fitted dynamics and models](model-based.md) | 5 |
| [Representation and comparison](embedding.md) | 24 |

## Reproduce and validate

```bash
python -m pip install -e '.[dev,docs]'
python tools/build_method_animations.py
python tools/build_method_animations.py --check
echotime --export-pages docs
```

The renderer uses Pillow and the DejaVu fonts distributed with Matplotlib. Rendering needs only a CPU. Input traces retain the example parameters, intermediate matrices/vectors and output values. Runtime imports and website export use the prebuilt files, without plotting dependencies.

**Visual convention:** A is cyan and B is coral. Gold marks the active contribution, state or alignment path. Matrix blank cells are unavailable/uncomputed as described by the frame; matrix color scales can change as the visible range changes. Distances, divergences, correlations and kernels keep their own units and direction. A large score has no cross-method interpretation.

