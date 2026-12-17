# Local contrast fusion · offset 0

[Research map](../research-map.md) · Encoder and learned features · [Open in the dashboard](http://127.0.0.1:8765/research?area=representation&thread=fusion-encoder-depth)

**Discard** · 40.35% Dice, +0.627 pp versus middle (+1.58% relative). Precision -4.600 pp, recall +3.599 pp. 2 of 4 regions improved. Failed the registered mechanism test. Worse on F, P, Q10, Err.

## What would distinguish the explanations?

Spatial gating improves equal-region Dice over both single blocks and uniform averaging, recovers region 4 recall and field 7 Dice versus block 6, and preserves block 6 route preference. Its Dice advantage persists at matched recall and exceeds shuffled gating.

Compare single blocks 6 and 12, uniform 6+12 averaging, identically gated 6+9, and 6+12 with spatially shuffled gate weights within each field. Match training pixels, normalization, estimator, feature width and evaluation fields. Prespecify a threshold sweep and compare Dice at common recall, including threshold-adjusted block 6. Report equal-region results and individual regions and fields, especially region 4 and field 7.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gate vs final | T28 excluded · training offset 0 | 37.28% | 40.35% | +3.07 pp | +8.24% | +5.09 pp | +3.79 pp | 3/4 |
| gate vs uniform | T28 excluded · training offset 0 | 40.41% | 40.35% | -0.054 pp | -0.13% | -0.055 pp | -0.12 pp | 2/4 |
| gate vs shuffled | T28 excluded · training offset 0 | 40.62% | 40.35% | -0.26 pp | -0.64% | +0.002 pp | -0.20 pp | 1/4 |
| gate vs adjacent | T28 excluded · training offset 0 | 41.39% | 40.35% | -1.03 pp | -2.50% | -2.72 pp | +0.11 pp | 1/4 |
| gate vs middle | T28 excluded · training offset 0 | 39.73% | 40.35% | +0.63 pp | +1.58% | -4.60 pp | +3.60 pp | 2/4 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| gate vs final | T28 excluded · training offset 0 | +7.21 pp | +4.49 pp | -0.074 pp | +6.25 pp |
| gate vs uniform | T28 excluded · training offset 0 | -0.076 pp | -0.16 pp | -0.087 pp | +0.63 pp |
| gate vs shuffled | T28 excluded · training offset 0 | +0.081 pp | +0.009 pp | +0.00 pp | +3.75 pp |
| gate vs adjacent | T28 excluded · training offset 0 | -1.32 pp | +0.31 pp | +1.52 pp | +8.54 pp |
| gate vs middle | T28 excluded · training offset 0 | -0.52 pp | -0.008 pp | -0.33 pp | -9.51 pp |

[Trial protocol](../experiments/fusion-encoder-depth/protocol.md) · [Matched inputs](../experiments/fusion-encoder-depth/registration.json) · [Measurements](../experiments/fusion-encoder-depth/results.json)

## Observed outcomes

Every field in T40, the region selected by the recurring-loss rule. These fields have equal weight within their region.

| Field | Decision | Dice | Precision | Recall |
| --- | --- | --- | --- | --- |
| T44 | middle | 38.23% | 74.76% | 25.68% |
| T44 | final | 42.72% | 46.51% | 39.50% |
| T44 | uniform | 41.71% | 61.73% | 31.50% |
| T44 | gate | 41.27% | 61.73% | 30.99% |
| T44 | shuffled | 42.42% | 61.84% | 32.28% |
| T44 | adjacent | 46.36% | 61.88% | 37.07% |
| T46 | middle | 26.31% | 55.17% | 17.28% |
| T46 | final | 39.33% | 40.86% | 37.91% |
| T46 | uniform | 34.96% | 47.24% | 27.74% |
| T46 | gate | 34.49% | 46.32% | 27.48% |
| T46 | shuffled | 35.61% | 46.06% | 29.03% |
| T46 | adjacent | 31.10% | 62.03% | 20.75% |

[Source records](../experiments/fusion-encoder-depth/results.json)

## Next decision

Reject the proposed spatial-selection mechanism if any primary Dice comparison fails, region 4 recall or field 7 Dice fails to improve, route preference declines, or matched-recall or shuffled-gate comparisons erase the advantage. Reject block 12 specificity if gated 6+9 matches the gains.

[Screened literature and proposals](../literature/representation/README.md) · [Screening decisions](../literature/representation/screening.json)

**Registered** · [Development proposal · encoder-depth-repeat](../literature/agenda.md#method-encoder-depth-repeat)

Both unrounded releases satisfy admission. Block 6 improves equal-region Dice over block 12 by 2.4464 and 2.0080 percentage points and over block 9 by 3.8648 and 3.1390 points. T40 alone loses both Dice and recall against block 12 twice, with recall deficits of 17.2223 and 21.0021 points. T44 loses Dice against block 9 by 1.9279 and 7.4176 points. T40 and T44 correspond to blinded region 4 and image 7. Report T46 alongside T44. The frozen contrast-percentile gate, separate normalization, native-width fusion, unchanged linear estimator, matched pixels and six arms implement the proposal. Existing drawings and frozen representations suffice for 32 new fits across four folds and two draws, excluding T28. The screened studies motivate this experiment without establishing lung TEM complementarity.

## Worklog

### Local contrast fusion · both draws

2026-12-17 · 07:31 UTC · Controlled comparison · [Full entry](../cycles/journal.md#model-investigations-paired-encoder-depth-repeat-registered)

Test a parameter-free spatial gate distinct from uniform averaging. Separately normalize and align frozen blocks 6 and 12. Compute each block's local feature contrast as the Euclidean distance between its feature vector and the mean of its eight neighboring vectors. Convert contrasts to percentiles using training-pixel distributions. Weight block 12 by its percentile divided by the sum of both percentiles, using equal weights when both vanish. Fuse at native width and train the unchanged linear head. Freeze the rule before evaluation.

### Local contrast fusion · offset 0

2026-12-17 · 08:00 UTC · Measured result · [Full entry](../cycles/journal.md#model-investigations-paired-encoder-depth-repeat-result-fusion-encoder-depth)

40.35% Dice, +0.627 pp versus middle (+1.58% relative). Precision -4.600 pp, recall +3.599 pp. 2 of 4 regions improved. Failed the registered mechanism test. Worse on F, P, Q10, Err.

## Related questions

- [Second draw · Which transformer block follows the drawing?](encoder-depth-repeat.md)
- [Which transformer block follows the drawing?](encoder-depth.md)
- [Local contrast fusion · offset 10000](fusion-encoder-depth-repeat.md)
