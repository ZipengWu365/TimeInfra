# Explicit features

[All animation families](README.md) · [Existing web Methods Atlas](https://timeinfra.tech/echotime/guide/methods.html#method-animations)

The values below belong to the documented synthetic example. Animation coverage and EchoTime API coverage are separate.

- [Basic statistics distance](#stats_distance)
- [Robust statistics distance](#robust_stats_distance)
- [Autocorrelation features distance](#acf_distance)
- [Fourier-magnitude cosine similarity](#spectral_cosine_similarity)
- [Fourier-magnitude cosine distance](#spectral_distance)
- [Normalized FFT-bin powers distance](#periodogram_distance)
- [PAA block means distance](#paa_distance)
- [Full Haar coefficient distance](#dwt_distance)
- [Value histograms distance](#histogram_distance)
- [Permutation-entropy distance](#permutation_entropy_distance)
- [Ordinal-pattern JS distance](#ordinal_pattern_js_distance)
- [Linear trend features distance](#trend_distance)
- [SAX Hamming distance](#sax_hamming_distance)
- [SAX MINDIST lower bound](#sax_mindist)
- [Bag-of-patterns cosine similarity](#bag_of_patterns_cosine_similarity)
- [Bag-of-patterns cosine distance](#bag_of_patterns_distance)
- [Independent-channel basic statistics distance](#independent_stats_distance)
- [Independent-channel paa block means distance](#independent_paa_distance)

<a id="stats_distance"></a>
## Basic statistics distance · `stats_distance`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Possible addition

![Basic statistics distance: four-stage numerical explanation](../assets/method-animations/media/stats_distance.gif)

[Static image](../assets/method-animations/media/stats_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/stats_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-stats_distance)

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

<a id="robust_stats_distance"></a>
## Robust statistics distance · `robust_stats_distance`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Possible addition

![Robust statistics distance: four-stage numerical explanation](../assets/method-animations/media/robust_stats_distance.gif)

[Static image](../assets/method-animations/media/robust_stats_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/robust_stats_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-robust_stats_distance)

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

<a id="acf_distance"></a>
## Autocorrelation features distance · `acf_distance`

**Demonstration:** Checked against EchoTime

**EchoTime coverage:** Implemented in EchoTime · `acf_distance`

![Autocorrelation features distance: four-stage numerical explanation](../assets/method-animations/media/acf_distance.gif)

[Static image](../assets/method-animations/media/acf_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/acf_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-acf_distance)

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

<a id="spectral_cosine_similarity"></a>
## Fourier-magnitude cosine similarity · `spectral_cosine_similarity`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Conceptually covered · `spectral_similarity`

![Fourier-magnitude cosine similarity: four-stage numerical explanation](../assets/method-animations/media/spectral_cosine_similarity.gif)

[Static image](../assets/method-animations/media/spectral_cosine_similarity.png) · [Inputs and full calculation trace](../assets/method-animations/traces/spectral_cosine_similarity.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-spectral_cosine_similarity)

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

<a id="spectral_distance"></a>
## Fourier-magnitude cosine distance · `spectral_distance`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Possible addition

![Fourier-magnitude cosine distance: four-stage numerical explanation](../assets/method-animations/media/spectral_distance.gif)

[Static image](../assets/method-animations/media/spectral_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/spectral_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-spectral_distance)

Project the series onto sine and cosine bases, combine the real and imaginary parts into magnitudes, and compare the resulting frequency bins. The example retains all nine nonnegative-frequency bins of a length-16 real transform, including the DC bin. Cosine compares vector direction and is defined here for nonzero feature vectors.

### Calculation

```text
d(x,y) = 1 - dot(phi(x),phi(y)) / (norm(phi(x))*norm(phi(y)))
```

1. Compute the unnormalized real FFT and retain the magnitude of each bin.
2. Collect the computed coordinates in the same fixed order for both inputs.
3. Compute cosine similarity, then subtract it from one.
4. Interpret the score in this representation, accounting for the information it discards.

**Example distance:** `0.021821236`. Computed from the explicitly defined illustrative encoder; no learned weights.

**Parameters:**

```json
{
  "fft": "rfft",
  "normalization": "backward",
  "n_bins": 9,
  "include_DC": true,
  "comparison": "one_minus_cosine"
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

<a id="periodogram_distance"></a>
## Normalized FFT-bin powers distance · `periodogram_distance`

**Demonstration:** Checked against EchoTime

**EchoTime coverage:** Implemented in EchoTime · `periodogram_distance`

![Normalized FFT-bin powers distance: four-stage numerical explanation](../assets/method-animations/media/periodogram_distance.gif)

[Static image](../assets/method-animations/media/periodogram_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/periodogram_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-periodogram_distance)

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

<a id="paa_distance"></a>
## PAA block means distance · `paa_distance`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Possible addition

![PAA block means distance: four-stage numerical explanation](../assets/method-animations/media/paa_distance.gif)

[Static image](../assets/method-animations/media/paa_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/paa_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-paa_distance)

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

<a id="dwt_distance"></a>
## Full Haar coefficient distance · `dwt_distance`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Possible addition

![Full Haar coefficient distance: four-stage numerical explanation](../assets/method-animations/media/dwt_distance.gif)

[Static image](../assets/method-animations/media/dwt_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/dwt_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-dwt_distance)

Apply the complete orthonormal Haar transform and compare all coefficients. The animation separates pair averages and details across four levels. With every coefficient retained and no boundary padding, the resulting Euclidean distance equals the raw-sample Euclidean distance by norm preservation.

### Calculation

```text
d = ||W_Haar x - W_Haar y||_2 = ||x-y||_2 (complete orthonormal transform)
```

1. Use equal-length inputs of length 16, so Haar pairs need no padding.
2. Recursively form orthonormal pair sums and differences at four levels.
3. Collect all 16 coefficients in [A4,D4,D3,D2,D1] order.
4. Take their Euclidean distance and verify equality with raw Euclidean distance.

**Example distance:** `1.9325587`. Full-coefficient L2; raw Euclidean distance = 1.93255872199.

**Parameters:**

```json
{
  "wavelet": "orthonormal Haar",
  "length": 16,
  "retained": 16,
  "coefficient_order": "A4,D4,D3,D2,D1",
  "padding": false
}
```

### Interpretation and limits

- Using all orthonormal coefficients does not by itself create a new Euclidean notion of similarity.
- Truncating coefficients, weighting scales or changing boundary conventions changes this equivalence.

### Definition sources

- [PyWavelets: Haar approximation and detail coefficients](https://pywavelets.readthedocs.io/en/latest/ref/dwt-discrete-wavelet-transform.html)
- [Imported registry: named feature and comparison conventions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)
- [Exact illustrative inputs and encoder definitions](https://github.com/ZipengWu365/EchoTime/blob/main/tools/method_animation_data/feature_model_embedding.py)

<a id="histogram_distance"></a>
## Value histograms distance · `histogram_distance`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Possible addition

![Value histograms distance: four-stage numerical explanation](../assets/method-animations/media/histogram_distance.gif)

[Static image](../assets/method-animations/media/histogram_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/histogram_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-histogram_distance)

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

<a id="permutation_entropy_distance"></a>
## Permutation-entropy distance · `permutation_entropy_distance`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Possible addition

![Permutation-entropy distance: four-stage numerical explanation](../assets/method-animations/media/permutation_entropy_distance.gif)

[Static image](../assets/method-animations/media/permutation_entropy_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/permutation_entropy_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-permutation_entropy_distance)

Turn length-three windows into ordering patterns and compute each distribution's normalized Shannon entropy. Compare the two scalar entropies with an absolute difference. The score measures equality of this particular summary, so distinct pattern distributions can still have zero distance.

### Calculation

```text
d = |H(p)-H(q)|; H(p)=-sum(p log p)/log(3!)
```

1. Form overlapping windows with order 3 and delay 1.
2. Stably rank each window and count all six possible permutations.
3. Compute H=-sum(p log p)/log(6) for each distribution.
4. Take |H(x)-H(y)| and remember that entropy discards pattern identities.

**Example distance:** `0.13023244`. Normalized entropies H(x)=0.79848069, H(y)=0.66824825

**Parameters:**

```json
{
  "order": 3,
  "delay": 1,
  "tie_policy": "stable by index",
  "log_base": "e",
  "entropy_normalized": true
}
```

### Interpretation and limits

- Order 3, delay 1 and stable tie-breaking by earlier position are explicit choices; frequent ties can change the interpretation.
- Short sequences provide sparse pattern counts; overlapping windows are not independent samples.
- Equal entropy does not imply equal ordinal distributions or similar dynamics.

### Definition sources

- [Bandt and Pompe (2002), permutation entropy](https://doi.org/10.1103/PhysRevLett.88.174102)
- [Exact illustrative inputs and encoder definitions](https://github.com/ZipengWu365/EchoTime/blob/main/tools/method_animation_data/feature_model_embedding.py)
- [EchoTime low-level implementation](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/similarity_methods.py)

<a id="ordinal_pattern_js_distance"></a>
## Ordinal-pattern JS distance · `ordinal_pattern_js_distance`

**Demonstration:** Checked against EchoTime

**EchoTime coverage:** Implemented in EchoTime · `ordinal_pattern_js_distance`

![Ordinal-pattern JS distance: four-stage numerical explanation](../assets/method-animations/media/ordinal_pattern_js_distance.gif)

[Static image](../assets/method-animations/media/ordinal_pattern_js_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/ordinal_pattern_js_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-ordinal_pattern_js_distance)

Turn every three-observation window into its ordering pattern, then compare the six-pattern probability vectors with square-root Jensen-Shannon divergence. This retains which patterns are frequent and follows EchoTime's natural-log definition.

### Calculation

```text
d = sqrt((KL(p||m)+KL(q||m))/2), m=(p+q)/2
```

1. Form overlapping windows with order 3 and delay 1.
2. Stably rank each window and count all six possible permutations.
3. Compute square-root Jensen-Shannon divergence with natural logarithms.
4. Read a distribution distance and check the chosen order/delay.

**Example distance:** `0.25686047`. Natural-log JS distance

**Parameters:**

```json
{
  "order": 3,
  "delay": 1,
  "tie_policy": "stable by index",
  "log_base": "e",
  "entropy_normalized": false
}
```

### Interpretation and limits

- Order 3, delay 1 and stable tie-breaking by earlier position are explicit choices; frequent ties can change the interpretation.
- Short sequences provide sparse pattern counts; overlapping windows are not independent samples.
- Pattern frequencies discard when patterns occur.

### Definition sources

- [Bandt and Pompe (2002), permutation entropy](https://doi.org/10.1103/PhysRevLett.88.174102)
- [SciPy: square-root Jensen-Shannon divergence](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.distance.jensenshannon.html)
- [EchoTime low-level implementation](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/similarity_methods.py)

<a id="trend_distance"></a>
## Linear trend features distance · `trend_distance`

**Demonstration:** Checked against EchoTime

**EchoTime coverage:** Implemented in EchoTime · `trend_distance`

![Linear trend features distance: four-stage numerical explanation](../assets/method-animations/media/trend_distance.gif)

[Static image](../assets/method-animations/media/trend_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/trend_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-trend_distance)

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

<a id="sax_hamming_distance"></a>
## SAX Hamming distance · `sax_hamming_distance`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Possible addition

![SAX Hamming distance: four-stage numerical explanation](../assets/method-animations/media/sax_hamming_distance.gif)

[Static image](../assets/method-animations/media/sax_hamming_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/sax_hamming_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-sax_hamming_distance)

Convert each standardized series to a four-symbol SAX word, then count the fraction of positions with different symbols. This treats every mismatch equally, including adjacent bins; it is a distance between words, with information lost during aggregation and quantization.

### Calculation

```text
d = sum_i [SAX_i(x) != SAX_i(y)] / 4
```

1. Z-normalize each complete series and use four equal PAA blocks.
2. Quantize each mean with shared standard-normal quartile breakpoints.
3. Count mismatching symbols.
4. Divide the mismatch count by four.

**Example word distance:** `1`. Normalized symbol mismatch rate

**Parameters:**

```json
{
  "length": 16,
  "word_length": 4,
  "alphabet_size": 4,
  "breakpoints": [
    -0.6744897501960817,
    0.0,
    0.6744897501960817
  ],
  "z_normalization_ddof": 0,
  "x_word": "cadb",
  "y_word": "bbcc"
}
```

### Interpretation and limits

- Gaussian breakpoints are a coding convention; they do not make arbitrary observed signals normally distributed.
- Hamming on words does not have the SAX Euclidean lower-bound interpretation.
- Both PAA aggregation and quantization can map distinct signals to the same code.

### Definition sources

- [Lin et al. (2007), Experiencing SAX, author copy](https://www.cs.ucr.edu/~stelo/papers/DMKD07b.pdf)
- [Exact illustrative inputs and encoder definitions](https://github.com/ZipengWu365/EchoTime/blob/main/tools/method_animation_data/feature_model_embedding.py)

<a id="sax_mindist"></a>
## SAX MINDIST lower bound · `sax_mindist`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Possible addition

![SAX MINDIST lower bound: four-stage numerical explanation](../assets/method-animations/media/sax_mindist.gif)

[Static image](../assets/method-animations/media/sax_mindist.png) · [Inputs and full calculation trace](../assets/method-animations/traces/sax_mindist.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-sax_mindist)

Compare SAX words using the minimum gap between their symbol intervals, sum squared gaps and multiply by the PAA length factor. Equal or adjacent symbols contribute zero. In this example all paired symbols are adjacent, demonstrating why a valid lower bound can be zero for distinct series.

### Calculation

```text
MINDIST = sqrt(16/4)*sqrt(sum_i interval_gap(SAX_i(x),SAX_i(y))^2)
```

1. Z-normalize each complete series and use four equal PAA blocks.
2. Quantize each mean with shared standard-normal quartile breakpoints.
3. Look up the minimum gap between the two symbol intervals.
4. Take sqrt(n/w)*sqrt(sum(gap^2)); this is a lower-bound calculation.

**Example lower bound:** `0`. Compare with actual z-normalized Euclidean distance 3.3214665.

**Parameters:**

```json
{
  "length": 16,
  "word_length": 4,
  "alphabet_size": 4,
  "breakpoints": [
    -0.6744897501960817,
    0.0,
    0.6744897501960817
  ],
  "z_normalization_ddof": 0,
  "x_word": "cadb",
  "y_word": "bbcc"
}
```

### Interpretation and limits

- Gaussian breakpoints are a coding convention; they do not make arbitrary observed signals normally distributed.
- The Euclidean lower-bound interpretation requires the same normalized length, partitions and ordered breakpoints; lower-bounding does not imply metric axioms.
- Both PAA aggregation and quantization can map distinct signals to the same code.

### Definition sources

- [Lin et al. (2007), Experiencing SAX, author copy](https://www.cs.ucr.edu/~stelo/papers/DMKD07b.pdf)
- [Exact illustrative inputs and encoder definitions](https://github.com/ZipengWu365/EchoTime/blob/main/tools/method_animation_data/feature_model_embedding.py)

<a id="bag_of_patterns_cosine_similarity"></a>
## Bag-of-patterns cosine similarity · `bag_of_patterns_cosine_similarity`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Possible addition

![Bag-of-patterns cosine similarity: four-stage numerical explanation](../assets/method-animations/media/bag_of_patterns_cosine_similarity.gif)

[Static image](../assets/method-animations/media/bag_of_patterns_cosine_similarity.png) · [Inputs and full calculation trace](../assets/method-animations/traces/bag_of_patterns_cosine_similarity.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-bag_of_patterns_cosine_similarity)

Slide an eight-sample window, normalize each window, encode it as a four-letter SAX word and count the words. Consecutive duplicate words are suppressed in this example. The resulting bag is compared by cosine, so local motifs contribute through their frequencies while their global order is discarded.

### Calculation

```text
s = cosine(counts(SAX_windows(x)), counts(SAX_windows(y)))
```

1. Slide a length-eight window, normalize it, then encode four PAA means with the shared SAX alphabet.
2. Suppress consecutive duplicate words and count both series in one shared vocabulary.
3. Accumulate matching word-count products divided by both vector norms.
4. Read cosine similarity between count vectors.

**Example similarity:** `0.45454545`. Explicit BoP + cosine composition; shared vocabulary.

**Parameters:**

```json
{
  "window": 8,
  "stride": 1,
  "word_length": 4,
  "alphabet_size": 4,
  "local_z_normalization": true,
  "numerosity_reduction": "consecutive exact duplicate words",
  "vocabulary": [
    "aacd",
    "abdc",
    "abdd",
    "acdb",
    "adca",
    "bacd",
    "bdda",
    "cabd",
    "cdba",
    "daac",
    "dbac",
    "dcab"
  ],
  "comparison": "cosine"
}
```

### Interpretation and limits

- Window length, word length, alphabet and numerosity reduction define the comparison; the original BoP representation does not mandate this exact cosine adapter.
- Global motif order and absolute window level/scale are discarded; a similar bag need not imply aligned events.
- A zero count vector needs an explicit policy. This example has nonempty bags.

### Definition sources

- [Lin, Khade and Li (2012), bag-of-patterns representation](https://link.springer.com/article/10.1007/s10844-012-0196-5)
- [Lin et al. (2007), Experiencing SAX, author copy](https://www.cs.ucr.edu/~stelo/papers/DMKD07b.pdf)
- [Exact illustrative inputs and encoder definitions](https://github.com/ZipengWu365/EchoTime/blob/main/tools/method_animation_data/feature_model_embedding.py)

<a id="bag_of_patterns_distance"></a>
## Bag-of-patterns cosine distance · `bag_of_patterns_distance`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Possible addition

![Bag-of-patterns cosine distance: four-stage numerical explanation](../assets/method-animations/media/bag_of_patterns_distance.gif)

[Static image](../assets/method-animations/media/bag_of_patterns_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/bag_of_patterns_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-bag_of_patterns_distance)

Slide an eight-sample window, normalize each window, encode it as a four-letter SAX word and count the words. Consecutive duplicate words are suppressed in this example. The resulting bag is compared by cosine, so local motifs contribute through their frequencies while their global order is discarded.

### Calculation

```text
d = 1 - cosine(counts(SAX_windows(x)), counts(SAX_windows(y)))
```

1. Slide a length-eight window, normalize it, then encode four PAA means with the shared SAX alphabet.
2. Suppress consecutive duplicate words and count both series in one shared vocabulary.
3. Accumulate matching word-count products divided by both vector norms.
4. Subtract the completed cosine similarity from one.

**Example distance:** `0.54545455`. Explicit BoP + cosine composition; shared vocabulary.

**Parameters:**

```json
{
  "window": 8,
  "stride": 1,
  "word_length": 4,
  "alphabet_size": 4,
  "local_z_normalization": true,
  "numerosity_reduction": "consecutive exact duplicate words",
  "vocabulary": [
    "aacd",
    "abdc",
    "abdd",
    "acdb",
    "adca",
    "bacd",
    "bdda",
    "cabd",
    "cdba",
    "daac",
    "dbac",
    "dcab"
  ],
  "comparison": "one_minus_cosine"
}
```

### Interpretation and limits

- Window length, word length, alphabet and numerosity reduction define the comparison; the original BoP representation does not mandate this exact cosine adapter.
- Global motif order and absolute window level/scale are discarded; a similar bag need not imply aligned events.
- A zero count vector needs an explicit policy. This example has nonempty bags.

### Definition sources

- [Lin, Khade and Li (2012), bag-of-patterns representation](https://link.springer.com/article/10.1007/s10844-012-0196-5)
- [Lin et al. (2007), Experiencing SAX, author copy](https://www.cs.ucr.edu/~stelo/papers/DMKD07b.pdf)
- [Exact illustrative inputs and encoder definitions](https://github.com/ZipengWu365/EchoTime/blob/main/tools/method_animation_data/feature_model_embedding.py)

<a id="independent_stats_distance"></a>
## Independent-channel basic statistics distance · `independent_stats_distance`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Possible addition

![Independent-channel basic statistics distance: four-stage numerical explanation](../assets/method-animations/media/independent_stats_distance.gif)

[Static image](../assets/method-animations/media/independent_stats_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/independent_stats_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-independent_stats_distance)

Extract basic statistics separately in each of two channels, compute one Euclidean distance per channel, then take their arithmetic mean. The displayed input concatenates channels only for visualization; the computation preserves channel boundaries and has no cross-channel dependence term.

### Calculation

```text
d(X,Y) = mean_c ||phi(X[:,c])-phi(Y[:,c])||_2
```

1. Keep corresponding channel identities and units aligned.
2. Extract basic statistics independently from each channel.
3. Compute the Euclidean feature distance inside each channel.
4. Average the two channel distances with equal weights.

**Example distance:** `0.42234674`. Channel distances 0.3997628 and 0.44493067; arithmetic mean.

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
  "channels": 2,
  "channel_weights": [
    0.5,
    0.5
  ],
  "raw_X": [
    [
      0.0,
      0.4
    ],
    [
      0.8769216919004693,
      0.15360679774997898
    ],
    [
      0.8094744111674236,
      -0.26360679774997897
    ],
    [
      0.7863961030678929,
      -0.23360679774997903
    ],
    [
      0.3905255888325767,
      0.2436067977499789
    ],
    [
      -0.5769216919004693,
      0.55
    ],
    [
      -0.6000000000000001,
      0.3036067977499791
    ],
    [
      -0.09587051423531628,
      -0.11360679774997892
    ],
    [
      0.2094744111674235,
      -0.08360679774997909
    ],
    [
      1.0863961030678926,
      0.3936067977499788
    ],
    [
      1.5905255888325764,
      0.7
    ],
    [
      0.9958705142353173,
      0.4536067977499798
    ],
    [
      0.6000000000000002,
      0.03639320225002113
    ],
    [
      0.20412948576468337,
      0.06639320225002088
    ],
    [
      -0.39052558883257615,
      0.5436067977499787
    ],
    [
      0.11360389693210537,
      0.85
    ]
  ],
  "raw_Y": [
    [
      -0.2003300858899106,
      0.45263659640173104
    ],
    [
      0.185,
      -0.13144121120883534
    ],
    [
      0.5703300858899106,
      -0.6444290133512534
    ],
    [
      1.005,
      -0.34975578305380517
    ],
    [
      1.0003300858899107,
      0.3729894112121631
    ],
    [
      0.3250000000000002,
      0.552636596401731
    ],
    [
      -0.35033008588991066,
      -0.03144121120883547
    ],
    [
      -0.3550000000000001,
      -0.5444290133512534
    ],
    [
      0.07966991411008931,
      -0.2497557830538053
    ],
    [
      0.46499999999999997,
      0.472989411212163
    ],
    [
      0.8503300858899105,
      0.652636596401731
    ],
    [
      1.2849999999999995,
      0.06855878879116573
    ],
    [
      1.2803300858899114,
      -0.4444290133512534
    ],
    [
      0.6050000000000002,
      -0.1497557830538063
    ],
    [
      -0.07033008588991083,
      0.5729894112121622
    ],
    [
      -0.07500000000000043,
      0.7526365964017315
    ]
  ],
  "display_layout": "channel-major flattening only"
}
```

### Interpretation and limits

- Permuting observations leaves this vector unchanged, even when temporal behavior changes completely.
- Features have different scales; this example uses no coordinate weighting. A production scaler must be fitted without test-data leakage.
- A metric on these feature vectors can be only a pseudometric on the original series when the representation loses information.
- Averaging independent channel distances cannot detect cross-channel timing or dependence changes that preserve each marginal descriptor.

### Definition sources

- [NumPy: summary-statistic definitions](https://numpy.org/doc/stable/reference/routines.statistics.html)
- [Imported registry: named feature and comparison conventions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)
- [Exact illustrative inputs and encoder definitions](https://github.com/ZipengWu365/EchoTime/blob/main/tools/method_animation_data/feature_model_embedding.py)

<a id="independent_paa_distance"></a>
## Independent-channel paa block means distance · `independent_paa_distance`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Possible addition

![Independent-channel paa block means distance: four-stage numerical explanation](../assets/method-animations/media/independent_paa_distance.gif)

[Static image](../assets/method-animations/media/independent_paa_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/independent_paa_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-independent_paa_distance)

Extract paa block means separately in each of two channels, compute one Euclidean distance per channel, then take their arithmetic mean. The displayed input concatenates channels only for visualization; the computation preserves channel boundaries and has no cross-channel dependence term.

### Calculation

```text
d(X,Y) = mean_c ||phi(X[:,c])-phi(Y[:,c])||_2
```

1. Keep corresponding channel identities and units aligned.
2. Extract paa block means independently from each channel.
3. Compute the Euclidean feature distance inside each channel.
4. Average the two channel distances with equal weights.

**Example distance:** `0.47351384`. Channel distances 0.61269408 and 0.33433359; arithmetic mean.

**Parameters:**

```json
{
  "n_segments": 4,
  "block_size": 4,
  "z_normalization": false,
  "distance_length_scaling": false,
  "channels": 2,
  "channel_weights": [
    0.5,
    0.5
  ],
  "raw_X": [
    [
      0.0,
      0.4
    ],
    [
      0.8769216919004693,
      0.15360679774997898
    ],
    [
      0.8094744111674236,
      -0.26360679774997897
    ],
    [
      0.7863961030678929,
      -0.23360679774997903
    ],
    [
      0.3905255888325767,
      0.2436067977499789
    ],
    [
      -0.5769216919004693,
      0.55
    ],
    [
      -0.6000000000000001,
      0.3036067977499791
    ],
    [
      -0.09587051423531628,
      -0.11360679774997892
    ],
    [
      0.2094744111674235,
      -0.08360679774997909
    ],
    [
      1.0863961030678926,
      0.3936067977499788
    ],
    [
      1.5905255888325764,
      0.7
    ],
    [
      0.9958705142353173,
      0.4536067977499798
    ],
    [
      0.6000000000000002,
      0.03639320225002113
    ],
    [
      0.20412948576468337,
      0.06639320225002088
    ],
    [
      -0.39052558883257615,
      0.5436067977499787
    ],
    [
      0.11360389693210537,
      0.85
    ]
  ],
  "raw_Y": [
    [
      -0.2003300858899106,
      0.45263659640173104
    ],
    [
      0.185,
      -0.13144121120883534
    ],
    [
      0.5703300858899106,
      -0.6444290133512534
    ],
    [
      1.005,
      -0.34975578305380517
    ],
    [
      1.0003300858899107,
      0.3729894112121631
    ],
    [
      0.3250000000000002,
      0.552636596401731
    ],
    [
      -0.35033008588991066,
      -0.03144121120883547
    ],
    [
      -0.3550000000000001,
      -0.5444290133512534
    ],
    [
      0.07966991411008931,
      -0.2497557830538053
    ],
    [
      0.46499999999999997,
      0.472989411212163
    ],
    [
      0.8503300858899105,
      0.652636596401731
    ],
    [
      1.2849999999999995,
      0.06855878879116573
    ],
    [
      1.2803300858899114,
      -0.4444290133512534
    ],
    [
      0.6050000000000002,
      -0.1497557830538063
    ],
    [
      -0.07033008588991083,
      0.5729894112121622
    ],
    [
      -0.07500000000000043,
      0.7526365964017315
    ]
  ],
  "display_layout": "channel-major flattening only"
}
```

### Interpretation and limits

- The displayed Euclidean feature distance is unscaled; the usual length-scaled PAA lower bound additionally multiplies it by sqrt(n/w).
- Short events within a block can cancel, and moving a block boundary can alter the representation.
- A metric on these feature vectors can be only a pseudometric on the original series when the representation loses information.
- Averaging independent channel distances cannot detect cross-channel timing or dependence changes that preserve each marginal descriptor.

### Definition sources

- [tslearn: piecewise aggregate approximation](https://tslearn.readthedocs.io/en/stable/gen_modules/piecewise/tslearn.piecewise.PiecewiseAggregateApproximation.html)
- [Imported registry: named feature and comparison conventions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)
- [Exact illustrative inputs and encoder definitions](https://github.com/ZipengWu365/EchoTime/blob/main/tools/method_animation_data/feature_model_embedding.py)
