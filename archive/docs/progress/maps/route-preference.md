# Can axial alignment pick the better of two frozen bends?

17 December 2026 · [Signed prediction and rejection rule](../cycles/route-opportunity/opportunity/followup/review.json) · [Provenance decision](../cycles/route-provenance/assessment.json) · [Two targeted Valency screens](../literature/route-preference/README.md)

**Conditional feasibility.** Commission a counts-only check first. Five regions have geometrically distinguishable missed pixels on each grid. The public totals cannot establish that each region has a contest with *unequal numbers* of covered misses. That is the signed denominator. A supervised, region-excluded scoring test is feasible if those denominators and independent native measurements are available. This proposal grants no scoring or training authority.

## Evidence driving the decision

* [Straight correction](../experiments/five-directional-gaps/results.json) changed longest omission by **0 nm in every region on both grids** versus intensity. On overlap, both methods recovered the same two additional chain sites over late averaging. Directional minus intensity matched recall was −0.00067 percentage points there. On the original grid both T28 training recall residuals were −0.000001082, outside the previous 0.000001 limit. T28 abstained twice.
* [Curve census](../experiments/curved-route-opportunity/results.json) counted distinct internal sites in the symmetric difference of each pair and then took a union. The two bends could each reach one different mark and still tie in count. Shared coordinates across several pairs inflate a simple sum of contacts. On original, 231 of 293 bounded spans had no distinguishing site. On overlap, 206 of 283 lacked one.
* [Source review](../cycles/route-opportunity/opportunity/followup/inputs.json) deferred three provenance items. The [independent check](../cycles/route-provenance/check.json) reproduced all 18 packets from acquired-image predictions. The subsequent assessment covers library provenance alone. The aggregate observations below come from the public releases. No local route arrays or unpublished scores entered this design.

Read `results.evaluations[field][grid]`. Each cell gives **original / overlap**. A span is one distinct bounded run. A site is a deduplicated native chain pixel. D means a site reached by exactly one bend in at least one pair.

| Region | Field | Accepted pairs | Spans with D | Bounded spans | D sites | Internal sites |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| T01 | T05 | 47 / 66 | 4 / 10 | 48 / 54 | 26 / 83 | 1753 / 1957 |
| T01 | T11 | 109 / 70 | 6 / 13 | 25 / 30 | 101 / 240 | 646 / 767 |
| T01 | T17 | 159 / 250 | 12 / 10 | 45 / 45 | 187 / 143 | 848 / 828 |
| T24 | T26 | 394 / 291 | 9 / 10 | 31 / 20 | 194 / 143 | 800 / 818 |
| T28 | T28 | 87 / 75 | 9 / 12 | 50 / 47 | 86 / 111 | 1547 / 1352 |
| T32 | T38 | 196 / 204 | 0 / 1 | 11 / 8 | 0 / 4 | 233 / 142 |
| T32 | T39 | 199 / 140 | 4 / 7 | 32 / 30 | 58 / 155 | 1141 / 1098 |
| T40 | T44 | 331 / 282 | 10 / 9 | 31 / 32 | 84 / 144 | 1255 / 1217 |
| T40 | T46 | 136 / 225 | 8 / 5 | 20 / 17 | 219 / 191 | 1775 / 1401 |
| All | 9 fields | 1658 / 1603 | 62 / 77 | 293 / 283 | 955 / 1214 | 9998 / 9580 |

T32 depends entirely on T39 for original-grid evidence. T24 and T28 each have a single field. Keep all five regions at equal weight even though T40 contributes 467 / 507 possible contests against T28’s 87 / 75.

## First gate and data separation

1. Freeze the protocol before any new count. A separate reader verifies [the released lock](../../../src/interplane/route_provenance.py), the two signed gzip records per field and grid, and every contest identity `(field, grid, ordered tip indices, sag_pixels)`. Reconcile [accepted geometry and contact rows](../../../src/interplane/curved_routes.py). A missing contact row implies two zero hits only after validating complete coverage and the recorded measurement digest. Publish counts for zero/zero, equal positive, unequal, invalid, unique endpoint pairs and distinct represented fields by region and grid. Hold back sign, per-pair labels and route IDs from the trainer. Require a positive unequal count in all ten region-grid cells. Otherwise return unresolved.
2. The archived bends of training region h use heads trained on every region except h, **including target g**. Pooling those bends for an outer fit excluding g leaks g. Even filtering training cases by their census coverage imports that dependence. Give the trainer only the other four groups’ audited native images, drawings and pitches. Exclude all group-g acquisitions and all census-derived coordinates, features, learned masks and summaries from fitting, normalization and tuning. Check disjoint hashes and group IDs. Freeze coefficients before exposing g’s clean images or geometry to the scorer.
3. For scoring g, require its original g-excluding states, late threshold and exact pre-reveal packet. A restricted loader supplies only accepted pairs, tips, physical pitch, ordered native pixels and the clean raster. Reconstruct tangent and traversal only from the recorded [mirror rule](../../../src/interplane/curved_routes.py), checking both added lists against the signed mask. Never regenerate the library, adjust a tip, bridge an omitted pair or drop a pair because another arm reached the same site. Seal all arms, repetitions, fields and grids before joining any evaluation labels. The previously inspected panel and model choices make this retrospective.

## One training contract without learned training geometry

This is a proposed transfer of supervised **local** evidence to path preference. Training does not optimize held contest accuracy. A local ridge cue may fail to characterize a long curved course. Retain that failure as evidence.

* Use [Phase 4 training stations](../../../src/nomad_harness/evidence.py) from each allowed drawing. Keep its 175 nm tangent neighborhood and original validity rules. Pair a marked center with each existing unpainted flank at ±100 nm along its normal, rounded to nearest native pixel with ties to even. Keep the same tangent for both locations. Require full profiles, distinct pixels and exact source membership. Record unavailable flanks. Unpainted means absence of a mark only. Give regions equal total weight, then fields, then stations, then available sides. A missing training region leaves the fit unresolved.
* Use the same two clean-image functions at training and scoring. **C** is mean intensity 100 nm to either side along the normal minus center after reflected 10 nm Gaussian smoothing, with bilinear samples. **A** is q cos(2(θ−φ)), using [the clean tensor](../../../src/nomad_harness/directional_filter.py) with 20 nm derivatives and 100 nm integration. θ is the minor axis and φ the tangent, both measured from the row axis. Preserve q = eigenvalue difference divided by sum when the larger exceeds four times the smaller, else zero. Zero reliability gives zero contribution and stays in the denominator. No painting enters tensor construction.
* For each arm fit nonnegative least squares to unit margin on center-minus-flank feature differences. Divide each column by its training weighted RMS, no intercept. Use the minimum-norm minimizer and report coefficient, support, rank, objective and zero columns. Retire a zero column in that fit and record the degeneracy. Use C alone, C plus native A, and C plus permuted A. Same rows and objective, one fit apiece, no hyperparameter selection. Lock one model per arm and held region across both grids.
* In each bend use the ordered raster predecessor-to-successor secant as tangent, including covered path neighbors for the secant only. Compute means of C and A over **exclusive newly added** pixels, subtracting the shared set from each list. Matched area makes both denominators equal. Shared and endpoint terms cancel. Apply the frozen scaled linear score to these means. Missing traversal, undefined secants, clipped profiles or missing scores exclude the contest for every arm with reason. Retain zero-confidence and tied-score contests.

## Specificity control and decision

Partition each clean field independently. Use the angular-mean contrast magnitude from `directional_filter.Geometry.contrast` to avoid selecting a bin from the route being tested. Among positive-confidence pixels cross within-field quartiles of this contrast and q, keeping ties together at the lower empirical quantile. Hold q=0 fixed. Sort native addresses within each cell. Uniformly permute only the unit doubled-angle axes, restoring each destination’s original q. Do this once per field and repetition, shared by every revisit and both grids. Keep the actual transverse C, endpoints and all coordinates fixed. The existing unrestricted shuffle is insufficient.

Use PCG64 seeded by the first 128 bits of SHA-256 of UTF-8 `registration|field|rep` with decimal repetitions 0–99 and the scoring registration digest. Freeze library versions and permutation hashes. Train each shuffled arm on its corresponding permuted training fields. Report singleton cells, moved fractions, angle changes, within-bin spread and repetition variability. A shuffle with no movable directional evidence cannot establish specificity. This control disrupts spatial coherence and approximates contrast matching. It provides no exact permutation p-value. See [mechanism and confounding evidence](../literature/route-preference/README.md).

For every common contest with unequal drawn missed-site counts, give one for favoring more, half for a score tie at the [existing ten-decimal difference convention](../../../src/nomad_harness/geometry.py), zero otherwise. Pool credits and contests within region, average five regional fractions separately per grid. Compare native to contrast and to the arithmetic mean of 100 shuffled P values. Publish both signed changes in percentage points, field and region denominators, abstentions and ties. Show equal-endpoint-pair weighting and leave-one-region-out sensitivity to repeated bends. Missing common region means unresolved. Any complete nonpositive comparison rejects the signed prediction. Require all four differences positive for support.

## Separate map question and resource gate

Ranking produces no replacement score map. The frozen masks would give identical omission and image error, so the signed secondary comparison **cannot be inferred from P**. Keep it unresolved pending a separately registered, label-blind map action, disjoint contest selection and a common pixel budget. Require an independently verified drawing-free native profile operator on original pixels. For example, assess opposing gradients on matched transverse sections of the same endpoint chord with [the native edge operator](../../../microscopy/interplane_inputs.py), no proposal prior, retaining ambiguous or missing edges. Freeze support before comparing the arms. The [drawing-anchored contrast error](../../../src/nomad_harness/directional_measure.py) alone cannot satisfy that independence requirement.

For any subsequent map comparison, freeze recall targets on training regions, retain whole ties and bracket only attainable recalls. Measure [longest contiguous marked omissions](../../../src/interplane/internal_gaps.py) and common-site image errors at the same contributing endpoints. Report common support, reach, residuals and losses. No extrapolation or zero credit for missing measurements. Claim omission benefit only if omissions strictly decrease against contrast on both grids at matched recall and shared image error never increases.

| Work | Proposed reservation |
| --- | --- |
| Verified count gate | 18 packet pairs, zero fits. Report counts only. |
| Training after separate approval | 5 × 102 = 510 small coefficient fits, no encoder updates. |
| Scoring | 3,261 pairs × 102 = 332,622 pair scores before exclusions. Stream 100 permutations over each of nine native fields. |
| Limits | CPU only, one field and shuffle in memory, 2 GiB RAM, 1 GiB scratch, 2 CPU hours and 2 elapsed hours proposed. Measure one training-only field first and charge it. Stop if projection exceeds the reservation. |

The previous census took 28.52 CPU seconds for 36 jobs. Its timing cannot price spatial permutations. A single full 2048² float64 plane is 32 MiB. Retain hashes and compact scores instead of all shuffled rasters. No authorization for a new model, mask or anatomy claim follows from this design.

```mermaid
flowchart TD
  A["Authenticate 18 packets and count unequal hits"] --> B{"All ten region-grid cells represented?"}
  B -->|No| U["Unresolved with missing denominators"]
  B -->|Yes| C["Independent scoring decision and cost check"]
  C --> D["Fit on four regions of acquired training profiles"]
  D --> E["Seal held scores on unchanged pairs for all five exclusions"]
  E --> F{"Common unequal contests in every region?"}
  F -->|No| U
  F -->|Yes| G{"Positive against both controls on both grids?"}
  G -->|No| H["Reject preference prediction"]
  G -->|Yes| I["Support exploratory ranking only"]
  I --> J["Separate decision for matched-recall map assessment"]
```
