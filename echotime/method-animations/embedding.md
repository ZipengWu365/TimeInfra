# Representation and comparison

[All animation families](README.md) · [Existing web Methods Atlas](https://timeinfra.tech/echotime/guide/methods.html#method-animations)

The values below belong to the documented synthetic example. Animation coverage and EchoTime API coverage are separate.

- [Specified encoder protocol embedding distance](#embedding_distance)
- [Specified encoder protocol embedding similarity](#embedding_similarity)
- [PAA block means embedding distance](#paa_embedding_distance)
- [PAA block means embedding similarity](#paa_embedding_similarity)
- [DFT magnitudes embedding distance](#dft_embedding_distance)
- [DFT magnitudes embedding similarity](#dft_embedding_similarity)
- [Basic statistics embedding distance](#stats_embedding_distance)
- [Basic statistics embedding similarity](#stats_embedding_similarity)
- [Robust statistics embedding distance](#robust_stats_embedding_distance)
- [Robust statistics embedding similarity](#robust_stats_embedding_similarity)
- [Autocorrelation features embedding distance](#acf_embedding_distance)
- [Autocorrelation features embedding similarity](#acf_embedding_similarity)
- [Coarse Haar coefficients embedding distance](#wavelet_embedding_distance)
- [Coarse Haar coefficients embedding similarity](#wavelet_embedding_similarity)
- [Value histograms embedding distance](#histogram_embedding_distance)
- [Value histograms embedding similarity](#histogram_embedding_similarity)
- [Normalized FFT-bin powers embedding distance](#periodogram_embedding_distance)
- [Normalized FFT-bin powers embedding similarity](#periodogram_embedding_similarity)
- [Linear trend features embedding distance](#trend_embedding_distance)
- [Linear trend features embedding similarity](#trend_embedding_similarity)
- [Fixed Gaussian projection embedding distance](#random_projection_embedding_distance)
- [Fixed Gaussian projection embedding similarity](#random_projection_embedding_similarity)
- [Identity-resample features embedding distance](#identity_embedding_distance)
- [Identity-resample features embedding similarity](#identity_embedding_similarity)

<a id="embedding_distance"></a>
## Specified encoder protocol embedding distance · `embedding_distance`

**Demonstration:** Specified illustrative protocol

**EchoTime coverage:** Low-priority addition

![Specified encoder protocol embedding distance: four-stage numerical explanation](../assets/method-animations/media/embedding_distance.gif)

[Static image](../assets/method-animations/media/embedding_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/embedding_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-embedding_distance)

An embedding comparison first specifies an encoder, then a distance or similarity on its output. This diagram instantiates that protocol with the fixed vector [mean, population SD, adjusted lag-one ACF, linear slope]. It demonstrates the interface with actual numbers; no learned or pretrained representation is used. Euclidean distance retains differences in both vector scale and coordinates.

### Calculation

```text
d(x,y) = sqrt(sum_j (phi_j(x)-phi_j(y))^2)
```

1. Apply the explicitly specified four-statistic encoder identically to both inputs.
2. Collect the computed coordinates in the same fixed order for both inputs.
3. Take the Euclidean norm of the coordinate differences.
4. Interpret the score in this representation, accounting for the information it discards.

**Example distance:** `0.082672381`. Computed from the explicitly defined illustrative encoder; no learned weights.

**Parameters:**

```json
{
  "encoder": [
    "mean",
    "std_ddof0",
    "adjusted_ACF_lag1",
    "OLS_slope"
  ],
  "learned_weights": false,
  "coordinate_scaling": "none",
  "comparison": "euclidean"
}
```

### Interpretation and limits

- This name is an interface pattern, not one uniquely defined algorithm; another encoder can produce entirely different neighbors.
- The illustrative coordinates have different units and receive no scaling. No semantic, causal or task-transfer guarantee follows from a small score.
- A metric on these feature vectors can be only a pseudometric on the original series when the representation loses information.

### Definition sources

- [Exact illustrative inputs and encoder definitions](https://github.com/ZipengWu365/EchoTime/blob/main/tools/method_animation_data/feature_model_embedding.py)
- [Imported registry: named feature and comparison conventions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)

<a id="embedding_similarity"></a>
## Specified encoder protocol embedding similarity · `embedding_similarity`

**Demonstration:** Specified illustrative protocol

**EchoTime coverage:** Low-priority addition

![Specified encoder protocol embedding similarity: four-stage numerical explanation](../assets/method-animations/media/embedding_similarity.gif)

[Static image](../assets/method-animations/media/embedding_similarity.png) · [Inputs and full calculation trace](../assets/method-animations/traces/embedding_similarity.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-embedding_similarity)

An embedding comparison first specifies an encoder, then a distance or similarity on its output. This diagram instantiates that protocol with the fixed vector [mean, population SD, adjusted lag-one ACF, linear slope]. It demonstrates the interface with actual numbers; no learned or pretrained representation is used. Cosine compares vector direction and is defined here for nonzero feature vectors.

### Calculation

```text
s(x,y) = dot(phi(x),phi(y)) / (norm(phi(x))*norm(phi(y)))
```

1. Apply the explicitly specified four-statistic encoder identically to both inputs.
2. Collect the computed coordinates in the same fixed order for both inputs.
3. Normalize by both vector lengths and sum coordinate products to obtain cosine similarity.
4. Interpret the score in this representation, accounting for the information it discards.

**Example similarity:** `0.99646416`. Computed from the explicitly defined illustrative encoder; no learned weights.

**Parameters:**

```json
{
  "encoder": [
    "mean",
    "std_ddof0",
    "adjusted_ACF_lag1",
    "OLS_slope"
  ],
  "learned_weights": false,
  "coordinate_scaling": "none",
  "comparison": "cosine"
}
```

### Interpretation and limits

- This name is an interface pattern, not one uniquely defined algorithm; another encoder can produce entirely different neighbors.
- The illustrative coordinates have different units and receive no scaling. No semantic, causal or task-transfer guarantee follows from a small score.
- Cosine ignores positive rescaling of the entire feature vector; 1-cosine is generally not a metric, and zero vectors require an explicit policy.

### Definition sources

- [Exact illustrative inputs and encoder definitions](https://github.com/ZipengWu365/EchoTime/blob/main/tools/method_animation_data/feature_model_embedding.py)
- [Imported registry: named feature and comparison conventions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)

<a id="paa_embedding_distance"></a>
## PAA block means embedding distance · `paa_embedding_distance`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![PAA block means embedding distance: four-stage numerical explanation](../assets/method-animations/media/paa_embedding_distance.gif)

[Static image](../assets/method-animations/media/paa_embedding_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/paa_embedding_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-paa_embedding_distance)

Split the 16 observations into four equal, consecutive blocks and replace each block by its mean. Comparing these ordered block averages emphasizes coarse temporal structure. The animation highlights the exact observations contributing to each coordinate. Euclidean distance retains differences in both vector scale and coordinates.

### Calculation

```text
d(x,y) = sqrt(sum_j (phi_j(x)-phi_j(y))^2)
```

1. Average each consecutive block of four observations to obtain four coordinates.
2. Collect the computed coordinates in the same fixed order for both inputs.
3. Take the Euclidean norm of the coordinate differences.
4. Interpret the score in this representation, accounting for the information it discards.

**Example distance:** `0.61269408`. Computed from the explicitly defined illustrative encoder; no learned weights.

**Parameters:**

```json
{
  "n_segments": 4,
  "block_size": 4,
  "z_normalization": false,
  "distance_length_scaling": false,
  "comparison": "euclidean"
}
```

### Interpretation and limits

- The displayed Euclidean feature distance is unscaled; the usual length-scaled PAA lower bound additionally multiplies it by sqrt(n/w).
- Short events within a block can cancel, and moving a block boundary can alter the representation.
- A metric on these feature vectors can be only a pseudometric on the original series when the representation loses information.

### Definition sources

- [tslearn: piecewise aggregate approximation](https://tslearn.readthedocs.io/en/stable/gen_modules/piecewise/tslearn.piecewise.PiecewiseAggregateApproximation.html)
- [Imported registry: named feature and comparison conventions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)
- [Exact illustrative inputs and encoder definitions](https://github.com/ZipengWu365/EchoTime/blob/main/tools/method_animation_data/feature_model_embedding.py)

<a id="paa_embedding_similarity"></a>
## PAA block means embedding similarity · `paa_embedding_similarity`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![PAA block means embedding similarity: four-stage numerical explanation](../assets/method-animations/media/paa_embedding_similarity.gif)

[Static image](../assets/method-animations/media/paa_embedding_similarity.png) · [Inputs and full calculation trace](../assets/method-animations/traces/paa_embedding_similarity.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-paa_embedding_similarity)

Split the 16 observations into four equal, consecutive blocks and replace each block by its mean. Comparing these ordered block averages emphasizes coarse temporal structure. The animation highlights the exact observations contributing to each coordinate. Cosine compares vector direction and is defined here for nonzero feature vectors.

### Calculation

```text
s(x,y) = dot(phi(x),phi(y)) / (norm(phi(x))*norm(phi(y)))
```

1. Average each consecutive block of four observations to obtain four coordinates.
2. Collect the computed coordinates in the same fixed order for both inputs.
3. Normalize by both vector lengths and sum coordinate products to obtain cosine similarity.
4. Interpret the score in this representation, accounting for the information it discards.

**Example similarity:** `0.85956485`. Computed from the explicitly defined illustrative encoder; no learned weights.

**Parameters:**

```json
{
  "n_segments": 4,
  "block_size": 4,
  "z_normalization": false,
  "distance_length_scaling": false,
  "comparison": "cosine"
}
```

### Interpretation and limits

- The displayed Euclidean feature distance is unscaled; the usual length-scaled PAA lower bound additionally multiplies it by sqrt(n/w).
- Short events within a block can cancel, and moving a block boundary can alter the representation.
- Cosine ignores positive rescaling of the entire feature vector; 1-cosine is generally not a metric, and zero vectors require an explicit policy.

### Definition sources

- [tslearn: piecewise aggregate approximation](https://tslearn.readthedocs.io/en/stable/gen_modules/piecewise/tslearn.piecewise.PiecewiseAggregateApproximation.html)
- [Imported registry: named feature and comparison conventions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)
- [Exact illustrative inputs and encoder definitions](https://github.com/ZipengWu365/EchoTime/blob/main/tools/method_animation_data/feature_model_embedding.py)

<a id="dft_embedding_distance"></a>
## DFT magnitudes embedding distance · `dft_embedding_distance`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![DFT magnitudes embedding distance: four-stage numerical explanation](../assets/method-animations/media/dft_embedding_distance.gif)

[Static image](../assets/method-animations/media/dft_embedding_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/dft_embedding_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-dft_embedding_distance)

Project the series onto sine and cosine bases, combine the real and imaginary parts into magnitudes, and compare the resulting frequency bins. The example retains all nine nonnegative-frequency bins of a length-16 real transform, including the DC bin. Euclidean distance retains differences in both vector scale and coordinates.

### Calculation

```text
d(x,y) = sqrt(sum_j (phi_j(x)-phi_j(y))^2)
```

1. Compute the unnormalized real FFT and retain the magnitude of each bin.
2. Collect the computed coordinates in the same fixed order for both inputs.
3. Take the Euclidean norm of the coordinate differences.
4. Interpret the score in this representation, accounting for the information it discards.

**Example distance:** `1.9042105`. Computed from the explicitly defined illustrative encoder; no learned weights.

**Parameters:**

```json
{
  "fft": "rfft",
  "normalization": "backward",
  "n_bins": 9,
  "include_DC": true,
  "comparison": "euclidean"
}
```

### Interpretation and limits

- Magnitude discards phase; a circular shift changes Fourier phase while preserving these magnitudes.
- The DC coordinate reflects the mean, and raw magnitudes depend on record length and amplitude. Matching sampling rates and frequency grids is required.
- This example compares unweighted nonnegative-frequency rFFT magnitudes. Comparing a full FFT, or weighting interior rFFT magnitudes by sqrt(2), gives a different distance/cosine convention.
- A metric on these feature vectors can be only a pseudometric on the original series when the representation loses information.

### Definition sources

- [NumPy: real-input discrete Fourier transform](https://numpy.org/doc/stable/reference/generated/numpy.fft.rfft.html)
- [Imported registry: named feature and comparison conventions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)
- [Exact illustrative inputs and encoder definitions](https://github.com/ZipengWu365/EchoTime/blob/main/tools/method_animation_data/feature_model_embedding.py)

<a id="dft_embedding_similarity"></a>
## DFT magnitudes embedding similarity · `dft_embedding_similarity`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![DFT magnitudes embedding similarity: four-stage numerical explanation](../assets/method-animations/media/dft_embedding_similarity.gif)

[Static image](../assets/method-animations/media/dft_embedding_similarity.png) · [Inputs and full calculation trace](../assets/method-animations/traces/dft_embedding_similarity.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-dft_embedding_similarity)

Project the series onto sine and cosine bases, combine the real and imaginary parts into magnitudes, and compare the resulting frequency bins. The example retains all nine nonnegative-frequency bins of a length-16 real transform, including the DC bin. Cosine compares vector direction and is defined here for nonzero feature vectors.

### Calculation

```text
s(x,y) = dot(phi(x),phi(y)) / (norm(phi(x))*norm(phi(y)))
```

1. Compute the unnormalized real FFT and retain the magnitude of each bin.
2. Collect the computed coordinates in the same fixed order for both inputs.
3. Normalize by both vector lengths and sum coordinate products to obtain cosine similarity.
4. Interpret the score in this representation, accounting for the information it discards.

**Example similarity:** `0.97817876`. Computed from the explicitly defined illustrative encoder; no learned weights.

**Parameters:**

```json
{
  "fft": "rfft",
  "normalization": "backward",
  "n_bins": 9,
  "include_DC": true,
  "comparison": "cosine"
}
```

### Interpretation and limits

- Magnitude discards phase; a circular shift changes Fourier phase while preserving these magnitudes.
- The DC coordinate reflects the mean, and raw magnitudes depend on record length and amplitude. Matching sampling rates and frequency grids is required.
- This example compares unweighted nonnegative-frequency rFFT magnitudes. Comparing a full FFT, or weighting interior rFFT magnitudes by sqrt(2), gives a different distance/cosine convention.
- Cosine ignores positive rescaling of the entire feature vector; 1-cosine is generally not a metric, and zero vectors require an explicit policy.

### Definition sources

- [NumPy: real-input discrete Fourier transform](https://numpy.org/doc/stable/reference/generated/numpy.fft.rfft.html)
- [Imported registry: named feature and comparison conventions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)
- [Exact illustrative inputs and encoder definitions](https://github.com/ZipengWu365/EchoTime/blob/main/tools/method_animation_data/feature_model_embedding.py)

<a id="stats_embedding_distance"></a>
## Basic statistics embedding distance · `stats_embedding_distance`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Basic statistics embedding distance: four-stage numerical explanation](../assets/method-animations/media/stats_embedding_distance.gif)

[Static image](../assets/method-animations/media/stats_embedding_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/stats_embedding_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-stats_embedding_distance)

Represent each series by its mean, population standard deviation, minimum and maximum. These four coordinates summarize level, spread and range; their order in the vector is fixed, while the original temporal order is discarded. Euclidean distance retains differences in both vector scale and coordinates.

### Calculation

```text
d(x,y) = sqrt(sum_j (phi_j(x)-phi_j(y))^2)
```

1. Compute mean, population SD, minimum and maximum in that order.
2. Collect the computed coordinates in the same fixed order for both inputs.
3. Take the Euclidean norm of the coordinate differences.
4. Interpret the score in this representation, accounting for the information it discards.

**Example distance:** `0.3997628`. Computed from the explicitly defined illustrative encoder; no learned weights.

**Parameters:**

```json
{
  "features": [
    "mean",
    "std_ddof0",
    "min",
    "max"
  ],
  "coordinate_scaling": "none",
  "comparison": "euclidean"
}
```

### Interpretation and limits

- Permuting observations leaves this vector unchanged, even when temporal behavior changes completely.
- Features have different scales; this example uses no coordinate weighting. A production scaler must be fitted without test-data leakage.
- A metric on these feature vectors can be only a pseudometric on the original series when the representation loses information.

### Definition sources

- [NumPy: summary-statistic definitions](https://numpy.org/doc/stable/reference/routines.statistics.html)
- [Imported registry: named feature and comparison conventions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)
- [Exact illustrative inputs and encoder definitions](https://github.com/ZipengWu365/EchoTime/blob/main/tools/method_animation_data/feature_model_embedding.py)

<a id="stats_embedding_similarity"></a>
## Basic statistics embedding similarity · `stats_embedding_similarity`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Basic statistics embedding similarity: four-stage numerical explanation](../assets/method-animations/media/stats_embedding_similarity.gif)

[Static image](../assets/method-animations/media/stats_embedding_similarity.png) · [Inputs and full calculation trace](../assets/method-animations/traces/stats_embedding_similarity.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-stats_embedding_similarity)

Represent each series by its mean, population standard deviation, minimum and maximum. These four coordinates summarize level, spread and range; their order in the vector is fixed, while the original temporal order is discarded. Cosine compares vector direction and is defined here for nonzero feature vectors.

### Calculation

```text
s(x,y) = dot(phi(x),phi(y)) / (norm(phi(x))*norm(phi(y)))
```

1. Compute mean, population SD, minimum and maximum in that order.
2. Collect the computed coordinates in the same fixed order for both inputs.
3. Normalize by both vector lengths and sum coordinate products to obtain cosine similarity.
4. Interpret the score in this representation, accounting for the information it discards.

**Example similarity:** `0.99306157`. Computed from the explicitly defined illustrative encoder; no learned weights.

**Parameters:**

```json
{
  "features": [
    "mean",
    "std_ddof0",
    "min",
    "max"
  ],
  "coordinate_scaling": "none",
  "comparison": "cosine"
}
```

### Interpretation and limits

- Permuting observations leaves this vector unchanged, even when temporal behavior changes completely.
- Features have different scales; this example uses no coordinate weighting. A production scaler must be fitted without test-data leakage.
- Cosine ignores positive rescaling of the entire feature vector; 1-cosine is generally not a metric, and zero vectors require an explicit policy.

### Definition sources

- [NumPy: summary-statistic definitions](https://numpy.org/doc/stable/reference/routines.statistics.html)
- [Imported registry: named feature and comparison conventions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)
- [Exact illustrative inputs and encoder definitions](https://github.com/ZipengWu365/EchoTime/blob/main/tools/method_animation_data/feature_model_embedding.py)

<a id="robust_stats_embedding_distance"></a>
## Robust statistics embedding distance · `robust_stats_embedding_distance`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Robust statistics embedding distance: four-stage numerical explanation](../assets/method-animations/media/robust_stats_embedding_distance.gif)

[Static image](../assets/method-animations/media/robust_stats_embedding_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/robust_stats_embedding_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-robust_stats_embedding_distance)

Replace extrema and moments with the lower quartile, median, upper quartile and median absolute deviation. This explicit descriptor emphasizes the central distribution and reduces the influence of isolated extreme values. It does not preserve the timing of those values. Euclidean distance retains differences in both vector scale and coordinates.

### Calculation

```text
d(x,y) = sqrt(sum_j (phi_j(x)-phi_j(y))^2)
```

1. Calculate Q25, median, Q75 and unscaled median absolute deviation.
2. Collect the computed coordinates in the same fixed order for both inputs.
3. Take the Euclidean norm of the coordinate differences.
4. Interpret the score in this representation, accounting for the information it discards.

**Example distance:** `0.12641944`. Computed from the explicitly defined illustrative encoder; no learned weights.

**Parameters:**

```json
{
  "features": [
    "q25",
    "median",
    "q75",
    "unscaled_MAD"
  ],
  "quantile_method": "linear",
  "comparison": "euclidean"
}
```

### Interpretation and limits

- Robustness concerns these particular statistics, not immunity to arbitrary contamination or distribution shift.
- Quantiles use linear interpolation and MAD is unscaled; alternative conventions produce different vectors.
- A metric on these feature vectors can be only a pseudometric on the original series when the representation loses information.

### Definition sources

- [NumPy: summary-statistic definitions](https://numpy.org/doc/stable/reference/routines.statistics.html)
- [Imported registry: named feature and comparison conventions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)
- [Exact illustrative inputs and encoder definitions](https://github.com/ZipengWu365/EchoTime/blob/main/tools/method_animation_data/feature_model_embedding.py)

<a id="robust_stats_embedding_similarity"></a>
## Robust statistics embedding similarity · `robust_stats_embedding_similarity`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Robust statistics embedding similarity: four-stage numerical explanation](../assets/method-animations/media/robust_stats_embedding_similarity.gif)

[Static image](../assets/method-animations/media/robust_stats_embedding_similarity.png) · [Inputs and full calculation trace](../assets/method-animations/traces/robust_stats_embedding_similarity.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-robust_stats_embedding_similarity)

Replace extrema and moments with the lower quartile, median, upper quartile and median absolute deviation. This explicit descriptor emphasizes the central distribution and reduces the influence of isolated extreme values. It does not preserve the timing of those values. Cosine compares vector direction and is defined here for nonzero feature vectors.

### Calculation

```text
s(x,y) = dot(phi(x),phi(y)) / (norm(phi(x))*norm(phi(y)))
```

1. Calculate Q25, median, Q75 and unscaled median absolute deviation.
2. Collect the computed coordinates in the same fixed order for both inputs.
3. Normalize by both vector lengths and sum coordinate products to obtain cosine similarity.
4. Interpret the score in this representation, accounting for the information it discards.

**Example similarity:** `0.9949377`. Computed from the explicitly defined illustrative encoder; no learned weights.

**Parameters:**

```json
{
  "features": [
    "q25",
    "median",
    "q75",
    "unscaled_MAD"
  ],
  "quantile_method": "linear",
  "comparison": "cosine"
}
```

### Interpretation and limits

- Robustness concerns these particular statistics, not immunity to arbitrary contamination or distribution shift.
- Quantiles use linear interpolation and MAD is unscaled; alternative conventions produce different vectors.
- Cosine ignores positive rescaling of the entire feature vector; 1-cosine is generally not a metric, and zero vectors require an explicit policy.

### Definition sources

- [NumPy: summary-statistic definitions](https://numpy.org/doc/stable/reference/routines.statistics.html)
- [Imported registry: named feature and comparison conventions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)
- [Exact illustrative inputs and encoder definitions](https://github.com/ZipengWu365/EchoTime/blob/main/tools/method_animation_data/feature_model_embedding.py)

<a id="acf_embedding_distance"></a>
## Autocorrelation features embedding distance · `acf_embedding_distance`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Autocorrelation features embedding distance: four-stage numerical explanation](../assets/method-animations/media/acf_embedding_distance.gif)

[Static image](../assets/method-animations/media/acf_embedding_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/acf_embedding_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-acf_embedding_distance)

Center each series and compare it with delayed versions of itself. Six lag coordinates summarize repeated linear dependence. This example follows EchoTime's adjusted denominator, (n-lag) times the population variance, and omits the always-one lag-zero coordinate. Euclidean distance retains differences in both vector scale and coordinates.

### Calculation

```text
d(x,y) = sqrt(sum_j (phi_j(x)-phi_j(y))^2)
```

1. At each lag, sum centered lagged products and divide by (n-lag) times variance.
2. Collect the computed coordinates in the same fixed order for both inputs.
3. Take the Euclidean norm of the coordinate differences.
4. Interpret the score in this representation, accounting for the information it discards.

**Example distance:** `0.36880413`. Computed from the explicitly defined illustrative encoder; no learned weights.

**Parameters:**

```json
{
  "max_lag": 6,
  "denominator": "(n-lag)*population_variance",
  "lag_zero": "omitted",
  "comparison": "euclidean"
}
```

### Interpretation and limits

- Adjusted high-lag sample estimates need not remain inside [-1,1]; estimates are less reliable with fewer overlapping pairs.
- ACF drops the mean and amplitude scale and cannot fully identify nonlinear dependence or the original waveform.
- A metric on these feature vectors can be only a pseudometric on the original series when the representation loses information.

### Definition sources

- [EchoTime low-level implementation](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/similarity_methods.py)
- [statsmodels: ACF denominator and adjusted convention](https://www.statsmodels.org/stable/generated/statsmodels.tsa.stattools.acf.html)
- [Exact illustrative inputs and encoder definitions](https://github.com/ZipengWu365/EchoTime/blob/main/tools/method_animation_data/feature_model_embedding.py)

<a id="acf_embedding_similarity"></a>
## Autocorrelation features embedding similarity · `acf_embedding_similarity`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Autocorrelation features embedding similarity: four-stage numerical explanation](../assets/method-animations/media/acf_embedding_similarity.gif)

[Static image](../assets/method-animations/media/acf_embedding_similarity.png) · [Inputs and full calculation trace](../assets/method-animations/traces/acf_embedding_similarity.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-acf_embedding_similarity)

Center each series and compare it with delayed versions of itself. Six lag coordinates summarize repeated linear dependence. This example follows EchoTime's adjusted denominator, (n-lag) times the population variance, and omits the always-one lag-zero coordinate. Cosine compares vector direction and is defined here for nonzero feature vectors.

### Calculation

```text
s(x,y) = dot(phi(x),phi(y)) / (norm(phi(x))*norm(phi(y)))
```

1. At each lag, sum centered lagged products and divide by (n-lag) times variance.
2. Collect the computed coordinates in the same fixed order for both inputs.
3. Normalize by both vector lengths and sum coordinate products to obtain cosine similarity.
4. Interpret the score in this representation, accounting for the information it discards.

**Example similarity:** `0.97144913`. Computed from the explicitly defined illustrative encoder; no learned weights.

**Parameters:**

```json
{
  "max_lag": 6,
  "denominator": "(n-lag)*population_variance",
  "lag_zero": "omitted",
  "comparison": "cosine"
}
```

### Interpretation and limits

- Adjusted high-lag sample estimates need not remain inside [-1,1]; estimates are less reliable with fewer overlapping pairs.
- ACF drops the mean and amplitude scale and cannot fully identify nonlinear dependence or the original waveform.
- Cosine ignores positive rescaling of the entire feature vector; 1-cosine is generally not a metric, and zero vectors require an explicit policy.

### Definition sources

- [EchoTime low-level implementation](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/similarity_methods.py)
- [statsmodels: ACF denominator and adjusted convention](https://www.statsmodels.org/stable/generated/statsmodels.tsa.stattools.acf.html)
- [Exact illustrative inputs and encoder definitions](https://github.com/ZipengWu365/EchoTime/blob/main/tools/method_animation_data/feature_model_embedding.py)

<a id="wavelet_embedding_distance"></a>
## Coarse Haar coefficients embedding distance · `wavelet_embedding_distance`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Coarse Haar coefficients embedding distance: four-stage numerical explanation](../assets/method-animations/media/wavelet_embedding_distance.gif)

[Static image](../assets/method-animations/media/wavelet_embedding_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/wavelet_embedding_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-wavelet_embedding_distance)

Recursively average and difference adjacent pairs with orthonormal Haar scaling. Keep the coarsest average and the next three detail levels: eight of the 16 coefficients. Comparing this vector emphasizes retained scales while deliberately discarding the finest eight detail coefficients. Euclidean distance retains differences in both vector scale and coordinates.

### Calculation

```text
d(x,y) = sqrt(sum_j (phi_j(x)-phi_j(y))^2)
```

1. Apply Haar pair averages/differences recursively and retain [A4,D4,D3,D2].
2. Collect the computed coordinates in the same fixed order for both inputs.
3. Take the Euclidean norm of the coordinate differences.
4. Interpret the score in this representation, accounting for the information it discards.

**Example distance:** `1.586823`. Computed from the explicitly defined illustrative encoder; no learned weights.

**Parameters:**

```json
{
  "wavelet": "orthonormal Haar",
  "length": 16,
  "coefficient_order": "A4,D4,D3,D2,D1",
  "retained": 8,
  "boundary": "no padding",
  "comparison": "euclidean"
}
```

### Interpretation and limits

- This is a truncated transform; different high-frequency details can produce exactly the same retained vector.
- Haar coefficients depend on alignment and boundary handling. Here the length is a power of two and no padding is needed.
- A metric on these feature vectors can be only a pseudometric on the original series when the representation loses information.

### Definition sources

- [PyWavelets: Haar approximation and detail coefficients](https://pywavelets.readthedocs.io/en/latest/ref/dwt-discrete-wavelet-transform.html)
- [Imported registry: named feature and comparison conventions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)
- [Exact illustrative inputs and encoder definitions](https://github.com/ZipengWu365/EchoTime/blob/main/tools/method_animation_data/feature_model_embedding.py)

<a id="wavelet_embedding_similarity"></a>
## Coarse Haar coefficients embedding similarity · `wavelet_embedding_similarity`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Coarse Haar coefficients embedding similarity: four-stage numerical explanation](../assets/method-animations/media/wavelet_embedding_similarity.gif)

[Static image](../assets/method-animations/media/wavelet_embedding_similarity.png) · [Inputs and full calculation trace](../assets/method-animations/traces/wavelet_embedding_similarity.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-wavelet_embedding_similarity)

Recursively average and difference adjacent pairs with orthonormal Haar scaling. Keep the coarsest average and the next three detail levels: eight of the 16 coefficients. Comparing this vector emphasizes retained scales while deliberately discarding the finest eight detail coefficients. Cosine compares vector direction and is defined here for nonzero feature vectors.

### Calculation

```text
s(x,y) = dot(phi(x),phi(y)) / (norm(phi(x))*norm(phi(y)))
```

1. Apply Haar pair averages/differences recursively and retain [A4,D4,D3,D2].
2. Collect the computed coordinates in the same fixed order for both inputs.
3. Normalize by both vector lengths and sum coordinate products to obtain cosine similarity.
4. Interpret the score in this representation, accounting for the information it discards.

**Example similarity:** `0.80704365`. Computed from the explicitly defined illustrative encoder; no learned weights.

**Parameters:**

```json
{
  "wavelet": "orthonormal Haar",
  "length": 16,
  "coefficient_order": "A4,D4,D3,D2,D1",
  "retained": 8,
  "boundary": "no padding",
  "comparison": "cosine"
}
```

### Interpretation and limits

- This is a truncated transform; different high-frequency details can produce exactly the same retained vector.
- Haar coefficients depend on alignment and boundary handling. Here the length is a power of two and no padding is needed.
- Cosine ignores positive rescaling of the entire feature vector; 1-cosine is generally not a metric, and zero vectors require an explicit policy.

### Definition sources

- [PyWavelets: Haar approximation and detail coefficients](https://pywavelets.readthedocs.io/en/latest/ref/dwt-discrete-wavelet-transform.html)
- [Imported registry: named feature and comparison conventions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)
- [Exact illustrative inputs and encoder definitions](https://github.com/ZipengWu365/EchoTime/blob/main/tools/method_animation_data/feature_model_embedding.py)

<a id="histogram_embedding_distance"></a>
## Value histograms embedding distance · `histogram_embedding_distance`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Value histograms embedding distance: four-stage numerical explanation](../assets/method-animations/media/histogram_embedding_distance.gif)

[Static image](../assets/method-animations/media/histogram_embedding_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/histogram_embedding_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-histogram_embedding_distance)

Count observations in seven shared, fixed value intervals and divide by the sample count. The two probability vectors describe how often values occur. Shared edges make the coordinates comparable; all temporal ordering is intentionally removed. Euclidean distance retains differences in both vector scale and coordinates.

### Calculation

```text
d(x,y) = sqrt(sum_j (phi_j(x)-phi_j(y))^2)
```

1. Use identical bin edges for both inputs and normalize counts into bin probabilities.
2. Collect the computed coordinates in the same fixed order for both inputs.
3. Take the Euclidean norm of the coordinate differences.
4. Interpret the score in this representation, accounting for the information it discards.

**Example distance:** `0.33071891`. Computed from the explicitly defined illustrative encoder; no learned weights.

**Parameters:**

```json
{
  "edges": [
    -1.5,
    -1.0,
    -0.5,
    0.0,
    0.5,
    1.0,
    1.5,
    2.0
  ],
  "normalization": "probability mass, not density",
  "comparison": "euclidean"
}
```

### Interpretation and limits

- Separate automatic binning can make coordinate-wise comparison invalid; the edges must be shared.
- Values within one bin are indistinguishable, and permuted sequences have identical histograms.
- A metric on these feature vectors can be only a pseudometric on the original series when the representation loses information.

### Definition sources

- [NumPy: histogram bins and normalization](https://numpy.org/doc/stable/reference/generated/numpy.histogram.html)
- [Imported registry: named feature and comparison conventions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)
- [Exact illustrative inputs and encoder definitions](https://github.com/ZipengWu365/EchoTime/blob/main/tools/method_animation_data/feature_model_embedding.py)

<a id="histogram_embedding_similarity"></a>
## Value histograms embedding similarity · `histogram_embedding_similarity`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Value histograms embedding similarity: four-stage numerical explanation](../assets/method-animations/media/histogram_embedding_similarity.gif)

[Static image](../assets/method-animations/media/histogram_embedding_similarity.png) · [Inputs and full calculation trace](../assets/method-animations/traces/histogram_embedding_similarity.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-histogram_embedding_similarity)

Count observations in seven shared, fixed value intervals and divide by the sample count. The two probability vectors describe how often values occur. Shared edges make the coordinates comparable; all temporal ordering is intentionally removed. Cosine compares vector direction and is defined here for nonzero feature vectors.

### Calculation

```text
s(x,y) = dot(phi(x),phi(y)) / (norm(phi(x))*norm(phi(y)))
```

1. Use identical bin edges for both inputs and normalize counts into bin probabilities.
2. Collect the computed coordinates in the same fixed order for both inputs.
3. Normalize by both vector lengths and sum coordinate products to obtain cosine similarity.
4. Interpret the score in this representation, accounting for the information it discards.

**Example similarity:** `0.77866111`. Computed from the explicitly defined illustrative encoder; no learned weights.

**Parameters:**

```json
{
  "edges": [
    -1.5,
    -1.0,
    -0.5,
    0.0,
    0.5,
    1.0,
    1.5,
    2.0
  ],
  "normalization": "probability mass, not density",
  "comparison": "cosine"
}
```

### Interpretation and limits

- Separate automatic binning can make coordinate-wise comparison invalid; the edges must be shared.
- Values within one bin are indistinguishable, and permuted sequences have identical histograms.
- Cosine ignores positive rescaling of the entire feature vector; 1-cosine is generally not a metric, and zero vectors require an explicit policy.

### Definition sources

- [NumPy: histogram bins and normalization](https://numpy.org/doc/stable/reference/generated/numpy.histogram.html)
- [Imported registry: named feature and comparison conventions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)
- [Exact illustrative inputs and encoder definitions](https://github.com/ZipengWu365/EchoTime/blob/main/tools/method_animation_data/feature_model_embedding.py)

<a id="periodogram_embedding_distance"></a>
## Normalized FFT-bin powers embedding distance · `periodogram_embedding_distance`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Normalized FFT-bin powers embedding distance: four-stage numerical explanation](../assets/method-animations/media/periodogram_embedding_distance.gif)

[Static image](../assets/method-animations/media/periodogram_embedding_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/periodogram_embedding_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-periodogram_embedding_distance)

Square the real-FFT magnitudes and normalize their sum to one. EchoTime compares these power-share vectors with Euclidean distance. The example retains all nine bins and the mean-related DC component, so every coordinate represents a share of this particular discrete power convention. Euclidean distance retains differences in both vector scale and coordinates.

### Calculation

```text
d(x,y) = sqrt(sum_j (phi_j(x)-phi_j(y))^2)
```

1. Square each rFFT magnitude, then divide by the sum over all retained nonnegative-frequency bins.
2. Collect the computed coordinates in the same fixed order for both inputs.
3. Take the Euclidean norm of the coordinate differences.
4. Interpret the score in this representation, accounting for the information it discards.

**Example distance:** `0.13173288`. Computed from the explicitly defined illustrative encoder; no learned weights.

**Parameters:**

```json
{
  "n_coeffs": 9,
  "normalization": "divide rFFT squared magnitudes by their sum",
  "detrend": false,
  "one_sided_doubling": false,
  "comparison": "euclidean"
}
```

### Interpretation and limits

- This is EchoTime's normalized rFFT-bin convention: no detrending, window, or one-sided interior-bin doubling. It is not a physical-density PSD estimate.
- Normalization discards total power and phase; positive amplitude rescaling alone leaves this representation unchanged.
- A metric on these feature vectors can be only a pseudometric on the original series when the representation loses information.

### Definition sources

- [EchoTime low-level implementation](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/similarity_methods.py)
- [NumPy: real-input discrete Fourier transform](https://numpy.org/doc/stable/reference/generated/numpy.fft.rfft.html)
- [Exact illustrative inputs and encoder definitions](https://github.com/ZipengWu365/EchoTime/blob/main/tools/method_animation_data/feature_model_embedding.py)

<a id="periodogram_embedding_similarity"></a>
## Normalized FFT-bin powers embedding similarity · `periodogram_embedding_similarity`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Normalized FFT-bin powers embedding similarity: four-stage numerical explanation](../assets/method-animations/media/periodogram_embedding_similarity.gif)

[Static image](../assets/method-animations/media/periodogram_embedding_similarity.png) · [Inputs and full calculation trace](../assets/method-animations/traces/periodogram_embedding_similarity.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-periodogram_embedding_similarity)

Square the real-FFT magnitudes and normalize their sum to one. EchoTime compares these power-share vectors with Euclidean distance. The example retains all nine bins and the mean-related DC component, so every coordinate represents a share of this particular discrete power convention. Cosine compares vector direction and is defined here for nonzero feature vectors.

### Calculation

```text
s(x,y) = dot(phi(x),phi(y)) / (norm(phi(x))*norm(phi(y)))
```

1. Square each rFFT magnitude, then divide by the sum over all retained nonnegative-frequency bins.
2. Collect the computed coordinates in the same fixed order for both inputs.
3. Normalize by both vector lengths and sum coordinate products to obtain cosine similarity.
4. Interpret the score in this representation, accounting for the information it discards.

**Example similarity:** `0.9816434`. Computed from the explicitly defined illustrative encoder; no learned weights.

**Parameters:**

```json
{
  "n_coeffs": 9,
  "normalization": "divide rFFT squared magnitudes by their sum",
  "detrend": false,
  "one_sided_doubling": false,
  "comparison": "cosine"
}
```

### Interpretation and limits

- This is EchoTime's normalized rFFT-bin convention: no detrending, window, or one-sided interior-bin doubling. It is not a physical-density PSD estimate.
- Normalization discards total power and phase; positive amplitude rescaling alone leaves this representation unchanged.
- Cosine ignores positive rescaling of the entire feature vector; 1-cosine is generally not a metric, and zero vectors require an explicit policy.

### Definition sources

- [EchoTime low-level implementation](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/similarity_methods.py)
- [NumPy: real-input discrete Fourier transform](https://numpy.org/doc/stable/reference/generated/numpy.fft.rfft.html)
- [Exact illustrative inputs and encoder definitions](https://github.com/ZipengWu365/EchoTime/blob/main/tools/method_animation_data/feature_model_embedding.py)

<a id="trend_embedding_distance"></a>
## Linear trend features embedding distance · `trend_embedding_distance`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Linear trend features embedding distance: four-stage numerical explanation](../assets/method-animations/media/trend_embedding_distance.gif)

[Static image](../assets/method-animations/media/trend_embedding_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/trend_embedding_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-trend_embedding_distance)

Fit an ordinary least-squares line to each series on the sample-index axis. Compare the intercept, slope and population standard deviation of residuals. This is EchoTime's three-coordinate trend description; it retains overall direction and unexplained variation while compressing local structure. Euclidean distance retains differences in both vector scale and coordinates.

### Calculation

```text
d(x,y) = sqrt(sum_j (phi_j(x)-phi_j(y))^2)
```

1. Fit x_t = intercept + slope*t and append the residual population SD.
2. Collect the computed coordinates in the same fixed order for both inputs.
3. Take the Euclidean norm of the coordinate differences.
4. Interpret the score in this representation, accounting for the information it discards.

**Example distance:** `0.11805668`. Computed from the explicitly defined illustrative encoder; no learned weights.

**Parameters:**

```json
{
  "time_axis": "sample index 0..15",
  "fit": "ordinary least squares",
  "residual_std_ddof": 0,
  "features": [
    "intercept",
    "slope",
    "residual_std"
  ],
  "comparison": "euclidean"
}
```

### Interpretation and limits

- The slope uses sample index, so changing the sampling interval changes its interpretation; physical-time comparisons require consistent units.
- Intercept, slope and residual SD have different scales. Curved trends and different residual patterns can share the same vector.
- A metric on these feature vectors can be only a pseudometric on the original series when the representation loses information.

### Definition sources

- [EchoTime low-level implementation](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/similarity_methods.py)
- [Exact illustrative inputs and encoder definitions](https://github.com/ZipengWu365/EchoTime/blob/main/tools/method_animation_data/feature_model_embedding.py)

<a id="trend_embedding_similarity"></a>
## Linear trend features embedding similarity · `trend_embedding_similarity`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Linear trend features embedding similarity: four-stage numerical explanation](../assets/method-animations/media/trend_embedding_similarity.gif)

[Static image](../assets/method-animations/media/trend_embedding_similarity.png) · [Inputs and full calculation trace](../assets/method-animations/traces/trend_embedding_similarity.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-trend_embedding_similarity)

Fit an ordinary least-squares line to each series on the sample-index axis. Compare the intercept, slope and population standard deviation of residuals. This is EchoTime's three-coordinate trend description; it retains overall direction and unexplained variation while compressing local structure. Cosine compares vector direction and is defined here for nonzero feature vectors.

### Calculation

```text
s(x,y) = dot(phi(x),phi(y)) / (norm(phi(x))*norm(phi(y)))
```

1. Fit x_t = intercept + slope*t and append the residual population SD.
2. Collect the computed coordinates in the same fixed order for both inputs.
3. Normalize by both vector lengths and sum coordinate products to obtain cosine similarity.
4. Interpret the score in this representation, accounting for the information it discards.

**Example similarity:** `0.99811962`. Computed from the explicitly defined illustrative encoder; no learned weights.

**Parameters:**

```json
{
  "time_axis": "sample index 0..15",
  "fit": "ordinary least squares",
  "residual_std_ddof": 0,
  "features": [
    "intercept",
    "slope",
    "residual_std"
  ],
  "comparison": "cosine"
}
```

### Interpretation and limits

- The slope uses sample index, so changing the sampling interval changes its interpretation; physical-time comparisons require consistent units.
- Intercept, slope and residual SD have different scales. Curved trends and different residual patterns can share the same vector.
- Cosine ignores positive rescaling of the entire feature vector; 1-cosine is generally not a metric, and zero vectors require an explicit policy.

### Definition sources

- [EchoTime low-level implementation](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/similarity_methods.py)
- [Exact illustrative inputs and encoder definitions](https://github.com/ZipengWu365/EchoTime/blob/main/tools/method_animation_data/feature_model_embedding.py)

<a id="random_projection_embedding_distance"></a>
## Fixed Gaussian projection embedding distance · `random_projection_embedding_distance`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Fixed Gaussian projection embedding distance: four-stage numerical explanation](../assets/method-animations/media/random_projection_embedding_distance.gif)

[Static image](../assets/method-animations/media/random_projection_embedding_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/random_projection_embedding_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-random_projection_embedding_distance)

Multiply both 16-coordinate inputs by the same six-by-16 Gaussian matrix. Each output coordinate is a weighted sum of all observations. The matrix is fixed by an explicit random seed, allowing the comparison to be reproduced without fitting a neural encoder. Euclidean distance retains differences in both vector scale and coordinates.

### Calculation

```text
d(x,y) = sqrt(sum_j (phi_j(x)-phi_j(y))^2)
```

1. Use the same fixed matrix with entries N(0,1/6) to project both inputs to six dimensions.
2. Collect the computed coordinates in the same fixed order for both inputs.
3. Take the Euclidean norm of the coordinate differences.
4. Interpret the score in this representation, accounting for the information it discards.

**Example distance:** `2.1747811`. Computed from the explicitly defined illustrative encoder; no learned weights.

**Parameters:**

```json
{
  "seed": 20261029,
  "matrix_shape": [
    6,
    16
  ],
  "entry_variance": 0.16666666666666666,
  "matrix": [
    [
      -0.5194508388046408,
      0.6925531409100528,
      0.5276738178253589,
      0.3421103162417348,
      -0.24189739800758292,
      -0.9318042670330671,
      -0.34699445019019953,
      0.14895157038933,
      0.6577606001663231,
      -0.21587247502476686,
      -0.2105641686898666,
      -0.015183263110597449,
      -0.20443004209346777,
      -0.10526240498773033,
      -0.5486230062454652,
      0.4718299455848165
    ],
    [
      0.2327057158176952,
      0.6454625109247026,
      -0.12318259251046923,
      0.25288704457474365,
      0.5299530066457878,
      0.14748919107826164,
      -0.5529611921267462,
      -0.7973348966527448,
      -0.08858696791282737,
      0.3087051680423722,
      -0.007836755555181388,
      0.019690312134448135,
      0.006657913594121614,
      0.3019453761132193,
      -0.19151184428095228,
      -0.13148287000823003
    ],
    [
      0.21955486202821017,
      0.48781296520432166,
      0.07854972933328519,
      0.02919957197589381,
      0.6884227119244153,
      -0.09857667067434531,
      -0.5437985569677152,
      -0.4491742559455326,
      0.08120241246922642,
      0.3630345341848169,
      0.30908359446022704,
      -0.7365370367941714,
      0.15527484782427062,
      -0.4016272660891914,
      -0.12859587242424278,
      -0.5582775404109902
    ],
    [
      -0.44441214068371343,
      -0.6466959020726512,
      -0.08407162511751691,
      0.03746271400150741,
      0.6884879939914507,
      0.22936749259862166,
      -0.019760913537307537,
      0.2904130430090459,
      0.15322119753002061,
      -0.225364493051222,
      0.49494073969284363,
      -0.2821395369092543,
      0.41034750400122044,
      -0.16927341099846036,
      -0.07673290479639887,
      0.12944873559450343
    ],
    [
      -0.51820184901937,
      -0.25613690547027307,
      0.6864569705061614,
      0.11672156402718992,
      0.12811765966664293,
      0.4888237591453126,
      0.6243619724292387,
      0.10779096348337862,
      -0.24638569673590888,
      0.35934223480128535,
      0.31266069712623906,
      0.42222017603534623,
      -0.42806978292645914,
      0.6200435544376961,
      -0.32300884834046717,
      0.31090852239967715
    ],
    [
      -1.0255688097145366,
      0.006464660794459475,
      0.037491746873668665,
      -0.2758645415506253,
      -0.17787689637825516,
      -0.1919426644991183,
      -0.23769543055234207,
      -0.16238956597387602,
      0.05048832099679738,
      -0.24592874184414845,
      0.007701695534513878,
      0.07873697208976303,
      -0.4160840825154048,
      0.5885124515203,
      0.18272399200616546,
      0.17656027328524054
    ]
  ],
  "comparison": "euclidean"
}
```

### Interpretation and limits

- The six-dimensional example has no asserted distortion guarantee. Johnson-Lindenstrauss guarantees require dimensions and probability assumptions tied to a finite point set.
- Changing the random seed changes the representation; a shared matrix and identical input length/order are essential.
- A metric on these feature vectors can be only a pseudometric on the original series when the representation loses information.

### Definition sources

- [scikit-learn: Gaussian random projection](https://scikit-learn.org/stable/modules/random_projection.html)
- [Exact illustrative inputs and encoder definitions](https://github.com/ZipengWu365/EchoTime/blob/main/tools/method_animation_data/feature_model_embedding.py)

<a id="random_projection_embedding_similarity"></a>
## Fixed Gaussian projection embedding similarity · `random_projection_embedding_similarity`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Fixed Gaussian projection embedding similarity: four-stage numerical explanation](../assets/method-animations/media/random_projection_embedding_similarity.gif)

[Static image](../assets/method-animations/media/random_projection_embedding_similarity.png) · [Inputs and full calculation trace](../assets/method-animations/traces/random_projection_embedding_similarity.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-random_projection_embedding_similarity)

Multiply both 16-coordinate inputs by the same six-by-16 Gaussian matrix. Each output coordinate is a weighted sum of all observations. The matrix is fixed by an explicit random seed, allowing the comparison to be reproduced without fitting a neural encoder. Cosine compares vector direction and is defined here for nonzero feature vectors.

### Calculation

```text
s(x,y) = dot(phi(x),phi(y)) / (norm(phi(x))*norm(phi(y)))
```

1. Use the same fixed matrix with entries N(0,1/6) to project both inputs to six dimensions.
2. Collect the computed coordinates in the same fixed order for both inputs.
3. Normalize by both vector lengths and sum coordinate products to obtain cosine similarity.
4. Interpret the score in this representation, accounting for the information it discards.

**Example similarity:** `0.68863331`. Computed from the explicitly defined illustrative encoder; no learned weights.

**Parameters:**

```json
{
  "seed": 20261029,
  "matrix_shape": [
    6,
    16
  ],
  "entry_variance": 0.16666666666666666,
  "matrix": [
    [
      -0.5194508388046408,
      0.6925531409100528,
      0.5276738178253589,
      0.3421103162417348,
      -0.24189739800758292,
      -0.9318042670330671,
      -0.34699445019019953,
      0.14895157038933,
      0.6577606001663231,
      -0.21587247502476686,
      -0.2105641686898666,
      -0.015183263110597449,
      -0.20443004209346777,
      -0.10526240498773033,
      -0.5486230062454652,
      0.4718299455848165
    ],
    [
      0.2327057158176952,
      0.6454625109247026,
      -0.12318259251046923,
      0.25288704457474365,
      0.5299530066457878,
      0.14748919107826164,
      -0.5529611921267462,
      -0.7973348966527448,
      -0.08858696791282737,
      0.3087051680423722,
      -0.007836755555181388,
      0.019690312134448135,
      0.006657913594121614,
      0.3019453761132193,
      -0.19151184428095228,
      -0.13148287000823003
    ],
    [
      0.21955486202821017,
      0.48781296520432166,
      0.07854972933328519,
      0.02919957197589381,
      0.6884227119244153,
      -0.09857667067434531,
      -0.5437985569677152,
      -0.4491742559455326,
      0.08120241246922642,
      0.3630345341848169,
      0.30908359446022704,
      -0.7365370367941714,
      0.15527484782427062,
      -0.4016272660891914,
      -0.12859587242424278,
      -0.5582775404109902
    ],
    [
      -0.44441214068371343,
      -0.6466959020726512,
      -0.08407162511751691,
      0.03746271400150741,
      0.6884879939914507,
      0.22936749259862166,
      -0.019760913537307537,
      0.2904130430090459,
      0.15322119753002061,
      -0.225364493051222,
      0.49494073969284363,
      -0.2821395369092543,
      0.41034750400122044,
      -0.16927341099846036,
      -0.07673290479639887,
      0.12944873559450343
    ],
    [
      -0.51820184901937,
      -0.25613690547027307,
      0.6864569705061614,
      0.11672156402718992,
      0.12811765966664293,
      0.4888237591453126,
      0.6243619724292387,
      0.10779096348337862,
      -0.24638569673590888,
      0.35934223480128535,
      0.31266069712623906,
      0.42222017603534623,
      -0.42806978292645914,
      0.6200435544376961,
      -0.32300884834046717,
      0.31090852239967715
    ],
    [
      -1.0255688097145366,
      0.006464660794459475,
      0.037491746873668665,
      -0.2758645415506253,
      -0.17787689637825516,
      -0.1919426644991183,
      -0.23769543055234207,
      -0.16238956597387602,
      0.05048832099679738,
      -0.24592874184414845,
      0.007701695534513878,
      0.07873697208976303,
      -0.4160840825154048,
      0.5885124515203,
      0.18272399200616546,
      0.17656027328524054
    ]
  ],
  "comparison": "cosine"
}
```

### Interpretation and limits

- The six-dimensional example has no asserted distortion guarantee. Johnson-Lindenstrauss guarantees require dimensions and probability assumptions tied to a finite point set.
- Changing the random seed changes the representation; a shared matrix and identical input length/order are essential.
- Cosine ignores positive rescaling of the entire feature vector; 1-cosine is generally not a metric, and zero vectors require an explicit policy.

### Definition sources

- [scikit-learn: Gaussian random projection](https://scikit-learn.org/stable/modules/random_projection.html)
- [Exact illustrative inputs and encoder definitions](https://github.com/ZipengWu365/EchoTime/blob/main/tools/method_animation_data/feature_model_embedding.py)

<a id="identity_embedding_distance"></a>
## Identity-resample features embedding distance · `identity_embedding_distance`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Identity-resample features embedding distance: four-stage numerical explanation](../assets/method-animations/media/identity_embedding_distance.gif)

[Static image](../assets/method-animations/media/identity_embedding_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/identity_embedding_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-identity_embedding_distance)

Linearly interpolate each series onto the same eight-point normalized-time grid and use the samples themselves as coordinates. This explicit identity-resample adapter aligns the representation length without learning a latent model or aligning local events. Euclidean distance retains differences in both vector scale and coordinates.

### Calculation

```text
d(x,y) = sqrt(sum_j (phi_j(x)-phi_j(y))^2)
```

1. Map each span to [0,1] and linearly interpolate at eight shared grid positions.
2. Collect the computed coordinates in the same fixed order for both inputs.
3. Take the Euclidean norm of the coordinate differences.
4. Interpret the score in this representation, accounting for the information it discards.

**Example distance:** `0.9749464`. Computed from the explicitly defined illustrative encoder; no learned weights.

**Parameters:**

```json
{
  "n_points": 8,
  "interpolation": "linear",
  "grid": "independent normalized spans [0,1]",
  "comparison": "euclidean"
}
```

### Interpretation and limits

- Normalizing time spans discards absolute duration unless it is retained separately.
- Interpolation can miss or smooth brief events; it provides no invariance to arbitrary local timing changes.
- A metric on these feature vectors can be only a pseudometric on the original series when the representation loses information.

### Definition sources

- [Imported registry: named feature and comparison conventions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)
- [NumPy: one-dimensional linear interpolation](https://numpy.org/doc/stable/reference/generated/numpy.interp.html)
- [Exact illustrative inputs and encoder definitions](https://github.com/ZipengWu365/EchoTime/blob/main/tools/method_animation_data/feature_model_embedding.py)

<a id="identity_embedding_similarity"></a>
## Identity-resample features embedding similarity · `identity_embedding_similarity`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Identity-resample features embedding similarity: four-stage numerical explanation](../assets/method-animations/media/identity_embedding_similarity.gif)

[Static image](../assets/method-animations/media/identity_embedding_similarity.png) · [Inputs and full calculation trace](../assets/method-animations/traces/identity_embedding_similarity.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-identity_embedding_similarity)

Linearly interpolate each series onto the same eight-point normalized-time grid and use the samples themselves as coordinates. This explicit identity-resample adapter aligns the representation length without learning a latent model or aligning local events. Cosine compares vector direction and is defined here for nonzero feature vectors.

### Calculation

```text
s(x,y) = dot(phi(x),phi(y)) / (norm(phi(x))*norm(phi(y)))
```

1. Map each span to [0,1] and linearly interpolate at eight shared grid positions.
2. Collect the computed coordinates in the same fixed order for both inputs.
3. Normalize by both vector lengths and sum coordinate products to obtain cosine similarity.
4. Interpret the score in this representation, accounting for the information it discards.

**Example similarity:** `0.84096008`. Computed from the explicitly defined illustrative encoder; no learned weights.

**Parameters:**

```json
{
  "n_points": 8,
  "interpolation": "linear",
  "grid": "independent normalized spans [0,1]",
  "comparison": "cosine"
}
```

### Interpretation and limits

- Normalizing time spans discards absolute duration unless it is retained separately.
- Interpolation can miss or smooth brief events; it provides no invariance to arbitrary local timing changes.
- Cosine ignores positive rescaling of the entire feature vector; 1-cosine is generally not a metric, and zero vectors require an explicit policy.

### Definition sources

- [Imported registry: named feature and comparison conventions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)
- [NumPy: one-dimensional linear interpolation](https://numpy.org/doc/stable/reference/generated/numpy.interp.html)
- [Exact illustrative inputs and encoder definitions](https://github.com/ZipengWu365/EchoTime/blob/main/tools/method_animation_data/feature_model_embedding.py)
