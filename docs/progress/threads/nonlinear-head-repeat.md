# Second draw · Does nonlinear feature mixing help?

[Research map](../research-map.md) · Classifier and optimization · [Open in the dashboard](http://127.0.0.1:8765/research?area=classifier&thread=nonlinear-head-repeat)

**Supported** · Tanh changed Dice by +2.320 pp against the parent (+6.26% relative) and +0.979 pp against identity. Dice increased in 3 of 4 regions versus the original classifier. Recall changed by -1.600 pp.

## What would distinguish the explanations?

Tanh will again exceed both controls in equal-region Dice. The incremental advantage over identity will be predominantly precision-driven.

Share the new training pixels across all arms. Match identity and tanh on all 393 features, width 16, initialization, batch order, AdamW updates and calibration recipe. Change only the hidden activation. Retain original W+E as the second comparator.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Identity vs parent | T28 excluded · Original grid · Draw 2 | 37.05% | 38.39% | +1.34 pp | +3.62% | +4.54 pp | -0.57 pp | 2/4 |
| Tanh vs identity | T28 excluded · Original grid · Draw 2 | 38.39% | 39.37% | +0.98 pp | +2.55% | +3.10 pp | -1.03 pp | 3/4 |
| Tanh vs parent | T28 excluded · Original grid · Draw 2 | 37.05% | 39.37% | +2.32 pp | +6.26% | +7.64 pp | -1.60 pp | 3/4 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| Tanh vs identity | T28 excluded · Original grid · Draw 2 | +3.60 pp | +0.54 pp | -1.11 pp | -6.25 pp |
| Tanh vs parent | T28 excluded · Original grid · Draw 2 | +6.98 pp | +1.27 pp | +0.79 pp | +13.54 pp |

[Trial protocol](../experiments/nonlinear-head-repeat/protocol.md) · [Matched inputs](../experiments/nonlinear-head-repeat/registration.json) · [Measurements](../experiments/nonlinear-head-repeat/results.json)

## Next decision

Freeze both fitted heads and compare their existing calibration with a cross-fitted, recall-targeted threshold rule. Select thresholds using calibration annotations excluding the evaluated region, targeting the identity head's original calibration recall. Evaluate equal-region Dice, precision, recall, route preference, profile error and Q10 on held-out regions. Report both region 4 fields separately. Preserve the existing annotation-aware scoring domain and leave unknown tissue unlabeled.

[Screened literature and proposals](../literature/classifier/README.md) · [Screening decisions](../literature/classifier/screening.json)

**Measured** · [Development proposal · nonlinear-head-repeat](../literature/agenda.md#method-nonlinear-head-repeat)

40.48% Dice, -0.001 pp versus original-tanh (-0.00% relative). Precision +0.012 pp, recall -0.006 pp. 0 of 4 regions improved. Failed the registered mechanism test. Worse on F, P, Q10, Err. 39.36% Dice, -0.005 pp versus original-tanh (-0.01% relative). Precision +0.011 pp, recall -0.010 pp. 0 of 4 regions improved. Failed the registered mechanism test. Worse on F, P, Q10, Err.

## Worklog

### Replicate · Does nonlinear feature mixing help?

2026-12-17 · 05:12 UTC · Investigator · [Full entry](../cycles/journal.md#model-investigations-decision-nonlinear-head)

Tanh improved equal-region Dice from 37.28% to 40.48% against W+E, a gain of 3.201 percentage points (8.59% relative). Against matched identity, the gain narrowed to 0.488 points (1.22% relative). Tanh beat both controls in three of four regions and six of eight fields. The activation-specific gain merits one independent pixel draw before combining interventions. Its mechanism is distinct from the previously tested weighting changes. Against identity, precision rose 3.398 points, route preference rose 2.126 points, recovery rose 3.700 points and profile error fell 0.0544. Costs included 1.032 points of recall, 0.329 points of faint reach and 0.296 nm greater displacement. Q10 improved only 0.00625 hits, while Q5 fell 0.03125. Region 4 reversed the Dice advantage in both fields, losing 3.865 points overall against identity despite a 6.760-point precision gain and a 7.150-point recall loss. This is a precision-led trade-off. Unmarked tissue remains of unknown status.

### Result · Second draw · Does nonlinear feature mixing help?

2026-12-17 · 06:17 UTC · Measured result · [Full entry](../cycles/journal.md#model-investigations-result-nonlinear-head-repeat)

Tanh changed Dice by +2.320 pp against the parent (+6.26% relative) and +0.979 pp against identity. Dice increased in 3 of 4 regions versus the original classifier. Recall changed by -1.600 pp.

### Research · Second draw · Does nonlinear feature mixing help?

2026-12-17 · 06:17 UTC · Investigator · [Full entry](../cycles/journal.md#model-investigations-decision-nonlinear-head-repeat)

The nonlinear Dice advantage replicated on a new training-pixel draw from the same images. Equal-region Dice reached 39.366%, gaining 2.320 percentage points over W+E (6.26% relative) and 0.979 points over matched identity (2.55% relative). Tanh beat both controls in three of four regions and five of eight fields. Against identity, precision rose 3.101 points, recovery rose 3.596 points and faint reach rose 0.539 points. However, recall fell 1.030 points, route preference fell 1.113 points, profile error increased 0.307 and Q10 fell 0.0625 hits. Both region 4 fields reversed again, with regional Dice down 2.851 points despite precision rising 4.651 points. Field 5 also reversed, while field 6 gained 6.457 Dice points against identity. The replicated precision-led trade-off warrants a focused Valency review of decision-threshold calibration for heterogeneous membrane confidence. Unmarked tissue remains of unknown status.

### Research · Second draw · Does nonlinear feature mixing help?

2026-12-17 · 06:18 UTC · Valency review · [Full entry](../cycles/journal.md#model-investigations-review-nonlinear-head-repeat)

The replicated tanh advantage is precision-led, with reduced recall and recurrent region 4 losses. The relevant literature motivates spatially selective calibration and cross-validation. A single recall-targeted threshold could conceal differences between ambiguous membrane neighborhoods and confident predictions.

### Two training draws · nonlinear-head-repeat

2026-12-17 · 07:31 UTC · Eligibility · [Full entry](../cycles/journal.md#model-investigations-paired-nonlinear-head-repeat-screen)

Both draws improved mean Dice and reproduced the same regional loss.

### Proposal fit · execute · nonlinear-head-repeat

2026-12-17 · 07:32 UTC · Investigator · [Full entry](../cycles/journal.md#model-investigations-paired-nonlinear-head-repeat-assigned)

Both unrounded releases qualify. Mean Dice gains against parent and identity respectively were +3.200504 and +0.487904 percentage points on draw 0, and +2.320383 and +0.979217 on draw 10000. Against identity, precision increased and recall decreased on both draws. Region 4 maps to T40, the sole recurring joint Dice and recall loss. Its Dice deficits were 3.865335 and 2.850854 points, with recall deficits of 7.149723 and 4.543666 points. Both T44 (image 7) and T46 (image 8) repeatedly lost Dice, with T46 having the larger mean deficit. Report both separately. The frozen heads, existing drawings and coordinate draws support the proposed experiment without new fits. The 14-pixel predicted-contour dilation, prespecified grid, tie-breaking, identity recall target and training-only threshold selection implement the screened question exactly. The included literature motivates the test without establishing efficacy in lung TEM.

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

## Related questions

- [Does nonlinear feature mixing help?](nonlinear-head.md)
- [Controlled combinations](interactions.md)
- [Boundary calibration · offset 0](contour-nonlinear-head.md)
- [Boundary calibration · offset 10000](contour-nonlinear-head-repeat.md)
