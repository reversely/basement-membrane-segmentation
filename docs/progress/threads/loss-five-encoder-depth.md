# Train on the lowest-scoring quarter of the centerline

[Research map](../research-map.md) · Encoder and learned features · [Open in the dashboard](http://127.0.0.1:8765/research?area=representation&thread=loss-five-encoder-depth)

**Registered** · 4 agent tests passed. Independent checks covered 12 value and gradient comparisons using 10,309 real training logits and their subsets.

## What would distinguish the explanations?

Targeted positive gradients should shorten omissions and improve faint reach, especially in T28 and T32. Report T40 separately and assess false bridges and precision loss.

Pair the weight-one middle model with the identical original-loss middle model at weight zero. Match initialization, seeds, clean inputs, folds, features, grids, batches, optimizer, ordinary updates, update budget, calibration and threshold protocol. Retain the fresh logistic refit as the second control.

[Trial protocol](../experiments/loss-five-encoder-depth/protocol.md) · [Matched inputs](../experiments/loss-five-encoder-depth/registration.json)

## Next decision

Fit both arms in all five regions and seal predictions.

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

## Related questions

- [Five regions · Which transformer block follows the drawing?](five-encoder-depth.md)
- [Match training recall · overlap-middle](match-five-encoder-depth.md)
