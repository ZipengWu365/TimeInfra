# Aligned, pointwise comparison

[All animation families](README.md) · [Existing web Methods Atlas](https://timeinfra.tech/echotime/guide/methods.html#method-animations)

The values below belong to the documented synthetic example. Animation coverage and EchoTime API coverage are separate.

- [Euclidean distance](#euclidean)
- [Squared Euclidean](#squared_euclidean)
- [Root mean square error](#rmse_distance)
- [Manhattan distance](#manhattan)
- [Mean absolute error](#mae_distance)
- [Minkowski distance (p=3)](#minkowski)
- [Chebyshev distance](#chebyshev)
- [Canberra distance](#canberra)
- [Bray-Curtis dissimilarity](#bray_curtis)
- [Sorensen-style dissimilarity](#sorensen)
- [Soergel-style distance](#soergel)
- [Kulczynski-style ratio](#kulczynski)
- [Clark distance](#clark)
- [Wave-Hedges distance](#wave_hedges)
- [Lorentzian-style log distance](#lorentzian)
- [Cosine similarity](#cosine_similarity)
- [Cosine distance](#cosine_distance)
- [Angular distance](#angular_distance)
- [Pearson correlation](#pearson_similarity)
- [Pearson distance](#pearson_distance)
- [Spearman rank correlation](#spearman_similarity)
- [Spearman distance](#spearman_distance)
- [Kendall tau-b](#kendall_similarity)
- [Kendall distance](#kendall_distance)
- [Jensen-Shannon distance](#jensen_shannon)
- [Kullback-Leibler divergence](#kl_divergence)
- [Jeffreys divergence](#jeffreys_divergence)
- [Bhattacharyya distance](#bhattacharyya_distance)
- [Hellinger distance](#hellinger_distance)
- [Symmetric chi-square distance](#chi_square_distance)
- [Standardized Euclidean](#seuclidean_distance)
- [Z-normalized Euclidean](#znorm_euclidean)
- [Z-normalized Manhattan](#znorm_manhattan)
- [Complexity-invariant distance](#cid_distance)

<a id="euclidean"></a>
## Euclidean distance · `euclidean`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Euclidean distance: four-stage numerical explanation](../assets/method-animations/media/euclidean.gif)

[Static image](../assets/method-animations/media/euclidean.png) · [Inputs and full calculation trace](../assets/method-animations/traces/euclidean.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-euclidean)

Euclidean distance treats an aligned time series as one vector. Every vertical gap contributes a squared cost, and the final square root returns the result to the original amplitude units. The animation shows exactly which sample differences produce the final distance; no temporal realignment is performed.

### Calculation

```text
sqrt(sum_i (x_i-y_i)^2)
```

1. Keep the two series on the same sample grid; no shift or warping is estimated.
2. Square each residual; the highlighted point supplies one coordinate contribution.
3. Accumulate the coordinate contributions in sample order.
4. Take the square root of the total squared gap.

**Example distance:** `1.6613248`. Exact formula evaluation on the displayed aligned vectors.

**Parameters:**

```json
{
  "samples": 12,
  "preprocessing": "none",
  "domain": "strictly positive illustration"
}
```

### Interpretation and limits

- A single large residual can dominate the squared sum.
- Sample alignment and amplitude units are part of the comparison protocol.

### Definition sources

- [SciPy: euclidean](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.distance.euclidean.html)

<a id="squared_euclidean"></a>
## Squared Euclidean · `squared_euclidean`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Squared Euclidean: four-stage numerical explanation](../assets/method-animations/media/squared_euclidean.gif)

[Static image](../assets/method-animations/media/squared_euclidean.png) · [Inputs and full calculation trace](../assets/method-animations/traces/squared_euclidean.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-squared_euclidean)

Squared Euclidean distance accumulates squared residuals without taking a square root. This makes coordinate contributions additive and keeps large errors prominent. It has the same nearest-neighbour ordering as Euclidean distance on the same vectors, but the output has squared amplitude units and is not a metric.

### Calculation

```text
sum_i (x_i-y_i)^2
```

1. Keep the two series on the same sample grid; no shift or warping is estimated.
2. Square each residual; the highlighted point supplies one coordinate contribution.
3. Accumulate the coordinate contributions in sample order.
4. Keep the squared sum; do not take a square root.

**Example distance:** `2.76`. Exact formula evaluation on the displayed aligned vectors.

**Parameters:**

```json
{
  "samples": 12,
  "preprocessing": "none",
  "domain": "strictly positive illustration"
}
```

### Interpretation and limits

- Squaring a metric does not generally preserve the triangle inequality.
- Sample alignment and amplitude units are part of the comparison protocol.

### Definition sources

- [SciPy: sqeuclidean](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.distance.sqeuclidean.html)

<a id="rmse_distance"></a>
## Root mean square error · `rmse_distance`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Root mean square error: four-stage numerical explanation](../assets/method-animations/media/rmse_distance.gif)

[Static image](../assets/method-animations/media/rmse_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/rmse_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-rmse_distance)

RMSE averages squared residuals before taking a square root. For vectors of one fixed length it is Euclidean distance divided by the square root of that length. The animation separates the squared-error accumulation, averaging, and final root so its difference from a raw Euclidean total is visible.

### Calculation

```text
sqrt(mean_i (x_i-y_i)^2)
```

1. Keep the two series on the same sample grid; no shift or warping is estimated.
2. Square each residual; the highlighted point supplies one coordinate contribution.
3. Accumulate the coordinate contributions in sample order.
4. Divide by sample count, then take the square root.

**Example distance:** `0.47958315`. Exact formula evaluation on the displayed aligned vectors.

**Parameters:**

```json
{
  "samples": 12,
  "preprocessing": "none",
  "domain": "strictly positive illustration"
}
```

### Interpretation and limits

- The fixed-length equivalence does not justify comparing different missing-data or alignment protocols.
- Sample alignment and amplitude units are part of the comparison protocol.

### Definition sources

- [SciPy: euclidean](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.distance.euclidean.html)

<a id="manhattan"></a>
## Manhattan distance · `manhattan`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Manhattan distance: four-stage numerical explanation](../assets/method-animations/media/manhattan.gif)

[Static image](../assets/method-animations/media/manhattan.png) · [Inputs and full calculation trace](../assets/method-animations/traces/manhattan.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-manhattan)

Manhattan distance adds the absolute gap at every aligned time point. Positive and negative errors cannot cancel, and the penalty grows linearly with each residual. Its animation accumulates visible vertical discrepancies one by one. Longer vectors can produce larger totals even when their typical per-sample discrepancy is unchanged.

### Calculation

```text
sum_i abs(x_i-y_i)
```

1. Keep the two series on the same sample grid; no shift or warping is estimated.
2. Take each absolute residual; the highlighted point supplies one coordinate contribution.
3. Accumulate the coordinate contributions in sample order.
4. Sum the absolute gaps.

**Example distance:** `5.4`. Exact formula evaluation on the displayed aligned vectors.

**Parameters:**

```json
{
  "samples": 12,
  "preprocessing": "none",
  "domain": "strictly positive illustration"
}
```

### Interpretation and limits

- The sum depends on the number of compared coordinates.
- Sample alignment and amplitude units are part of the comparison protocol.

### Definition sources

- [SciPy: cityblock](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.distance.cityblock.html)

<a id="mae_distance"></a>
## Mean absolute error · `mae_distance`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Mean absolute error: four-stage numerical explanation](../assets/method-animations/media/mae_distance.gif)

[Static image](../assets/method-animations/media/mae_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/mae_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-mae_distance)

MAE reports the average absolute discrepancy on an aligned time axis. It divides the Manhattan total by the number of compared coordinates, retaining the original amplitude units. The animation shows both the individual absolute gaps and the average, making clear why the same total can imply different typical errors at different lengths.

### Calculation

```text
mean_i abs(x_i-y_i)
```

1. Keep the two series on the same sample grid; no shift or warping is estimated.
2. Take each absolute residual; the highlighted point supplies one coordinate contribution.
3. Accumulate the coordinate contributions in sample order.
4. Divide the absolute-error sum by sample count.

**Example distance:** `0.45`. Exact formula evaluation on the displayed aligned vectors.

**Parameters:**

```json
{
  "samples": 12,
  "preprocessing": "none",
  "domain": "strictly positive illustration"
}
```

### Interpretation and limits

- Averaging does not remove sensitivity to a systematic time shift.
- Sample alignment and amplitude units are part of the comparison protocol.

### Definition sources

- [SciPy: cityblock](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.distance.cityblock.html)

<a id="minkowski"></a>
## Minkowski distance (p=3) · `minkowski`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Minkowski distance (p=3): four-stage numerical explanation](../assets/method-animations/media/minkowski.gif)

[Static image](../assets/method-animations/media/minkowski.png) · [Inputs and full calculation trace](../assets/method-animations/traces/minkowski.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-minkowski)

Minkowski distance controls how strongly larger coordinate errors dominate through an exponent p. This illustration fixes p to three: absolute residuals are cubed, added, and then transformed by a cube root. Choosing another p changes the definition; p equals one and two recover Manhattan and Euclidean distances.

### Calculation

```text
(sum_i abs(x_i-y_i)^p)^(1/p); p=3
```

1. Keep the two series on the same sample grid; no shift or warping is estimated.
2. Cube the absolute residual (p=3); the highlighted point supplies one coordinate contribution.
3. Accumulate the coordinate contributions in sample order.
4. Take the p-th root of the accumulated p-th powers.

**Example distance:** `1.1567966`. Exact formula evaluation on the displayed aligned vectors.

**Parameters:**

```json
{
  "samples": 12,
  "preprocessing": "none",
  "domain": "strictly positive illustration",
  "p": 3
}
```

### Interpretation and limits

- The norm/metric property requires p >= 1; p < 1 defines a different quasi-distance.
- Sample alignment and amplitude units are part of the comparison protocol.

### Definition sources

- [SciPy: minkowski](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.distance.minkowski.html)

<a id="chebyshev"></a>
## Chebyshev distance · `chebyshev`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Chebyshev distance: four-stage numerical explanation](../assets/method-animations/media/chebyshev.gif)

[Static image](../assets/method-animations/media/chebyshev.png) · [Inputs and full calculation trace](../assets/method-animations/traces/chebyshev.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-chebyshev)

Chebyshev distance keeps only the largest aligned absolute error. A running maximum identifies the worst discrepancy as the animation scans the sequence. It answers a maximum-deviation question, so a small improvement at the worst point matters while changes below the current maximum may leave the result unchanged.

### Calculation

```text
max_i abs(x_i-y_i)
```

1. Keep the two series on the same sample grid; no shift or warping is estimated.
2. Measure the absolute residual; the highlighted point supplies one coordinate contribution.
3. Update the running maximum.
4. Keep the largest coordinate discrepancy.

**Example distance:** `0.7`. Exact formula evaluation on the displayed aligned vectors.

**Parameters:**

```json
{
  "samples": 12,
  "preprocessing": "none",
  "domain": "strictly positive illustration"
}
```

### Interpretation and limits

- One isolated spike may determine the entire result.
- Sample alignment and amplitude units are part of the comparison protocol.

### Definition sources

- [SciPy: chebyshev](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.distance.chebyshev.html)

<a id="canberra"></a>
## Canberra distance · `canberra`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Canberra distance: four-stage numerical explanation](../assets/method-animations/media/canberra.gif)

[Static image](../assets/method-animations/media/canberra.png) · [Inputs and full calculation trace](../assets/method-animations/traces/canberra.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-canberra)

Canberra distance normalizes each coordinate error by the magnitudes at that same coordinate before adding the ratios. This gives small-amplitude positions a potentially large influence compared with an unscaled absolute error. The example uses positive values so the animation can expose the local denominator without an undefined zero-over-zero term.

### Calculation

```text
sum_i abs(x_i-y_i)/(abs(x_i)+abs(y_i))
```

1. Keep the two series on the same sample grid; no shift or warping is estimated.
2. Divide each gap by local absolute magnitudes; the highlighted point supplies one coordinate contribution.
3. Accumulate the coordinate contributions in sample order.
4. Sum coordinate-wise relative errors.

**Example distance:** `0.97684677`. Exact formula evaluation on the displayed aligned vectors.

**Parameters:**

```json
{
  "samples": 12,
  "preprocessing": "none",
  "domain": "strictly positive illustration"
}
```

### Interpretation and limits

- Near-zero coordinates can be influential; a zero-over-zero convention must be stated.
- Sample alignment and amplitude units are part of the comparison protocol.

### Definition sources

- [SciPy: canberra](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.distance.canberra.html)

<a id="bray_curtis"></a>
## Bray-Curtis dissimilarity · `bray_curtis`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Bray-Curtis dissimilarity: four-stage numerical explanation](../assets/method-animations/media/bray_curtis.gif)

[Static image](../assets/method-animations/media/bray_curtis.png) · [Inputs and full calculation trace](../assets/method-animations/traces/bray_curtis.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-bray_curtis)

Bray-Curtis divides a total absolute discrepancy by a total combined magnitude. The denominator is global, unlike Canberra's coordinate-specific denominators. On the positive illustration it measures discrepancy relative to the combined mass. The displayed calculation uses the exact absolute-sum denominator in the imported registry and SciPy definition.

### Calculation

```text
sum_i abs(x_i-y_i) / sum_i abs(x_i+y_i)
```

1. Keep the two series on the same sample grid; no shift or warping is estimated.
2. Accumulate absolute gaps; the highlighted point supplies one coordinate contribution.
3. Accumulate the coordinate contributions in sample order.
4. Divide by the fixed total abs(x+y).

**Example distance:** `0.075`. Exact formula evaluation on the displayed aligned vectors.

**Parameters:**

```json
{
  "samples": 12,
  "preprocessing": "none",
  "domain": "strictly positive illustration",
  "global_denominator": 72.0
}
```

### Interpretation and limits

- Signed data can cause a zero or small denominator; the usual bounded interpretation assumes nonnegative data.
- Sample alignment and amplitude units are part of the comparison protocol.

### Definition sources

- [SciPy: braycurtis](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.distance.braycurtis.html)

<a id="sorensen"></a>
## Sorensen-style dissimilarity · `sorensen`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Sorensen-style dissimilarity: four-stage numerical explanation](../assets/method-animations/media/sorensen.gif)

[Static image](../assets/method-animations/media/sorensen.png) · [Inputs and full calculation trace](../assets/method-animations/traces/sorensen.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-sorensen)

This registry entry normalizes the absolute-error total by the sum of both vectors' absolute magnitudes. On nonnegative data it agrees with Bray-Curtis; signed data distinguish their denominators. The animation states the formula explicitly because the Sorensen name is also used for set-based coefficients with a different input object.

### Calculation

```text
sum_i abs(x_i-y_i) / sum_i (abs(x_i)+abs(y_i))
```

1. Keep the two series on the same sample grid; no shift or warping is estimated.
2. Accumulate absolute gaps; the highlighted point supplies one coordinate contribution.
3. Accumulate the coordinate contributions in sample order.
4. Divide by total absolute mass of both vectors.

**Example distance:** `0.075`. Exact formula evaluation on the displayed aligned vectors.

**Parameters:**

```json
{
  "samples": 12,
  "preprocessing": "none",
  "domain": "strictly positive illustration",
  "global_denominator": 72.0
}
```

### Interpretation and limits

- This is the registry's numerical-vector convention, not the binary set Dice coefficient.
- Sample alignment and amplitude units are part of the comparison protocol.

### Definition sources

- [Imported registry: explicit formula convention](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)

<a id="soergel"></a>
## Soergel-style distance · `soergel`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Soergel-style distance: four-stage numerical explanation](../assets/method-animations/media/soergel.gif)

[Static image](../assets/method-animations/media/soergel.png) · [Inputs and full calculation trace](../assets/method-animations/traces/soergel.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-soergel)

The Soergel-style entry divides total absolute discrepancy by the sum of the larger magnitudes at each coordinate. The animation contrasts its fixed maximum-envelope denominator with the residual sum. Nonnegative vectors provide the standard overlap interpretation; the absolute-magnitude extension shown in the registry needs its signed-data convention kept explicit.

### Calculation

```text
sum_i abs(x_i-y_i) / sum_i max(abs(x_i),abs(y_i))
```

1. Keep the two series on the same sample grid; no shift or warping is estimated.
2. Accumulate absolute gaps; the highlighted point supplies one coordinate contribution.
3. Accumulate the coordinate contributions in sample order.
4. Divide by the total maximum-magnitude envelope.

**Example distance:** `0.13953488`. Exact formula evaluation on the displayed aligned vectors.

**Parameters:**

```json
{
  "samples": 12,
  "preprocessing": "none",
  "domain": "strictly positive illustration",
  "global_denominator": 38.7
}
```

### Interpretation and limits

- The example uses nonnegative values; signed extensions need separate property checks.
- Sample alignment and amplitude units are part of the comparison protocol.

### Definition sources

- [Imported registry: explicit formula convention](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)

<a id="kulczynski"></a>
## Kulczynski-style ratio · `kulczynski`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Kulczynski-style ratio: four-stage numerical explanation](../assets/method-animations/media/kulczynski.gif)

[Static image](../assets/method-animations/media/kulczynski.png) · [Inputs and full calculation trace](../assets/method-animations/traces/kulczynski.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-kulczynski)

This registry convention compares total discrepancy with the smaller magnitude available at each coordinate. A small shared-magnitude denominator can amplify the result sharply. The animation exposes this denominator rather than hiding it in a generic distance score. Several different association coefficients share the Kulczynski name, so this particular formula is recorded explicitly.

### Calculation

```text
sum_i abs(x_i-y_i) / sum_i min(abs(x_i),abs(y_i))
```

1. Keep the two series on the same sample grid; no shift or warping is estimated.
2. Accumulate absolute gaps; the highlighted point supplies one coordinate contribution.
3. Accumulate the coordinate contributions in sample order.
4. Divide by the total minimum shared magnitude.

**Example distance:** `0.16216216`. Exact formula evaluation on the displayed aligned vectors.

**Parameters:**

```json
{
  "samples": 12,
  "preprocessing": "none",
  "domain": "strictly positive illustration",
  "global_denominator": 33.3
}
```

### Interpretation and limits

- The ratio is undefined at zero shared mass and is not bounded by one.
- Sample alignment and amplitude units are part of the comparison protocol.

### Definition sources

- [Imported registry: explicit formula convention](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)

<a id="clark"></a>
## Clark distance · `clark`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Clark distance: four-stage numerical explanation](../assets/method-animations/media/clark.gif)

[Static image](../assets/method-animations/media/clark.png) · [Inputs and full calculation trace](../assets/method-animations/traces/clark.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-clark)

Clark distance forms a relative error at each coordinate, then takes an Euclidean norm of those ratios. It therefore differs from Canberra's straight sum of relative errors. The animation first exposes the local ratios and then squares and aggregates them, showing how one relatively discordant coordinate can dominate the combined score.

### Calculation

```text
sqrt(sum_i (abs(x_i-y_i)/(abs(x_i)+abs(y_i)))^2)
```

1. Keep the two series on the same sample grid; no shift or warping is estimated.
2. Square the coordinate-wise relative error; the highlighted point supplies one coordinate contribution.
3. Accumulate the coordinate contributions in sample order.
4. Take the root of the sum of squared relative errors.

**Example distance:** `0.30074145`. Exact formula evaluation on the displayed aligned vectors.

**Parameters:**

```json
{
  "samples": 12,
  "preprocessing": "none",
  "domain": "strictly positive illustration"
}
```

### Interpretation and limits

- The local zero-over-zero convention matters, especially for sparse signals.
- Sample alignment and amplitude units are part of the comparison protocol.

### Definition sources

- [Imported registry: explicit formula convention](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)

<a id="wave_hedges"></a>
## Wave-Hedges distance · `wave_hedges`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Wave-Hedges distance: four-stage numerical explanation](../assets/method-animations/media/wave_hedges.gif)

[Static image](../assets/method-animations/media/wave_hedges.png) · [Inputs and full calculation trace](../assets/method-animations/traces/wave_hedges.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-wave_hedges)

Wave-Hedges normalizes each coordinate's absolute discrepancy by its larger magnitude and then adds the ratios. In contrast to a single global normalization, every active coordinate can contribute substantially regardless of its absolute scale. The animation illustrates the local maximum denominator on strictly positive data, avoiding an unstated zero-over-zero rule.

### Calculation

```text
sum_i abs(x_i-y_i)/max(abs(x_i),abs(y_i))
```

1. Keep the two series on the same sample grid; no shift or warping is estimated.
2. Scale each gap by its larger local magnitude; the highlighted point supplies one coordinate contribution.
3. Accumulate the coordinate contributions in sample order.
4. Add the local maximum-normalized discrepancies.

**Example distance:** `1.7894273`. Exact formula evaluation on the displayed aligned vectors.

**Parameters:**

```json
{
  "samples": 12,
  "preprocessing": "none",
  "domain": "strictly positive illustration"
}
```

### Interpretation and limits

- Sparse near-zero coordinates require a declared convention; signed inputs change the usual range.
- Sample alignment and amplitude units are part of the comparison protocol.

### Definition sources

- [Imported registry: explicit formula convention](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)

<a id="lorentzian"></a>
## Lorentzian-style log distance · `lorentzian`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Lorentzian-style log distance: four-stage numerical explanation](../assets/method-animations/media/lorentzian.gif)

[Static image](../assets/method-animations/media/lorentzian.png) · [Inputs and full calculation trace](../assets/method-animations/traces/lorentzian.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-lorentzian)

This Lorentzian-style entry applies a logarithm to each absolute residual before summing. The transformation compresses large residuals relative to a linear or squared penalty. Its animation compares raw residuals with the log-transformed contributions. The added constant one fixes an implicit amplitude scale, which must be meaningful for the data units.

### Calculation

```text
sum_i log(1+abs(x_i-y_i))
```

1. Keep the two series on the same sample grid; no shift or warping is estimated.
2. Apply log(1+absolute residual); the highlighted point supplies one coordinate contribution.
3. Accumulate the coordinate contributions in sample order.
4. Sum the log-compressed discrepancies.

**Example distance:** `4.3804448`. Exact formula evaluation on the displayed aligned vectors.

**Parameters:**

```json
{
  "samples": 12,
  "preprocessing": "none",
  "domain": "strictly positive illustration"
}
```

### Interpretation and limits

- Changing measurement units changes the balance introduced by the constant one.
- Sample alignment and amplitude units are part of the comparison protocol.

### Definition sources

- [Imported registry: explicit formula convention](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)

<a id="cosine_similarity"></a>
## Cosine similarity · `cosine_similarity`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Cosine similarity: four-stage numerical explanation](../assets/method-animations/media/cosine_similarity.gif)

[Static image](../assets/method-animations/media/cosine_similarity.png) · [Inputs and full calculation trace](../assets/method-animations/traces/cosine_similarity.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-cosine_similarity)

Cosine comparison uses the angle between two complete sample vectors. It divides their dot product by both vector norms and leaves the mean level intact. The animation shows the signed coordinate products and their norm-scaled accumulation, then applies the selected angular or one-minus transform when this card reports a distance.

### Calculation

```text
dot(x,y)/(||x||_2 ||y||_2)
```

1. Keep each full sample vector without mean subtraction.
2. Compute vector norms and coordinate-wise products.
3. Divide the product sum by the product of the two norms.
4. Read the signed agreement coefficient.

**Example similarity:** `0.9975587`.

**Parameters:**

```json
{
  "centering": false,
  "ranking": false,
  "tie_rule": "not applicable"
}
```

### Interpretation and limits

- Zero-norm vectors have no defined angle; this example excludes them.
- Positive scaling is removed but an additive offset changes the direction.
- The normalized angular form is a metric on unit directions; 1-cosine generally fails the triangle inequality.

### Definition sources

- [SciPy: cosine](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.distance.cosine.html)

<a id="cosine_distance"></a>
## Cosine distance · `cosine_distance`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Cosine distance: four-stage numerical explanation](../assets/method-animations/media/cosine_distance.gif)

[Static image](../assets/method-animations/media/cosine_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/cosine_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-cosine_distance)

Cosine comparison uses the angle between two complete sample vectors. It divides their dot product by both vector norms and leaves the mean level intact. The animation shows the signed coordinate products and their norm-scaled accumulation, then applies the selected angular or one-minus transform when this card reports a distance.

### Calculation

```text
1 - dot(x,y)/(||x||_2 ||y||_2)
```

1. Keep each full sample vector without mean subtraction.
2. Compute vector norms and coordinate-wise products.
3. Divide the product sum by the product of the two norms.
4. Subtract similarity from one.

**Example distance:** `0.0024412963`.

**Parameters:**

```json
{
  "centering": false,
  "ranking": false,
  "tie_rule": "not applicable"
}
```

### Interpretation and limits

- Zero-norm vectors have no defined angle; this example excludes them.
- Positive scaling is removed but an additive offset changes the direction.
- The normalized angular form is a metric on unit directions; 1-cosine generally fails the triangle inequality.

### Definition sources

- [SciPy: cosine](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.distance.cosine.html)

<a id="angular_distance"></a>
## Angular distance · `angular_distance`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Angular distance: four-stage numerical explanation](../assets/method-animations/media/angular_distance.gif)

[Static image](../assets/method-animations/media/angular_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/angular_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-angular_distance)

Cosine comparison uses the angle between two complete sample vectors. It divides their dot product by both vector norms and leaves the mean level intact. The animation shows the signed coordinate products and their norm-scaled accumulation, then applies the selected angular or one-minus transform when this card reports a distance.

### Calculation

```text
acos(cos(x,y))/pi
```

1. Keep each full sample vector without mean subtraction.
2. Compute vector norms and coordinate-wise products.
3. Divide the product sum by the product of the two norms.
4. Apply arccos and divide by pi.

**Example distance:** `0.022246606`.

**Parameters:**

```json
{
  "centering": false,
  "ranking": false,
  "tie_rule": "not applicable"
}
```

### Interpretation and limits

- Zero-norm vectors have no defined angle; this example excludes them.
- Positive scaling is removed but an additive offset changes the direction.
- The normalized angular form is a metric on unit directions; 1-cosine generally fails the triangle inequality.

### Definition sources

- [SciPy: cosine](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.distance.cosine.html)

<a id="pearson_similarity"></a>
## Pearson correlation · `pearson_similarity`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Conceptually covered · `pearson_r`

![Pearson correlation: four-stage numerical explanation](../assets/method-animations/media/pearson_similarity.gif)

[Static image](../assets/method-animations/media/pearson_similarity.png) · [Inputs and full calculation trace](../assets/method-animations/traces/pearson_similarity.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-pearson_similarity)

Pearson correlation measures linear co-variation of aligned observations after centering both vectors. The animation reveals each centered-product contribution and normalizes by the full centered norms. Positive correlation, anticorrelation and weak linear association remain different outcomes; a distance card applies the explicit one-minus transform to the same coefficient.

### Calculation

```text
corr(x,y)
```

1. Pair observations at the same sample index.
2. Subtract the mean from each series independently.
3. Sum centered products and divide by centered vector norms.
4. Read the signed agreement coefficient.

**Example similarity:** `0.98916553`.

**Parameters:**

```json
{
  "centering": true,
  "ranking": false,
  "tie_rule": "not applicable"
}
```

### Interpretation and limits

- Constant inputs have undefined statistical correlation; zero-return conventions are software-specific.
- Correlation describes linear dependence, not matching units or causal influence.
- 1-r is a dissimilarity and generally fails the triangle inequality.

### Definition sources

- [SciPy: correlation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.distance.correlation.html)

<a id="pearson_distance"></a>
## Pearson distance · `pearson_distance`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Conceptually covered · `pearson_r`

![Pearson distance: four-stage numerical explanation](../assets/method-animations/media/pearson_distance.gif)

[Static image](../assets/method-animations/media/pearson_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/pearson_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-pearson_distance)

Pearson correlation measures linear co-variation of aligned observations after centering both vectors. The animation reveals each centered-product contribution and normalizes by the full centered norms. Positive correlation, anticorrelation and weak linear association remain different outcomes; a distance card applies the explicit one-minus transform to the same coefficient.

### Calculation

```text
1 - corr(x,y)
```

1. Pair observations at the same sample index.
2. Subtract the mean from each series independently.
3. Sum centered products and divide by centered vector norms.
4. Subtract similarity from one.

**Example distance:** `0.010834469`.

**Parameters:**

```json
{
  "centering": true,
  "ranking": false,
  "tie_rule": "not applicable"
}
```

### Interpretation and limits

- Constant inputs have undefined statistical correlation; zero-return conventions are software-specific.
- Correlation describes linear dependence, not matching units or causal influence.
- 1-r is a dissimilarity and generally fails the triangle inequality.

### Definition sources

- [SciPy: correlation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.distance.correlation.html)

<a id="spearman_similarity"></a>
## Spearman rank correlation · `spearman_similarity`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Conceptually covered · `spearman_rho`

![Spearman rank correlation: four-stage numerical explanation](../assets/method-animations/media/spearman_similarity.gif)

[Static image](../assets/method-animations/media/spearman_similarity.png) · [Inputs and full calculation trace](../assets/method-animations/traces/spearman_similarity.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-spearman_similarity)

Spearman correlation replaces amplitudes by their ranks and then computes Pearson correlation of those ranks. Tied observations receive average ranks in this example. The animation makes this change of representation explicit: a monotone nonlinear amplitude transformation can retain rank agreement even when the raw scatter is not a straight line.

### Calculation

```text
corr(rank_average(x),rank_average(y))
```

1. Pair observations and retain their original sample identities.
2. Replace amplitudes with average ranks, including ties.
3. Compute Pearson correlation of the two rank vectors.
4. Read the signed agreement coefficient.

**Example similarity:** `0.99121418`.

**Parameters:**

```json
{
  "centering": true,
  "ranking": true,
  "tie_rule": "average rank or tau-b correction"
}
```

### Interpretation and limits

- Amplitude differences are intentionally discarded by ranking.
- A nonmonotone dependence may be strong while Spearman correlation is weak.
- The chosen tie rule and missing-value handling belong to the definition.

### Definition sources

- [SciPy: spearmanr](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.spearmanr.html)

<a id="spearman_distance"></a>
## Spearman distance · `spearman_distance`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Conceptually covered · `spearman_rho`

![Spearman distance: four-stage numerical explanation](../assets/method-animations/media/spearman_distance.gif)

[Static image](../assets/method-animations/media/spearman_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/spearman_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-spearman_distance)

Spearman correlation replaces amplitudes by their ranks and then computes Pearson correlation of those ranks. Tied observations receive average ranks in this example. The animation makes this change of representation explicit: a monotone nonlinear amplitude transformation can retain rank agreement even when the raw scatter is not a straight line.

### Calculation

```text
1 - corr(rank_average(x),rank_average(y))
```

1. Pair observations and retain their original sample identities.
2. Replace amplitudes with average ranks, including ties.
3. Compute Pearson correlation of the two rank vectors.
4. Subtract similarity from one.

**Example distance:** `0.0087858154`.

**Parameters:**

```json
{
  "centering": true,
  "ranking": true,
  "tie_rule": "average rank or tau-b correction"
}
```

### Interpretation and limits

- Amplitude differences are intentionally discarded by ranking.
- A nonmonotone dependence may be strong while Spearman correlation is weak.
- The chosen tie rule and missing-value handling belong to the definition.

### Definition sources

- [SciPy: spearmanr](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.spearmanr.html)

<a id="kendall_similarity"></a>
## Kendall tau-b · `kendall_similarity`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Conceptually covered · `kendall_tau`

![Kendall tau-b: four-stage numerical explanation](../assets/method-animations/media/kendall_similarity.gif)

[Static image](../assets/method-animations/media/kendall_similarity.png) · [Inputs and full calculation trace](../assets/method-animations/traces/kendall_similarity.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-kendall_similarity)

Kendall tau-b compares the ordering of every pair of aligned observations. Concordant and discordant pairs contribute with opposite signs, while one-sided ties alter the normalization. The animation exposes the pairwise sign matrix and count table. This implementation uses tau-b, so its treatment of ties is not replaced by a no-ties shortcut.

### Calculation

```text
(C-D)/sqrt((C+D+T_x)*(C+D+T_y))
```

1. Enumerate unordered observation pairs.
2. Classify each pair as concordant, discordant or tied.
3. Count one-sided ties separately; joint ties enter neither tie term.
4. Apply tau-b normalization, then 1-tau if this is the distance variant.

**Example similarity:** `0.96126919`.

**Parameters:**

```json
{
  "centering": true,
  "ranking": true,
  "tie_rule": "average rank or tau-b correction"
}
```

### Interpretation and limits

- Ordering does not preserve the magnitude of differences.
- A zero normalization denominator leaves tau undefined; the illustration avoids this case.
- The animated pair enumeration is educational; optimized software need not enumerate all pairs explicitly.

### Definition sources

- [SciPy: kendalltau](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.kendalltau.html)

<a id="kendall_distance"></a>
## Kendall distance · `kendall_distance`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Conceptually covered · `kendall_tau`

![Kendall distance: four-stage numerical explanation](../assets/method-animations/media/kendall_distance.gif)

[Static image](../assets/method-animations/media/kendall_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/kendall_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-kendall_distance)

Kendall tau-b compares the ordering of every pair of aligned observations. Concordant and discordant pairs contribute with opposite signs, while one-sided ties alter the normalization. The animation exposes the pairwise sign matrix and count table. This implementation uses tau-b, so its treatment of ties is not replaced by a no-ties shortcut.

### Calculation

```text
1 - (C-D)/sqrt((C+D+T_x)*(C+D+T_y))
```

1. Enumerate unordered observation pairs.
2. Classify each pair as concordant, discordant or tied.
3. Count one-sided ties separately; joint ties enter neither tie term.
4. Apply tau-b normalization, then 1-tau if this is the distance variant.

**Example distance:** `0.038730807`.

**Parameters:**

```json
{
  "centering": true,
  "ranking": true,
  "tie_rule": "average rank or tau-b correction"
}
```

### Interpretation and limits

- Ordering does not preserve the magnitude of differences.
- A zero normalization denominator leaves tau undefined; the illustration avoids this case.
- The animated pair enumeration is educational; optimized software need not enumerate all pairs explicitly.

### Definition sources

- [SciPy: kendalltau](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.kendalltau.html)

<a id="jensen_shannon"></a>
## Jensen-Shannon distance · `jensen_shannon`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Conceptually covered · `spectral_similarity`

![Jensen-Shannon distance: four-stage numerical explanation](../assets/method-animations/media/jensen_shannon.gif)

[Static image](../assets/method-animations/media/jensen_shannon.png) · [Inputs and full calculation trace](../assets/method-animations/traces/jensen_shannon.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-jensen_shannon)

Jensen-Shannon distance compares two probability vectors through their midpoint distribution. Each side contributes a KL divergence to that midpoint, the two values are averaged, and the square root produces the distance shown here. The animated bins share a fixed support; their positions describe probability mass rather than a time-warping alignment.

### Calculation

```text
sqrt(0.5*KL(p||m)+0.5*KL(q||m)); m=(p+q)/2; natural logarithm
```

1. Declare one shared bin support and normalize nonnegative mass to sum to one.
2. Compute each bin's two-sided KL-to-midpoint contribution.
3. Accumulate the displayed bin contributions, retaining any signed terms.
4. Take the square root of the averaged divergence.

**Example distance:** `0.17079871`.

**Parameters:**

```json
{
  "probability_p": [
    0.030303030303030304,
    0.09090909090909091,
    0.18181818181818182,
    0.2727272727272727,
    0.21212121212121213,
    0.12121212121212122,
    0.06060606060606061,
    0.030303030303030304
  ],
  "probability_q": [
    0.029411764705882353,
    0.058823529411764705,
    0.08823529411764706,
    0.17647058823529413,
    0.2647058823529412,
    0.20588235294117646,
    0.11764705882352941,
    0.058823529411764705
  ],
  "log_base": "e",
  "smoothing": "none",
  "support": "eight shared illustrative bins"
}
```

### Interpretation and limits

- This card shows the square root, not raw JS divergence.
- Logarithm base changes the scale; natural logs are used here.

### Definition sources

- [SciPy: jensenshannon](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.distance.jensenshannon.html)

<a id="kl_divergence"></a>
## Kullback-Leibler divergence · `kl_divergence`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Kullback-Leibler divergence: four-stage numerical explanation](../assets/method-animations/media/kl_divergence.gif)

[Static image](../assets/method-animations/media/kl_divergence.png) · [Inputs and full calculation trace](../assets/method-animations/traces/kl_divergence.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-kl_divergence)

KL divergence weights each log probability ratio by the mass of the first distribution. Individual bin contributions can be negative even though the complete divergence is nonnegative. The animation retains those signed contributions and a declared direction p to q. Changing the order of the distributions generally changes the answer.

### Calculation

```text
KL(p||q)=sum_i p_i*log(p_i/q_i); natural logarithm
```

1. Declare one shared bin support and normalize nonnegative mass to sum to one.
2. Weight log(p/q) by p.
3. Accumulate the displayed bin contributions, retaining any signed terms.
4. Add signed bin terms in the declared p-to-q direction.

**Example divergence:** `0.11916686`.

**Parameters:**

```json
{
  "probability_p": [
    0.030303030303030304,
    0.09090909090909091,
    0.18181818181818182,
    0.2727272727272727,
    0.21212121212121213,
    0.12121212121212122,
    0.06060606060606061,
    0.030303030303030304
  ],
  "probability_q": [
    0.029411764705882353,
    0.058823529411764705,
    0.08823529411764706,
    0.17647058823529413,
    0.2647058823529412,
    0.20588235294117646,
    0.11764705882352941,
    0.058823529411764705
  ],
  "log_base": "e",
  "smoothing": "none",
  "support": "eight shared illustrative bins"
}
```

### Interpretation and limits

- If p is positive where q is zero, KL is infinite; both vectors here are strictly positive.
- KL is asymmetric and does not obey the metric triangle inequality.

### Definition sources

- [SciPy: entropy](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.entropy.html)

<a id="jeffreys_divergence"></a>
## Jeffreys divergence · `jeffreys_divergence`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Jeffreys divergence: four-stage numerical explanation](../assets/method-animations/media/jeffreys_divergence.gif)

[Static image](../assets/method-animations/media/jeffreys_divergence.png) · [Inputs and full calculation trace](../assets/method-animations/traces/jeffreys_divergence.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-jeffreys_divergence)

Jeffreys divergence adds KL divergences in both directions. On strictly positive probabilities the two terms combine into a per-bin product of the probability difference and its log ratio. The animation shows this symmetric contribution directly. Symmetrizing KL removes its directional asymmetry while leaving a divergence whose metric properties need separate analysis.

### Calculation

```text
KL(p||q)+KL(q||p)=sum_i (p_i-q_i)*log(p_i/q_i)
```

1. Declare one shared bin support and normalize nonnegative mass to sum to one.
2. Combine KL terms in both directions.
3. Accumulate the displayed bin contributions, retaining any signed terms.
4. Sum the symmetric log-ratio contributions.

**Example divergence:** `0.23680981`.

**Parameters:**

```json
{
  "probability_p": [
    0.030303030303030304,
    0.09090909090909091,
    0.18181818181818182,
    0.2727272727272727,
    0.21212121212121213,
    0.12121212121212122,
    0.06060606060606061,
    0.030303030303030304
  ],
  "probability_q": [
    0.029411764705882353,
    0.058823529411764705,
    0.08823529411764706,
    0.17647058823529413,
    0.2647058823529412,
    0.20588235294117646,
    0.11764705882352941,
    0.058823529411764705
  ],
  "log_base": "e",
  "smoothing": "none",
  "support": "eight shared illustrative bins"
}
```

### Interpretation and limits

- Symmetry alone does not establish a metric.
- A support mismatch can make the result infinite; no smoothing is hidden in this illustration.

### Definition sources

- [SciPy: entropy](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.entropy.html)
- [Imported registry: two-sided KL convention](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)

<a id="bhattacharyya_distance"></a>
## Bhattacharyya distance · `bhattacharyya_distance`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Bhattacharyya distance: four-stage numerical explanation](../assets/method-animations/media/bhattacharyya_distance.gif)

[Static image](../assets/method-animations/media/bhattacharyya_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/bhattacharyya_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-bhattacharyya_distance)

Bhattacharyya distance first adds the geometric-mean overlap of corresponding probability masses. It then applies a negative logarithm, so greater overlap gives a smaller distance. The animation separates the overlap coefficient from the final transformed score. The supplied positive distributions overlap everywhere, making the logarithm finite without a numerical floor.

### Calculation

```text
-log(sum_i sqrt(p_i*q_i))
```

1. Declare one shared bin support and normalize nonnegative mass to sum to one.
2. Compute geometric-mean overlap in each bin.
3. Accumulate the displayed bin contributions, retaining any signed terms.
4. Apply negative log to the full overlap coefficient.

**Example distance:** `0.029824886`.

**Parameters:**

```json
{
  "probability_p": [
    0.030303030303030304,
    0.09090909090909091,
    0.18181818181818182,
    0.2727272727272727,
    0.21212121212121213,
    0.12121212121212122,
    0.06060606060606061,
    0.030303030303030304
  ],
  "probability_q": [
    0.029411764705882353,
    0.058823529411764705,
    0.08823529411764706,
    0.17647058823529413,
    0.2647058823529412,
    0.20588235294117646,
    0.11764705882352941,
    0.058823529411764705
  ],
  "log_base": "e",
  "smoothing": "none",
  "support": "eight shared illustrative bins"
}
```

### Interpretation and limits

- Disjoint support gives zero overlap and infinite distance.
- This log-overlap quantity generally lacks the triangle inequality.

### Definition sources

- [Imported registry: overlap definition](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)

<a id="hellinger_distance"></a>
## Hellinger distance · `hellinger_distance`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Hellinger distance: four-stage numerical explanation](../assets/method-animations/media/hellinger_distance.gif)

[Static image](../assets/method-animations/media/hellinger_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/hellinger_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-hellinger_distance)

Hellinger distance compares square-root probability vectors using a scaled Euclidean distance. The animation shows how transforming probabilities changes the coordinate gaps before squaring and accumulation. The factor one half inside the root fixes the common zero-to-one normalization. Shared bin definitions are essential because each square-root mass is compared with its corresponding bin.

### Calculation

```text
sqrt(0.5*sum_i (sqrt(p_i)-sqrt(q_i))^2)
```

1. Declare one shared bin support and normalize nonnegative mass to sum to one.
2. Square the difference between square-root masses; divide by two.
3. Accumulate the displayed bin contributions, retaining any signed terms.
4. Take the square root of the accumulated contributions.

**Example distance:** `0.17141912`.

**Parameters:**

```json
{
  "probability_p": [
    0.030303030303030304,
    0.09090909090909091,
    0.18181818181818182,
    0.2727272727272727,
    0.21212121212121213,
    0.12121212121212122,
    0.06060606060606061,
    0.030303030303030304
  ],
  "probability_q": [
    0.029411764705882353,
    0.058823529411764705,
    0.08823529411764706,
    0.17647058823529413,
    0.2647058823529412,
    0.20588235294117646,
    0.11764705882352941,
    0.058823529411764705
  ],
  "log_base": "e",
  "smoothing": "none",
  "support": "eight shared illustrative bins"
}
```

### Interpretation and limits

- This convention includes the factor 1/sqrt(2); some sources omit it.
- A distance between histograms does not preserve the temporal order that generated them.

### Definition sources

- [Imported registry: normalized Hellinger formula](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)

<a id="chi_square_distance"></a>
## Symmetric chi-square distance · `chi_square_distance`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Symmetric chi-square distance: four-stage numerical explanation](../assets/method-animations/media/chi_square_distance.gif)

[Static image](../assets/method-animations/media/chi_square_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/chi_square_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-chi_square_distance)

This symmetric chi-square histogram distance divides squared probability differences by the combined mass of each bin, then sums half of those ratios. Small-mass bins can matter disproportionately relative to unweighted squared error. The animation follows the exact symmetric convention in the registry; it does not perform a statistical chi-square hypothesis test.

### Calculation

```text
0.5*sum_i (p_i-q_i)^2/(p_i+q_i)
```

1. Declare one shared bin support and normalize nonnegative mass to sum to one.
2. Divide squared bin differences by combined probability mass.
3. Accumulate the displayed bin contributions, retaining any signed terms.
4. Sum half of the mass-scaled squared differences.

**Example distance:** `0.057520512`.

**Parameters:**

```json
{
  "probability_p": [
    0.030303030303030304,
    0.09090909090909091,
    0.18181818181818182,
    0.2727272727272727,
    0.21212121212121213,
    0.12121212121212122,
    0.06060606060606061,
    0.030303030303030304
  ],
  "probability_q": [
    0.029411764705882353,
    0.058823529411764705,
    0.08823529411764706,
    0.17647058823529413,
    0.2647058823529412,
    0.20588235294117646,
    0.11764705882352941,
    0.058823529411764705
  ],
  "log_base": "e",
  "smoothing": "none",
  "support": "eight shared illustrative bins"
}
```

### Interpretation and limits

- The name also denotes other asymmetric distances and test statistics; use the displayed formula.
- A zero-over-zero bin needs an explicit zero contribution convention.

### Definition sources

- [Imported registry: symmetric chi-square convention](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)

<a id="seuclidean_distance"></a>
## Standardized Euclidean · `seuclidean_distance`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Standardized Euclidean: four-stage numerical explanation](../assets/method-animations/media/seuclidean_distance.gif)

[Static image](../assets/method-animations/media/seuclidean_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/seuclidean_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-seuclidean_distance)

Standardized Euclidean distance divides each squared coordinate residual by a supplied variance. Coordinates with greater reference variation receive less weight. This animation uses an explicit, fixed variance vector, so the comparison does not secretly estimate scale from the two sequences being scored. The final root gives a distance in variance-standardized coordinates.

### Calculation

```text
sqrt(sum_i (x_i-y_i)^2 / v_i), with fixed v_i > 0
```

1. Align samples and provide a positive reference variance for every coordinate.
2. Square each residual and divide it by that coordinate's variance.
3. Sum the standardized squared contributions.
4. Take the square root; retain the same variance vector for future comparisons.

**Example distance:** `1.5347089`.

**Parameters:**

```json
{
  "variance": [
    0.4,
    0.6,
    1.0,
    1.5,
    2.0,
    1.3,
    0.9,
    0.7,
    1.1,
    1.7,
    1.8,
    1.2
  ],
  "variance_source": "fixed illustrative vector"
}
```

### Interpretation and limits

- Zero variances need an explicit exclusion or regularization policy.
- Estimating variances using test data can leak information; use a declared reference fit.

### Definition sources

- [SciPy: seuclidean](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.distance.seuclidean.html)

<a id="znorm_euclidean"></a>
## Z-normalized Euclidean · `znorm_euclidean`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Z-normalized Euclidean: four-stage numerical explanation](../assets/method-animations/media/znorm_euclidean.gif)

[Static image](../assets/method-animations/media/znorm_euclidean.png) · [Inputs and full calculation trace](../assets/method-animations/traces/znorm_euclidean.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-znorm_euclidean)

Z-normalized Euclidean first removes each sequence's own mean and divides by its standard deviation. The final Euclidean comparison therefore emphasizes the shape remaining on a common time grid. The input illustration deliberately includes an offset and gain difference so the normalized traces visibly differ from the raw signals.

### Calculation

```text
||z(x)-z(y)||_2; z(x)=(x-mean(x))/std(x, ddof=0)
```

1. Estimate each series' own mean and population standard deviation.
2. Subtract that mean and divide by that standard deviation.
3. Accumulate squared normalized gaps.
4. Take the square root of the total.

**Example distance:** `1.3981405`.

**Parameters:**

```json
{
  "ddof": 0,
  "norm": 2,
  "means": [
    2.966666666666667,
    8.46
  ],
  "standard_deviations": [
    1.0378931651293508,
    2.1466252583997987
  ]
}
```

### Interpretation and limits

- Positive gain and offset information is deliberately removed; distinct raw series can have zero distance.
- Constant sequences need a separately declared convention; this illustration has positive variance.

### Definition sources

- [Imported registry: normalization convention](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)
- [SciPy: euclidean](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.distance.euclidean.html)

<a id="znorm_manhattan"></a>
## Z-normalized Manhattan · `znorm_manhattan`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Z-normalized Manhattan: four-stage numerical explanation](../assets/method-animations/media/znorm_manhattan.gif)

[Static image](../assets/method-animations/media/znorm_manhattan.png) · [Inputs and full calculation trace](../assets/method-animations/traces/znorm_manhattan.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-znorm_manhattan)

Z-normalized Manhattan first removes each sequence's own mean and divides by its standard deviation. The final Manhattan comparison therefore emphasizes the shape remaining on a common time grid. The input illustration deliberately includes an offset and gain difference so the normalized traces visibly differ from the raw signals.

### Calculation

```text
||z(x)-z(y)||_1; z(x)=(x-mean(x))/std(x, ddof=0)
```

1. Estimate each series' own mean and population standard deviation.
2. Subtract that mean and divide by that standard deviation.
3. Accumulate absolute normalized gaps.
4. Keep the absolute-gap total.

**Example distance:** `4.4079033`.

**Parameters:**

```json
{
  "ddof": 0,
  "norm": 1,
  "means": [
    2.966666666666667,
    8.46
  ],
  "standard_deviations": [
    1.0378931651293508,
    2.1466252583997987
  ]
}
```

### Interpretation and limits

- Positive gain and offset information is deliberately removed; distinct raw series can have zero distance.
- Constant sequences need a separately declared convention; this illustration has positive variance.

### Definition sources

- [Imported registry: normalization convention](https://github.com/ZipengWu365/EchoTime/blob/main/src/echotime/data/ts_similarity_package_v2_registry.csv)
- [SciPy: cityblock](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.distance.cityblock.html)

<a id="cid_distance"></a>
## Complexity-invariant distance · `cid_distance`

**Demonstration:** Reference-formula demonstration

**EchoTime coverage:** Low-priority addition

![Complexity-invariant distance: four-stage numerical explanation](../assets/method-animations/media/cid_distance.gif)

[Static image](../assets/method-animations/media/cid_distance.png) · [Inputs and full calculation trace](../assets/method-animations/traces/cid_distance.json) · [Open in the website](https://timeinfra.tech/echotime/guide/methods.html#animation-cid_distance)

CID multiplies a base Euclidean distance by the ratio of the larger to the smaller series complexity. Here complexity is the Euclidean length of the first-difference vector. The animation separately computes the baseline mismatch, both complexity estimates and their correction factor; its name does not establish invariance to every possible change in complexity.

### Calculation

```text
CID=||x-y||_2 * max(CE(x),CE(y))/min(CE(x),CE(y)); CE(x)=||diff(x)||_2
```

1. Compute the ordinary Euclidean distance on aligned samples.
2. Form first differences and sum their squared values for each series.
3. Take both roots and divide the larger complexity by the smaller.
4. Multiply the baseline distance by this complexity ratio.

**Example distance:** `2.1870197`.

**Parameters:**

```json
{
  "base_distance": "Euclidean",
  "complexity": "L2 norm of first differences",
  "CE_x": 2.791057147390572,
  "CE_y": 3.6742346141747673
}
```

### Interpretation and limits

- A constant series has zero complexity; the correction needs an explicit boundary rule.
- The estimator depends on sampling and noise; this animation makes no accuracy or universal invariance claim.

### Definition sources

- [Batista, Wang and Keogh: original CID paper](https://www.cs.ucr.edu/~eamonn/Complexity-Invariant%20Distance%20Measure.pdf)
