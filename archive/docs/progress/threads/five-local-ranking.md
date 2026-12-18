# Can local ranks recover recall without losing the T40 gain?

[Research map](../research-map.md) · Supervision and example selection · [Open in the dashboard](http://127.0.0.1:8765/research?area=examples&thread=five-local-ranking)

**Discard** · Overlap Dice 48.81% → 48.55% (-0.256 pp, -0.52% relative). Precision -0.631 pp and recall -0.320 pp. Mean longest omission changed by -41.91 nm. The primary did not beat overlap-centerline-course-depth-examples-head, overlap-centerline-depth-examples-head, overlap-ordered. The recall prediction failed. Trade-offs include dice, recall, route.

## What would distinguish the explanations?

Spatial ranking will improve equal-region overlap Dice over every registered control, including the active parent, ordered ranking and removal of hard weighting. Mean recall will exceed both active and ordered controls, with recovery against the parent in at least two of T01, T28 and T32.

Preserve every training row and weight. Compare ranking within image cores against the same group sizes in sample order, the original teacher ranks and removal of hard weighting.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| original-spatial vs original-archive | Five regions · Original | 41.04% | 47.65% | +6.61 pp | +16.10% | +12.43 pp | +2.38 pp | 5/5 |
| original-spatial vs original-linear | Five regions · Original | 41.07% | 47.65% | +6.57 pp | +16.00% | +12.38 pp | +2.35 pp | 5/5 |
| original-spatial vs original-head | Five regions · Original | 44.10% | 47.65% | +3.55 pp | +8.05% | +5.46 pp | +3.45 pp | 4/5 |
| original-spatial vs original-centerline | Five regions · Original | 44.98% | 47.65% | +2.67 pp | +5.92% | +4.98 pp | +0.95 pp | 4/5 |
| original-spatial vs original-course-depth-examples-head | Five regions · Original | 47.55% | 47.65% | +0.094 pp | +0.20% | -0.18 pp | -0.032 pp | 3/5 |
| original-spatial vs original-centerline-depth-examples-head | Five regions · Original | 48.02% | 47.65% | -0.37 pp | -0.77% | -0.48 pp | -0.45 pp | 1/5 |
| original-spatial vs original-centerline-course-examples-head | Five regions · Original | 45.76% | 47.65% | +1.89 pp | +4.12% | +3.46 pp | +2.19 pp | 4/5 |
| original-spatial vs original-centerline-course-depth-head | Five regions · Original | 47.28% | 47.65% | +0.37 pp | +0.77% | +0.33 pp | -0.82 pp | 2/5 |
| original-spatial vs original-ordered | Five regions · Original | 48.21% | 47.65% | -0.56 pp | -1.17% | -0.64 pp | -0.55 pp | 0/5 |
| original-spatial vs original-centerline-course-depth-examples-head | Five regions · Original | 48.12% | 47.65% | -0.47 pp | -0.97% | -0.75 pp | -0.40 pp | 2/5 |
| overlap-spatial vs overlap-archive | Five regions · Overlap | 43.59% | 48.55% | +4.97 pp | +11.39% | +9.33 pp | +2.17 pp | 4/5 |
| overlap-spatial vs overlap-linear | Five regions · Overlap | 43.60% | 48.55% | +4.95 pp | +11.34% | +9.27 pp | +2.20 pp | 4/5 |
| overlap-spatial vs overlap-head | Five regions · Overlap | 45.79% | 48.55% | +2.76 pp | +6.03% | +3.79 pp | +2.67 pp | 4/5 |
| overlap-spatial vs overlap-centerline | Five regions · Overlap | 46.78% | 48.55% | +1.77 pp | +3.79% | +3.39 pp | +0.62 pp | 4/5 |
| overlap-spatial vs overlap-course-depth-examples-head | Five regions · Overlap | 48.40% | 48.55% | +0.15 pp | +0.32% | +0.15 pp | -0.15 pp | 2/5 |
| overlap-spatial vs overlap-centerline-depth-examples-head | Five regions · Overlap | 48.64% | 48.55% | -0.094 pp | -0.19% | -0.50 pp | -0.14 pp | 2/5 |
| overlap-spatial vs overlap-centerline-course-examples-head | Five regions · Overlap | 47.39% | 48.55% | +1.16 pp | +2.45% | +2.22 pp | +1.27 pp | 3/5 |
| overlap-spatial vs overlap-centerline-course-depth-head | Five regions · Overlap | 48.08% | 48.55% | +0.48 pp | +0.99% | +0.84 pp | -1.30 pp | 3/5 |
| overlap-spatial vs overlap-ordered | Five regions · Overlap | 48.76% | 48.55% | -0.21 pp | -0.43% | -0.49 pp | -0.54 pp | 2/5 |
| overlap-spatial vs overlap-centerline-course-depth-examples-head | Five regions · Overlap | 48.81% | 48.55% | -0.26 pp | -0.52% | -0.63 pp | -0.32 pp | 2/5 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| original-spatial vs original-archive | Five regions · Original | +12.91 pp | +13.78 pp | -0.37 pp | +1.80 pp |
| original-spatial vs original-linear | Five regions · Original | +12.88 pp | +13.79 pp | -0.44 pp | -1.06 pp |
| original-spatial vs original-head | Five regions · Original | +8.14 pp | +10.86 pp | -1.19 pp | -11.08 pp |
| original-spatial vs original-centerline | Five regions · Original | +5.91 pp | +8.46 pp | -4.29 pp | -0.22 pp |
| original-spatial vs original-course-depth-examples-head | Five regions · Original | +0.82 pp | -0.62 pp | +0.57 pp | +8.47 pp |
| original-spatial vs original-centerline-depth-examples-head | Five regions · Original | -0.27 pp | +0.17 pp | +0.48 pp | -5.00 pp |
| original-spatial vs original-centerline-course-examples-head | Five regions · Original | +4.83 pp | +7.18 pp | -3.39 pp | -6.06 pp |
| original-spatial vs original-centerline-course-depth-head | Five regions · Original | +0.11 pp | +1.18 pp | -0.50 pp | -2.90 pp |
| original-spatial vs original-ordered | Five regions · Original | -0.64 pp | -0.17 pp | +0.21 pp | +5.71 pp |
| original-spatial vs original-centerline-course-depth-examples-head | Five regions · Original | -0.61 pp | -0.25 pp | +0.21 pp | +5.99 pp |
| overlap-spatial vs overlap-archive | Five regions · Overlap | +10.36 pp | +7.30 pp | -0.27 pp | +4.05 pp |
| overlap-spatial vs overlap-linear | Five regions · Overlap | +10.24 pp | +7.35 pp | -0.27 pp | +1.55 pp |
| overlap-spatial vs overlap-head | Five regions · Overlap | +6.82 pp | +5.84 pp | -1.71 pp | -12.86 pp |
| overlap-spatial vs overlap-centerline | Five regions · Overlap | +4.83 pp | +4.63 pp | -2.93 pp | -10.63 pp |
| overlap-spatial vs overlap-course-depth-examples-head | Five regions · Overlap | +0.90 pp | -0.61 pp | +1.59 pp | +4.67 pp |
| overlap-spatial vs overlap-centerline-depth-examples-head | Five regions · Overlap | -0.42 pp | -0.48 pp | -0.75 pp | +1.81 pp |
| overlap-spatial vs overlap-centerline-course-examples-head | Five regions · Overlap | +3.69 pp | +4.04 pp | -3.50 pp | +0.079 pp |
| overlap-spatial vs overlap-centerline-course-depth-head | Five regions · Overlap | -0.16 pp | -0.20 pp | -1.79 pp | +4.48 pp |
| overlap-spatial vs overlap-ordered | Five regions · Overlap | -0.41 pp | -0.95 pp | -0.91 pp | -1.52 pp |
| overlap-spatial vs overlap-centerline-course-depth-examples-head | Five regions · Overlap | -0.41 pp | -0.96 pp | -0.61 pp | -9.66 pp |

[Trial protocol](../experiments/five-local-ranking/protocol.md) · [Matched inputs](../experiments/five-local-ranking/registration.json) · [Measurements](../experiments/five-local-ranking/results.json)

## Observed outcomes

Changes use the active joint classifier as control. Matched recall uses a second training-only cutoff. Negative gap changes indicate shorter omissions. Fields are reused.

| Grid | Region | Field | Dice Δ | Precision Δ | Recall Δ | Matched recall Δ | Gap Δ nm |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Original | T01 | T05 | +0.304 pp | +0.161 pp | +0.850 pp | +1.137 pp | -47.28 |
| Original | T01 | T11 | -0.096 pp | +0.125 pp | -0.628 pp | -0.293 pp | -31.21 |
| Original | T01 | T17 | +0.115 pp | +0.039 pp | +0.357 pp | +0.783 pp | -3.05 |
| Original | T24 | T26 | -0.536 pp | -0.829 pp | -0.289 pp | -0.262 pp | -32.92 |
| Original | T28 | T28 | +0.181 pp | -1.142 pp | +0.778 pp | +1.084 pp | -8.62 |
| Original | T32 | T38 | -0.605 pp | -0.297 pp | -2.287 pp | -1.360 pp | +9.84 |
| Original | T32 | T39 | -0.317 pp | -0.226 pp | -0.526 pp | +0.450 pp | -20.65 |
| Original | T40 | T44 | -0.684 pp | -0.695 pp | -0.626 pp | +0.096 pp | +10.61 |
| Original | T40 | T46 | -2.588 pp | -2.593 pp | -1.880 pp | -1.291 pp | +7.20 |
| Overlap | T01 | T05 | +0.322 pp | +0.308 pp | +0.094 pp | +0.834 pp | -2.72 |
| Overlap | T01 | T11 | -0.165 pp | +0.328 pp | -1.255 pp | -0.332 pp | -45.81 |
| Overlap | T01 | T17 | +0.298 pp | +0.311 pp | +0.126 pp | +1.139 pp | -3.94 |
| Overlap | T24 | T26 | -0.389 pp | -0.532 pp | -0.270 pp | -0.162 pp | +2.02 |
| Overlap | T28 | T28 | +0.550 pp | -1.649 pp | +1.535 pp | +0.999 pp | -169.13 |
| Overlap | T32 | T38 | -0.211 pp | -0.008 pp | -1.674 pp | -0.812 pp | -45.21 |
| Overlap | T32 | T39 | -0.488 pp | -0.152 pp | -1.550 pp | -0.449 pp | +6.87 |
| Overlap | T40 | T44 | -0.521 pp | -0.750 pp | -0.397 pp | -0.013 pp | -19.07 |
| Overlap | T40 | T46 | -1.960 pp | -1.674 pp | -1.419 pp | -1.132 pp | +7.45 |

[Source records](../../../artifacts/reports/five-local-ranking/results.json)

## Next decision

The required reduction is impossible in T01, T24, T28, T32, T40. Close · Record the five-fold infeasibility result in the sampling thread, retain the incumbent and signed mask decision, and withhold all 105 proposed fits. Stop under the original design and thresholds.

[Screened literature and proposals](../literature/examples/README.md) · [Screening decisions](../literature/examples/screening.json)

**Withheld** · [Does spatial dispersion preserve precision when negative difficulty is held fixed? Reassign existing weights within narrow training-only teacher-logit strata, compare spatial allocation with repeated randomized partitions preserving group sizes, and require verified dispersion, matched difficulty and T40 protection before interpreting recovery.](../literature/agenda.md#after-five-local-ranking)

Record the five-fold infeasibility result in the sampling thread, retain the incumbent and signed mask decision, and withhold all 105 proposed fits. Stop under the original design and thresholds.

## Worklog

### Can local ranks recover recall without losing the T40 gain?

2026-12-17 · 17:46 UTC · Evidence review · [Full entry](../cycles/journal.md#five-local-ranking-screening)

The active model reached 48.81% Dice on nine reused drawings in five regions. Precision was 54.61% and recall 53.23%.

### Review the sampling comparison

2026-12-17 · 17:46 UTC · Investigator · [Full entry](../cycles/journal.md#five-local-ranking-admit)

The matched examples contrasts satisfy admission. Hard weighting gains 0.731 pp Dice with centerline supervision and 0.312 pp without it, while recall falls in T01, T28 and T32 under both objectives. The registered spatial and ordered assignments use the available rows, preserve weight distributions and marked supervision, and isolate the assignment change at ten paired fits across five folds. All five training checks show substantially lower real-core concentration under spatial ranking than under either comparator. The ordered control makes this an informative test of whether spatial grouping adds value beyond regrouping alone. The bounded cost is justified for this exploratory question.

### Local teacher ranks · 10 fits

2026-12-17 · 17:46 UTC · Registration · [Full entry](../cycles/journal.md#five-local-ranking-registered)

Locked primary spatial. Newly scored arms include spatial, ordered.

### Can local ranks recover recall without losing the T40 gain?

2026-12-17 · 18:21 UTC · Measured result · [Full entry](../cycles/journal.md#five-local-ranking-measured)

The primary did not beat overlap-centerline-course-depth-examples-head, overlap-centerline-depth-examples-head, overlap-ordered. The recall prediction failed. Trade-offs include dice, recall, route.

### Review the sampling result

2026-12-17 · 18:22 UTC · Interpretation · [Full entry](../cycles/journal.md#five-local-ranking-interpret)

Retain the incumbent and the signed mask decision. On nine reused drawings, spatial sampling failed both forecast predictions. Overlap Dice, precision and recall were 0.48551, 0.53976 and 0.52907. Candidate-minus-control differences in that order were −0.00256, −0.00631 and −0.00320 against the incumbent, and +0.04966, +0.09334 and +0.02166 against the archive. The ordered regrouping control also beat spatial sampling on all three measures (−0.00211, −0.00486, −0.00541). Removing course supervision likewise beat spatial sampling on Dice by 0.00094. Only two of five regions gained Dice, and every leave-one-region-out mean remained negative.

### Follow the sampling evidence

2026-12-17 · 18:22 UTC · Valency review · [Full entry](../cycles/journal.md#five-local-ranking-followup)

Retain the incumbent and signed mask decision. Test whether spatial dispersion improves drawn-overlap Dice without sacrificing precision when teacher-estimated negative difficulty is matched. The previous allocation substantially lowered weighted teacher logits, leaving this mechanism unresolved. Error-guided segmentation and pathology mining reports support taking difficulty seriously. None establishes a benefit from dispersion at fixed difficulty.

### Do separate depth projections and local ranks reinforce each other?

2026-12-17 · 18:24 UTC · Evidence review · [Full entry](../cycles/journal.md#five-split-ranking-screening)

Representation changed Dice by +2.966 pp. The required comparisons failed against overlap-late.

### Eligible for a feasibility check · Can local ranks recover recall without losing the T40 gain?

2026-12-17 · 18:29 UTC · Source decision · [Full entry](../cycles/journal.md#five-local-ranking-inputs)

The investigation requires recoverable training-only logits and existing pixel weights with sufficient spatial variation to satisfy every fold’s admission thresholds. Redistribution and randomized controls use observed data without fabricating examples. Fresh adjudicated regions are needed only for later independent efficacy and true negative claims, so they are not experimental dependencies.

### Can weights be spread within narrow teacher-score intervals enough to justify the proposed training contrast?

2026-12-17 · 18:39 UTC · Registration · [Full entry](../cycles/journal.md#matched-dispersion-bound-registration)

Mean training logits changed by -2.026 to -1.599 across the folds.

### Training weight feasibility

2026-12-17 · 18:47 UTC · Measured result · [Full entry](../cycles/journal.md#matched-dispersion-bound-result)

The required reduction is impossible in T01, T24, T28, T32, T40.

### Training weight feasibility · close

2026-12-17 · 18:49 UTC · Reassessment · [Full entry](../cycles/journal.md#matched-dispersion-bound-assessment)

Close the exact proposal as infeasible on acquired data. The concentration reduction cannot exceed 2.06% in T01, 2.64% in T24, 2.44% in T28, 2.51% in T32 or 2.50% in T40. Every fold independently rules out the required 50%. The frozen release checks establish the training routing, original weights, teacher states and hashes, sampled coordinates, labels, scores and prior assignments underlying the bound.

## Related questions

- [Can centerline supervision improve the joint classifier?](centerline-joint-t28-0.md)
- [Do separate depth projections and local ranks reinforce each other?](five-split-ranking.md)
- [Can weights be spread within narrow teacher-score intervals enough to justify the proposed training contrast?](matched-dispersion-bound.md)
