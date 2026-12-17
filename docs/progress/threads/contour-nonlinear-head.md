# Boundary calibration · offset 0

[Research map](../research-map.md) · Classifier and optimization · [Open in the dashboard](http://127.0.0.1:8765/research?area=classifier&thread=contour-nonlinear-head)

**Discard** · 40.48% Dice, -0.001 pp versus original-tanh (-0.00% relative). Precision +0.012 pp, recall -0.006 pp. 0 of 4 regions improved. Failed the registered mechanism test. Worse on F, P, Q10, Err.

## What would distinguish the explanations?

Boundary-localized calibration will recover missed membrane pixels more selectively than global calibration, improving tanh region 4 Dice and narrowing its recall deficit while retaining a positive equal-region Dice advantage over equally calibrated identity.

Compare both heads under original thresholds, the proposed global recall-targeted calibration and the two-threshold rule. Use identical folds, recall targets, search grids, scoring masks and selection criteria. Include a spatially shuffled neighborhood mask matched in area to test whether boundary localization matters. Freeze features, weights and training pixels.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| contour-tanh vs original-identity | T28 excluded · training offset 0 | 39.99% | 40.48% | +0.49 pp | +1.22% | +3.41 pp | -1.04 pp | 3/4 |
| contour-tanh vs global-identity | T28 excluded · training offset 0 | 39.99% | 40.48% | +0.49 pp | +1.22% | +3.41 pp | -1.04 pp | 3/4 |
| contour-tanh vs global-tanh | T28 excluded · training offset 0 | 40.48% | 40.48% | -0.001 pp | -0.002% | +0.012 pp | -0.006 pp | 0/4 |
| contour-tanh vs contour-identity | T28 excluded · training offset 0 | 40.00% | 40.48% | +0.48 pp | +1.19% | +3.44 pp | -1.14 pp | 3/4 |
| contour-tanh vs shuffled-identity | T28 excluded · training offset 0 | 40.00% | 40.48% | +0.48 pp | +1.21% | +3.43 pp | -1.09 pp | 3/4 |
| contour-tanh vs shuffled-tanh | T28 excluded · training offset 0 | 40.48% | 40.48% | -0.001 pp | -0.004% | +0.022 pp | -0.023 pp | 1/4 |
| contour-tanh vs original-tanh | T28 excluded · training offset 0 | 40.48% | 40.48% | -0.001 pp | -0.002% | +0.012 pp | -0.006 pp | 0/4 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| contour-tanh vs original-identity | T28 excluded · training offset 0 | +3.25 pp | -0.59 pp | +0.66 pp | -8.75 pp |
| contour-tanh vs global-identity | T28 excluded · training offset 0 | +3.25 pp | -0.59 pp | +0.66 pp | -8.75 pp |
| contour-tanh vs global-tanh | T28 excluded · training offset 0 | -0.45 pp | -0.26 pp | -1.47 pp | -9.38 pp |
| contour-tanh vs contour-identity | T28 excluded · training offset 0 | +3.45 pp | -0.94 pp | +0.66 pp | -4.58 pp |
| contour-tanh vs shuffled-identity | T28 excluded · training offset 0 | +3.27 pp | -0.61 pp | +0.66 pp | -11.88 pp |
| contour-tanh vs shuffled-tanh | T28 excluded · training offset 0 | -0.45 pp | -0.30 pp | -1.47 pp | -18.75 pp |
| contour-tanh vs original-tanh | T28 excluded · training offset 0 | -0.45 pp | -0.26 pp | -1.47 pp | -9.38 pp |

[Trial protocol](../experiments/contour-nonlinear-head/protocol.md) · [Matched inputs](../experiments/contour-nonlinear-head/registration.json) · [Measurements](../experiments/contour-nonlinear-head/results.json)

## Observed outcomes

Every field in T40, the region selected by the recurring-loss rule. These fields have equal weight within their region.

| Field | Decision | Dice | Precision | Recall |
| --- | --- | --- | --- | --- |
| T44 | original-identity | 45.95% | 52.33% | 40.95% |
| T44 | original-tanh | 42.27% | 56.60% | 33.73% |
| T44 | global-identity | 45.95% | 52.33% | 40.95% |
| T44 | global-tanh | 42.27% | 56.60% | 33.73% |
| T44 | contour-identity | 45.95% | 52.33% | 40.95% |
| T44 | contour-tanh | 42.27% | 56.71% | 33.70% |
| T44 | shuffled-identity | 45.97% | 52.31% | 41.00% |
| T44 | shuffled-tanh | 42.29% | 56.59% | 33.76% |
| T46 | original-identity | 42.53% | 55.63% | 34.42% |
| T46 | original-tanh | 38.48% | 64.88% | 27.35% |
| T46 | global-identity | 42.53% | 55.63% | 34.42% |
| T46 | global-tanh | 38.48% | 64.88% | 27.35% |
| T46 | contour-identity | 42.53% | 55.63% | 34.42% |
| T46 | contour-tanh | 38.47% | 64.87% | 27.34% |
| T46 | shuffled-identity | 42.55% | 55.60% | 34.46% |
| T46 | shuffled-tanh | 38.49% | 64.86% | 27.36% |

[Source records](../experiments/contour-nonlinear-head/results.json)

## Next decision

Reject spatial calibration if tanh fails to improve equal-region and region 4 Dice over globally calibrated tanh, fails to narrow the original recall deficit, ties or loses against spatially calibrated identity, or fails to outperform the shuffled-mask control on equal-region Dice. Report precision, route preference, profile error and Q10 alongside recall. Treat deterioration in structural metrics as an unresolved cost.

[Screened literature and proposals](../literature/classifier/README.md) · [Screening decisions](../literature/classifier/screening.json)

**Registered** · [Development proposal · nonlinear-head-repeat](../literature/agenda.md#method-nonlinear-head-repeat)

Both unrounded releases qualify. Mean Dice gains against parent and identity respectively were +3.200504 and +0.487904 percentage points on draw 0, and +2.320383 and +0.979217 on draw 10000. Against identity, precision increased and recall decreased on both draws. Region 4 maps to T40, the sole recurring joint Dice and recall loss. Its Dice deficits were 3.865335 and 2.850854 points, with recall deficits of 7.149723 and 4.543666 points. Both T44 (image 7) and T46 (image 8) repeatedly lost Dice, with T46 having the larger mean deficit. Report both separately. The frozen heads, existing drawings and coordinate draws support the proposed experiment without new fits. The 14-pixel predicted-contour dilation, prespecified grid, tie-breaking, identity recall target and training-only threshold selection implement the screened question exactly. The included literature motivates the test without establishing efficacy in lung TEM.

## Worklog

### Boundary calibration · both draws

2026-12-17 · 07:32 UTC · Controlled comparison · [Full entry](../cycles/journal.md#model-investigations-paired-nonlinear-head-repeat-registered)

Test a two-threshold decision rule using frozen score maps. Define candidate boundary neighborhoods from a fixed-width dilation of each head's original predicted contour, without annotations. Allow a lower threshold inside that neighborhood and a separate threshold elsewhere. With each region held out, select the threshold pair on the remaining annotated regions to maximize equal-region Dice subject to reaching the identity head's original calibration recall. Prespecify neighborhood width, threshold grid and tie-breaking. Apply the selected pair unchanged to the held-out region. Report both region 4 fields separately.

### Boundary calibration · offset 0

2026-12-17 · 13:03 UTC · Measured result · [Full entry](../cycles/journal.md#model-investigations-paired-nonlinear-head-repeat-result-contour-nonlinear-head)

40.48% Dice, -0.001 pp versus original-tanh (-0.00% relative). Precision +0.012 pp, recall -0.006 pp. 0 of 4 regions improved. Failed the registered mechanism test. Worse on F, P, Q10, Err.

## Related questions

- [Second draw · Does nonlinear feature mixing help?](nonlinear-head-repeat.md)
- [Does nonlinear feature mixing help?](nonlinear-head.md)
- [Boundary calibration · offset 10000](contour-nonlinear-head-repeat.md)
