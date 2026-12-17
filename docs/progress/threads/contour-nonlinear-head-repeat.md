# Boundary calibration · offset 10000

[Research map](../research-map.md) · Classifier and optimization · [Open in the dashboard](http://127.0.0.1:8765/research?area=classifier&thread=contour-nonlinear-head-repeat)

**Registered** · Test a two-threshold decision rule using frozen score maps. Define candidate boundary neighborhoods from a fixed-width dilation of each head's original predicted contour, without annotations. Allow a lower threshold inside that neighborhood and a separate threshold elsewhere. With each region held out, select the threshold pair on the remaining annotated regions to maximize equal-region Dice subject to reaching the identity head's original calibration recall. Prespecify neighborhood width, threshold grid and tie-breaking. Apply the selected pair unchanged to the held-out region. Report both region 4 fields separately.

## What would distinguish the explanations?

Boundary-localized calibration will recover missed membrane pixels more selectively than global calibration, improving tanh region 4 Dice and narrowing its recall deficit while retaining a positive equal-region Dice advantage over equally calibrated identity.

Compare both heads under original thresholds, the proposed global recall-targeted calibration and the two-threshold rule. Use identical folds, recall targets, search grids, scoring masks and selection criteria. Include a spatially shuffled neighborhood mask matched in area to test whether boundary localization matters. Freeze features, weights and training pixels.

[Trial protocol](../experiments/contour-nonlinear-head-repeat/protocol.md) · [Matched inputs](../experiments/contour-nonlinear-head-repeat/registration.json)

## Next decision

Reject spatial calibration if tanh fails to improve equal-region and region 4 Dice over globally calibrated tanh, fails to narrow the original recall deficit, ties or loses against spatially calibrated identity, or fails to outperform the shuffled-mask control on equal-region Dice. Report precision, route preference, profile error and Q10 alongside recall. Treat deterioration in structural metrics as an unresolved cost.

[Screened literature and proposals](../literature/classifier/README.md) · [Screening decisions](../literature/classifier/screening.json)

**Registered** · [Development proposal · nonlinear-head-repeat](../literature/agenda.md#method-nonlinear-head-repeat)

Both unrounded releases qualify. Mean Dice gains against parent and identity respectively were +3.200504 and +0.487904 percentage points on draw 0, and +2.320383 and +0.979217 on draw 10000. Against identity, precision increased and recall decreased on both draws. Region 4 maps to T40, the sole recurring joint Dice and recall loss. Its Dice deficits were 3.865335 and 2.850854 points, with recall deficits of 7.149723 and 4.543666 points. Both T44 (image 7) and T46 (image 8) repeatedly lost Dice, with T46 having the larger mean deficit. Report both separately. The frozen heads, existing drawings and coordinate draws support the proposed experiment without new fits. The 14-pixel predicted-contour dilation, prespecified grid, tie-breaking, identity recall target and training-only threshold selection implement the screened question exactly. The included literature motivates the test without establishing efficacy in lung TEM.

## Worklog

### Boundary calibration · both draws

2026-12-17 · 07:32 UTC · Controlled comparison · [Full entry](../cycles/journal.md#model-investigations-paired-nonlinear-head-repeat-registered)

Test a two-threshold decision rule using frozen score maps. Define candidate boundary neighborhoods from a fixed-width dilation of each head's original predicted contour, without annotations. Allow a lower threshold inside that neighborhood and a separate threshold elsewhere. With each region held out, select the threshold pair on the remaining annotated regions to maximize equal-region Dice subject to reaching the identity head's original calibration recall. Prespecify neighborhood width, threshold grid and tie-breaking. Apply the selected pair unchanged to the held-out region. Report both region 4 fields separately.

## Related questions

- [Second draw · Does nonlinear feature mixing help?](nonlinear-head-repeat.md)
- [Does nonlinear feature mixing help?](nonlinear-head.md)
- [Boundary calibration · offset 0](contour-nonlinear-head.md)
