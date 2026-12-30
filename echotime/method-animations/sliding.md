# Shifts and lead–lag relationships

[All animation families](README.md) · [Existing web Methods Atlas](https://timeinfra.tech/echotime/guide/methods.html#method-animations)

The values below belong to the documented synthetic example. Animation coverage and EchoTime API coverage are separate.

- [Maximum normalized cross-correlation](#max_normalized_cross_correlation)
- [Shape-based distance (SBD)](#sbd)
- [Shifted Euclidean](#shift_euclidean_distance)
- [Shifted RMSE](#shift_rmse_distance)
- [Shifted Manhattan](#shift_manhattan_distance)
- [Shifted MAE](#shift_mae_distance)
- [Shifted cosine similarity](#shift_cosine_similarity)
- [Shifted cosine distance](#shift_cosine_distance)
- [Shifted Pearson correlation](#shift_pearson_similarity)
- [Shifted Pearson distance](#shift_pearson_distance)
- [Independent channel SBD](#independent_sbd)
- [Independent channel maximum NCC](#independent_max_ncc)

<a id="max_normalized_cross_correlation"></a>
## Maximum normalized cross-correlation · `max_normalized_cross_correlation`

**Demonstration:** Checked against EchoTime

**EchoTime coverage:** Implemented in EchoTime · `max_ncc`

![Maximum normalized cross-correlation: four-stage numerical explanation](../assets/method-animations/media/max_normalized_cross_correlation.gif)

[Static image](../assets/method-animations/media/max_normalized_cross_correlation.png) · [Inputs and full calculation trace](../assets/method-animations/traces/max_normalized_cross_correlation.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-max_normalized_cross_correlation)

Maximum NCC finds the global integer shift with the largest normalized cross-correlation. EchoTime first z-normalizes each full series, then uses full-series norms at every lag. The animation shows overlap pairs and the complete lag profile, including the reduced overlap near the boundaries.

### Calculation

```text
max_lag sum_overlap z(x)[i]*z(y)[i-lag] / (||z(x)||_2*||z(y)||_2)
```

1. Z-normalize both complete series once.
2. Slide through all integer lags and match only overlapping samples.
3. Divide each overlap dot product by the same full-series norm product.
4. Select the largest NCC and record its lag.

**Example similarity:** `0.93059631`.

**Parameters:**

```json
{
  "normalize": true,
  "padding": "zero outside overlap",
  "normalization": "full-series norm product",
  "lags": [
    -9,
    -8,
    -7,
    -6,
    -5,
    -4,
    -3,
    -2,
    -1,
    0,
    1,
    2,
    3,
    4,
    5,
    6,
    7,
    8,
    9
  ],
  "selected_lag": -2
}
```

### Interpretation and limits

- This is a global shift, not local time warping.
- Full-norm zero-padding NCC differs from Pearson or cosine re-normalized on each overlap.
- Constant series have undefined statistical correlation; EchoTime retains a zero-NCC convention for zero energy.

### Definition sources

- [EchoTime: ncc_sequence, max_ncc and sbd](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/similarity_methods.py)
- [k-Shape original paper: shape-based cross-correlation](https://www.paparrizos.org/papers/PaparrizosSIGMOD15.pdf)

<a id="sbd"></a>
## Shape-based distance (SBD) · `sbd`

**Demonstration:** Checked against EchoTime

**EchoTime coverage:** Implemented in EchoTime · `sbd`

![Shape-based distance (SBD): four-stage numerical explanation](../assets/method-animations/media/sbd.gif)

[Static image](../assets/method-animations/media/sbd.png) · [Inputs and full calculation trace](../assets/method-animations/traces/sbd.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-sbd)

SBD transforms the best normalized cross-correlation into a dissimilarity by subtracting it from one. EchoTime first z-normalizes each full series, then uses full-series norms at every lag. The animation shows overlap pairs and the complete lag profile, including the reduced overlap near the boundaries.

### Calculation

```text
1 - max_lag sum_overlap z(x)[i]*z(y)[i-lag] / (||z(x)||_2*||z(y)||_2)
```

1. Z-normalize both complete series once.
2. Slide through all integer lags and match only overlapping samples.
3. Divide each overlap dot product by the same full-series norm product.
4. Subtract the best NCC from one.

**Example distance:** `0.06940369`.

**Parameters:**

```json
{
  "normalize": true,
  "padding": "zero outside overlap",
  "normalization": "full-series norm product",
  "lags": [
    -9,
    -8,
    -7,
    -6,
    -5,
    -4,
    -3,
    -2,
    -1,
    0,
    1,
    2,
    3,
    4,
    5,
    6,
    7,
    8,
    9
  ],
  "selected_lag": -2
}
```

### Interpretation and limits

- This is a global shift, not local time warping.
- Full-norm zero-padding NCC differs from Pearson or cosine re-normalized on each overlap.
- Constant series have undefined statistical correlation; EchoTime retains a zero-NCC convention for zero energy.

### Definition sources

- [EchoTime: ncc_sequence, max_ncc and sbd](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/similarity_methods.py)
- [k-Shape original paper: shape-based cross-correlation](https://www.paparrizos.org/papers/PaparrizosSIGMOD15.pdf)

<a id="shift_euclidean_distance"></a>
## Shifted Euclidean · `shift_euclidean_distance`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Possible addition

![Shifted Euclidean: four-stage numerical explanation](../assets/method-animations/media/shift_euclidean_distance.gif)

[Static image](../assets/method-animations/media/shift_euclidean_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/shift_euclidean_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-shift_euclidean_distance)

Shifted Euclidean evaluates sqrt(sum of squared overlap errors) after each permitted integer shift, using only samples that overlap. This example admits lags from minus three to plus three samples, leaving at least seven paired observations. The animation shows the actual overlap pairs and candidate scores before selecting their minimum.

### Calculation

```text
min_{lag=-3,...,3} ||x_overlap-y_overlap||_2
```

1. Fix the permitted lags and minimum acceptable overlap before scoring.
2. At each lag, compute sqrt(sum of squared overlap errors) on the actual paired samples.
3. Record every candidate score together with its lag.
4. Choose the minimum overlap score.

**Example distance:** `0.059980484`.

**Parameters:**

```json
{
  "lags": [
    -3,
    -2,
    -1,
    0,
    1,
    2,
    3
  ],
  "minimum_overlap": 7,
  "normalization": "none beyond stated mean/root",
  "selected_lag": -2
}
```

### Interpretation and limits

- The unnormalized total can favour lags with fewer overlapping points.
- The bounded window is an explicit demonstration choice; allowing every possible lag changes the problem.
- Overlap cropping removes unmatched endpoints from this score.

### Definition sources

- [Imported registry: overlap-based shift definitions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)
- [SciPy: euclidean](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.distance.euclidean.html)

<a id="shift_rmse_distance"></a>
## Shifted RMSE · `shift_rmse_distance`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Possible addition

![Shifted RMSE: four-stage numerical explanation](../assets/method-animations/media/shift_rmse_distance.gif)

[Static image](../assets/method-animations/media/shift_rmse_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/shift_rmse_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-shift_rmse_distance)

Shifted RMSE evaluates sqrt(mean of squared overlap errors) after each permitted integer shift, using only samples that overlap. This example admits lags from minus three to plus three samples, leaving at least seven paired observations. The animation shows the actual overlap pairs and candidate scores before selecting their minimum.

### Calculation

```text
min_{lag=-3,...,3} sqrt(mean((x_overlap-y_overlap)^2))
```

1. Fix the permitted lags and minimum acceptable overlap before scoring.
2. At each lag, compute sqrt(mean of squared overlap errors) on the actual paired samples.
3. Record every candidate score together with its lag.
4. Choose the minimum overlap score.

**Example distance:** `0.021206303`.

**Parameters:**

```json
{
  "lags": [
    -3,
    -2,
    -1,
    0,
    1,
    2,
    3
  ],
  "minimum_overlap": 7,
  "normalization": "none beyond stated mean/root",
  "selected_lag": -2
}
```

### Interpretation and limits

- Averaging adjusts for overlap length but a tiny overlap can still give an unstable optimum.
- The bounded window is an explicit demonstration choice; allowing every possible lag changes the problem.
- Overlap cropping removes unmatched endpoints from this score.

### Definition sources

- [Imported registry: overlap-based shift definitions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)
- [SciPy: euclidean](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.distance.euclidean.html)

<a id="shift_manhattan_distance"></a>
## Shifted Manhattan · `shift_manhattan_distance`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Possible addition

![Shifted Manhattan: four-stage numerical explanation](../assets/method-animations/media/shift_manhattan_distance.gif)

[Static image](../assets/method-animations/media/shift_manhattan_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/shift_manhattan_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-shift_manhattan_distance)

Shifted Manhattan evaluates sum of absolute overlap errors after each permitted integer shift, using only samples that overlap. This example admits lags from minus three to plus three samples, leaving at least seven paired observations. The animation shows the actual overlap pairs and candidate scores before selecting their minimum.

### Calculation

```text
min_{lag=-3,...,3} ||x_overlap-y_overlap||_1
```

1. Fix the permitted lags and minimum acceptable overlap before scoring.
2. At each lag, compute sum of absolute overlap errors on the actual paired samples.
3. Record every candidate score together with its lag.
4. Choose the minimum overlap score.

**Example distance:** `0.15312069`.

**Parameters:**

```json
{
  "lags": [
    -3,
    -2,
    -1,
    0,
    1,
    2,
    3
  ],
  "minimum_overlap": 7,
  "normalization": "none beyond stated mean/root",
  "selected_lag": -2
}
```

### Interpretation and limits

- The unnormalized L1 total changes with overlap size; restrict admissible lags.
- The bounded window is an explicit demonstration choice; allowing every possible lag changes the problem.
- Overlap cropping removes unmatched endpoints from this score.

### Definition sources

- [Imported registry: overlap-based shift definitions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)
- [SciPy: cityblock](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.distance.cityblock.html)

<a id="shift_mae_distance"></a>
## Shifted MAE · `shift_mae_distance`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Possible addition

![Shifted MAE: four-stage numerical explanation](../assets/method-animations/media/shift_mae_distance.gif)

[Static image](../assets/method-animations/media/shift_mae_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/shift_mae_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-shift_mae_distance)

Shifted MAE evaluates mean absolute overlap error after each permitted integer shift, using only samples that overlap. This example admits lags from minus three to plus three samples, leaving at least seven paired observations. The animation shows the actual overlap pairs and candidate scores before selecting their minimum.

### Calculation

```text
min_{lag=-3,...,3} mean(abs(x_overlap-y_overlap))
```

1. Fix the permitted lags and minimum acceptable overlap before scoring.
2. At each lag, compute mean absolute overlap error on the actual paired samples.
3. Record every candidate score together with its lag.
4. Choose the minimum overlap score.

**Example distance:** `0.019140086`.

**Parameters:**

```json
{
  "lags": [
    -3,
    -2,
    -1,
    0,
    1,
    2,
    3
  ],
  "minimum_overlap": 7,
  "normalization": "none beyond stated mean/root",
  "selected_lag": -2
}
```

### Interpretation and limits

- Per-overlap averaging does not guarantee a stable estimate on very short overlaps.
- The bounded window is an explicit demonstration choice; allowing every possible lag changes the problem.
- Overlap cropping removes unmatched endpoints from this score.

### Definition sources

- [Imported registry: overlap-based shift definitions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)
- [SciPy: cityblock](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.distance.cityblock.html)

<a id="shift_cosine_similarity"></a>
## Shifted cosine similarity · `shift_cosine_similarity`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Possible addition

![Shifted cosine similarity: four-stage numerical explanation](../assets/method-animations/media/shift_cosine_similarity.gif)

[Static image](../assets/method-animations/media/shift_cosine_similarity.png) · [Inputs and full calculation trace](../assets/method-animations/traces/shift_cosine_similarity.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-shift_cosine_similarity)

Shifted cosine similarity evaluates cosine on the current overlap after each permitted integer shift, using only samples that overlap. This example admits lags from minus three to plus three samples, leaving at least seven paired observations. The animation shows the actual overlap pairs and candidate scores before selecting their maximum.

### Calculation

```text
max_{lag=-3,...,3} cosine(x_overlap,y_overlap)
```

1. Fix the permitted lags and minimum acceptable overlap before scoring.
2. At each lag, compute cosine on the current overlap on the actual paired samples.
3. Record every candidate score together with its lag.
4. Choose the maximum overlap score.

**Example similarity:** `0.99992749`.

**Parameters:**

```json
{
  "lags": [
    -3,
    -2,
    -1,
    0,
    1,
    2,
    3
  ],
  "minimum_overlap": 7,
  "normalization": "per overlap",
  "selected_lag": -2
}
```

### Interpretation and limits

- Every overlap has its own norm; this is different from full-norm NCC.
- The bounded window is an explicit demonstration choice; allowing every possible lag changes the problem.
- Overlap cropping removes unmatched endpoints from this score.

### Definition sources

- [Imported registry: overlap-based shift definitions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)
- [SciPy: cosine](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.distance.cosine.html)

<a id="shift_cosine_distance"></a>
## Shifted cosine distance · `shift_cosine_distance`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Possible addition

![Shifted cosine distance: four-stage numerical explanation](../assets/method-animations/media/shift_cosine_distance.gif)

[Static image](../assets/method-animations/media/shift_cosine_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/shift_cosine_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-shift_cosine_distance)

Shifted cosine distance evaluates cosine on the current overlap after each permitted integer shift, using only samples that overlap. This example admits lags from minus three to plus three samples, leaving at least seven paired observations. The animation shows the actual overlap pairs and candidate scores before selecting their maximum. The final one-minus transform produces the displayed dissimilarity.

### Calculation

```text
1 - max_{lag=-3,...,3} cosine(x_overlap,y_overlap)
```

1. Fix the permitted lags and minimum acceptable overlap before scoring.
2. At each lag, compute cosine on the current overlap on the actual paired samples.
3. Record every candidate score together with its lag.
4. Choose the maximum and apply 1-score.

**Example distance:** `7.251435e-05`.

**Parameters:**

```json
{
  "lags": [
    -3,
    -2,
    -1,
    0,
    1,
    2,
    3
  ],
  "minimum_overlap": 7,
  "normalization": "per overlap",
  "selected_lag": -2
}
```

### Interpretation and limits

- The one-minus transform does not establish a metric on raw time series.
- The bounded window is an explicit demonstration choice; allowing every possible lag changes the problem.
- Overlap cropping removes unmatched endpoints from this score.

### Definition sources

- [Imported registry: overlap-based shift definitions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)
- [SciPy: cosine](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.distance.cosine.html)

<a id="shift_pearson_similarity"></a>
## Shifted Pearson correlation · `shift_pearson_similarity`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Conceptually covered · `best_lag_pearson_r`

![Shifted Pearson correlation: four-stage numerical explanation](../assets/method-animations/media/shift_pearson_similarity.gif)

[Static image](../assets/method-animations/media/shift_pearson_similarity.png) · [Inputs and full calculation trace](../assets/method-animations/traces/shift_pearson_similarity.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-shift_pearson_similarity)

Shifted Pearson correlation evaluates Pearson r on the current overlap after each permitted integer shift, using only samples that overlap. This example admits lags from minus three to plus three samples, leaving at least seven paired observations. The animation shows the actual overlap pairs and candidate scores before selecting their maximum.

### Calculation

```text
max_{lag=-3,...,3} corr(x_overlap,y_overlap)
```

1. Fix the permitted lags and minimum acceptable overlap before scoring.
2. At each lag, compute Pearson r on the current overlap on the actual paired samples.
3. Record every candidate score together with its lag.
4. Choose the maximum overlap score.

**Example similarity:** `0.9998975`.

**Parameters:**

```json
{
  "lags": [
    -3,
    -2,
    -1,
    0,
    1,
    2,
    3
  ],
  "minimum_overlap": 7,
  "normalization": "per overlap",
  "selected_lag": -2
}
```

### Interpretation and limits

- Each overlap is independently centered; selecting the best lag also selects among several correlations.
- The bounded window is an explicit demonstration choice; allowing every possible lag changes the problem.
- Overlap cropping removes unmatched endpoints from this score.

### Definition sources

- [Imported registry: overlap-based shift definitions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)
- [SciPy: correlation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.distance.correlation.html)

<a id="shift_pearson_distance"></a>
## Shifted Pearson distance · `shift_pearson_distance`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Conceptually covered · `best_lag_pearson_r`

![Shifted Pearson distance: four-stage numerical explanation](../assets/method-animations/media/shift_pearson_distance.gif)

[Static image](../assets/method-animations/media/shift_pearson_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/shift_pearson_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-shift_pearson_distance)

Shifted Pearson distance evaluates Pearson r on the current overlap after each permitted integer shift, using only samples that overlap. This example admits lags from minus three to plus three samples, leaving at least seven paired observations. The animation shows the actual overlap pairs and candidate scores before selecting their maximum. The final one-minus transform produces the displayed dissimilarity.

### Calculation

```text
1 - max_{lag=-3,...,3} corr(x_overlap,y_overlap)
```

1. Fix the permitted lags and minimum acceptable overlap before scoring.
2. At each lag, compute Pearson r on the current overlap on the actual paired samples.
3. Record every candidate score together with its lag.
4. Choose the maximum and apply 1-score.

**Example distance:** `0.00010249589`.

**Parameters:**

```json
{
  "lags": [
    -3,
    -2,
    -1,
    0,
    1,
    2,
    3
  ],
  "minimum_overlap": 7,
  "normalization": "per overlap",
  "selected_lag": -2
}
```

### Interpretation and limits

- One minus the selected correlation is an explicit dissimilarity, not a probability or significance test.
- The bounded window is an explicit demonstration choice; allowing every possible lag changes the problem.
- Overlap cropping removes unmatched endpoints from this score.

### Definition sources

- [Imported registry: overlap-based shift definitions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)
- [SciPy: correlation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.distance.correlation.html)

<a id="independent_sbd"></a>
## Independent channel SBD · `independent_sbd`

**Demonstration:** Checked against EchoTime

**EchoTime coverage:** Implemented in EchoTime · `independent_sbd`

![Independent channel SBD: four-stage numerical explanation](../assets/method-animations/media/independent_sbd.gif)

[Static image](../assets/method-animations/media/independent_sbd.png) · [Inputs and full calculation trace](../assets/method-animations/traces/independent_sbd.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-independent_sbd)

Independent channel comparison permits each paired channel to choose a different global lag. The illustration uses two channels with peaks shifted in opposite directions, then averages their individually optimized scores. For SBD it averages one minus each channel's maximum NCC. The upper input plot shows channel one; both channels are displayed in the computational frames.

### Calculation

```text
mean_c (1-max_lag NCC_c(lag))
```

1. Match channels explicitly and normalize each series within each channel.
2. Compute the full-norm NCC lag profile for channel one.
3. Repeat the lag scan independently for channel two.
4. Average channel-wise dissimilarities.

**Example distance:** `0.068217211`.

**Parameters:**

```json
{
  "channels_x": [
    [
      0.0,
      0.2
    ],
    [
      0.1,
      0.9
    ],
    [
      0.8,
      1.8
    ],
    [
      2.1,
      1.2
    ],
    [
      1.4,
      0.1
    ],
    [
      0.3,
      -0.6
    ],
    [
      -0.2,
      -0.3
    ],
    [
      -0.1,
      0.4
    ],
    [
      0.1,
      0.8
    ],
    [
      0.0,
      0.2
    ]
  ],
  "channels_y": [
    [
      0.0,
      1.82
    ],
    [
      0.025244129544236896,
      1.2108060461173626
    ],
    [
      0.02727892280477045,
      0.09167706326905715
    ],
    [
      0.10423360024179602,
      -0.6197998499320089
    ],
    [
      0.7772959251407622,
      -0.3130728724172722
    ],
    [
      2.071232271760106,
      0.40567324370926455
    ],
    [
      1.391617535054032,
      0.8192034057330073
    ],
    [
      0.3197095979615637,
      0.2150780450868661
    ],
    [
      -0.17031925260129854,
      -0.0029100006761722708
    ],
    [
      -0.0876364454427473,
      -0.018222605237693538
    ]
  ],
  "upper_plot_channel": 0,
  "channel_best_lags": [
    -2,
    2
  ],
  "aggregation": "equal channel mean"
}
```

### Interpretation and limits

- Independent lags discard cross-channel timing consistency; choose a joint-lag method if synchrony matters.
- Channels are averaged equally here; this is not a learned weighting.
- The channel pairing must have a scientific meaning.

### Definition sources

- [EchoTime: independent_max_ncc and independent_sbd](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/similarity_methods.py)

<a id="independent_max_ncc"></a>
## Independent channel maximum NCC · `independent_max_ncc`

**Demonstration:** Checked against EchoTime

**EchoTime coverage:** Implemented in EchoTime · `independent_max_ncc`

![Independent channel maximum NCC: four-stage numerical explanation](../assets/method-animations/media/independent_max_ncc.gif)

[Static image](../assets/method-animations/media/independent_max_ncc.png) · [Inputs and full calculation trace](../assets/method-animations/traces/independent_max_ncc.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-independent_max_ncc)

Independent channel comparison permits each paired channel to choose a different global lag. The illustration uses two channels with peaks shifted in opposite directions, then averages their individually optimized scores. For independent maximum NCC it averages the channel maxima. The upper input plot shows channel one; both channels are displayed in the computational frames.

### Calculation

```text
mean_c max_lag NCC_c(lag)
```

1. Match channels explicitly and normalize each series within each channel.
2. Compute the full-norm NCC lag profile for channel one.
3. Repeat the lag scan independently for channel two.
4. Average the maxima; no common lag is required.

**Example similarity:** `0.93178279`.

**Parameters:**

```json
{
  "channels_x": [
    [
      0.0,
      0.2
    ],
    [
      0.1,
      0.9
    ],
    [
      0.8,
      1.8
    ],
    [
      2.1,
      1.2
    ],
    [
      1.4,
      0.1
    ],
    [
      0.3,
      -0.6
    ],
    [
      -0.2,
      -0.3
    ],
    [
      -0.1,
      0.4
    ],
    [
      0.1,
      0.8
    ],
    [
      0.0,
      0.2
    ]
  ],
  "channels_y": [
    [
      0.0,
      1.82
    ],
    [
      0.025244129544236896,
      1.2108060461173626
    ],
    [
      0.02727892280477045,
      0.09167706326905715
    ],
    [
      0.10423360024179602,
      -0.6197998499320089
    ],
    [
      0.7772959251407622,
      -0.3130728724172722
    ],
    [
      2.071232271760106,
      0.40567324370926455
    ],
    [
      1.391617535054032,
      0.8192034057330073
    ],
    [
      0.3197095979615637,
      0.2150780450868661
    ],
    [
      -0.17031925260129854,
      -0.0029100006761722708
    ],
    [
      -0.0876364454427473,
      -0.018222605237693538
    ]
  ],
  "upper_plot_channel": 0,
  "channel_best_lags": [
    -2,
    2
  ],
  "aggregation": "equal channel mean"
}
```

### Interpretation and limits

- Independent lags discard cross-channel timing consistency; choose a joint-lag method if synchrony matters.
- Channels are averaged equally here; this is not a learned weighting.
- The channel pairing must have a scientific meaning.

### Definition sources

- [EchoTime: independent_max_ncc and independent_sbd](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/similarity_methods.py)
