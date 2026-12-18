# Five regions · Which transformer block follows the drawing?

[Research map](../research-map.md) · Encoder and learned features · [Open in the dashboard](http://127.0.0.1:8765/research?area=representation&thread=five-encoder-depth)

**Supported** · 45.29% Dice across all five studied regions. +1.701 pp against archived overlap (+3.90% relative). Precision +4.159 pp, recall +1.754 pp. Dice increased in 4 of five regions.

## What would distinguish the explanations?

Overlapping block 6 will improve equal-region Dice over archived W+E overlap, fresh W+E overlap and block 9 overlap. The joint representation explanation additionally predicts improved marked-route preference over both fresh controls. Report original-grid effects, precision, recall, recovery, faint reach, review hits, error and displacement separately. Auxiliary gains cannot rescue a failed primary comparison.

Keep native channels, final normalization, linear-head capacity, estimator recipe, training-pixel selection and calibration procedure matched across fresh arms. Archived W+E overlap anchors the primary comparison. Fresh W+E tests whether refitting explains the gain. Block 9 tests depth specificity. Within-arm grid comparisons assess sensitivity to overlap.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| overlap-middle vs original-archive | Fixed · Five regions | 41.04% | 45.29% | +4.25 pp | +10.35% | +8.73 pp | +2.32 pp | 4/5 |
| overlap-middle vs original-late | Fixed · Five regions | 42.94% | 45.29% | +2.34 pp | +5.46% | +4.72 pp | -0.080 pp | 4/5 |
| overlap-middle vs original-linear | Fixed · Five regions | 41.07% | 45.29% | +4.21 pp | +10.25% | +8.69 pp | +2.29 pp | 4/5 |
| overlap-middle vs original-middle | Fixed · Five regions | 44.68% | 45.29% | +0.61 pp | +1.36% | +0.72 pp | +0.37 pp | 3/5 |
| overlap-middle vs overlap-late | Fixed · Five regions | 43.71% | 45.29% | +1.58 pp | +3.61% | +2.95 pp | -0.23 pp | 4/5 |
| overlap-middle vs overlap-linear | Fixed · Five regions | 43.60% | 45.29% | +1.68 pp | +3.86% | +4.09 pp | +1.79 pp | 4/5 |
| overlap-middle vs overlap-archive | Fixed · Five regions | 43.59% | 45.29% | +1.70 pp | +3.90% | +4.16 pp | +1.75 pp | 4/5 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| overlap-middle vs original-archive | Fixed · Five regions | +8.05 pp | +9.38 pp | +0.91 pp | +10.00 pp |
| overlap-middle vs original-late | Fixed · Five regions | +3.68 pp | -0.17 pp | -0.65 pp | +18.33 pp |
| overlap-middle vs original-linear | Fixed · Five regions | +8.01 pp | +9.40 pp | +0.84 pp | +7.14 pp |
| overlap-middle vs original-middle | Fixed · Five regions | +0.78 pp | -0.53 pp | +1.59 pp | +7.38 pp |
| overlap-middle vs overlap-late | Fixed · Five regions | +2.21 pp | -0.48 pp | +0.19 pp | +10.83 pp |
| overlap-middle vs overlap-linear | Fixed · Five regions | +4.47 pp | +3.28 pp | +1.43 pp | +8.21 pp |
| overlap-middle vs overlap-archive | Fixed · Five regions | +4.59 pp | +3.23 pp | +1.43 pp | +10.71 pp |

[Trial protocol](../experiments/five-encoder-depth/protocol.md) · [Matched inputs](../experiments/five-encoder-depth/registration.json) · [Measurements](../experiments/five-encoder-depth/results.json)

## Next decision

Does middle representation retain its Dice advantage over late at matched recall without increasing omission length, particularly in T28 and T40?

[Screened literature and proposals](../literature/representation/README.md) · [Screening decisions](../literature/representation/screening.json)

**Future protocol** · [Training proposal · overlap-middle](../literature/agenda.md#method-five-encoder-depth)

Retain · Retain the screened proposal as an untested hypothesis. T28 omission harm, recurring T28/T32 recall deficits against late and weaker mean faint reach still justify targeting difficult skeleton positives. Keep the lowest-scoring quarter per batch using detached probabilities, mean negative log probability with coefficient one, and skip empty batches. Use training drawings only.

## Worklog

### Test all regions · Which transformer block follows the drawing?

2026-12-17 · 05:25 UTC · Five-region assignment · [Full entry](../cycles/journal.md#model-investigations-assignment-encoder-depth)

Block 6 reached 39.73% equal-region Dice, gaining 2.446 percentage points over block 12 and 3.865 over block 9. The broadest gain is measured precision, up 9.691 and 6.689 points respectively, with little aggregate recall change. Dice beat both comparators in three of four regions and four of eight fields. Route preference improved by only 0.257 points over block 12 and 1.925 over block 9. The mask result warrants the authorized exploratory evaluation. The route explanation remains fragile.

### Result · Five regions · Which transformer block follows the drawing?

2026-12-17 · 06:10 UTC · Measured result · [Full entry](../cycles/journal.md#model-investigations-result-five-encoder-depth)

45.29% Dice across all five studied regions. +1.701 pp against archived overlap (+3.90% relative). Precision +4.159 pp, recall +1.754 pp. Dice increased in 4 of five regions.

### Interpret · Five regions · Which transformer block follows the drawing?

2026-12-17 · 06:11 UTC · Five-region interpretation · [Full entry](../cycles/journal.md#model-investigations-report-five-encoder-depth)

Across five equally weighted regions, overlap-middle improved Dice from 0.43586 to 0.45286 (+0.01701, 4/5 wins). Precision rose 0.04159 and recall 0.01754. Route preference P rose 0.01431 and faint reach F rose 0.03229. Against the linear refit, Dice improved 0.01682. Against matched overlap-late, Dice improved 0.01578 and precision 0.02945, while recall fell 0.00227. P rose only 0.00189 and F fell 0.00483. Omission length decreased in seven of nine fields, but increased in T05 (+58 nm) and T38 (+37 nm).

### Match training recall · overlap-middle

2026-12-17 · 06:11 UTC · Follow-up question · [Full entry](../cycles/journal.md#question-five-encoder-depth)

overlap-late/recall · T28 -11.830 pp, T32 -10.993 pp, T40 -0.953 pp

### Research · Match training recall · overlap-middle

2026-12-17 · 06:11 UTC · Valency review · [Full entry](../cycles/journal.md#screen-five-encoder-depth)

Middle gained 0.01578 mean Dice and 0.02945 precision over late, with recall down 0.00227 on average and declining in three regions. A conservative operating point remains plausible. Retained comparisons motivate testing but do not establish matched-recall superiority.

### Result · Match training recall · overlap-middle

2026-12-17 · 06:39 UTC · Measured result · [Full entry](../cycles/journal.md#matched-result-five-encoder-depth)

Validation Dice 45.71%, +1.609 pp against the matched control (+3.65% relative). Held-out recall changed by +2.917 pp. This is a threshold diagnostic.

### Interpret · Match training recall · overlap-middle

2026-12-17 · 06:40 UTC · Investigator · [Full entry](../cycles/journal.md#matched-report-five-encoder-depth)

The registered support decision passes. Fold-specific training recall targets from the fresh logistic refit ranged from 0.720838 to 0.778177. Absolute residuals were below 0.000000681 for both models and zero for the refit. Yet validation recall increased by 0.02917 versus matched late and 0.06110 versus the refit. Equally weighted mean Dice increased by 0.01609 and 0.02104 respectively, precision by 0.00869 and 0.01318, and omission length decreased by 185.94 and 488.22 nm. Both Dice requirements, the late precision requirement and mean omission safety pass.

### Implementation review · match-five-encoder-depth

2026-12-17 · 06:43 UTC · Eligibility · [Full entry](../cycles/journal.md#model-investigations-implementation-five-encoder-depth)

Retain the screened proposal as an untested hypothesis. T28 omission harm, recurring T28/T32 recall deficits against late and weaker mean faint reach still justify targeting difficult skeleton positives. Keep the lowest-scoring quarter per batch using detached probabilities, mean negative log probability with coefficient one, and skip empty batches. Use training drawings only.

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

- [Which transformer block follows the drawing?](encoder-depth.md)
- [Controlled combinations](interactions.md)
- [Five regions · Which combinations transfer?](five-joint-t28-0.md)
- [Match training recall · overlap-middle](match-five-encoder-depth.md)
- [Train on the lowest-scoring quarter of the centerline](loss-five-encoder-depth.md)
