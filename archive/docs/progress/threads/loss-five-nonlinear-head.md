# Reward coverage of each complete training centerline

[Research map](../research-map.md) · Classifier and optimization · [Open in the dashboard](http://127.0.0.1:8765/research?area=classifier&thread=loss-five-nonlinear-head)

**Superseded** · Raw parent logits did not reproduce on T11.

## What would distinguish the explanations?

Direct centerline supervision should shorten mean omissions and improve faint reach and route preference.

Pair unit-weight tanh with zero-weight tanh using identical clean inputs, folds, seeds, initialization, features, sampling, AdamW updates, grids, calibration and decision rules. Retain the fresh logistic refit with full-batch logistic loss and require L-BFGS convergence. Preserve both architectures.

[Trial protocol](../experiments/loss-five-nonlinear-head/protocol.md) · [Matched inputs](../experiments/loss-five-nonlinear-head/registration.json)

## Next decision

Compare the corrected checkpoint layout in loss-five-nonlinear-head-layout.

[Screened literature and proposals](../literature/classifier/README.md) · [Screening decisions](../literature/classifier/screening.json)

## Worklog

### Reward coverage of each complete training centerline

2026-12-17 · 06:45 UTC · Implementation assigned · [Full entry](../cycles/journal.md#model-investigations-assigned-five-nonlinear-head)

The operator exactly implements the prospective tanh penalty at fixed unit weight. Each update averages 1 − mean sigmoid foreground probability over each nonempty drawing skeleton, giving every eligible drawing equal weight across the complete training batch. Binary skeletons are obtained by thinning original training drawings only. Clean training fields and existing drawings suffice. Persistent omissions motivate this experiment, but the continuity benefit remains untested.

### Reward coverage of each complete training centerline · submitted

2026-12-17 · 06:46 UTC · Source submitted · [Full entry](../cycles/journal.md#model-investigations-submitted-five-nonlinear-head)

An implementation agent submitted a candidate and tests.

### Reward coverage of each complete training centerline · ready to fit

2026-12-17 · 06:46 UTC · Independent checks · [Full entry](../cycles/journal.md#model-investigations-validated-five-nonlinear-head)

4 agent tests passed. Independent checks covered 12 value and gradient comparisons using 10,309 real training logits and their subsets.

### Reward coverage of each complete training centerline · five regions

2026-12-17 · 06:50 UTC · Controlled fit · [Full entry](../cycles/journal.md#model-investigations-fit-five-nonlinear-head)

Direct centerline supervision should shorten mean omissions and improve faint reach and route preference.

### Reward coverage of each complete training centerline · control mismatch

2026-12-17 · 07:14 UTC · Blocked · [Full entry](../cycles/journal.md#model-investigations-layout-failure-five-nonlinear-head)

Raw parent logits did not reproduce on T11.

### Reward coverage of each complete training centerline · reproduce parent layout

2026-12-17 · 07:19 UTC · Controlled inference · [Full entry](../cycles/journal.md#model-investigations-layout-five-nonlinear-head)

Decode all ten committed heads with their original parameter layout.

### Result · Reward coverage of each complete training centerline

2026-12-17 · 07:42 UTC · Measured result · [Full entry](../cycles/journal.md#model-investigations-outcome-five-nonlinear-head)

46.78% Dice across all five studied regions. +3.191 pp against archived overlap (+7.32% relative). Precision +5.945 pp, recall +1.550 pp. Dice increased in 4 of five regions. +0.986 pp against zero weight (+2.15% relative). Longest omission against zero weight · -148.17 nm with equal region weights. The simple mean across nine fields is -158.48 nm. Negative changes mean shorter omissions.

### Reward coverage of each complete training centerline · supported

2026-12-17 · 07:42 UTC · Investigator · [Full entry](../cycles/journal.md#model-investigations-review-five-nonlinear-head)

Longest omission against zero weight · -148.17 nm with equal region weights. The simple mean across nine fields is -158.48 nm. Negative changes mean shorter omissions.

## Related questions

- [Five regions · Does nonlinear feature mixing help?](five-nonlinear-head.md)
- [Match training recall · overlap-tanh](match-five-nonlinear-head.md)
- [Reward coverage of each complete training centerline](loss-five-nonlinear-head-layout.md)
