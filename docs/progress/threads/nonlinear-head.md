# Does nonlinear feature mixing help?

[Research map](../research-map.md) · Classifier and optimization · [Open in the dashboard](http://127.0.0.1:8765/research?area=classifier&thread=nonlinear-head)

**Supported** · Tanh changed Dice by +3.201 pp against the parent (+8.59% relative) and +0.488 pp against identity. Dice increased in 3 of 4 regions versus the original classifier. Recall changed by +0.505 pp.

## What would distinguish the explanations?

A nonlinear classifier improves whole-field Dice over both the original logistic model and the same shallow network with identity activation.

Reuse the features and samples. Match the two networks on initialization, width, minibatch order, optimizer, epochs and threshold procedure.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Identity vs parent | T28 excluded · Original grid | 37.28% | 39.99% | +2.71 pp | +7.28% | +4.10 pp | +1.54 pp | 4/4 |
| Tanh vs identity | T28 excluded · Original grid | 39.99% | 40.48% | +0.49 pp | +1.22% | +3.40 pp | -1.03 pp | 3/4 |
| Tanh vs parent | T28 excluded · Original grid | 37.28% | 40.48% | +3.20 pp | +8.59% | +7.50 pp | +0.51 pp | 3/4 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| Tanh vs identity | T28 excluded · Original grid | +3.70 pp | -0.33 pp | +2.13 pp | +0.63 pp |
| Tanh vs parent | T28 excluded · Original grid | +7.25 pp | +2.82 pp | +1.52 pp | +0.00 pp |

[Trial protocol](../experiments/nonlinear-head/protocol.md) · [Matched inputs](../experiments/nonlinear-head/registration.json) · [Measurements](../experiments/nonlinear-head/results.json)

## Next decision

Repeat W+E, identity and tanh on one independent training-pixel draw from the same eight images. Keep evaluation and equal-region aggregation fixed. Report paired Dice, precision, recall, anatomical endpoints and retrieval, with field-level reversals explicitly retained. Assess the replication separately before combining draws or interventions.

[Screened literature and proposals](../literature/classifier/README.md) · [Screening decisions](../literature/classifier/screening.json)

**Measured** · [Can a shallow nonlinear classifier recover more membrane from the same features?](../literature/agenda.md#nonlinear-head)

Tanh changed Dice by +3.201 pp against the parent (+8.59% relative) and +0.488 pp against identity. Dice increased in 3 of 4 regions versus the original classifier. Recall changed by +0.505 pp.

## Worklog

### Register three direct tests of the model

2026-12-17 · 00:00 ET · Design · [Full entry](../research-journal.md#2026-12-17--0000-et--register-three-direct-tests-of-the-model)

Three area workers screened Valency records for separate questions. All three comparisons use the same original W+E heads on the original grid, the same training pixels and four validation regions, excluding T28. Each reserves eight new fits. The fixed five-region overlap score would be an unmatched comparator here.

### Result · Does nonlinear feature mixing help?

2026-12-17 · 05:10 UTC · Measured result · [Full entry](../cycles/journal.md#model-investigations-result-nonlinear-head)

Tanh changed Dice by +3.201 pp against the parent (+8.59% relative) and +0.488 pp against identity. Dice increased in 3 of 4 regions versus the original classifier. Recall changed by +0.505 pp.

### Replicate · Does nonlinear feature mixing help?

2026-12-17 · 05:12 UTC · Investigator · [Full entry](../cycles/journal.md#model-investigations-decision-nonlinear-head)

Tanh improved equal-region Dice from 37.28% to 40.48% against W+E, a gain of 3.201 percentage points (8.59% relative). Against matched identity, the gain narrowed to 0.488 points (1.22% relative). Tanh beat both controls in three of four regions and six of eight fields. The activation-specific gain merits one independent pixel draw before combining interventions. Its mechanism is distinct from the previously tested weighting changes. Against identity, precision rose 3.398 points, route preference rose 2.126 points, recovery rose 3.700 points and profile error fell 0.0544. Costs included 1.032 points of recall, 0.329 points of faint reach and 0.296 nm greater displacement. Q10 improved only 0.00625 hits, while Q5 fell 0.03125. Region 4 reversed the Dice advantage in both fields, losing 3.865 points overall against identity despite a 6.760-point precision gain and a 7.150-point recall loss. This is a precision-led trade-off. Unmarked tissue remains of unknown status.

### Test all regions · Does nonlinear feature mixing help?

2026-12-17 · 05:20 UTC · Five-region assignment · [Full entry](../cycles/journal.md#model-investigations-assignment-nonlinear-head)

Tanh raised equal-region Dice from 37.28% to 40.48% against W+E (+3.201 percentage points, 8.59% relative), but only from 39.99% against identity (+0.488 points, 1.22% relative). It beat both comparators in three of four regions and six of eight fields. Against identity, precision gained 3.398 points while recall lost 1.032 points. Both region 4 fields reversed the Dice benefit. Image 8 fell from 42.53% to 38.48% against identity, with recall falling from 34.42% to 27.35%. This supports evaluating a precision-led trade-off. Unmarked tissue remains of unknown status.

### Identify interactions · joint-t28-0

2026-12-17 · 05:38 UTC · Interaction design · [Full entry](../cycles/journal.md#plan-joint-t28-0)

Skeleton-location weighting and intermediate features are promising complements. Weighting primarily improves recall (+0.00719), while intermediate features primarily improve precision (+0.09691). In the region where intermediate features lose the most recall (−0.17222), weighting independently recovers recall (+0.01218). Their combination could preserve spatial coverage while improving discrimination.

### Result · Five regions · Does nonlinear feature mixing help?

2026-12-17 · 05:48 UTC · Measured result · [Full entry](../cycles/journal.md#model-investigations-result-five-nonlinear-head)

45.79% Dice across all five studied regions. +2.205 pp against archived overlap (+5.06% relative). Precision +5.543 pp, recall -0.505 pp. Dice increased in 4 of five regions.

### Interpret · Five regions · Does nonlinear feature mixing help?

2026-12-17 · 05:48 UTC · Five-region interpretation · [Full entry](../cycles/journal.md#model-investigations-report-five-nonlinear-head)

Across five equally weighted regions, overlap-tanh improved Dice from 0.43586 to 0.45791 (+0.02205), winning four regions. Precision rose 0.05543 and recall fell 0.00505. Route preference P rose 0.01441 and faint reach F rose 0.01462. Against the linear refit, Dice improved 0.02187. Against matched identity, the gain narrowed to 0.00578, with precision +0.03544, recall −0.01267, P +0.01625 and F +0.00205. Omission length increased in six of nine fields, averaging approximately +17.1 nm with equal region weights.

### Result · Second draw · Does nonlinear feature mixing help?

2026-12-17 · 06:17 UTC · Measured result · [Full entry](../cycles/journal.md#model-investigations-result-nonlinear-head-repeat)

Tanh changed Dice by +2.320 pp against the parent (+6.26% relative) and +0.979 pp against identity. Dice increased in 3 of 4 regions versus the original classifier. Recall changed by -1.600 pp.

### Two training draws · nonlinear-head-repeat

2026-12-17 · 07:31 UTC · Eligibility · [Full entry](../cycles/journal.md#model-investigations-paired-nonlinear-head-repeat-screen)

Both draws improved mean Dice and reproduced the same regional loss.

### Proposal fit · execute · nonlinear-head-repeat

2026-12-17 · 07:32 UTC · Investigator · [Full entry](../cycles/journal.md#model-investigations-paired-nonlinear-head-repeat-assigned)

Both unrounded releases qualify. Mean Dice gains against parent and identity respectively were +3.200504 and +0.487904 percentage points on draw 0, and +2.320383 and +0.979217 on draw 10000. Against identity, precision increased and recall decreased on both draws. Region 4 maps to T40, the sole recurring joint Dice and recall loss. Its Dice deficits were 3.865335 and 2.850854 points, with recall deficits of 7.149723 and 4.543666 points. Both T44 (image 7) and T46 (image 8) repeatedly lost Dice, with T46 having the larger mean deficit. Report both separately. The frozen heads, existing drawings and coordinate draws support the proposed experiment without new fits. The 14-pixel predicted-contour dilation, prespecified grid, tie-breaking, identity recall target and training-only threshold selection implement the screened question exactly. The included literature motivates the test without establishing efficacy in lung TEM.

### Boundary calibration · both draws

2026-12-17 · 07:32 UTC · Controlled comparison · [Full entry](../cycles/journal.md#model-investigations-paired-nonlinear-head-repeat-registered)

Test a two-threshold decision rule using frozen score maps. Define candidate boundary neighborhoods from a fixed-width dilation of each head's original predicted contour, without annotations. Allow a lower threshold inside that neighborhood and a separate threshold elsewhere. With each region held out, select the threshold pair on the remaining annotated regions to maximize equal-region Dice subject to reaching the identity head's original calibration recall. Prespecify neighborhood width, threshold grid and tie-breaking. Apply the selected pair unchanged to the held-out region. Report both region 4 fields separately.

### Boundary calibration · offset 0

2026-12-17 · 13:03 UTC · Measured result · [Full entry](../cycles/journal.md#model-investigations-paired-nonlinear-head-repeat-result-contour-nonlinear-head)

40.48% Dice, -0.001 pp versus original-tanh (-0.00% relative). Precision +0.012 pp, recall -0.006 pp. 0 of 4 regions improved. Failed the registered mechanism test. Worse on F, P, Q10, Err.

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

- [Which transformer block follows the drawing?](encoder-depth.md)
- [Learning from difficult unmarked tissue](example-selection.md)
- [Frozen features and local context](encoder.md)
- [Controlled combinations](interactions.md)
- [Five regions · Does nonlinear feature mixing help?](five-nonlinear-head.md)
- [Second draw · Does nonlinear feature mixing help?](nonlinear-head-repeat.md)
- [Which changes work together? · T28 excluded](joint-t28-0.md)
- [Boundary calibration · offset 0](contour-nonlinear-head.md)
- [Boundary calibration · offset 10000](contour-nonlinear-head-repeat.md)
