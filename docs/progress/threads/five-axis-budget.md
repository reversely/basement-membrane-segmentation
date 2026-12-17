# At identical areas, does averaging orientations recover more marked course than either view?

[Research map](../research-map.md) · Encoder and learned features · [Open in the dashboard](http://127.0.0.1:8765/research?area=representation&thread=five-axis-budget)

**Discard** · 0 of 6 grid and area combinations passed all criteria.

## What would distinguish the explanations?

At 80%, 100% and 120% of acquired area on each grid, the mean will improve marked recall and reduce the field mean of per-chain longest missed lengths against both individual orientations jointly in at least four of five regions. Both improvements will survive every single-region exclusion under equal regional weighting.

Use the acquired view and inverse-mapped transpose separately on both grids.

## Why this comparison was opened

- Original · Separate cutoffs give +1.510 pp Dice. Sharing the cutoff gives -0.367 pp.
- Overlap · Separate cutoffs give +0.274 pp Dice. Sharing the cutoff gives -0.910 pp.
- Select 80%, 100% and 120% of each acquired mask area. Keep every tie in coordinate order and repeat all regional exclusions.

[Evidence and literature](../maps/orientation-result.md) · [Study protocol](../cycles/axis-budget/protocol.md)

[Trial protocol](../experiments/five-axis-budget/protocol.md) · [Matched inputs](../experiments/five-axis-budget/registration.json) · [Measurements](../experiments/five-axis-budget/results.json)

[Score-triggered screening and next intervention](../cycles/axis-budget/allocation/screening.json)

## Observed outcomes

The last two changes are the worst results when excluding each region in turn. A joint winner gains recall and shortens omissions against both single views.

| Grid | Area | Against | Recall Δ | Omission Δ (nm) | Min recall Δ | Max omission Δ (nm) | Joint winners |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Original | 0.8× | acquired | +0.823 pp | -80.53 | +0.494 pp | +0.53 | T01 |
| Original | 0.8× | transpose | +2.456 pp | +9.35 | +2.013 pp | +42.14 | T01 |
| Original | 1.0× | acquired | +1.044 pp | -28.12 | +0.775 pp | -9.59 | T01, T32 |
| Original | 1.0× | transpose | +2.494 pp | +30.46 | +2.155 pp | +58.81 | T01, T32 |
| Original | 1.2× | acquired | +1.216 pp | -1.44 | +0.957 pp | +10.05 | T01, T24 |
| Original | 1.2× | transpose | +2.473 pp | -11.69 | +2.062 pp | +13.92 | T01, T24 |
| Overlap | 0.8× | acquired | +0.265 pp | -131.65 | +0.117 pp | -103.81 | T01, T32 |
| Overlap | 0.8× | transpose | +2.487 pp | +3.45 | +2.176 pp | +36.91 | T01, T32 |
| Overlap | 1.0× | acquired | +0.385 pp | -21.98 | +0.189 pp | +0.69 | T01, T32 |
| Overlap | 1.0× | transpose | +2.498 pp | -15.18 | +2.132 pp | +13.61 | T01, T32 |
| Overlap | 1.2× | acquired | +0.619 pp | -25.93 | +0.404 pp | -20.87 | T01, T32 |
| Overlap | 1.2× | transpose | +2.630 pp | -4.11 | +2.209 pp | +30.07 | T01, T32 |

[Source records](../experiments/five-axis-budget/results.json)

## Next decision

Eligible for a feasibility check · Freeze both aligned response maps. Estimate tangent and coherence independently from clean native grayscale images using a Gaussian structure tensor with derivative scale one pixel and integration scale three pixels. Where coherence is at least 0.5, choose the orientation whose response averages higher at offsets ±2 and ±4 pixels along the tangent, excluding the center. Use its center score. Elsewhere and on ties use the arithmetic mean. Rank globally within each field with fixed tie breaking.

[Screened literature and proposals](../literature/representation/README.md) · [Screening decisions](../literature/representation/screening.json)

**Future protocol** · [Does local contour orientation predict where averaging disrupts continuity? On independent tissue, compare a prespecified orientation-selective fusion rule with averaging, both single orientations and a spatially shuffled orientation gate at identical areas. Stratify missed lengths by independently measured native image-edge direction and strength. Require blinded anatomical tracing to assess boundary accuracy separately.](../literature/agenda.md#after-five-axis-budget)

Existing clean images and incomplete drawings support this distinct exploratory test if aligned continuous orientation scores, spatial calibration, ordered drawn contours and sufficient coherent segments in at least four regions are available. Verify these before scoring and defer if absent. Freeze all choices before inspecting results. Independent tissue and blinded anatomical tracing remain necessary for confirmation, precision and deployment changes.

## Worklog

### At identical areas, does averaging orientations recover more marked course than either view?

2026-12-17 · 22:58 UTC · Evidence review · [Full entry](../cycles/journal.md#five-axis-budget-screening)

Original · Separate cutoffs give +1.510 pp Dice. Sharing the cutoff gives -0.367 pp.

### Assess At identical areas, does averaging orientations recover more marked course than either view?

2026-12-17 · 22:58 UTC · Investigator · [Full entry](../cycles/journal.md#five-axis-budget-assignment)

The controlled protocol tests a distinct question. Does averaging improve within-field ranking when predicted area is identical? Separate cutoffs yielded Dice gains of 1.510 and 0.274 percentage points on original and overlap grids, alongside precision losses of 1.284 and 0.969 points. Shared-cutoff Dice fell by 0.367 and 0.910 points. Overlap gained 45,590 marks and lost 31,837 while selecting 38,135 additional pixels. These results motivate controlling area. Regional wins were only three and two respectively, and excluding T01 reversed the overlap advantage. The released measurements provide distinct, nonexhaustive budgets for all nine fields on both grids. The controlled protocol provides frozen acquired and inverse-transpose competitors, archived maps, drawing recovery and authentication checks. Admission remains subject to those checks.

### Compare equal areas on the same two views

2026-12-17 · 22:58 UTC · Registration · [Full entry](../cycles/journal.md#five-axis-budget-registration)

At 80%, 100% and 120% of acquired area on each grid, the mean will improve marked recall and reduce the field mean of per-chain longest missed lengths against both individual orientations jointly in at least four of five regions. Both improvements will survive every single-region exclusion under equal regional weighting.

### At identical areas, does averaging orientations recover more marked course than either view?

2026-12-17 · 23:02 UTC · Measured result · [Full entry](../cycles/journal.md#five-axis-budget-result)

0 of 6 grid and area combinations passed all criteria.

### At identical areas, does averaging orientations recover more marked course than either view?

2026-12-17 · 23:02 UTC · Interpretation · [Full entry](../cycles/journal.md#five-axis-budget-interpretation)

Rejected. At equal selected area, averaging consistently improved recognition of drawn marks, but failed the forecast of distributed improvement in continuity. At 80%, 100% and 120% of acquired area, respectively, candidate-minus-control effects were as follows. Recall differences are percentage points and omission differences are nanometres.

Original grid versus acquired: recall +0.823, +1.044, +1.216 and omission −80.53, −28.12, −1.44. Versus transpose: recall +2.456, +2.494, +2.473 and omission +9.35, +30.46, −11.69.

Overlap grid versus acquired: recall +0.265, +0.385, +0.619 and omission −131.65, −21.98, −25.93. Versus transpose: recall +2.487, +2.498, +2.630 and omission +3.45, −15.18, −4.11.

### Compare equal areas on the same two views · propose

2026-12-17 · 23:07 UTC · Literature review · [Full entry](../cycles/journal.md#five-axis-budget-followup)

Geometric merging can improve microscopy segmentation (32193485). Two boundary studies support treating gaps and topology as separate outcomes (2002.01036v1, 2404.18539v2). None establishes that local image direction identifies the better orientation response. The next hypothesis is that orientation-specific responses supported by neighboring evidence along the native image tangent can recover drawn contour gaps at fixed area.

### Eligible for a feasibility check · At identical areas, does averaging orientations recover more marked course than either view?

2026-12-17 · 23:08 UTC · Source decision · [Full entry](../cycles/journal.md#five-axis-budget-inputs)

The exploratory test requires existing aligned orientation scores and sufficient coherent segments derived from the supplied observations. Circular shifts rearrange an existing choice map and introduce no fabricated anatomy. Independent tissue and blinded tracing are reserved for subsequent confirmation and are not inputs to this test.

## Related questions

- [Does a transposed view add recognition beyond either orientation alone?](five-axis-exchange.md)
