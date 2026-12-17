# Local contrast fusion · offset 10000

[Research map](../research-map.md) · Encoder and learned features · [Open in the dashboard](http://127.0.0.1:8765/research?area=representation&thread=fusion-encoder-depth-repeat)

**Registered** · Test a parameter-free spatial gate distinct from uniform averaging. Separately normalize and align frozen blocks 6 and 12. Compute each block's local feature contrast as the Euclidean distance between its feature vector and the mean of its eight neighboring vectors. Convert contrasts to percentiles using training-pixel distributions. Weight block 12 by its percentile divided by the sum of both percentiles, using equal weights when both vanish. Fuse at native width and train the unchanged linear head. Freeze the rule before evaluation.

## What would distinguish the explanations?

Spatial gating improves equal-region Dice over both single blocks and uniform averaging, recovers region 4 recall and field 7 Dice versus block 6, and preserves block 6 route preference. Its Dice advantage persists at matched recall and exceeds shuffled gating.

Compare single blocks 6 and 12, uniform 6+12 averaging, identically gated 6+9, and 6+12 with spatially shuffled gate weights within each field. Match training pixels, normalization, estimator, feature width and evaluation fields. Prespecify a threshold sweep and compare Dice at common recall, including threshold-adjusted block 6. Report equal-region results and individual regions and fields, especially region 4 and field 7.

[Trial protocol](../experiments/fusion-encoder-depth-repeat/protocol.md) · [Matched inputs](../experiments/fusion-encoder-depth-repeat/registration.json)

## Next decision

Reject the proposed spatial-selection mechanism if any primary Dice comparison fails, region 4 recall or field 7 Dice fails to improve, route preference declines, or matched-recall or shuffled-gate comparisons erase the advantage. Reject block 12 specificity if gated 6+9 matches the gains.

[Screened literature and proposals](../literature/representation/README.md) · [Screening decisions](../literature/representation/screening.json)

**Registered** · [Development proposal · encoder-depth-repeat](../literature/agenda.md#method-encoder-depth-repeat)

Both unrounded releases satisfy admission. Block 6 improves equal-region Dice over block 12 by 2.4464 and 2.0080 percentage points and over block 9 by 3.8648 and 3.1390 points. T40 alone loses both Dice and recall against block 12 twice, with recall deficits of 17.2223 and 21.0021 points. T44 loses Dice against block 9 by 1.9279 and 7.4176 points. T40 and T44 correspond to blinded region 4 and image 7. Report T46 alongside T44. The frozen contrast-percentile gate, separate normalization, native-width fusion, unchanged linear estimator, matched pixels and six arms implement the proposal. Existing drawings and frozen representations suffice for 32 new fits across four folds and two draws, excluding T28. The screened studies motivate this experiment without establishing lung TEM complementarity.

## Worklog

### Local contrast fusion · both draws

2026-12-17 · 07:31 UTC · Controlled comparison · [Full entry](../cycles/journal.md#model-investigations-paired-encoder-depth-repeat-registered)

Test a parameter-free spatial gate distinct from uniform averaging. Separately normalize and align frozen blocks 6 and 12. Compute each block's local feature contrast as the Euclidean distance between its feature vector and the mean of its eight neighboring vectors. Convert contrasts to percentiles using training-pixel distributions. Weight block 12 by its percentile divided by the sum of both percentiles, using equal weights when both vanish. Fuse at native width and train the unchanged linear head. Freeze the rule before evaluation.

## Related questions

- [Second draw · Which transformer block follows the drawing?](encoder-depth-repeat.md)
- [Which transformer block follows the drawing?](encoder-depth.md)
- [Local contrast fusion · offset 0](fusion-encoder-depth.md)
