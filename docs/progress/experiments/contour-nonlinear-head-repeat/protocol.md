# Contour · nonlinear-head-repeat

[Source scores](../nonlinear-head-repeat/results.json) · [Screened proposal](../../cycles/model-investigations/reviews/nonlinear-head-repeat.json) · [Investigator](../../cycles/model-investigations/refinements/nonlinear-head-repeat/assignment.json) · [Decision rules](../../cycles/model-investigations/refinements.md)

## Recurring loss

Both unrounded releases qualify. Mean Dice gains against parent and identity respectively were +3.200504 and +0.487904 percentage points on draw 0, and +2.320383 and +0.979217 on draw 10000. Against identity, precision increased and recall decreased on both draws. Region 4 maps to T40, the sole recurring joint Dice and recall loss. Its Dice deficits were 3.865335 and 2.850854 points, with recall deficits of 7.149723 and 4.543666 points. Both T44 (image 7) and T46 (image 8) repeatedly lost Dice, with T46 having the larger mean deficit. Report both separately. The frozen heads, existing drawings and coordinate draws support the proposed experiment without new fits. The 14-pixel predicted-contour dilation, prespecified grid, tie-breaking, identity recall target and training-only threshold selection implement the screened question exactly. The included literature motivates the test without establishing efficacy in lung TEM.

Target T40. Report every field in this region. Recurrent field losses in order of mean Dice deficit · T46, T44. Exclude T28 throughout. Retain training offset 10000.

## Test

Test a two-threshold decision rule using frozen score maps. Define candidate boundary neighborhoods from a fixed-width dilation of each head's original predicted contour, without annotations. Allow a lower threshold inside that neighborhood and a separate threshold elsewhere. With each region held out, select the threshold pair on the remaining annotated regions to maximize equal-region Dice subject to reaching the identity head's original calibration recall. Prespecify neighborhood width, threshold grid and tie-breaking. Apply the selected pair unchanged to the held-out region. Report both region 4 fields separately.

Boundary-localized calibration will recover missed membrane pixels more selectively than global calibration, improving tanh region 4 Dice and narrowing its recall deficit while retaining a positive equal-region Dice advantage over equally calibrated identity.

## Matched controls

Compare both heads under original thresholds, the proposed global recall-targeted calibration and the two-threshold rule. Use identical folds, recall targets, search grids, scoring masks and selection criteria. Include a spatially shuffled neighborhood mask matched in area to test whether boundary localization matters. Freeze features, weights and training pixels.

Preserve all eight arms across the same four folds, excluding T28. The area-matched within-field shuffled contour is critical for isolating localization from threshold flexibility. Global tanh controls for recall targeting, and contour identity controls for head-specific benefit. Retain whole-field scoring and equal-region weighting.

Advance only if contour-tanh beats each of original-tanh, global-tanh, shuffled-tanh, contour-identity on mean regional Dice on both draws. Reserve 0 new fits for this draw.

## Rejection and uncertainty

Reject spatial calibration if tanh fails to improve equal-region and region 4 Dice over globally calibrated tanh, fails to narrow the original recall deficit, ties or loses against spatially calibrated identity, or fails to outperform the shuffled-mask control on equal-region Dice. Report precision, route preference, profile error and Q10 alongside recall. Treat deterioration in structural metrics as an unresolved cost.

Reject localization if contour tanh fails to improve both mean and T40 Dice over global tanh, fails to narrow the original T40 recall deficit against correspondingly calibrated identity, or ties or loses to contour identity or shuffled tanh on mean Dice. Advancement separately requires strictly higher mean Dice than original tanh and all three other required controls on both draws.

Sparse positive drawings leave anatomy outside them unknown while every predicted pixel consumes Dice area. A gain could reflect annotation coverage or operating-point changes without better anatomical recovery. Both draws reuse the same images and establish only training sensitivity. Report precision, recall, route preference, faint reach, profile error and Q10, retaining structural deterioration as unresolved.
