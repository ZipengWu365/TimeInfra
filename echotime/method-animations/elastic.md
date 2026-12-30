# Elastic alignment and edit operations

[All animation families](README.md) · [Existing web Methods Atlas](https://timeinfra.tech/echotime/guide/methods.html#method-animations)

The values below belong to the documented synthetic example. Animation coverage and EchoTime API coverage are separate.

- [Dynamic time warping](#dtw)
- [DTW with a path band](#cdtw)
- [DTW with slope constraints](#itakura_dtw)
- [Weighted dynamic time warping](#wdtw)
- [DTW on first differences](#ddtw)
- [Weighted DTW on differences](#wddtw)
- [Soft dynamic time warping](#soft_dtw)
- [Soft-DTW divergence](#soft_dtw_divergence)
- [LCSS matched fraction](#lcss_similarity)
- [One minus LCSS similarity](#lcss_distance)
- [Edit distance on real sequences](#edr)
- [SWALE rewards and gap costs](#swale_similarity)
- [Edit distance with a real gap](#erp)
- [Move, split and merge](#msm)
- [Time warp edit distance](#twed)
- [Discrete Frechet bottleneck](#discrete_frechet)
- [Global sequence alignment](#needleman_wunsch_similarity)
- [Local sequence alignment](#smith_waterman_similarity)
- [DTW on local shape descriptors](#shape_dtw)
- [Independent-channel DTW](#independent_dtw)
- [Independent-channel CDTW](#independent_cdtw)
- [Independent-channel WDTW](#independent_wdtw)
- [Independent-channel DDTW](#independent_ddtw)
- [Independent-channel ERP](#independent_erp)

<a id="dtw"></a>
## Dynamic time warping · `dtw`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Conceptually covered · `dtw_similarity`

![Dynamic time warping: four-stage numerical explanation](../assets/method-animations/media/dtw.gif)

[Static image](../assets/method-animations/media/dtw.png) · [Inputs and full calculation trace](../assets/method-animations/traces/dtw.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-dtw)

DTW compares ordered series while allowing repeated matches along a monotone alignment path. The animation builds squared pointwise costs, fills the dynamic-programming table, and traces a minimum-cost path. This reference example returns the square root of the total cost; EchoTime's composite dtw_similarity uses a different local cost and scaling.

### Calculation

```text
DTW(x,y) = sqrt(min_path sum_(i,j) (x_i-y_j)^2)
```

1. Choose raw observations and any neighborhood descriptor.
2. Compute local squared discrepancies; apply the indicated weights or admissibility mask.
3. At each admissible cell, add its local cost to the smallest predecessor cost.
4. Trace one minimizing path and take the square root of its accumulated objective.

**Example distance:** `0.4472136`. The explicit definition and parameters shown on this card.

**Parameters:**

```json
{
  "local_cost": "squared Euclidean",
  "final_square_root": true,
  "normalization": "none"
}
```

### Interpretation and limits

- Unrestricted warping can align events that should remain distinct; the output is not generally a metric.
- Signal scale, path constraints and final normalization must match before distances from different tools are compared.

### Definition sources

- [tslearn: DTW definitions and path constraints](https://tslearn.readthedocs.io/en/stable/user_guide/dtw.html)
- [EchoTime imported atlas: named formula conventions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)

<a id="cdtw"></a>
## DTW with a path band · `cdtw`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Conceptually covered · `dtw_similarity`

![DTW with a path band: four-stage numerical explanation](../assets/method-animations/media/cdtw.gif)

[Static image](../assets/method-animations/media/cdtw.png) · [Inputs and full calculation trace](../assets/method-animations/traces/cdtw.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-cdtw)

Constrained DTW restricts the allowed correspondences before optimizing their cumulative cost. Here only cells at most one sample from the diagonal are admissible. Empty cells in the animation are forbidden states, not zero-cost matches; the same recurrence operates on the remaining band.

### Calculation

```text
cDTW = sqrt(min_path sum (x_i-y_j)^2), with |i-j| <= 1
```

1. Choose raw observations and any neighborhood descriptor.
2. Compute local squared discrepancies; apply the indicated weights or admissibility mask.
3. At each admissible cell, add its local cost to the smallest predecessor cost.
4. Trace one minimizing path and take the square root of its accumulated objective.

**Example distance:** `0.4472136`. The explicit definition and parameters shown on this card.

**Parameters:**

```json
{
  "local_cost": "squared Euclidean",
  "final_square_root": true,
  "normalization": "none",
  "window": 1
}
```

### Interpretation and limits

- A narrow band can exclude the desired alignment. Unequal-length inputs require an endpoint-aware constraint.
- Signal scale, path constraints and final normalization must match before distances from different tools are compared.

### Definition sources

- [tslearn: DTW definitions and path constraints](https://tslearn.readthedocs.io/en/stable/user_guide/dtw.html)
- [EchoTime imported atlas: named formula conventions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)

<a id="itakura_dtw"></a>
## DTW with slope constraints · `itakura_dtw`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Possible addition

![DTW with slope constraints: four-stage numerical explanation](../assets/method-animations/media/itakura_dtw.gif)

[Static image](../assets/method-animations/media/itakura_dtw.png) · [Inputs and full calculation trace](../assets/method-animations/traces/itakura_dtw.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-itakura_dtw)

An Itakura-style parallelogram limits how strongly an alignment can stretch near either endpoint. This equal-length illustration uses slopes one half and two, anchored at the first and last samples. Dynamic programming then finds the least-cost path inside that explicitly shown region.

### Calculation

```text
Allowed: i/2 <= j <= 2i and (n-1-i)/2 <= n-1-j <= 2(n-1-i)
```

1. Choose raw observations and any neighborhood descriptor.
2. Compute local squared discrepancies; apply the indicated weights or admissibility mask.
3. At each admissible cell, add its local cost to the smallest predecessor cost.
4. Trace one minimizing path and take the square root of its accumulated objective.

**Example distance:** `0.74161985`. The explicit definition and parameters shown on this card.

**Parameters:**

```json
{
  "local_cost": "squared Euclidean",
  "final_square_root": true,
  "normalization": "none",
  "itakura": true
}
```

### Interpretation and limits

- Mask discretization and unequal-length slope conventions differ across libraries; this card specifies an equal-length integer-grid example.
- Signal scale, path constraints and final normalization must match before distances from different tools are compared.

### Definition sources

- [tslearn: DTW definitions and path constraints](https://tslearn.readthedocs.io/en/stable/user_guide/dtw.html)
- [EchoTime imported atlas: named formula conventions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)

<a id="wdtw"></a>
## Weighted dynamic time warping · `wdtw`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Possible addition

![Weighted dynamic time warping: four-stage numerical explanation](../assets/method-animations/media/wdtw.gif)

[Static image](../assets/method-animations/media/wdtw.png) · [Inputs and full calculation trace](../assets/method-animations/traces/wdtw.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-wdtw)

Weighted DTW changes the price of a match according to its displacement from the diagonal. The local squared discrepancy is multiplied by a logistic weight that increases with displacement. The animation then optimizes those weighted costs and displays the resulting path, without imposing a hard band.

### Calculation

```text
w(k)=1/(1+exp(-0.6*(k-L/2))); d=sqrt(min_path sum w(|i-j|)*(x_i-y_j)^2)
```

1. Choose raw observations and any neighborhood descriptor.
2. Compute local squared discrepancies; apply the indicated weights or admissibility mask.
3. At each admissible cell, add its local cost to the smallest predecessor cost.
4. Trace one minimizing path and take the square root of its accumulated objective.

**Example distance:** `0.12037329`. The explicit definition and parameters shown on this card.

**Parameters:**

```json
{
  "local_cost": "squared Euclidean",
  "final_square_root": true,
  "normalization": "none",
  "weighted": true,
  "g": 0.6
}
```

### Interpretation and limits

- These weights are at most one: the penalty is relative across displacements, not an added nonnegative surcharge to ordinary DTW.
- Signal scale, path constraints and final normalization must match before distances from different tools are compared.

### Definition sources

- [aeon: logistic weighted DTW](https://www.aeon-toolkit.org/en/stable/api_reference/auto_generated/aeon.distances.wdtw_distance.html)
- [EchoTime imported atlas: named formula conventions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)

<a id="ddtw"></a>
## DTW on first differences · `ddtw`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Conceptually covered · `dtw_similarity`

![DTW on first differences: four-stage numerical explanation](../assets/method-animations/media/ddtw.gif)

[Static image](../assets/method-animations/media/ddtw.png) · [Inputs and full calculation trace](../assets/method-animations/traces/ddtw.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-ddtw)

This atlas entry applies DTW to first differences, so the alignment responds to changes rather than absolute levels. The first frames expose the transformed series before the local table is accumulated. It is an explicit first-difference variant; other DDTW implementations use a smoothed derivative estimator.

### Calculation

```text
Delta x_i=x_(i+1)-x_i; d=DTW(Delta x,Delta y), squared costs then square root
```

1. Take first differences with the stated convention.
2. Compute local squared discrepancies; apply the indicated weights or admissibility mask.
3. At each admissible cell, add its local cost to the smallest predecessor cost.
4. Trace one minimizing path and take the square root of its accumulated objective.

**Example distance:** `0.89442719`. The explicit definition and parameters shown on this card.

**Parameters:**

```json
{
  "local_cost": "squared Euclidean",
  "final_square_root": true,
  "normalization": "none",
  "derivative": "adjacent first differences; n-1 outputs"
}
```

### Interpretation and limits

- Differencing removes constant offsets and amplifies high-frequency noise. The result depends on the derivative estimator.
- Signal scale, path constraints and final normalization must match before distances from different tools are compared.

### Definition sources

- [tslearn: DTW definitions and path constraints](https://tslearn.readthedocs.io/en/stable/user_guide/dtw.html)
- [EchoTime imported atlas: named formula conventions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)

<a id="wddtw"></a>
## Weighted DTW on differences · `wddtw`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Possible addition

![Weighted DTW on differences: four-stage numerical explanation](../assets/method-animations/media/wddtw.gif)

[Static image](../assets/method-animations/media/wddtw.png) · [Inputs and full calculation trace](../assets/method-animations/traces/wddtw.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-wddtw)

This variant first takes adjacent differences and then uses displacement-weighted DTW. It combines sensitivity to local changes with a preference for smaller index displacement. The displayed derivative table and weighted path belong to that stated composition, which need not equal every library's WDDTW convention.

### Calculation

```text
d=sqrt(min_path sum w(|i-j|)*(Delta x_i-Delta y_j)^2), g=0.6
```

1. Take first differences with the stated convention.
2. Compute local squared discrepancies; apply the indicated weights or admissibility mask.
3. At each admissible cell, add its local cost to the smallest predecessor cost.
4. Trace one minimizing path and take the square root of its accumulated objective.

**Example distance:** `0.23646036`. The explicit definition and parameters shown on this card.

**Parameters:**

```json
{
  "local_cost": "squared Euclidean",
  "final_square_root": true,
  "normalization": "none",
  "derivative": "adjacent first differences; n-1 outputs",
  "weighted": true,
  "g": 0.6
}
```

### Interpretation and limits

- Both derivative estimation and the logistic slope change the answer; offset tolerance does not imply robustness to arbitrary noise.
- Signal scale, path constraints and final normalization must match before distances from different tools are compared.

### Definition sources

- [aeon: logistic weighted DTW](https://www.aeon-toolkit.org/en/stable/api_reference/auto_generated/aeon.distances.wdtw_distance.html)
- [EchoTime imported atlas: named formula conventions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)

<a id="soft_dtw"></a>
## Soft dynamic time warping · `soft_dtw`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Possible addition

![Soft dynamic time warping: four-stage numerical explanation](../assets/method-animations/media/soft_dtw.gif)

[Static image](../assets/method-animations/media/soft_dtw.png) · [Inputs and full calculation trace](../assets/method-animations/traces/soft_dtw.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-soft_dtw)

Soft-DTW replaces the hard minimum over alignment alternatives with a log-sum-exp soft minimum. Many paths contribute to the result, and the gradient with respect to local costs gives expected cell occupancy. The score is a smooth objective and may be negative or favor a point different from the input itself.

### Calculation

```text
R_ij=(x_i-y_j)^2-gamma*log(sum_predecessors exp(-R/gamma))
```

1. Form the squared local discrepancy table and choose gamma=0.7.
2. Use -gamma*log(sum(exp(-previous/gamma))) in each DP update.
3. Propagate derivatives backward to display expected alignment occupancy across multiple paths.
4. Read the signed soft objective without choosing a unique path.

**Example soft objective:** `-4.4439633`. The explicit definition and parameters shown on this card.

**Parameters:**

```json
{
  "gamma": 0.7,
  "local_cost": "squared Euclidean",
  "self_x": -4.542304721573488,
  "self_y": -4.93660871304499,
  "cross": -4.4439633238876635
}
```

### Interpretation and limits

- Gamma controls the spread over alignments; this example uses squared local costs and no path band.
- Raw soft-DTW can be negative and has an entropic self-bias; do not treat it as a conventional nonnegative distance.

### Definition sources

- [Cuturi and Blondel (2017): Soft-DTW](https://proceedings.mlr.press/v70/cuturi17a.html)
- [Blondel, Mensch and Vert (2021): corrected divergences](https://proceedings.mlr.press/v130/blondel21a.html)

<a id="soft_dtw_divergence"></a>
## Soft-DTW divergence · `soft_dtw_divergence`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Possible addition

![Soft-DTW divergence: four-stage numerical explanation](../assets/method-animations/media/soft_dtw_divergence.gif)

[Static image](../assets/method-animations/media/soft_dtw_divergence.png) · [Inputs and full calculation trace](../assets/method-animations/traces/soft_dtw_divergence.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-soft_dtw_divergence)

The corrected soft-DTW divergence subtracts self-alignment terms from the cross-series soft score. This removes its nonzero self-cost by construction. The animation shows both the diffuse alignment occupancy and the three-term correction; theoretical nonnegativity and identification results depend on the ground-cost assumptions.

### Calculation

```text
D_gamma(x,y)=sDTW_gamma(x,y)-0.5*sDTW_gamma(x,x)-0.5*sDTW_gamma(y,y)
```

1. Form the squared local discrepancy table and choose gamma=0.7.
2. Use -gamma*log(sum(exp(-previous/gamma))) in each DP update.
3. Propagate derivatives backward to display expected alignment occupancy across multiple paths.
4. Subtract half of softDTW(x,x) and half of softDTW(y,y).

**Example divergence:** `0.29549339`. The explicit definition and parameters shown on this card.

**Parameters:**

```json
{
  "gamma": 0.7,
  "local_cost": "squared Euclidean",
  "self_x": -4.542304721573488,
  "self_y": -4.93660871304499,
  "cross": -4.4439633238876635
}
```

### Interpretation and limits

- Gamma controls the spread over alignments; this example uses squared local costs and no path band.
- A divergence is not automatically a metric; its properties depend on the ground cost and it need not satisfy the triangle inequality.

### Definition sources

- [Cuturi and Blondel (2017): Soft-DTW](https://proceedings.mlr.press/v70/cuturi17a.html)
- [Blondel, Mensch and Vert (2021): corrected divergences](https://proceedings.mlr.press/v130/blondel21a.html)

<a id="lcss_similarity"></a>
## LCSS matched fraction · `lcss_similarity`

**Demonstration:** Checked against EchoTime

**EchoTime coverage:** Implemented in EchoTime · `lcss_similarity`

![LCSS matched fraction: four-stage numerical explanation](../assets/method-animations/media/lcss_similarity.gif)

[Static image](../assets/method-animations/media/lcss_similarity.png) · [Inputs and full calculation trace](../assets/method-animations/traces/lcss_similarity.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-lcss_similarity)

LCSS counts an order-preserving set of sufficiently close sample pairs. Unmatched samples may be skipped, so the result describes matched coverage rather than the magnitude of every residual. The animation uses a tolerance of 0.35 and divides the match count by the shorter sequence length.

### Calculation

```text
L_ij=L_(i-1,j-1)+1 if |x_i-y_j|<=epsilon, else max(L_(i-1,j),L_(i,j-1)); s=L_nm/min(n,m)
```

1. Set the stated local scoring rule, tolerance and boundary conditions.
2. Count tolerance matches and carry forward the larger match count when skipping.
3. Trace the selected predecessor operations from the complete-prefix state.
4. Read the final score with the normalization explicitly stated below.

**Example similarity:** `0.9`. The explicit definition and parameters shown on this card.

**Parameters:**

```json
{
  "normalization": "match count / min(n,m)",
  "local_norm": "absolute difference",
  "epsilon": 0.35
}
```

### Interpretation and limits

- Tolerance changes which pairs count as matches. Missing subsequences may be ignored by the shorter-length normalization.
- The small arrays are an algorithm illustration, not evidence of retrieval or classification quality.

### Definition sources

- [tslearn: Longest Common Subsequence](https://tslearn.readthedocs.io/en/stable/user_guide/lcss.html)
- [EchoTime low-level similarity implementations](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/similarity_methods.py)

<a id="lcss_distance"></a>
## One minus LCSS similarity · `lcss_distance`

**Demonstration:** Checked against EchoTime

**EchoTime coverage:** Implemented in EchoTime · `lcss_distance`

![One minus LCSS similarity: four-stage numerical explanation](../assets/method-animations/media/lcss_distance.gif)

[Static image](../assets/method-animations/media/lcss_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/lcss_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-lcss_distance)

This distance-like transform is one minus the normalized LCSS match count. It retains the order-preserving, tolerance-based matching rule. The final conversion reverses the direction of the score without restoring information discarded by skipped points or thresholding; different sequences can therefore receive zero distance.

### Calculation

```text
d_LCSS=1-LCSS_epsilon(x,y)/min(n,m)
```

1. Set the stated local scoring rule, tolerance and boundary conditions.
2. Count tolerance matches and carry forward the larger match count when skipping.
3. Trace the selected predecessor operations from the complete-prefix state.
4. Convert the count to one minus its shorter-length-normalized value.

**Example distance:** `0.1`. The explicit definition and parameters shown on this card.

**Parameters:**

```json
{
  "normalization": "match count / min(n,m)",
  "local_norm": "absolute difference",
  "epsilon": 0.35
}
```

### Interpretation and limits

- One minus a similarity need not satisfy metric axioms. Zero here means full tolerance-based coverage of the shorter sequence.
- The small arrays are an algorithm illustration, not evidence of retrieval or classification quality.

### Definition sources

- [tslearn: Longest Common Subsequence](https://tslearn.readthedocs.io/en/stable/user_guide/lcss.html)
- [EchoTime low-level similarity implementations](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/similarity_methods.py)

<a id="edr"></a>
## Edit distance on real sequences · `edr`

**Demonstration:** Checked against EchoTime

**EchoTime coverage:** Implemented in EchoTime · `edr_distance`

![Edit distance on real sequences: four-stage numerical explanation](../assets/method-animations/media/edr.gif)

[Static image](../assets/method-animations/media/edr.png) · [Inputs and full calculation trace](../assets/method-animations/traces/edr.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-edr)

EDR replaces the size of a sample discrepancy with a thresholded substitution cost. A nearby pair costs zero, a mismatching substitution costs one, and insertions or deletions cost one. Dynamic programming finds the least expensive edit sequence; this example reports EchoTime's length-normalized default.

### Calculation

```text
D_ij=min(D_(i-1,j)+1,D_(i,j-1)+1,D_(i-1,j-1)+1[|x_i-y_j|>epsilon]); d=D_nm/max(n,m)
```

1. Set the stated local scoring rule, tolerance and boundary conditions.
2. Choose the cheapest substitution, insertion or deletion for each prefix.
3. Trace the selected predecessor operations from the complete-prefix state.
4. Read the final score with the normalization explicitly stated below.

**Example distance:** `0.2`. The explicit definition and parameters shown on this card.

**Parameters:**

```json
{
  "normalization": "edit count / max(n,m)",
  "local_norm": "absolute difference",
  "epsilon": 0.35
}
```

### Interpretation and limits

- The amplitude of a mismatch beyond epsilon is discarded. Normalization and epsilon must be specified when comparing implementations.
- The small arrays are an algorithm illustration, not evidence of retrieval or classification quality.

### Definition sources

- [EchoTime low-level similarity implementations](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/similarity_methods.py)
- [EchoTime imported atlas: named formula conventions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)

<a id="swale_similarity"></a>
## SWALE rewards and gap costs · `swale_similarity`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Possible addition

![SWALE rewards and gap costs: four-stage numerical explanation](../assets/method-animations/media/swale_similarity.gif)

[Static image](../assets/method-animations/media/swale_similarity.png) · [Inputs and full calculation trace](../assets/method-animations/traces/swale_similarity.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-swale_similarity)

SWALE scores tolerance-based matches with a reward and unmatched observations with a gap penalty. Its recurrence combines the number of accepted matches with the price of omitted observations. This example uses reward 2, gap score -0.5 and epsilon 0.35; the raw score is not normalized to a probability.

### Calculation

```text
S_ij=2+S_(i-1,j-1) for a tolerance match; otherwise max(S_(i-1,j)-0.5,S_(i,j-1)-0.5)
```

1. Set the stated local scoring rule, tolerance and boundary conditions.
2. Reward a tolerance match; otherwise choose the less costly gap transition.
3. Trace the selected predecessor operations from the complete-prefix state.
4. Read the final score with the normalization explicitly stated below.

**Example alignment score:** `17`. The explicit definition and parameters shown on this card.

**Parameters:**

```json
{
  "normalization": "none",
  "local_norm": "absolute difference",
  "epsilon": 0.35,
  "match_reward": 2.0,
  "gap_score": -0.5
}
```

### Interpretation and limits

- Rewards, gap penalties and sequence length influence the score scale. This implements the paper's scoring recurrence, not its FTSE acceleration.
- The small arrays are an algorithm illustration, not evidence of retrieval or classification quality.

### Definition sources

- [Morse and Patel (2007), Definition 5.1](https://dbgroup.eecs.umich.edu/files/sigmod07timeseries.pdf)

<a id="erp"></a>
## Edit distance with a real gap · `erp`

**Demonstration:** Checked against EchoTime

**EchoTime coverage:** Implemented in EchoTime · `erp_distance`

![Edit distance with a real gap: four-stage numerical explanation](../assets/method-animations/media/erp.gif)

[Static image](../assets/method-animations/media/erp.png) · [Inputs and full calculation trace](../assets/method-animations/traces/erp.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-erp)

ERP charges the numerical cost of matching observations or matching one observation to a fixed gap value. The animation compares substitution with deletion and insertion at each prefix. Here the gap is 0.5 and the univariate local norm is absolute difference, matching EchoTime's explicit low-level calculation.

### Calculation

```text
D_ij=min(D_(i-1,j-1)+|x_i-y_j|,D_(i-1,j)+|x_i-g|,D_(i,j-1)+|y_j-g|)
```

1. Set the stated local scoring rule, tolerance and boundary conditions.
2. Compare matching x to y with matching either observation to gap g=0.5.
3. Trace the selected predecessor operations from the complete-prefix state.
4. Read the final score with the normalization explicitly stated below.

**Example distance:** `1.7`. The explicit definition and parameters shown on this card.

**Parameters:**

```json
{
  "normalization": "none",
  "local_norm": "absolute difference",
  "gap_value": 0.5
}
```

### Interpretation and limits

- Gap choice changes the cost. If the gap value is also a valid observation, distinct raw lists can have zero ERP distance.
- The small arrays are an algorithm illustration, not evidence of retrieval or classification quality.

### Definition sources

- [EchoTime low-level similarity implementations](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/similarity_methods.py)
- [EchoTime imported atlas: named formula conventions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)

<a id="msm"></a>
## Move, split and merge · `msm`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Possible addition

![Move, split and merge: four-stage numerical explanation](../assets/method-animations/media/msm.gif)

[Static image](../assets/method-animations/media/msm.png) · [Inputs and full calculation trace](../assets/method-animations/traces/msm.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-msm)

MSM transforms one ordered sequence through move, split and merge operations. Moving costs the absolute change in value. Split/merge costs depend on a base cost and neighboring values, so the recurrence uses local context instead of a fixed gap symbol. The animation displays its cumulative operation costs.

### Calculation

```text
C(v,a,b)=c if v lies between a,b; else c+min(|v-a|,|v-b|); D=min(move,split,merge)
```

1. Set the stated local scoring rule, tolerance and boundary conditions.
2. Compare a move with context-dependent split and merge costs.
3. Trace the selected predecessor operations from the complete-prefix state.
4. Read the final score with the normalization explicitly stated below.

**Example distance:** `2.6`. The explicit definition and parameters shown on this card.

**Parameters:**

```json
{
  "normalization": "none",
  "local_norm": "absolute difference",
  "c": 0.6
}
```

### Interpretation and limits

- This is a univariate definition with c=0.6. Multivariate dependent and independent generalizations require separate conventions.
- The small arrays are an algorithm illustration, not evidence of retrieval or classification quality.

### Definition sources

- [aeon: Move-Split-Merge recurrence](https://www.aeon-toolkit.org/en/stable/api_reference/auto_generated/aeon.distances.msm_distance.html)

<a id="twed"></a>
## Time warp edit distance · `twed`

**Demonstration:** Checked against EchoTime

**EchoTime coverage:** Implemented in EchoTime · `twed_distance`

![Time warp edit distance: four-stage numerical explanation](../assets/method-animations/media/twed.gif)

[Static image](../assets/method-animations/media/twed.png) · [Inputs and full calculation trace](../assets/method-animations/traces/twed.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-twed)

TWED combines edit penalties, consecutive-value changes and timestamp discrepancies. A match compares both the current pair and the preceding pair; deletions also include elapsed-time stiffness. The animation uses the zero-value, zero-time sentinel and infinite leading boundaries from EchoTime's corrected recurrence.

### Calculation

```text
D=min(Dprev+|x_i-y_j|+|x_(i-1)-y_(j-1)|+nu*(|t_i-s_j|+|t_(i-1)-s_(j-1)|),delete_x,delete_y)
```

1. Set the stated local scoring rule, tolerance and boundary conditions.
2. Combine value changes, time stiffness and deletion penalties in the minimum-cost recurrence.
3. Trace the selected predecessor operations from the complete-prefix state.
4. Read the final score with the normalization explicitly stated below.

**Example distance:** `6.7`. The explicit definition and parameters shown on this card.

**Parameters:**

```json
{
  "normalization": "none",
  "local_norm": "absolute difference",
  "lambda_": 0.4,
  "nu": 0.2,
  "t_x": [
    1.0,
    1.8,
    2.9000000000000004,
    3.8000000000000003,
    5.0,
    6.0,
    6.8,
    8.0,
    9.0,
    9.9
  ],
  "t_y": [
    0.9,
    1.9,
    2.8,
    4.0,
    4.8,
    6.0,
    7.0,
    7.9,
    9.0,
    10.0
  ],
  "sentinel": [
    0,
    0
  ],
  "boundary": "D00=0; other leading states infinite"
}
```

### Interpretation and limits

- Positive stiffness, timestamps, the sentinel and boundary conventions matter to metric claims. A constrained or resampled approximation does not automatically inherit them.
- The small arrays are an algorithm illustration, not evidence of retrieval or classification quality.

### Definition sources

- [Marteau: TWED recurrence and stiffness](https://arxiv.org/pdf/cs/0703033)
- [EchoTime low-level similarity implementations](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/similarity_methods.py)

<a id="discrete_frechet"></a>
## Discrete Frechet bottleneck · `discrete_frechet`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Possible addition

![Discrete Frechet bottleneck: four-stage numerical explanation](../assets/method-animations/media/discrete_frechet.gif)

[Static image](../assets/method-animations/media/discrete_frechet.png) · [Inputs and full calculation trace](../assets/method-animations/traces/discrete_frechet.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-discrete_frechet)

Discrete Frechet comparison minimizes the largest local separation along a monotone traversal. This differs from objectives that add every local mismatch: one difficult pair can determine the bottleneck. Here observations are points on the value axis, with order preserved and no extra time coordinate in the local norm.

### Calculation

```text
F_ij=max(|x_i-y_j|,min(F_(i-1,j),F_(i,j-1),F_(i-1,j-1)))
```

1. Set the stated local scoring rule, tolerance and boundary conditions.
2. Keep the larger of the present separation and the smallest predecessor bottleneck.
3. Trace the selected predecessor operations from the complete-prefix state.
4. Read the final score with the normalization explicitly stated below.

**Example distance:** `0.2`. The explicit definition and parameters shown on this card.

**Parameters:**

```json
{
  "normalization": "none",
  "local_norm": "absolute difference"
}
```

### Interpretation and limits

- Repeated vertices can make distinct raw vertex lists indistinguishable. Adding time as a coordinate changes the geometry and its scale.
- The small arrays are an algorithm illustration, not evidence of retrieval or classification quality.

### Definition sources

- [Eiter and Mannila (1994): discrete Frechet distance](https://www.kr.tuwien.ac.at/staff/eiter/et-archive/files/cdtr9464.pdf)

<a id="needleman_wunsch_similarity"></a>
## Global sequence alignment · `needleman_wunsch_similarity`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Possible addition

![Global sequence alignment: four-stage numerical explanation](../assets/method-animations/media/needleman_wunsch_similarity.gif)

[Static image](../assets/method-animations/media/needleman_wunsch_similarity.png) · [Inputs and full calculation trace](../assets/method-animations/traces/needleman_wunsch_similarity.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-needleman_wunsch_similarity)

This numerical Needleman-Wunsch illustration aligns both full sequences using an explicit match/mismatch rule and linear gap costs. The entire prefix table contributes to a global solution ending at its bottom-right cell. The time-series scoring rule is specified here, rather than implied by the algorithm name.

### Calculation

```text
S_ij=max(S_(i-1,j-1)+s_ij,S_(i-1,j)-0.5,S_(i,j-1)-0.5); s_ij=2 if close else -1
```

1. Set the stated local scoring rule, tolerance and boundary conditions.
2. Maximize the global score with a match/mismatch or a linear gap transition.
3. Trace the selected predecessor operations from the complete-prefix state.
4. Read the final score with the normalization explicitly stated below.

**Example alignment score:** `17`. The explicit definition and parameters shown on this card.

**Parameters:**

```json
{
  "normalization": "none",
  "local_norm": "absolute difference",
  "epsilon": 0.35,
  "match_reward": 2.0,
  "gap_score": -0.5,
  "mismatch_score": -1.0
}
```

### Interpretation and limits

- The biological algorithm does not fix a numerical time-series substitution score. This educational adaptation uses epsilon=0.35 and linear, not affine, gaps.
- The small arrays are an algorithm illustration, not evidence of retrieval or classification quality.

### Definition sources

- [Biopython: global and local sequence alignment](https://biopython.org/docs/latest/Tutorial/chapter_pairwise.html)
- [EchoTime imported atlas: named formula conventions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)

<a id="smith_waterman_similarity"></a>
## Local sequence alignment · `smith_waterman_similarity`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Possible addition

![Local sequence alignment: four-stage numerical explanation](../assets/method-animations/media/smith_waterman_similarity.gif)

[Static image](../assets/method-animations/media/smith_waterman_similarity.png) · [Inputs and full calculation trace](../assets/method-animations/traces/smith_waterman_similarity.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-smith_waterman_similarity)

Smith-Waterman allows an alignment to restart at zero, so it can select matching internal subsequences while leaving unrelated ends unused. This explicit numerical example uses the same threshold substitution scores as the global card. The best cell may occur anywhere, and traceback stops when the score returns to zero.

### Calculation

```text
S_ij=max(0,S_(i-1,j-1)+s_ij,S_(i-1,j)-0.5,S_(i,j-1)-0.5); result=max_ij S_ij
```

1. Set the stated local scoring rule, tolerance and boundary conditions.
2. Maximize the score with an additional zero restart option at every cell.
3. Start at the maximum score and stop traceback at zero.
4. Read the final score with the normalization explicitly stated below.

**Example alignment score:** `18`. The explicit definition and parameters shown on this card.

**Parameters:**

```json
{
  "normalization": "none",
  "local_norm": "absolute difference",
  "epsilon": 0.35,
  "match_reward": 2.0,
  "gap_score": -0.5,
  "mismatch_score": -1.0
}
```

### Interpretation and limits

- A high local alignment score does not establish whole-series similarity. Substitution and gap choices determine which segment wins.
- The small arrays are an algorithm illustration, not evidence of retrieval or classification quality.

### Definition sources

- [Biopython: global and local sequence alignment](https://biopython.org/docs/latest/Tutorial/chapter_pairwise.html)
- [EchoTime imported atlas: named formula conventions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)

<a id="shape_dtw"></a>
## DTW on local shape descriptors · `shape_dtw`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Possible addition

![DTW on local shape descriptors: four-stage numerical explanation](../assets/method-animations/media/shape_dtw.gif)

[Static image](../assets/method-animations/media/shape_dtw.png) · [Inputs and full calculation trace](../assets/method-animations/traces/shape_dtw.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-shape_dtw)

shapeDTW compares short neighborhoods around samples so that a match reflects local context. Here each descriptor contains three raw values with edge repetition, and DTW minimizes squared descriptor differences. The animation reports the descriptor-space objective, an explicit variant rather than a raw-signal score recomputed along its path.

### Calculation

```text
phi(x_i)=[x_(i-1),x_i,x_(i+1)] with edge repetition; d=DTW(phi(x),phi(y))
```

1. Construct a three-sample raw neighborhood descriptor at each index, repeating edge values.
2. Compute local squared discrepancies; apply the indicated weights or admissibility mask.
3. At each admissible cell, add its local cost to the smallest predecessor cost.
4. Trace one minimizing path and take the square root of its accumulated objective.

**Example distance:** `0.97467943`. The explicit definition and parameters shown on this card.

**Parameters:**

```json
{
  "local_cost": "squared Euclidean",
  "final_square_root": true,
  "normalization": "none",
  "descriptor": true,
  "descriptor_radius": 1,
  "padding": "edge repetition",
  "reported_cost": "descriptor-space"
}
```

### Interpretation and limits

- Descriptor radius, scaling and the choice to rescore the final path in raw space all change the method. No trained descriptor is used here.
- Signal scale, path constraints and final normalization must match before distances from different tools are compared.

### Definition sources

- [Zhao and Itti: shapeDTW](https://arxiv.org/abs/1606.01601)
- [EchoTime imported atlas: named formula conventions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)

<a id="independent_dtw"></a>
## Independent-channel DTW · `independent_dtw`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Possible addition

![Independent-channel DTW: four-stage numerical explanation](../assets/method-animations/media/independent_dtw.gif)

[Static image](../assets/method-animations/media/independent_dtw.png) · [Inputs and full calculation trace](../assets/method-animations/traces/independent_dtw.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-independent_dtw)

Independent DTW computes a separate alignment problem for every channel, then averages the resulting distances. The two channels in this example prefer different correspondences. Their paths are shown separately, making explicit that averaging final scores does not impose a shared multivariate warping path.

### Calculation

```text
d_independent(X,Y) = (d_base(X_channel1,Y_channel1)+d_base(X_channel2,Y_channel2))/2
```

1. Keep matching channel identities and define channelwise preprocessing.
2. Solve the stated DTW problem independently for channel one and channel two.
3. Retain each channel's own alignment; different channels may select different time matches.
4. Take the arithmetic mean of channel distances, with equal weights in this example.

**Example distance:** `0.41068967`. The explicit definition and parameters shown on this card.

**Parameters:**

```json
{
  "channels_x": [
    [
      0.2,
      0.4,
      1.1,
      2.4,
      3.2,
      2.5,
      1.2,
      0.3,
      -0.4,
      -0.1
    ],
    [
      0.2,
      0.5,
      1.2,
      2.2,
      2.9,
      2.1,
      1.1,
      0.1,
      -0.2,
      0.1
    ]
  ],
  "channels_y": [
    [
      0.1,
      0.3,
      0.5,
      1.2,
      2.6,
      3.1,
      2.3,
      1.1,
      0.2,
      -0.3
    ],
    [
      0.4,
      1.1,
      2.3,
      3.0,
      2.0,
      1.0,
      0.2,
      -0.1,
      0.0,
      0.2
    ]
  ],
  "base": "dtw",
  "aggregation": "arithmetic mean",
  "channel_values": [
    0.4472135954999581,
    0.37416573867739417
  ]
}
```

### Interpretation and limits

- Independent warping can break simultaneity across channels; use a shared-path definition when simultaneous events must remain coupled.
- Channel scale and aggregation convention matter. This atlas uses a mean; some libraries use a sum.

### Definition sources

- [tslearn: DTW definitions and path constraints](https://tslearn.readthedocs.io/en/stable/user_guide/dtw.html)
- [EchoTime imported atlas: named formula conventions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)

<a id="independent_cdtw"></a>
## Independent-channel CDTW · `independent_cdtw`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Possible addition

![Independent-channel CDTW: four-stage numerical explanation](../assets/method-animations/media/independent_cdtw.gif)

[Static image](../assets/method-animations/media/independent_cdtw.png) · [Inputs and full calculation trace](../assets/method-animations/traces/independent_cdtw.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-independent_cdtw)

Independent CDTW computes a separate alignment problem for every channel, then averages the resulting distances. The two channels in this example prefer different correspondences. Their paths are shown separately, making explicit that averaging final scores does not impose a shared multivariate warping path.

### Calculation

```text
d_independent(X,Y) = (d_base(X_channel1,Y_channel1)+d_base(X_channel2,Y_channel2))/2
```

1. Keep matching channel identities and define channelwise preprocessing.
2. Solve the stated CDTW problem independently for channel one and channel two.
3. Retain each channel's own alignment; different channels may select different time matches.
4. Take the arithmetic mean of channel distances, with equal weights in this example.

**Example distance:** `0.41068967`. The explicit definition and parameters shown on this card.

**Parameters:**

```json
{
  "channels_x": [
    [
      0.2,
      0.4,
      1.1,
      2.4,
      3.2,
      2.5,
      1.2,
      0.3,
      -0.4,
      -0.1
    ],
    [
      0.2,
      0.5,
      1.2,
      2.2,
      2.9,
      2.1,
      1.1,
      0.1,
      -0.2,
      0.1
    ]
  ],
  "channels_y": [
    [
      0.1,
      0.3,
      0.5,
      1.2,
      2.6,
      3.1,
      2.3,
      1.1,
      0.2,
      -0.3
    ],
    [
      0.4,
      1.1,
      2.3,
      3.0,
      2.0,
      1.0,
      0.2,
      -0.1,
      0.0,
      0.2
    ]
  ],
  "base": "cdtw",
  "aggregation": "arithmetic mean",
  "channel_values": [
    0.4472135954999581,
    0.37416573867739417
  ],
  "window": 1
}
```

### Interpretation and limits

- Independent warping can break simultaneity across channels; use a shared-path definition when simultaneous events must remain coupled.
- Channel scale and aggregation convention matter. This atlas uses a mean; some libraries use a sum.

### Definition sources

- [tslearn: DTW definitions and path constraints](https://tslearn.readthedocs.io/en/stable/user_guide/dtw.html)
- [EchoTime imported atlas: named formula conventions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)

<a id="independent_wdtw"></a>
## Independent-channel WDTW · `independent_wdtw`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Possible addition

![Independent-channel WDTW: four-stage numerical explanation](../assets/method-animations/media/independent_wdtw.gif)

[Static image](../assets/method-animations/media/independent_wdtw.png) · [Inputs and full calculation trace](../assets/method-animations/traces/independent_wdtw.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-independent_wdtw)

Independent WDTW computes a separate alignment problem for every channel, then averages the resulting distances. The two channels in this example prefer different correspondences. Their paths are shown separately, making explicit that averaging final scores does not impose a shared multivariate warping path.

### Calculation

```text
d_independent(X,Y) = (d_base(X_channel1,Y_channel1)+d_base(X_channel2,Y_channel2))/2
```

1. Keep matching channel identities and define channelwise preprocessing.
2. Solve the stated WDTW problem independently for channel one and channel two.
3. Retain each channel's own alignment; different channels may select different time matches.
4. Take the arithmetic mean of channel distances, with equal weights in this example.

**Example distance:** `0.10982745`. The explicit definition and parameters shown on this card.

**Parameters:**

```json
{
  "channels_x": [
    [
      0.2,
      0.4,
      1.1,
      2.4,
      3.2,
      2.5,
      1.2,
      0.3,
      -0.4,
      -0.1
    ],
    [
      0.2,
      0.5,
      1.2,
      2.2,
      2.9,
      2.1,
      1.1,
      0.1,
      -0.2,
      0.1
    ]
  ],
  "channels_y": [
    [
      0.1,
      0.3,
      0.5,
      1.2,
      2.6,
      3.1,
      2.3,
      1.1,
      0.2,
      -0.3
    ],
    [
      0.4,
      1.1,
      2.3,
      3.0,
      2.0,
      1.0,
      0.2,
      -0.1,
      0.0,
      0.2
    ]
  ],
  "base": "wdtw",
  "aggregation": "arithmetic mean",
  "channel_values": [
    0.12037329396424752,
    0.09928160123271255
  ],
  "weighted": true,
  "g": 0.6
}
```

### Interpretation and limits

- Independent warping can break simultaneity across channels; use a shared-path definition when simultaneous events must remain coupled.
- Channel scale and aggregation convention matter. This atlas uses a mean; some libraries use a sum.

### Definition sources

- [aeon: logistic weighted DTW](https://www.aeon-toolkit.org/en/stable/api_reference/auto_generated/aeon.distances.wdtw_distance.html)
- [EchoTime imported atlas: named formula conventions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)

<a id="independent_ddtw"></a>
## Independent-channel DDTW · `independent_ddtw`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Possible addition

![Independent-channel DDTW: four-stage numerical explanation](../assets/method-animations/media/independent_ddtw.gif)

[Static image](../assets/method-animations/media/independent_ddtw.png) · [Inputs and full calculation trace](../assets/method-animations/traces/independent_ddtw.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-independent_ddtw)

Independent DDTW computes a separate alignment problem for every channel, then averages the resulting distances. The two channels in this example prefer different correspondences. Their paths are shown separately, making explicit that averaging final scores does not impose a shared multivariate warping path.

### Calculation

```text
d_independent(X,Y) = (d_base(X_channel1,Y_channel1)+d_base(X_channel2,Y_channel2))/2
```

1. Keep matching channel identities and define channelwise preprocessing.
2. Solve the stated DDTW problem independently for channel one and channel two.
3. Retain each channel's own alignment; different channels may select different time matches.
4. Take the arithmetic mean of channel distances, with equal weights in this example.

**Example distance:** `0.73444173`. The explicit definition and parameters shown on this card.

**Parameters:**

```json
{
  "channels_x": [
    [
      0.2,
      0.4,
      1.1,
      2.4,
      3.2,
      2.5,
      1.2,
      0.3,
      -0.4,
      -0.1
    ],
    [
      0.2,
      0.5,
      1.2,
      2.2,
      2.9,
      2.1,
      1.1,
      0.1,
      -0.2,
      0.1
    ]
  ],
  "channels_y": [
    [
      0.1,
      0.3,
      0.5,
      1.2,
      2.6,
      3.1,
      2.3,
      1.1,
      0.2,
      -0.3
    ],
    [
      0.4,
      1.1,
      2.3,
      3.0,
      2.0,
      1.0,
      0.2,
      -0.1,
      0.0,
      0.2
    ]
  ],
  "base": "ddtw",
  "aggregation": "arithmetic mean",
  "channel_values": [
    0.8944271909999162,
    0.5744562646538028
  ],
  "derivative": true,
  "derivative_convention": "adjacent first differences"
}
```

### Interpretation and limits

- Independent warping can break simultaneity across channels; use a shared-path definition when simultaneous events must remain coupled.
- Channel scale and aggregation convention matter. This atlas uses a mean; some libraries use a sum.

### Definition sources

- [tslearn: DTW definitions and path constraints](https://tslearn.readthedocs.io/en/stable/user_guide/dtw.html)
- [EchoTime imported atlas: named formula conventions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)

<a id="independent_erp"></a>
## Independent-channel ERP · `independent_erp`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Possible addition

![Independent-channel ERP: four-stage numerical explanation](../assets/method-animations/media/independent_erp.gif)

[Static image](../assets/method-animations/media/independent_erp.png) · [Inputs and full calculation trace](../assets/method-animations/traces/independent_erp.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-independent_erp)

Independent ERP computes a separate alignment problem for every channel, then averages the resulting distances. The two channels in this example prefer different correspondences. Their paths are shown separately, making explicit that averaging final scores does not impose a shared multivariate warping path.

### Calculation

```text
d_independent(X,Y) = (d_base(X_channel1,Y_channel1)+d_base(X_channel2,Y_channel2))/2
```

1. Keep matching channel identities and define channelwise preprocessing.
2. Solve the stated ERP problem independently for channel one and channel two.
3. Retain each channel's own alignment; different channels may select different time matches.
4. Take the arithmetic mean of channel distances, with equal weights in this example.

**Example distance:** `1.5`. The explicit definition and parameters shown on this card.

**Parameters:**

```json
{
  "channels_x": [
    [
      0.2,
      0.4,
      1.1,
      2.4,
      3.2,
      2.5,
      1.2,
      0.3,
      -0.4,
      -0.1
    ],
    [
      0.2,
      0.5,
      1.2,
      2.2,
      2.9,
      2.1,
      1.1,
      0.1,
      -0.2,
      0.1
    ]
  ],
  "channels_y": [
    [
      0.1,
      0.3,
      0.5,
      1.2,
      2.6,
      3.1,
      2.3,
      1.1,
      0.2,
      -0.3
    ],
    [
      0.4,
      1.1,
      2.3,
      3.0,
      2.0,
      1.0,
      0.2,
      -0.1,
      0.0,
      0.2
    ]
  ],
  "base": "erp",
  "aggregation": "arithmetic mean",
  "channel_values": [
    1.7000000000000002,
    1.2999999999999996
  ],
  "gap_value": 0.5
}
```

### Interpretation and limits

- Independent warping can break simultaneity across channels; use a shared-path definition when simultaneous events must remain coupled.
- Channel scale and aggregation convention matter. This atlas uses a mean; some libraries use a sum.

### Definition sources

- [EchoTime low-level similarity implementations](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/similarity_methods.py)
- [EchoTime imported atlas: named formula conventions](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)
