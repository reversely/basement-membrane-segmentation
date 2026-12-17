# Fusion · encoder-depth-repeat

[Source scores](../encoder-depth-repeat/results.json) · [Screened proposal](../../cycles/model-investigations/reviews/encoder-depth-repeat.json) · [Investigator](../../cycles/model-investigations/refinements/encoder-depth-repeat/assignment.json) · [Decision rules](../../cycles/model-investigations/refinements.md)

## Recurring loss

Both unrounded releases satisfy admission. Block 6 improves equal-region Dice over block 12 by 2.4464 and 2.0080 percentage points and over block 9 by 3.8648 and 3.1390 points. T40 alone loses both Dice and recall against block 12 twice, with recall deficits of 17.2223 and 21.0021 points. T44 loses Dice against block 9 by 1.9279 and 7.4176 points. T40 and T44 correspond to blinded region 4 and image 7. Report T46 alongside T44. The frozen contrast-percentile gate, separate normalization, native-width fusion, unchanged linear estimator, matched pixels and six arms implement the proposal. Existing drawings and frozen representations suffice for 32 new fits across four folds and two draws, excluding T28. The screened studies motivate this experiment without establishing lung TEM complementarity.

Target T40. Report every field in this region. Recurrent field losses in order of mean Dice deficit · T44. Exclude T28 throughout. Retain training offset 10000.

## Test

Test a parameter-free spatial gate distinct from uniform averaging. Separately normalize and align frozen blocks 6 and 12. Compute each block's local feature contrast as the Euclidean distance between its feature vector and the mean of its eight neighboring vectors. Convert contrasts to percentiles using training-pixel distributions. Weight block 12 by its percentile divided by the sum of both percentiles, using equal weights when both vanish. Fuse at native width and train the unchanged linear head. Freeze the rule before evaluation.

Spatial gating improves equal-region Dice over both single blocks and uniform averaging, recovers region 4 recall and field 7 Dice versus block 6, and preserves block 6 route preference. Its Dice advantage persists at matched recall and exceeds shuffled gating.

## Matched controls

Compare single blocks 6 and 12, uniform 6+12 averaging, identically gated 6+9, and 6+12 with spatially shuffled gate weights within each field. Match training pixels, normalization, estimator, feature width and evaluation fields. Prespecify a threshold sweep and compare Dice at common recall, including threshold-adjusted block 6. Report equal-region results and individual regions and fields, especially region 4 and field 7.

The within-field shuffled gate preserves the weight distribution while disrupting spatial assignment. Retain both single blocks, uniform fusion and gated 6+9. Apply both the original cutoff policy and the prespecified training-recall sweep to all six arms. Report residuals and realized validation recall. Preserve field means followed by equal-region weighting and every structural endpoint.

Advance only if gate beats each of middle, final, uniform, shuffled, adjacent on mean regional Dice on both draws. Reserve 16 new fits for this draw.

## Rejection and uncertainty

Reject the proposed spatial-selection mechanism if any primary Dice comparison fails, region 4 recall or field 7 Dice fails to improve, route preference declines, or matched-recall or shuffled-gate comparisons erase the advantage. Reject block 12 specificity if gated 6+9 matches the gains.

Advance only if gated 6+12 strictly beats all five original-policy Dice controls on both draws. Reject spatial selection if the required matched-recall advantages disappear, shuffled gating erases the advantage, T40 recall or T44 Dice fails to improve over block 6, or route preference declines. Reject block 12 specificity separately if gated 6+9 matches or exceeds gated 6+12 under either cutoff policy. Report structural costs even if Dice advances.

Local contrast may favor texture unrelated to painted membrane. Whole-field Dice charges all predicted area, although unmarked anatomy remains unknown. Training-recall matching cannot guarantee equal validation recall. The two draws reuse images and cannot establish new-image generalization.
