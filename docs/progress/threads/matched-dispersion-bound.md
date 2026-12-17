# Can weights be spread within narrow teacher-score intervals enough to justify the proposed training contrast?

[Research map](../research-map.md) · Supervision and example selection · [Open in the dashboard](http://127.0.0.1:8765/research?area=examples&thread=matched-dispersion-bound)

**Withheld** · The required reduction is impossible in T01, T24, T28, T32, T40.

## What would distinguish the explanations?

Existing clean images and incomplete drawings suffice conditionally. Verify fold isolation, recoverable eligible-pixel weights, coordinates, training-only logits and reproducible incumbent scoring. Before scoring require exact weight and supervision preservation, absolute weighted mean logit difference ≤0.01 against each control per fold, and at least 50% lower spatial concentration than the randomized median in every fold. These are proposed admission thresholds. If infeasible, defer for adequate within-stratum spatial variation. Independent efficacy and true negative assessment require fresh, exhaustively adjudicated regions.

Use 20 prespecified random partitions within the same strata, preserving spatial-arm group sizes and applying the same weight assignment rule. Pair initialization, training order and augmentation across arms. Average randomized results within drawing before regional aggregation. Use fixed incumbent thresholds and report original-grid sensitivity separately.

## Why this comparison was opened

- Mean training logits changed by -2.026 to -1.599 across the folds.
- The proposed weights must stay within intervals of width 0.05 logit.
- Concentration must fall by at least 50% against the randomized median in every fold.

[Evidence and literature](../maps/ranking-result.md) · [Study protocol](../cycles/difficulty-check/protocol.md)

[Trial protocol](../experiments/matched-dispersion-bound/protocol.md) · [Matched inputs](../experiments/matched-dispersion-bound/registration.json) · [Measurements](../experiments/matched-dispersion-bound/results.json)

## Observed outcomes

These are conservative bounds on training weights. No segmentation changed.

| Held group | Original | Lower bound | Upper bound | Max reduction | Ruled out |
| --- | --- | --- | --- | --- | --- |
| T01 | 0.21045 | 0.20826 | 0.21264 | 2.06% | Yes |
| T24 | 0.19698 | 0.19434 | 0.19961 | 2.64% | Yes |
| T28 | 0.19774 | 0.19529 | 0.20018 | 2.44% | Yes |
| T32 | 0.19993 | 0.19739 | 0.20247 | 2.51% | Yes |
| T40 | 0.19465 | 0.19218 | 0.19712 | 2.50% | Yes |

[Source records](../experiments/matched-dispersion-bound/results.json)

## Next decision

Close · Record the five-fold infeasibility result in the sampling thread, retain the incumbent and signed mask decision, and withhold all 105 proposed fits. Stop under the original design and thresholds.

[Screened literature and proposals](../literature/examples/README.md) · [Screening decisions](../literature/examples/screening.json)

## Worklog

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

- [Can local ranks recover recall without losing the T40 gain?](five-local-ranking.md)
