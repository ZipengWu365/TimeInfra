# EchoTime comparison layer

[All animation families](README.md) · [Existing web Methods Atlas](https://timeinfra.tech/echotime/guide/methods.html#method-animations)

The values below belong to the documented synthetic example. Animation coverage and EchoTime API coverage are separate.

- [EchoTime shape similarity](#shape_similarity)
- [EchoTime DTW similarity](#dtw_similarity)
- [EchoTime trend similarity](#trend_similarity)
- [EchoTime derivative similarity](#derivative_similarity)
- [EchoTime spectral similarity](#spectral_similarity)
- [EchoTime reference: Pearson r](#pearson_r)
- [EchoTime reference: Spearman rho](#spearman_rho)
- [EchoTime reference: Kendall tau-b](#kendall_tau)
- [EchoTime reference: best-lag Pearson](#best_lag_pearson_r)
- [EchoTime reference: normalized mutual information](#normalized_mutual_information)

<a id="shape_similarity"></a>
## EchoTime shape similarity · `shape_similarity`

**Demonstration:** Checked against EchoTime

**EchoTime coverage:** EchoTime report component / reference metric · `shape_similarity`

![EchoTime shape similarity: four-stage numerical explanation](../assets/method-animations/media/shape_similarity.gif)

[Static image](../assets/method-animations/media/shape_similarity.png) · [Inputs and full calculation trace](../assets/method-animations/traces/shape_similarity.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-shape_similarity)

EchoTime's shape component combines agreement in standardized levels with agreement in their first differences. Negative correlations are clipped to zero, and a geometric mean requires both views to contribute positively. The animation reproduces these intermediate views and their actual component scores on a 24-point example, making the package-specific blend explicit.

### Calculation

```text
sqrt(max(r(x,y),0)*max(r(z(diff(x)),z(diff(y))),0))
```

1. Resample and standardize each channel with the same declared point count.
2. Compute Pearson correlation of aligned levels.
3. Compute Pearson correlation of standardized first differences.
4. Clip correlations to [0,1] and take their geometric mean.

**Example similarity:** `0.89404489`.

**Parameters:**

```json
{
  "n_points": 24,
  "default_n_points": 256,
  "channels": 1,
  "preprocessing": "compare_series linear resampling followed by per-channel population z-score",
  "demonstration_note": "24 points expose the computation; production default is 256"
}
```

### Interpretation and limits

- Clipping makes anticorrelation and zero correlation equally contribute zero.
- This is a package-specific similarity component, not a calibrated probability.
- The 24-point demonstration changes resolution from the default 256-point pipeline.

### Definition sources

- [EchoTime comparison implementation](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/similarity.py)

<a id="dtw_similarity"></a>
## EchoTime DTW similarity · `dtw_similarity`

**Demonstration:** Checked against EchoTime

**EchoTime coverage:** EchoTime report component / reference metric · `dtw_similarity`

![EchoTime DTW similarity: four-stage numerical explanation](../assets/method-animations/media/dtw_similarity.gif)

[Static image](../assets/method-animations/media/dtw_similarity.png) · [Inputs and full calculation trace](../assets/method-animations/traces/dtw_similarity.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-dtw_similarity)

The native DTW component runs constrained alignments on both standardized levels and standardized first differences. Each local cost is an absolute gap; the accumulated path cost is divided by the sum of sequence lengths. Two different exponential scales convert those costs into scores, whose geometric mean is the reported component. The animation reconstructs both actual dynamic programs.

### Calculation

```text
sqrt(exp(-aDTW_w(x,y)/0.45)*exp(-aDTW_v(z(diff(x)),z(diff(y)))/0.35)); aDTW=sum_path abs(gap)/(n+m)
```

1. Standardize levels and first differences separately.
2. Accumulate absolute local costs within the level warping band.
3. Run the same recurrence on differences with their declared band.
4. Normalize costs by n+m, use scales 0.45 and 0.35, and combine geometrically.

**Example similarity:** `0.65107619`.

**Parameters:**

```json
{
  "n_points": 24,
  "default_n_points": 256,
  "channels": 1,
  "preprocessing": "compare_series linear resampling followed by per-channel population z-score",
  "demonstration_note": "24 points expose the computation; production default is 256",
  "level_band": 3,
  "difference_band": 3,
  "level_scale": 0.45,
  "difference_scale": 0.35,
  "level_cost": 0.09157025962848607,
  "difference_cost": 0.22916870927834282
}
```

### Interpretation and limits

- This native score differs from square-root-of-squared-cost DTW distances in other libraries.
- The band, resampling resolution, derivative normalization and scales affect the value.
- A high score does not imply causal correspondence or a probability of identity.

### Definition sources

- [EchoTime comparison implementation](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/similarity.py)

<a id="trend_similarity"></a>
## EchoTime trend similarity · `trend_similarity`

**Demonstration:** Checked against EchoTime

**EchoTime coverage:** EchoTime report component / reference metric · `trend_similarity`

![EchoTime trend similarity: four-stage numerical explanation](../assets/method-animations/media/trend_similarity.gif)

[Static image](../assets/method-animations/media/trend_similarity.png) · [Inputs and full calculation trace](../assets/method-animations/traces/trend_similarity.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-trend_similarity)

The trend component smooths each standardized input with the package's Savitzky-Golay settings. It compares both the smoothed levels and their standardized first differences, then combines clipped correlations geometrically. The animation reveals the fitted trend before comparison. This separates the declared smoothing scale from a claim that the observed signal has one uniquely identifiable trend.

### Calculation

```text
sqrt(max(corr(T(x),T(y)),0)*max(corr(z(diff(T(x))),z(diff(T(y)))),0))
```

1. Apply the declared Savitzky-Golay smoother to both standardized inputs.
2. Measure correlation between the smooth level curves.
3. Measure correlation between standardized first differences of those curves.
4. Clip both correlations and take their geometric mean.

**Example similarity:** `0.9869748`.

**Parameters:**

```json
{
  "n_points": 24,
  "default_n_points": 256,
  "channels": 1,
  "preprocessing": "compare_series linear resampling followed by per-channel population z-score",
  "demonstration_note": "24 points expose the computation; production default is 256",
  "window_length": 9,
  "polyorder": 3,
  "mode": "interp"
}
```

### Interpretation and limits

- The window is length-dependent, so changing n_points changes the smoothing scale.
- Smoothing can conceal short events that still matter for the application.
- Endpoint interpolation is part of the displayed Savitzky-Golay convention.

### Definition sources

- [EchoTime comparison implementation](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/similarity.py)
- [SciPy: Savitzky-Golay filter](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.savgol_filter.html)

<a id="derivative_similarity"></a>
## EchoTime derivative similarity · `derivative_similarity`

**Demonstration:** Checked against EchoTime

**EchoTime coverage:** EchoTime report component / reference metric · `derivative_similarity`

![EchoTime derivative similarity: four-stage numerical explanation](../assets/method-animations/media/derivative_similarity.gif)

[Static image](../assets/method-animations/media/derivative_similarity.png) · [Inputs and full calculation trace](../assets/method-animations/traces/derivative_similarity.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-derivative_similarity)

The derivative component compares local increments after standardizing the input and then standardizing its first differences. It reports the positive part of their Pearson correlation. The animation follows the difference vectors and their normalized product terms, exposing why two signals can share a slow level pattern while differing substantially in their local changes.

### Calculation

```text
max(corr(z(diff(x)),z(diff(y))),0)
```

1. Resample and standardize each original series.
2. Take first differences and standardize those differences separately.
3. Compute Pearson correlation of the aligned change vectors.
4. Clip the correlation to [0,1].

**Example similarity:** `0.81927245`.

**Parameters:**

```json
{
  "n_points": 24,
  "default_n_points": 256,
  "channels": 1,
  "preprocessing": "compare_series linear resampling followed by per-channel population z-score",
  "demonstration_note": "24 points expose the computation; production default is 256"
}
```

### Interpretation and limits

- Differencing can amplify measurement noise and reduces the sample count by one.
- Anticorrelated changes receive zero similarity after clipping.
- Sampling resolution determines which changes are treated as local.

### Definition sources

- [EchoTime comparison implementation](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/similarity.py)

<a id="spectral_similarity"></a>
## EchoTime spectral similarity · `spectral_similarity`

**Demonstration:** Checked against EchoTime

**EchoTime coverage:** EchoTime report component / reference metric · `spectral_similarity`

![EchoTime spectral similarity: four-stage numerical explanation](../assets/method-animations/media/spectral_similarity.gif)

[Static image](../assets/method-animations/media/spectral_similarity.png) · [Inputs and full calculation trace](../assets/method-animations/traces/spectral_similarity.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-spectral_similarity)

EchoTime's spectral component works on standardized first differences. It linearly detrends the periodogram input, drops the zero-frequency bin, and normalizes the remaining power. One term measures one minus base-two JS divergence; another measures positive correlation of spectral structure. Their geometric mean produces the actual score shown by the animation.

### Calculation

```text
sqrt(clip(1-JS_base2(Px,Py),0,1)*max(corr(Px-U,Py-U),0)); spectra of z(diff(x))
```

1. Use standardized first differences as spectral input.
2. Compute linearly detrended periodograms, remove DC and normalize power.
3. Calculate 1-JS divergence in bits and positive spectral correlation.
4. Take the geometric mean of overlap and structure scores.

**Example similarity:** `0.99423541`.

**Parameters:**

```json
{
  "n_points": 24,
  "default_n_points": 256,
  "channels": 1,
  "preprocessing": "compare_series linear resampling followed by per-channel population z-score",
  "demonstration_note": "24 points expose the computation; production default is 256",
  "periodogram_detrend": "linear",
  "drop_DC": true,
  "JS_log_base": 2,
  "frequency_grid": [
    0.043478260869565216,
    0.08695652173913043,
    0.13043478260869565,
    0.17391304347826086,
    0.21739130434782608,
    0.2608695652173913,
    0.30434782608695654,
    0.34782608695652173,
    0.3913043478260869,
    0.43478260869565216,
    0.4782608695652174
  ]
}
```

### Interpretation and limits

- Power spectra discard phase; similar spectra do not ensure aligned waveforms.
- The JS term here is a divergence in bits, not the square-root JS distance in another atlas card.
- Resampling, differentiation and detrending all change the spectral object being compared.

### Definition sources

- [EchoTime comparison implementation](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/similarity.py)
- [EchoTime spectral preprocessing and JS definition](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/metrics.py)

<a id="pearson_r"></a>
## EchoTime reference: Pearson r · `pearson_r`

**Demonstration:** Checked against EchoTime

**EchoTime coverage:** EchoTime report component / reference metric · `pearson_r`

![EchoTime reference: Pearson r: four-stage numerical explanation](../assets/method-animations/media/pearson_r.gif)

[Static image](../assets/method-animations/media/pearson_r.png) · [Inputs and full calculation trace](../assets/method-animations/traces/pearson_r.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-pearson_r)

The native report includes signed Pearson correlation as a familiar reference alongside its clipped component scores. It is evaluated after the same resampling and per-channel standardization as the other report terms. This animation reveals centered products on that actual comparison grid and retains negative values instead of interpreting them as positive shape agreement.

### Calculation

```text
corr(x,y) after compare_series preprocessing
```

1. Use the report's resampled, standardized input arrays.
2. Center the paired observations.
3. Normalize their product sum by both centered norms.
4. Keep the signed coefficient in the reference-metric section.

**Example similarity:** `0.97564158`.

**Parameters:**

```json
{
  "n_points": 24,
  "default_n_points": 256,
  "channels": 1,
  "preprocessing": "compare_series linear resampling followed by per-channel population z-score",
  "demonstration_note": "24 points expose the computation; production default is 256"
}
```

### Interpretation and limits

- EchoTime assigns zero for constant inputs; statistical correlation is undefined in that case.
- These are dependence summaries, not causal tests or identity probabilities.
- The illustrative report explicitly uses n_points=24; the default is 256.

### Definition sources

- [EchoTime comparison implementation](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/similarity.py)
- [SciPy: correlation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.distance.correlation.html)

<a id="spearman_rho"></a>
## EchoTime reference: Spearman rho · `spearman_rho`

**Demonstration:** Checked against EchoTime

**EchoTime coverage:** EchoTime report component / reference metric · `spearman_rho`

![EchoTime reference: Spearman rho: four-stage numerical explanation](../assets/method-animations/media/spearman_rho.gif)

[Static image](../assets/method-animations/media/spearman_rho.png) · [Inputs and full calculation trace](../assets/method-animations/traces/spearman_rho.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-spearman_rho)

The native Spearman reference converts the report's resampled observations to average ranks and correlates those ranks. It complements amplitude-based comparisons by exposing monotone agreement on the same grid. The animation makes the ranking operation visible, including ties, and retains a signed coefficient; its value depends on the observations created by the chosen interpolation resolution.

### Calculation

```text
corr(rank_average(x),rank_average(y)) after compare_series preprocessing
```

1. Use the same resampled observations as the native report.
2. Assign average ranks independently, retaining paired sample identities.
3. Center ranks and normalize their product sum.
4. Report the signed rank coefficient.

**Example similarity:** `0.98564603`.

**Parameters:**

```json
{
  "n_points": 24,
  "default_n_points": 256,
  "channels": 1,
  "preprocessing": "compare_series linear resampling followed by per-channel population z-score",
  "demonstration_note": "24 points expose the computation; production default is 256"
}
```

### Interpretation and limits

- EchoTime assigns zero for constant inputs; statistical correlation is undefined in that case.
- These are dependence summaries, not causal tests or identity probabilities.
- The illustrative report explicitly uses n_points=24; the default is 256.

### Definition sources

- [EchoTime comparison implementation](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/similarity.py)
- [SciPy: spearmanr](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.spearmanr.html)

<a id="kendall_tau"></a>
## EchoTime reference: Kendall tau-b · `kendall_tau`

**Demonstration:** Checked against EchoTime

**EchoTime coverage:** EchoTime report component / reference metric · `kendall_tau`

![EchoTime reference: Kendall tau-b: four-stage numerical explanation](../assets/method-animations/media/kendall_tau.gif)

[Static image](../assets/method-animations/media/kendall_tau.png) · [Inputs and full calculation trace](../assets/method-animations/traces/kendall_tau.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-kendall_tau)

The native Kendall reference uses tau-b, including corrections for one-sided ties, on the resampled input grid. It counts ordering agreements and disagreements rather than amplitude gaps. The animation reconstructs its pair classifications and normalization. This explanatory enumeration matches the score while leaving the numerical library free to use a more efficient algorithm internally.

### Calculation

```text
(C-D)/sqrt((C+D+T_x)*(C+D+T_y)) on resampled observations
```

1. Use the native report's resampled observations.
2. Compare relative orders for observation pairs.
3. Count concordance, discordance and one-sided ties.
4. Apply tau-b normalization and keep its sign.

**Example similarity:** `0.92364247`.

**Parameters:**

```json
{
  "n_points": 24,
  "default_n_points": 256,
  "channels": 1,
  "preprocessing": "compare_series linear resampling followed by per-channel population z-score",
  "demonstration_note": "24 points expose the computation; production default is 256"
}
```

### Interpretation and limits

- EchoTime assigns zero for constant inputs; statistical correlation is undefined in that case.
- These are dependence summaries, not causal tests or identity probabilities.
- The illustrative report explicitly uses n_points=24; the default is 256.

### Definition sources

- [EchoTime comparison implementation](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/similarity.py)
- [SciPy: kendalltau](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.kendalltau.html)

<a id="best_lag_pearson_r"></a>
## EchoTime reference: best-lag Pearson · `best_lag_pearson_r`

**Demonstration:** Checked against EchoTime

**EchoTime coverage:** EchoTime report component / reference metric · `best_lag_pearson_r`

![EchoTime reference: best-lag Pearson: four-stage numerical explanation](../assets/method-animations/media/best_lag_pearson_r.gif)

[Static image](../assets/method-animations/media/best_lag_pearson_r.png) · [Inputs and full calculation trace](../assets/method-animations/traces/best_lag_pearson_r.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-best_lag_pearson_r)

The native best-lag reference scans a bounded set of shifts on the report's resampled grid. Pearson correlation is recomputed on each actual overlap, including a separate overlap mean and norm. The animation uses a delayed illustrative series to show the improvement from lag zero to the selected lag while keeping the finite search window explicit.

### Calculation

```text
max_{|lag|<=max(1,min(24,n//10))} corr(x_overlap,y_overlap)
```

1. Resample both inputs; derive the native maximum lag from n_points.
2. At every admitted lag, take the actual overlap.
3. Recompute centered Pearson correlation on each overlap.
4. Return the maximum signed coefficient and interpret its lag in resampled points.

**Example similarity:** `0.99763515`.

**Parameters:**

```json
{
  "n_points": 24,
  "default_n_points": 256,
  "channels": 1,
  "preprocessing": "compare_series linear resampling followed by per-channel population z-score",
  "demonstration_note": "24 points expose the computation; production default is 256",
  "max_lag": 2,
  "selected_lag": -2
}
```

### Interpretation and limits

- The selected lag is measured on the normalized/resampled axis, not automatically in physical time.
- Searching several lags changes the interpretation from a prespecified single correlation.
- Overlap-specific centering differs from full-norm normalized cross-correlation.

### Definition sources

- [EchoTime comparison implementation](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/similarity.py)

<a id="normalized_mutual_information"></a>
## EchoTime reference: normalized mutual information · `normalized_mutual_information`

**Demonstration:** Checked against EchoTime

**EchoTime coverage:** EchoTime report component / reference metric · `normalized_mutual_information`

![EchoTime reference: normalized mutual information: four-stage numerical explanation](../assets/method-animations/media/normalized_mutual_information.gif)

[Static image](../assets/method-animations/media/normalized_mutual_information.png) · [Inputs and full calculation trace](../assets/method-animations/traces/normalized_mutual_information.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-normalized_mutual_information)

EchoTime estimates mutual information from a joint histogram of aligned, resampled observations. It compares observed joint mass with the product of marginal masses, then divides by the geometric mean of marginal entropies. The animation shows the actual bin counts and information terms. The resulting finite-sample dependence estimate is sensitive to the declared binning rule.

### Calculation

```text
I(X;Y)/sqrt(H(X)*H(Y)); bins=clip(round(sqrt(n/4)),4,20); natural logarithms
```

1. Use the aligned resampled observations and the native bin-count rule.
2. Count their joint histogram and normalize it to probability mass.
3. Compute MI from joint-versus-independent mass and both marginal entropies.
4. Divide MI by sqrt(Hx*Hy) and clip to [0,1].

**Example similarity:** `0.68284131`.

**Parameters:**

```json
{
  "n_points": 24,
  "default_n_points": 256,
  "channels": 1,
  "preprocessing": "compare_series linear resampling followed by per-channel population z-score",
  "demonstration_note": "24 points expose the computation; production default is 256",
  "bins_per_axis": 4,
  "x_bin_edges": [
    -1.9249938311141905,
    -0.9791700904722576,
    -0.033346349830324584,
    0.9124773908116084,
    1.8583011314535414
  ],
  "y_bin_edges": [
    -2.010364037206175,
    -1.0094117352307777,
    -0.008459433255380233,
    0.9924928687200172,
    1.9934451706954148
  ],
  "log_base": "e"
}
```

### Interpretation and limits

- Binning and finite sample size introduce estimation bias; a nonzero score is not a significance test.
- The native function needs at least twelve finite paired observations and gives constant inputs a zero convention.
- Dependence does not establish causality, waveform equality or temporal forecasting ability.

### Definition sources

- [EchoTime comparison implementation](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/similarity.py)
