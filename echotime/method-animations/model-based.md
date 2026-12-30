# Fitted dynamics and models

[All animation families](README.md) · [Existing web Methods Atlas](https://timeinfra.tech/echotime/guide/methods.html#method-animations)

The values below belong to the documented synthetic example. Animation coverage and EchoTime API coverage are separate.

- [Autoregressive-coefficient distance](#ar_distance)
- [AR log-spectrum distance](#ar_spectrum_distance)
- [Symmetric AR cross-prediction error](#ar_prediction_error_distance)
- [Discretized Markov-transition distance](#markov_distance)
- [Linear-trend model distance](#linear_trend_model_distance)

<a id="ar_distance"></a>
## Autoregressive-coefficient distance · `ar_distance`

**Demonstration:** Specified illustrative protocol

**EchoTime coverage:** Possible addition

![Autoregressive-coefficient distance: four-stage numerical explanation](../assets/method-animations/media/ar_distance.gif)

[Static image](../assets/method-animations/media/ar_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/ar_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-ar_distance)

Fit a separately centered AR(2) model by conditional least squares to each short input, then compare the two lag coefficients. The distance describes this specified fitted linear recurrence. Mean level and innovation variance are excluded from the coefficient vector in this example.

### Calculation

```text
z_t = phi_1*z_(t-1)+phi_2*z_(t-2)+e_t; d=||phi_x-phi_y||_2
```

1. Remove each series' sample mean and construct two lagged predictors.
2. Fit the same AR(2) equation by ordinary least squares for each input.
3. Compare the corresponding lag-one and lag-two coefficients.
4. Take the Euclidean norm of the coefficient difference.

**Example distance:** `0.33905042`. Distance between separately demeaned conditional-OLS AR(2) coefficients.

**Parameters:**

```json
{
  "order": 2,
  "demean": "separately using full series mean",
  "intercept": false,
  "estimator": "conditional OLS, no regularization",
  "residual_variance": "mean squared fitted residual",
  "beta_x": [
    1.0243090422834804,
    -0.6188171023843692
  ],
  "beta_y": [
    1.2418713737062936,
    -0.8788590636409944
  ],
  "ar_companion_root_radii_x": [
    0.7866492880466931,
    0.7866492880466931
  ],
  "ar_companion_root_radii_y": [
    0.9374748336040784,
    0.9374748336040784
  ]
}
```

### Interpretation and limits

- The example fixes order two and demeans each series separately. Changing order, centering or estimator changes the fitted object.
- Sixteen samples suffice only for an illustration, not a reliable claim about the generating process.
- Coefficient similarity does not establish equal innovation noise, nonlinear dependence or causal dynamics.

### Definition sources

- [statsmodels: conditional least-squares autoregression](https://www.statsmodels.org/stable/generated/statsmodels.tsa.ar_model.AutoReg.html)
- [Exact illustrative inputs and encoder definitions](https://github.com/ZipengWu365/EchoTime/blob/main/tools/method_animation_data/feature_model_embedding.py)

<a id="ar_spectrum_distance"></a>
## AR log-spectrum distance · `ar_spectrum_distance`

**Demonstration:** Specified illustrative protocol

**EchoTime coverage:** Possible addition

![AR log-spectrum distance: four-stage numerical explanation](../assets/method-animations/media/ar_spectrum_distance.gif)

[Static image](../assets/method-animations/media/ar_spectrum_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/ar_spectrum_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-ar_spectrum_distance)

Fit the same centered AR(2) model to each input and evaluate its implied spectrum on 17 shared frequencies. The animation compares natural-log spectra with Euclidean distance. The two final fits are stable; their fitted residual variances are included, so both spectral shape and power level affect the score.

### Calculation

```text
S(w)=sigma^2/|1-sum_(j=1)^2 phi_j exp(-ijw)|^2; d=||log S_x-log S_y||_2
```

1. Demean each input, build two lags and fit conditional-OLS AR(2) models.
2. Check stability and evaluate sigma^2 / |1-phi_1 exp(-iw)-phi_2 exp(-2iw)|^2.
3. Take natural logs on the same 17-point frequency grid.
4. Take the Euclidean norm of the log-spectrum difference.

**Example distance:** `5.9653596`. Unweighted L2 over 17 natural-log spectral coordinates; no integration weighting.

**Parameters:**

```json
{
  "order": 2,
  "demean": "separately using full series mean",
  "intercept": false,
  "estimator": "conditional OLS, no regularization",
  "residual_variance": "mean squared fitted residual",
  "beta_x": [
    1.0243090422834804,
    -0.6188171023843692
  ],
  "beta_y": [
    1.2418713737062936,
    -0.8788590636409944
  ],
  "ar_companion_root_radii_x": [
    0.7866492880466931,
    0.7866492880466931
  ],
  "ar_companion_root_radii_y": [
    0.9374748336040784,
    0.9374748336040784
  ],
  "omega": [
    0.0,
    0.19634954084936207,
    0.39269908169872414,
    0.5890486225480862,
    0.7853981633974483,
    0.9817477042468103,
    1.1780972450961724,
    1.3744467859455345,
    1.5707963267948966,
    1.7671458676442586,
    1.9634954084936207,
    2.1598449493429825,
    2.356194490192345,
    2.552544031041707,
    2.748893571891069,
    2.945243112740431,
    3.141592653589793
  ],
  "spectrum_convention": "sigma2/abs(AR polynomial)^2; common 1/(2pi) omitted",
  "log_base": "e"
}
```

### Interpretation and limits

- The example fixes order two and demeans each series separately. Changing order, centering or estimator changes the fitted object.
- Sixteen samples suffice only for an illustration, not a reliable claim about the generating process.
- The spectrum is an AR model implication; stability and stationarity assumptions require scrutiny. Grid density and log conventions change the numeric distance.

### Definition sources

- [statsmodels: conditional least-squares autoregression](https://www.statsmodels.org/stable/generated/statsmodels.tsa.ar_model.AutoReg.html)
- [Exact illustrative inputs and encoder definitions](https://github.com/ZipengWu365/EchoTime/blob/main/tools/method_animation_data/feature_model_embedding.py)
- [statsmodels: ARMA lag-polynomial spectra](https://www.statsmodels.org/stable/generated/statsmodels.tsa.arima_process.arma_periodogram.html)

<a id="ar_prediction_error_distance"></a>
## Symmetric AR cross-prediction error · `ar_prediction_error_distance`

**Demonstration:** Specified illustrative protocol

**EchoTime coverage:** Possible addition

![Symmetric AR cross-prediction error: four-stage numerical explanation](../assets/method-animations/media/ar_prediction_error_distance.gif)

[Static image](../assets/method-animations/media/ar_prediction_error_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/ar_prediction_error_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-ar_prediction_error_distance)

Fit centered AR(2) models, apply the x model to y and the y model to x, then average their one-step mean-squared errors. This measures compatibility under a specified predictive model and centering convention. Even a self-comparison can remain positive because fitted innovations are not zero.

### Calculation

```text
d = (mean((y_centered-A_y phi_x)^2)+mean((x_centered-A_x phi_y)^2))/2
```

1. Fit one centered conditional-OLS AR(2) model to each full input.
2. Transfer the x coefficients to centered y, and transfer the y coefficients to centered x.
3. Compute each direction's one-step squared residuals on the available 14 lagged targets.
4. Average the two directional MSEs; interpret this as error rather than a mathematical metric.

**Example symmetric cross error:** `0.097047155`. MSE(x model -> y)=0.047154603; MSE(y model -> x)=0.14693971.

**Parameters:**

```json
{
  "order": 2,
  "demean": "separately using full series mean",
  "intercept": false,
  "estimator": "conditional OLS, no regularization",
  "residual_variance": "mean squared fitted residual",
  "beta_x": [
    1.0243090422834804,
    -0.6188171023843692
  ],
  "beta_y": [
    1.2418713737062936,
    -0.8788590636409944
  ],
  "ar_companion_root_radii_x": [
    0.7866492880466931,
    0.7866492880466931
  ],
  "ar_companion_root_radii_y": [
    0.9374748336040784,
    0.9374748336040784
  ]
}
```

### Interpretation and limits

- The example fixes order two and demeans each series separately. Changing order, centering or estimator changes the fitted object.
- Sixteen samples suffice only for an illustration, not a reliable claim about the generating process.
- This is not a held-out forecast evaluation: both models are fitted to the displayed records and only the comparison mechanism is illustrated. Self-error need not be zero.

### Definition sources

- [statsmodels: conditional least-squares autoregression](https://www.statsmodels.org/stable/generated/statsmodels.tsa.ar_model.AutoReg.html)
- [Exact illustrative inputs and encoder definitions](https://github.com/ZipengWu365/EchoTime/blob/main/tools/method_animation_data/feature_model_embedding.py)

<a id="markov_distance"></a>
## Discretized Markov-transition distance · `markov_distance`

**Demonstration:** Specified illustrative protocol

**EchoTime coverage:** Possible addition

![Discretized Markov-transition distance: four-stage numerical explanation](../assets/method-animations/media/markov_distance.gif)

[Static image](../assets/method-animations/media/markov_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/markov_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-markov_distance)

Map observations to three shared value states and count consecutive state transitions. Row-normalized count matrices describe the next-state distribution conditional on the current state. Compare these matrices by Frobenius distance. This illustrates a specified first-order discretization, without establishing that either signal is generated by a Markov chain.

### Calculation

```text
P_ij = count(s_t=i,s_(t+1)=j) / count(s_t=i); d=||P_x-P_y||_F
```

1. Use shared thresholds 0 and 0.7, then count consecutive transitions between the three states.
2. Divide each row by its outgoing-transition count; every row is observed in this example.
3. Square differences between corresponding conditional transition probabilities.
4. Sum these squared differences and take their square root, giving the Frobenius norm.

**Example distance:** `0.18856181`. Frobenius norm on conditional transition probabilities; rows unweighted.

**Parameters:**

```json
{
  "state_thresholds": [
    0.0,
    0.7
  ],
  "order": 1,
  "smoothing": 0,
  "unobserved_rows": "not present in this example",
  "P_x": [
    [
      0.5,
      0.5,
      0.0
    ],
    [
      0.4,
      0.2,
      0.4
    ],
    [
      0.0,
      0.3333333333333333,
      0.6666666666666666
    ]
  ],
  "P_y": [
    [
      0.5,
      0.5,
      0.0
    ],
    [
      0.3333333333333333,
      0.3333333333333333,
      0.3333333333333333
    ],
    [
      0.0,
      0.4,
      0.6
    ]
  ]
}
```

### Interpretation and limits

- State boundaries and sampling interval define the estimated transitions; independently chosen bins would not have matching meanings.
- Unobserved rows need a documented smoothing or missing-row policy. No smoothing is used here because every row has observations.
- First-order transition matrices discard longer history and do not prove causal equivalence or equal state occupancy.

### Definition sources

- [Imported registry: named feature and comparison conventions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)
- [Exact illustrative inputs and encoder definitions](https://github.com/ZipengWu365/EchoTime/blob/main/tools/method_animation_data/feature_model_embedding.py)

<a id="linear_trend_model_distance"></a>
## Linear-trend model distance · `linear_trend_model_distance`

**Demonstration:** Checked against EchoTime

**EchoTime coverage:** Implemented in EchoTime · `linear_trend_model_distance`

![Linear-trend model distance: four-stage numerical explanation](../assets/method-animations/media/linear_trend_model_distance.gif)

[Static image](../assets/method-animations/media/linear_trend_model_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/linear_trend_model_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-linear_trend_model_distance)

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
