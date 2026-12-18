# Train on the lowest-scoring quarter of the centerline

[Research map](../research-map.md) · Encoder and learned features · [Open in the dashboard](http://127.0.0.1:8765/research?area=representation&thread=loss-five-encoder-depth)

**Mixed** · 44.69% Dice across all five studied regions. +1.108 pp against archived overlap (+2.54% relative). Precision +2.983 pp, recall +2.795 pp. Dice increased in 3 of five regions. -0.592 pp against zero weight (-1.31% relative). Longest omission against zero weight · -48.81 nm with equal region weights. The simple mean across nine fields is -69.94 nm. Negative changes mean shorter omissions.

## What would distinguish the explanations?

Targeted positive gradients should shorten omissions and improve faint reach, especially in T28 and T32. Report T40 separately and assess false bridges and precision loss.

Pair the weight-one middle model with the identical original-loss middle model at weight zero. Match initialization, seeds, clean inputs, folds, features, grids, batches, optimizer, ordinary updates, update budget, calibration and threshold protocol. Retain the fresh logistic refit as the second control.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| overlap-penalty vs original-archive | Fixed · Five regions | 41.04% | 44.69% | +3.65 pp | +8.90% | +7.56 pp | +3.36 pp | 4/5 |
| overlap-penalty vs original-linear | Fixed · Five regions | 41.07% | 44.69% | +3.62 pp | +8.81% | +7.51 pp | +3.33 pp | 4/5 |
| overlap-penalty vs original-parent | Fixed · Five regions | 44.68% | 44.69% | +0.017 pp | +0.039% | -0.46 pp | +1.41 pp | 2/5 |
| overlap-penalty vs original-penalty | Fixed · Five regions | 44.05% | 44.69% | +0.65 pp | +1.47% | +0.64 pp | +0.63 pp | 4/5 |
| overlap-penalty vs original-unchanged | Fixed · Five regions | 44.68% | 44.69% | +0.017 pp | +0.039% | -0.46 pp | +1.41 pp | 2/5 |
| overlap-penalty vs overlap-linear | Fixed · Five regions | 43.60% | 44.69% | +1.09 pp | +2.50% | +2.92 pp | +2.83 pp | 3/5 |
| overlap-penalty vs overlap-parent | Fixed · Five regions | 45.29% | 44.69% | -0.59 pp | -1.31% | -1.18 pp | +1.04 pp | 1/5 |
| overlap-penalty vs overlap-unchanged | Fixed · Five regions | 45.29% | 44.69% | -0.59 pp | -1.31% | -1.18 pp | +1.04 pp | 1/5 |
| overlap-penalty vs overlap-archive | Fixed · Five regions | 43.59% | 44.69% | +1.11 pp | +2.54% | +2.98 pp | +2.79 pp | 3/5 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| overlap-penalty vs original-archive | Fixed · Five regions | +9.57 pp | +11.81 pp | +0.12 pp | +4.02 pp |
| overlap-penalty vs original-linear | Fixed · Five regions | +9.53 pp | +11.83 pp | +0.052 pp | +1.17 pp |
| overlap-penalty vs original-parent | Fixed · Five regions | +2.30 pp | +1.89 pp | +0.81 pp | +1.40 pp |
| overlap-penalty vs original-penalty | Fixed · Five regions | +1.00 pp | +0.92 pp | +0.47 pp | +1.17 pp |
| overlap-penalty vs original-unchanged | Fixed · Five regions | +2.30 pp | +1.89 pp | +0.81 pp | +1.40 pp |
| overlap-penalty vs overlap-linear | Fixed · Five regions | +5.99 pp | +5.71 pp | +0.65 pp | +2.24 pp |
| overlap-penalty vs overlap-parent | Fixed · Five regions | +1.52 pp | +2.43 pp | -0.78 pp | -5.98 pp |
| overlap-penalty vs overlap-unchanged | Fixed · Five regions | +1.52 pp | +2.43 pp | -0.78 pp | -5.98 pp |
| overlap-penalty vs overlap-archive | Fixed · Five regions | +6.11 pp | +5.66 pp | +0.65 pp | +4.74 pp |

[Trial protocol](../experiments/loss-five-encoder-depth/protocol.md) · [Matched inputs](../experiments/loss-five-encoder-depth/registration.json) · [Measurements](../experiments/loss-five-encoder-depth/results.json)

## Observed outcomes

Changes against the zero-weight training control. Longest omission against zero weight · -48.81 nm with equal region weights. The simple mean across nine fields is -69.94 nm. Negative changes mean shorter omissions.

| Region | Dice vs zero weight | Precision | Recall | Longest miss |
| --- | --- | --- | --- | --- |
| T01 | -0.431 pp | -0.658 pp | +1.583 pp | -153.70 nm |
| T24 | -1.555 pp | +2.149 pp | -5.471 pp | +15.37 nm |
| T28 | +1.836 pp | -1.106 pp | +3.062 pp | -27.71 nm |
| T32 | -2.470 pp | -3.151 pp | +5.931 pp | -62.76 nm |
| T40 | -0.340 pp | -3.114 pp | +0.097 pp | -15.24 nm |

[Source records](../experiments/loss-five-encoder-depth/results.json)

## Next decision

Compare the weakest-quarter loss with a uniformly random quarter of annotated skeleton pixels at coefficient one. This isolates whether difficulty-based selection adds value beyond increased positive weighting. Retain the zero-weight parent and fresh refit as references.

[Screened literature and proposals](../literature/representation/README.md) · [Screening decisions](../literature/representation/screening.json)

## Worklog

### Train on the lowest-scoring quarter of the centerline

2026-12-17 · 06:43 UTC · Implementation assigned · [Full entry](../cycles/journal.md#model-investigations-assigned-five-encoder-depth)

Thin the original training drawings within each fold. At each update, select the lowest-scoring quarter of annotated skeleton pixels using detached current sigmoid probabilities. Add their mean negative log probability to the middle logistic loss with coefficient one, skipping empty skeleton batches. Each update covers the complete training skeleton batch, so the available operator matches exactly. Preserve the architecture and require L-BFGS convergence. The recurring recall deficits and weaker faint reach motivate this untested hypothesis. Validation recall drift limits the prior ranking interpretation.

### Train on the lowest-scoring quarter of the centerline · submitted

2026-12-17 · 06:44 UTC · Source submitted · [Full entry](../cycles/journal.md#model-investigations-submitted-five-encoder-depth)

An implementation agent submitted a candidate and tests.

### Train on the lowest-scoring quarter of the centerline · ready to fit

2026-12-17 · 06:45 UTC · Independent checks · [Full entry](../cycles/journal.md#model-investigations-validated-five-encoder-depth)

4 agent tests passed. Independent checks covered 12 value and gradient comparisons using 10,309 real training logits and their subsets.

### Train on the lowest-scoring quarter of the centerline · five regions

2026-12-17 · 06:50 UTC · Controlled fit · [Full entry](../cycles/journal.md#model-investigations-fit-five-encoder-depth)

Targeted positive gradients should shorten omissions and improve faint reach, especially in T28 and T32. Report T40 separately and assess false bridges and precision loss.

### Result · Train on the lowest-scoring quarter of the centerline

2026-12-17 · 07:04 UTC · Measured result · [Full entry](../cycles/journal.md#model-investigations-outcome-five-encoder-depth)

44.69% Dice across all five studied regions. +1.108 pp against archived overlap (+2.54% relative). Precision +2.983 pp, recall +2.795 pp. Dice increased in 3 of five regions. -0.592 pp against zero weight (-1.31% relative). Longest omission against zero weight · -48.81 nm with equal region weights. The simple mean across nine fields is -69.94 nm. Negative changes mean shorter omissions.

### Train on the lowest-scoring quarter of the centerline · rejected

2026-12-17 · 07:05 UTC · Investigator · [Full entry](../cycles/journal.md#model-investigations-review-five-encoder-depth)

Longest omission against zero weight · -48.81 nm with equal region weights. The simple mean across nine fields is -69.94 nm. Negative changes mean shorter omissions.

### Which training sites mattered? · loss-five-encoder-depth

2026-12-17 · 07:59 UTC · Eligibility · [Full entry](../cycles/journal.md#model-investigations-sites-five-encoder-depth-eligibility)

Compare the weakest-quarter loss with a uniformly random quarter of annotated skeleton pixels at coefficient one. This isolates whether difficulty-based selection adds value beyond increased positive weighting. Retain the zero-weight parent and fresh refit as references.

## Related questions

- [Five regions · Which transformer block follows the drawing?](five-encoder-depth.md)
- [Match training recall · overlap-middle](match-five-encoder-depth.md)
