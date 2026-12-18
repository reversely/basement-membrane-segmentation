# Boundary calibration · offset 10000

[Research map](../research-map.md) · Classifier and optimization · [Open in the dashboard](http://127.0.0.1:8765/research?area=classifier&thread=contour-nonlinear-head-repeat)

**Discard** · 39.36% Dice, -0.005 pp versus original-tanh (-0.01% relative). Precision +0.011 pp, recall -0.010 pp. 0 of 4 regions improved. Failed the registered mechanism test. Worse on F, P, Q10, Err.

## What would distinguish the explanations?

Boundary-localized calibration will recover missed membrane pixels more selectively than global calibration, improving tanh region 4 Dice and narrowing its recall deficit while retaining a positive equal-region Dice advantage over equally calibrated identity.

Compare both heads under original thresholds, the proposed global recall-targeted calibration and the two-threshold rule. Use identical folds, recall targets, search grids, scoring masks and selection criteria. Include a spatially shuffled neighborhood mask matched in area to test whether boundary localization matters. Freeze features, weights and training pixels.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| contour-tanh vs original-identity | T28 excluded · training offset 10000 | 38.39% | 39.36% | +0.97 pp | +2.54% | +3.11 pp | -1.04 pp | 3/4 |
| contour-tanh vs global-identity | T28 excluded · training offset 10000 | 38.39% | 39.36% | +0.97 pp | +2.54% | +3.11 pp | -1.04 pp | 3/4 |
| contour-tanh vs global-tanh | T28 excluded · training offset 10000 | 39.37% | 39.36% | -0.005 pp | -0.012% | +0.011 pp | -0.010 pp | 0/4 |
| contour-tanh vs contour-identity | T28 excluded · training offset 10000 | 38.39% | 39.36% | +0.97 pp | +2.54% | +3.11 pp | -1.04 pp | 3/4 |
| contour-tanh vs shuffled-identity | T28 excluded · training offset 10000 | 38.39% | 39.36% | +0.97 pp | +2.53% | +3.12 pp | -1.06 pp | 3/4 |
| contour-tanh vs shuffled-tanh | T28 excluded · training offset 10000 | 39.37% | 39.36% | -0.008 pp | -0.021% | +0.023 pp | -0.043 pp | 0/4 |
| contour-tanh vs original-tanh | T28 excluded · training offset 10000 | 39.37% | 39.36% | -0.005 pp | -0.012% | +0.011 pp | -0.010 pp | 0/4 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| contour-tanh vs original-identity | T28 excluded · training offset 10000 | +3.30 pp | +0.39 pp | -2.58 pp | -12.50 pp |
| contour-tanh vs global-identity | T28 excluded · training offset 10000 | +3.30 pp | +0.39 pp | -2.58 pp | -12.50 pp |
| contour-tanh vs global-tanh | T28 excluded · training offset 10000 | -0.30 pp | -0.15 pp | -1.47 pp | -6.25 pp |
| contour-tanh vs contour-identity | T28 excluded · training offset 10000 | +3.35 pp | +0.44 pp | -2.58 pp | -6.25 pp |
| contour-tanh vs shuffled-identity | T28 excluded · training offset 10000 | +3.30 pp | +0.36 pp | -2.58 pp | -8.33 pp |
| contour-tanh vs shuffled-tanh | T28 excluded · training offset 10000 | -0.32 pp | -0.18 pp | -1.47 pp | -2.92 pp |
| contour-tanh vs original-tanh | T28 excluded · training offset 10000 | -0.30 pp | -0.15 pp | -1.47 pp | -6.25 pp |

[Trial protocol](../experiments/contour-nonlinear-head-repeat/protocol.md) · [Matched inputs](../experiments/contour-nonlinear-head-repeat/registration.json) · [Measurements](../experiments/contour-nonlinear-head-repeat/results.json)

## Observed outcomes

Every field in T40, the region selected by the recurring-loss rule. These fields have equal weight within their region.

| Field | Decision | Dice | Precision | Recall |
| --- | --- | --- | --- | --- |
| T44 | original-identity | 40.12% | 51.72% | 32.77% |
| T44 | original-tanh | 38.23% | 56.72% | 28.83% |
| T44 | global-identity | 40.12% | 51.72% | 32.77% |
| T44 | global-tanh | 38.23% | 56.72% | 28.83% |
| T44 | contour-identity | 40.12% | 51.72% | 32.77% |
| T44 | contour-tanh | 38.21% | 56.83% | 28.79% |
| T44 | shuffled-identity | 40.12% | 51.72% | 32.77% |
| T44 | shuffled-tanh | 38.23% | 56.72% | 28.83% |
| T46 | original-identity | 38.53% | 54.66% | 29.75% |
| T46 | original-tanh | 34.72% | 58.96% | 24.61% |
| T46 | global-identity | 38.53% | 54.66% | 29.75% |
| T46 | global-tanh | 34.72% | 58.96% | 24.61% |
| T46 | contour-identity | 38.53% | 54.66% | 29.75% |
| T46 | contour-tanh | 34.71% | 58.95% | 24.60% |
| T46 | shuffled-identity | 38.53% | 54.66% | 29.75% |
| T46 | shuffled-tanh | 34.72% | 58.96% | 24.61% |

[Source records](../experiments/contour-nonlinear-head-repeat/results.json)

## Next decision

Stop promotion. At least one draw failed to beat every required Dice control. Defer · Freeze the existing global model. Rescore short candidate gaps using agreement between endpoint tangents and intervening image orientations. Penalize incompatible directions. This changes connectivity evidence without retraining the nonlinear head.

[Screened literature and proposals](../literature/classifier/README.md) · [Screening decisions](../literature/classifier/screening.json)

**Measured** · [Development proposal · nonlinear-head-repeat](../literature/agenda.md#method-nonlinear-head-repeat)

40.48% Dice, -0.001 pp versus original-tanh (-0.00% relative). Precision +0.012 pp, recall -0.006 pp. 0 of 4 regions improved. Failed the registered mechanism test. Worse on F, P, Q10, Err. 39.36% Dice, -0.005 pp versus original-tanh (-0.01% relative). Precision +0.011 pp, recall -0.010 pp. 0 of 4 regions improved. Failed the registered mechanism test. Worse on F, P, Q10, Err.

**Trigger absent** · [After two draws · Would explicitly preserving weak structural continuity improve profile fidelity and review yield at matched recall? The next experiment should compare continuity-aware recovery with global calibration and shuffled spatial controls, using independently adjudicated faint structures and prespecified structural outcomes. Recovery under matched conditions would support a continuity mechanism. Disappearance of the deficit under fuller annotation would favor coverage bias.](../literature/agenda.md#method-contour-nonlinear-head)

Clean images support computing directional evidence and a technical pilot. Defer the efficacy test until blinded independent experts exhaustively adjudicate presampled regions containing faint continuations, genuine separations and unmarked profiles. Reserve independent calibration and test fields, lock gap lengths and scoring rules before evaluation, and retain T46 and T44 as exploratory stress cases. Rescore the frozen baseline against both drawing sets to assess coverage bias.

## Worklog

### Boundary calibration · both draws

2026-12-17 · 07:32 UTC · Controlled comparison · [Full entry](../cycles/journal.md#model-investigations-paired-nonlinear-head-repeat-registered)

Test a two-threshold decision rule using frozen score maps. Define candidate boundary neighborhoods from a fixed-width dilation of each head's original predicted contour, without annotations. Allow a lower threshold inside that neighborhood and a separate threshold elsewhere. With each region held out, select the threshold pair on the remaining annotated regions to maximize equal-region Dice subject to reaching the identity head's original calibration recall. Prespecify neighborhood width, threshold grid and tie-breaking. Apply the selected pair unchanged to the held-out region. Report both region 4 fields separately.

### Boundary calibration · offset 10000

2026-12-17 · 13:05 UTC · Measured result · [Full entry](../cycles/journal.md#model-investigations-paired-nonlinear-head-repeat-result-contour-nonlinear-head-repeat)

39.36% Dice, -0.005 pp versus original-tanh (-0.01% relative). Precision +0.011 pp, recall -0.010 pp. 0 of 4 regions improved. Failed the registered mechanism test. Worse on F, P, Q10, Err.

### Boundary calibration · common comparison

2026-12-17 · 13:05 UTC · Decision · [Full entry](../cycles/journal.md#model-investigations-paired-nonlinear-head-repeat-decision)

Stop promotion. At least one draw failed to beat every required Dice control.

### Boundary calibration · interpret both draws

2026-12-17 · 13:06 UTC · Investigator · [Full entry](../cycles/journal.md#model-investigations-paired-nonlinear-head-repeat-interpretation)

Neither experiment advances. Against original identity, contour tanh improved mean Dice by +0.004871 and +0.009743, with higher precision and lower recall on both draws. Neither experiment achieved the required mask gain across controls. The two draws reuse the same fields and establish training sensitivity only.

### Boundary calibration · defer

2026-12-17 · 13:06 UTC · Literature review · [Full entry](../cycles/journal.md#model-investigations-paired-nonlinear-head-repeat-followup)

The next hypothesis is that local directional agreement across weak membrane gaps improves structural recovery at matched recall. Orientation correlation offers a distinct mechanism. The strongest local counterevidence is T46, where Dice fell by 0.040599 and 0.038183 despite higher precision. On repeat, faint reach improved while profile error rose 0.634452 and review hits fell 0.125. Recovering more faint pixels can therefore coincide with worse structure. Shuffled tanh also repeatedly beat contour tanh, undermining the previous localization claim.

### Common comparison · contour

2026-12-17 · 13:06 UTC · Eligibility · [Full entry](../cycles/journal.md#model-investigations-spatial-nonlinear-head-repeat-screen)

No five-region training. At least one required paired contrast was nonpositive.

## Related questions

- [Second draw · Does nonlinear feature mixing help?](nonlinear-head-repeat.md)
- [Does nonlinear feature mixing help?](nonlinear-head.md)
- [Boundary calibration · offset 0](contour-nonlinear-head.md)
