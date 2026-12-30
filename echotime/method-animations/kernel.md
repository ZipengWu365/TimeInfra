# Kernel constructions

[All animation families](README.md) · [Existing web Methods Atlas](https://timeinfra.tech/echotime/guide/methods.html#method-animations)

The values below belong to the documented synthetic example. Animation coverage and EchoTime API coverage are separate.

- [Linear inner-product kernel](#linear_kernel)
- [Polynomial kernel](#polynomial_kernel)
- [Sigmoid similarity transform](#sigmoid_kernel)
- [Gaussian kernel on aligned values](#rbf_kernel)
- [Exponential transform of DTW](#dtw_rbf_kernel)
- [Exponential transform of SBD](#sbd_kernel)
- [Exponential soft-DTW divergence](#soft_dtw_kernel)
- [Global alignment kernel](#gak)
- [Log global alignment score](#lgak)
- [Weighted lag correlation score](#weighted_ncc_kernel)

<a id="linear_kernel"></a>
## Linear inner-product kernel · `linear_kernel`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Linear inner-product kernel: four-stage numerical explanation](../assets/method-animations/media/linear_kernel.gif)

[Static image](../assets/method-animations/media/linear_kernel.png) · [Inputs and full calculation trace](../assets/method-animations/traces/linear_kernel.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-linear_kernel)

The linear kernel adds products of corresponding coordinates. Its animation shows which indices contribute positively or negatively before adding them into the inner product. It preserves amplitude and offset effects unless preprocessing removes them, and its scale grows with vector energy.

### Calculation

```text
K(x,y)=sum_i x_i*y_i
```

1. Use the same aligned coordinate system for both vectors.
2. Compute and sum the coordinatewise contributions shown in the plot.
3. Apply the specified scalar kernel transformation to that complete sum.
4. Read the pair score; kernel magnitude is not a calibrated similarity probability.

**Example kernel score:** `22.68`. The explicit definition and parameters shown on this card.

**Parameters:**

```json
{
  "preprocessing": "none"
}
```

### Interpretation and limits

- An inner product is not bounded by one and can be negative; normalization would produce a different kernel or cosine score.
- No local time warping is performed by this aligned-vector construction.

### Definition sources

- [scikit-learn: pairwise kernels and their formulas](https://scikit-learn.org/stable/modules/metrics.html)

<a id="polynomial_kernel"></a>
## Polynomial kernel · `polynomial_kernel`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Polynomial kernel: four-stage numerical explanation](../assets/method-animations/media/polynomial_kernel.gif)

[Static image](../assets/method-animations/media/polynomial_kernel.png) · [Inputs and full calculation trace](../assets/method-animations/traces/polynomial_kernel.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-polynomial_kernel)

The polynomial kernel first computes an inner product, then applies a shifted integer power. Here degree three creates nonlinear interactions implicitly without constructing every product feature. The animation separates the coordinate sum from its nonlinear expansion, so the large final magnitude is not mistaken for a probability.

### Calculation

```text
K(x,y)=(0.1*dot(x,y)+1)^3
```

1. Use the same aligned coordinate system for both vectors.
2. Compute and sum the coordinatewise contributions shown in the plot.
3. Apply the specified scalar kernel transformation to that complete sum.
4. Read the pair score; kernel magnitude is not a calibrated similarity probability.

**Example kernel score:** `34.901665`. The explicit definition and parameters shown on this card.

**Parameters:**

```json
{
  "preprocessing": "none",
  "gamma": 0.1,
  "coef0": 1.0,
  "degree": 3
}
```

### Interpretation and limits

- The usual positive-semidefinite guarantee uses a nonnegative scale/offset and integer degree. Large norms or degrees can dominate numerically.
- No local time warping is performed by this aligned-vector construction.

### Definition sources

- [scikit-learn: pairwise kernels and their formulas](https://scikit-learn.org/stable/modules/metrics.html)

<a id="sigmoid_kernel"></a>
## Sigmoid similarity transform · `sigmoid_kernel`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Sigmoid similarity transform: four-stage numerical explanation](../assets/method-animations/media/sigmoid_kernel.gif)

[Static image](../assets/method-animations/media/sigmoid_kernel.png) · [Inputs and full calculation trace](../assets/method-animations/traces/sigmoid_kernel.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-sigmoid_kernel)

This sigmoid score maps an affine inner product through tanh. The animation shows saturation: sufficiently large input scores compress into a narrow output range. The formula is commonly called a sigmoid kernel, but arbitrary scale and offset choices do not guarantee a positive-semidefinite Gram matrix.

### Calculation

```text
K(x,y)=tanh(0.1*dot(x,y)-0.5)
```

1. Use the same aligned coordinate system for both vectors.
2. Compute and sum the coordinatewise contributions shown in the plot.
3. Apply the specified scalar kernel transformation to that complete sum.
4. Read the pair score; kernel magnitude is not a calibrated similarity probability.

**Example kernel score:** `0.94338981`. The explicit definition and parameters shown on this card.

**Parameters:**

```json
{
  "preprocessing": "none",
  "gamma": 0.1,
  "coef0": -0.5
}
```

### Interpretation and limits

- A bounded output does not establish positive semidefiniteness or a probabilistic interpretation; saturation can hide changes in the input dot product.
- No local time warping is performed by this aligned-vector construction.

### Definition sources

- [scikit-learn: pairwise kernels and their formulas](https://scikit-learn.org/stable/modules/metrics.html)

<a id="rbf_kernel"></a>
## Gaussian kernel on aligned values · `rbf_kernel`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Gaussian kernel on aligned values: four-stage numerical explanation](../assets/method-animations/media/rbf_kernel.gif)

[Static image](../assets/method-animations/media/rbf_kernel.png) · [Inputs and full calculation trace](../assets/method-animations/traces/rbf_kernel.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-rbf_kernel)

The Gaussian RBF kernel converts squared Euclidean discrepancy between aligned vectors into an exponentially decreasing score. The animation first accumulates squared residuals, then locates that total on the exponential curve. Its bandwidth controls how quickly disagreement reduces the score, while time alignment remains fixed.

### Calculation

```text
K(x,y)=exp(-0.4*sum_i (x_i-y_i)^2)
```

1. Use the same aligned coordinate system for both vectors.
2. Compute and sum the coordinatewise contributions shown in the plot.
3. Apply the specified scalar kernel transformation to that complete sum.
4. Read the pair score; kernel magnitude is not a calibrated similarity probability.

**Example kernel score:** `0.14719456`. The explicit definition and parameters shown on this card.

**Parameters:**

```json
{
  "preprocessing": "none",
  "gamma": 0.4
}
```

### Interpretation and limits

- Signal scaling changes effective bandwidth. Equal dimensionality and aligned coordinates are required by this illustrated vector kernel.
- No local time warping is performed by this aligned-vector construction.

### Definition sources

- [scikit-learn: pairwise kernels and their formulas](https://scikit-learn.org/stable/modules/metrics.html)

<a id="dtw_rbf_kernel"></a>
## Exponential transform of DTW · `dtw_rbf_kernel`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Exponential transform of DTW: four-stage numerical explanation](../assets/method-animations/media/dtw_rbf_kernel.gif)

[Static image](../assets/method-animations/media/dtw_rbf_kernel.png) · [Inputs and full calculation trace](../assets/method-animations/traces/dtw_rbf_kernel.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-dtw_rbf_kernel)

This construction first selects the minimum-cost DTW path and then exponentially transforms its squared distance. The animation shows the path calculation before the score conversion. Although the formula resembles a Gaussian kernel, replacing Euclidean distance by DTW does not automatically preserve positive semidefiniteness.

### Calculation

```text
K=exp(-0.7*DTW(x,y)^2), DTW uses squared costs then square root
```

1. Build squared local costs and a monotone DTW recurrence.
2. Select the path with the least accumulated discrepancy.
3. Use that accumulated cost as DTW squared in exp(-gamma*cost).
4. Interpret the decreasing score with gamma=0.7 and the stated local norm.

**Example kernel score:** `0.86935824`. The explicit definition and parameters shown on this card.

**Parameters:**

```json
{
  "gamma": 0.7,
  "base_distance": 0.4472135954999581,
  "squared_distance": 0.20000000000000015
}
```

### Interpretation and limits

- A DTW-based exponential may produce an indefinite Gram matrix. Do not infer kernel-method guarantees from its name.
- The value changes with the path band, local cost and distance normalization.

### Definition sources

- [tslearn: DTW definitions and path constraints](https://tslearn.readthedocs.io/en/stable/user_guide/dtw.html)
- [Cuturi (2011): local-kernel conditions for global alignment](https://marcocuturi.net/Papers/cuturi11fast.pdf)

<a id="sbd_kernel"></a>
## Exponential transform of SBD · `sbd_kernel`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Exponential transform of SBD: four-stage numerical explanation](../assets/method-animations/media/sbd_kernel.gif)

[Static image](../assets/method-animations/media/sbd_kernel.png) · [Inputs and full calculation trace](../assets/method-animations/traces/sbd_kernel.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-sbd_kernel)

SBD selects the largest normalized cross-correlation over global shifts, then subtracts it from one. This atlas construction maps that SBD value through exp(-2*SBD). The lag sweep makes its shift tolerance visible, while its full-series normalization distinguishes it from overlap-normalized Pearson correlation.

### Calculation

```text
K=exp(-2*(1-max_lag NCC_lag(z(x),z(y))))
```

1. Z-normalize both series using their own full-series mean and standard deviation.
2. Evaluate zero-padded cross-correlation at every global lag.
3. Set SBD to one minus the largest full-energy-normalized correlation.
4. Apply exp(-2*SBD) to obtain the stated kernel-like score.

**Example kernel score:** `0.82362`. The explicit definition and parameters shown on this card.

**Parameters:**

```json
{
  "gamma": 2.0,
  "normalize": true,
  "NCC_normalization": "full-series L2 energies",
  "best_lag": -1,
  "sbd": 0.09702301325884444
}
```

### Interpretation and limits

- Maximizing over shifts and exponentiating a distance-like score do not establish positive semidefiniteness.
- Only one global lag is chosen. Constant inputs have undefined statistical normalization and need an explicit software convention.

### Definition sources

- [EchoTime low-level similarity implementations](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/similarity_methods.py)
- [EchoTime imported atlas: named formula conventions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)

<a id="soft_dtw_kernel"></a>
## Exponential soft-DTW divergence · `soft_dtw_kernel`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Exponential soft-DTW divergence: four-stage numerical explanation](../assets/method-animations/media/soft_dtw_kernel.gif)

[Static image](../assets/method-animations/media/soft_dtw_kernel.png) · [Inputs and full calculation trace](../assets/method-animations/traces/soft_dtw_kernel.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-soft_dtw_kernel)

This imported atlas name denotes an exponential of the self-corrected soft-DTW divergence. It first includes contributions from multiple alignments, subtracts both self terms, then applies exp(-D/gamma). This explicit construction is separate from directly exponentiating raw soft-DTW or choosing a modified local kernel for GAK.

### Calculation

```text
K=exp(-D_gamma/gamma); D_gamma=sDTW(x,y)-0.5*sDTW(x,x)-0.5*sDTW(y,y)
```

1. Compute cross and self soft-DTW objectives with the same gamma and local cost.
2. Inspect the diffuse occupancy of alternative alignments.
3. Subtract the self terms to obtain the corrected divergence D.
4. Evaluate exp(-D/gamma) using gamma=0.7.

**Example kernel score:** `0.65564656`. The explicit definition and parameters shown on this card.

**Parameters:**

```json
{
  "gamma": 0.7,
  "ground_cost": "squared Euclidean",
  "divergence": 0.2954933934215753
}
```

### Interpretation and limits

- A corrected divergence does not by itself prove that its exponential is a positive-semidefinite kernel for an arbitrary ground cost.
- This gamma is used for both soft alignment and the final exponential; a separate outer bandwidth would define another variant.

### Definition sources

- [Blondel, Mensch and Vert (2021): corrected divergences](https://proceedings.mlr.press/v130/blondel21a.html)
- [Cuturi and Blondel (2017): Soft-DTW](https://proceedings.mlr.press/v70/cuturi17a.html)
- [EchoTime imported atlas: named formula conventions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)

<a id="gak"></a>
## Global alignment kernel · `gak`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Global alignment kernel: four-stage numerical explanation](../assets/method-animations/media/gak.gif)

[Static image](../assets/method-animations/media/gak.png) · [Inputs and full calculation trace](../assets/method-animations/traces/gak.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-gak)

The Global Alignment Kernel adds products of local similarities over all monotone alignment paths. The dynamic program uses a sum rather than choosing a minimum-cost predecessor. Here the local kernel is phi/(2-phi), with phi a Gaussian, following a sufficient positive-definiteness construction; the displayed result is unnormalized.

### Calculation

```text
K_ij=kappa_ij*(K_(i-1,j)+K_(i,j-1)+K_(i-1,j-1)); kappa=phi/(2-phi), K_00=1
```

1. Build phi=exp(-squared_cost/(2*sigma^2)) with sigma=1, then kappa=phi/(2-phi).
2. Multiply each local kappa by the sum of its three predecessor path weights.
3. Accumulate every monotone alignment; do not replace the sum with a maximum or minimum.
4. Read the unnormalized path sum; optional self-normalization is a separate step.

**Example kernel score:** `3739.5094`. The explicit definition and parameters shown on this card.

**Parameters:**

```json
{
  "sigma": 1.0,
  "local_kernel": "phi/(2-phi)",
  "normalization": "none",
  "hard_path_band": null,
  "epsilon": 0.0,
  "raw_gak": 3739.5094447576153
}
```

### Interpretation and limits

- An arbitrary local similarity or hard path restriction does not inherit the stated positive-definiteness construction.
- Raw path sums depend strongly on sequence length and can overflow for long inputs; log-domain computation and self-normalization are distinct remedies.

### Definition sources

- [Cuturi (2011): local-kernel conditions for global alignment](https://marcocuturi.net/Papers/cuturi11fast.pdf)
- [EchoTime imported atlas: named formula conventions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)

<a id="lgak"></a>
## Log global alignment score · `lgak`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Log global alignment score: four-stage numerical explanation](../assets/method-animations/media/lgak.gif)

[Static image](../assets/method-animations/media/lgak.png) · [Inputs and full calculation trace](../assets/method-animations/traces/lgak.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-lgak)

Log GAK applies a logarithm to the positive sum of alignment weights. The underlying computation still uses sum-product dynamic programming, so all admissible paths contribute. This card uses Cuturi's modified Gaussian local kernel and reports log of the unnormalized path sum, with a stated tiny epsilon for numerical definition.

### Calculation

```text
log(K_GA+1e-12), K_GA=sum_paths product(phi/(2-phi)), phi=exp(-(x_i-y_j)^2/2)
```

1. Build phi=exp(-squared_cost/(2*sigma^2)) with sigma=1, then kappa=phi/(2-phi).
2. Multiply each local kappa by the sum of its three predecessor path weights.
3. Accumulate every monotone alignment; do not replace the sum with a maximum or minimum.
4. Apply log(K+epsilon) to compress the positive output scale.

**Example kernel score:** `8.2267097`. The explicit definition and parameters shown on this card.

**Parameters:**

```json
{
  "sigma": 1.0,
  "local_kernel": "phi/(2-phi)",
  "normalization": "none",
  "hard_path_band": null,
  "epsilon": 1e-12,
  "raw_gak": 3739.5094447576153
}
```

### Interpretation and limits

- The logarithm does not generally preserve positive semidefiniteness; log GAK is a score transformation, not an automatic Mercer kernel.
- Raw path sums depend strongly on sequence length and can overflow for long inputs; log-domain computation and self-normalization are distinct remedies.

### Definition sources

- [Cuturi (2011): local-kernel conditions for global alignment](https://marcocuturi.net/Papers/cuturi11fast.pdf)
- [EchoTime imported atlas: named formula conventions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)

<a id="weighted_ncc_kernel"></a>
## Weighted lag correlation score · `weighted_ncc_kernel`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Weighted lag correlation score: four-stage numerical explanation](../assets/method-animations/media/weighted_ncc_kernel.gif)

[Static image](../assets/method-animations/media/weighted_ncc_kernel.png) · [Inputs and full calculation trace](../assets/method-animations/traces/weighted_ncc_kernel.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-weighted_ncc_kernel)

This explicitly specified score averages normalized cross-correlations across lags using fixed symmetric weights. Nearby shifts receive more weight than large shifts; no winning lag is selected. The animation separates correlation, lag preference, multiplication and accumulation, making clear how the score differs from maximum NCC.

### Calculation

```text
K=sum_l w_l*NCC_l(z(x),z(y)); w_l proportional to exp(-l^2/(2*2^2))
```

1. Z-normalize the input and compute full-energy NCC for all zero-padded shifts.
2. Assign Gaussian lag weights with sigma=2 and normalize their sum to one.
3. Multiply every lag correlation by its corresponding weight.
4. Sum the contributions; this score averages lag evidence rather than selecting one lag.

**Example kernel score:** `0.28020318`. The explicit definition and parameters shown on this card.

**Parameters:**

```json
{
  "lag_sigma": 2.0,
  "weights": [
    7.991883346614543e-06,
    6.691521999827503e-05,
    0.00043634204600584767,
    0.0022159277531582037,
    0.008764164276189704,
    0.026995526470205037,
    0.06475890149700968,
    0.12098555592953981,
    0.17603294517029064,
    0.1994714595085123,
    0.17603294517029064,
    0.12098555592953981,
    0.06475890149700968,
    0.026995526470205037,
    0.008764164276189704,
    0.0022159277531582037,
    0.00043634204600584767,
    6.691521999827503e-05,
    7.991883346614543e-06
  ],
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
  "normalization": "full-series energy; weights sum to one",
  "centered": true
}
```

### Interpretation and limits

- Weighting rules are part of the definition. This generic atlas formula does not supply a positive-semidefinite guarantee for arbitrary lag weights.
- Full-series normalization, zero padding and centering differ from overlap-specific correlations. Constant inputs need a separate convention.

### Definition sources

- [EchoTime low-level similarity implementations](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/similarity_methods.py)
- [EchoTime imported atlas: named formula conventions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)
