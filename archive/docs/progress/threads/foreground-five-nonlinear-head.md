# Compare centerline and uniform foreground supervision

[Research map](../research-map.md) · Classifier and optimization · [Open in the dashboard](http://127.0.0.1:8765/research?area=classifier&thread=foreground-five-nonlinear-head)

**Superseded** · All fields were sealed. Aggregation lacked paired diagnostics for the original grid.

## What would distinguish the explanations?

Centerline minus matched-foreground mean longest omission will be strictly negative on the overlap grid, averaging paired field differences within regions and then weighting all five regions equally. General positive supervision could instead produce equivalent or better foreground recovery.

Commission the registered five fits. Per training drawing, uniformly sample distinct painted positions without replacement equal to its thinned count, allowing chance centerline overlap. Use registered PCG64 seeds, row-major sorting, caching and digest checks. Hold inputs, features, folds, coordinates, eligible drawings, unit weight, normalization, binary cross-entropy, scaler, initialization, permutations, batches, optimizer, updates, calibration and decision rules fixed. Preserve zero-weight tanh and all reference maps and cutoffs. Seal predictions before scoring. Report nine paired changes, field mean, leave-one-region-out effects, secondary grid and all registered secondary metrics separately.

[Trial protocol](../experiments/foreground-five-nonlinear-head/protocol.md) · [Matched inputs](../experiments/foreground-five-nonlinear-head/registration.json)

## Next decision

Reuse the exact sealed predictions in foreground-five-nonlinear-head-grids.

[Screened literature and proposals](../literature/classifier/README.md) · [Screening decisions](../literature/classifier/screening.json)

## Worklog

### Compare centerline and uniform foreground supervision

2026-12-17 · 07:59 UTC · Investigator · [Full entry](../cycles/journal.md#model-investigations-sites-five-nonlinear-head-plan)

Does centerline supervision shorten the equal-region mean longest omission more than an equally weighted penalty on the same number of uniformly sampled foreground pixels per drawing, with all other training and evaluation conditions fixed?

### Compare centerline and uniform foreground supervision · compare

2026-12-17 · 07:59 UTC · Valency review · [Full entry](../cycles/journal.md#model-investigations-sites-five-nonlinear-head-review)

The included abstracts directly inform skeleton recall performance but provide only indirect support for the proposed causal comparison. Neither establishes centerline specificity. The original investigator supported the mechanism and requested this control. Mean Dice reached 0.46777, exceeding archive by 0.03191, fresh logistic refit by 0.03172 and both parent and zero-weight tanh by 0.00986. Against zero weight, equal-region mean longest omission fell 148.17 nm, faint reach rose 0.01202 and route preference rose 0.01221. All commissioning criteria are met.

### Compare centerline and uniform foreground supervision

2026-12-17 · 07:59 UTC · Controlled comparison · [Full entry](../cycles/journal.md#model-investigations-sites-five-nonlinear-head-registered)

Commission the registered five fits. Per training drawing, uniformly sample distinct painted positions without replacement equal to its thinned count, allowing chance centerline overlap. Use registered PCG64 seeds, row-major sorting, caching and digest checks. Hold inputs, features, folds, coordinates, eligible drawings, unit weight, normalization, binary cross-entropy, scaler, initialization, permutations, batches, optimizer, updates, calibration and decision rules fixed. Preserve zero-weight tanh and all reference maps and cutoffs. Seal predictions before scoring. Report nine paired changes, field mean, leave-one-region-out effects, secondary grid and all registered secondary metrics separately.

### Compare centerline and uniform foreground supervision

2026-12-17 · 12:55 UTC · Stopped · [Full entry](../cycles/journal.md#model-investigations-sites-five-nonlinear-head-stopped)

All fields were sealed. Aggregation lacked paired diagnostics for the original grid.

### Compare centerline and uniform foreground supervision · both grids

2026-12-17 · 13:02 UTC · Measurement revision · [Full entry](../cycles/journal.md#model-investigations-sites-five-nonlinear-head-revised)

Retain 64 committed jobs from foreground-five-nonlinear-head. No additional fits.

### Compare centerline and uniform foreground supervision · both grids

2026-12-17 · 13:06 UTC · Measured result · [Full entry](../cycles/journal.md#model-investigations-sites-five-nonlinear-head-outcome)

46.05% Dice across all five studied regions. +2.464 pp against archived overlap (+5.65% relative). Precision +5.117 pp, recall +0.688 pp. Dice increased in 4 of five regions. Centerline omissions were shorter against matched foreground supervision (-80.99 nm, equal regions).

### Compare centerline and uniform foreground supervision · both grids · propose

2026-12-17 · 13:07 UTC · Investigator · [Full entry](../cycles/journal.md#model-investigations-sites-five-nonlinear-head-interpretation)

The primary mechanism passes its registered directional criterion. The equal-region overlap mean for longest omission is −80.986 nm (centerline minus foreground), favoring centerline. Separately, foreground Dice is 0.46049, precision 0.49759 and recall 0.51428. Foreground loses Dice to centerline in all five regions, averaging −0.007272 (−1.55% relative). The foreground claim is unsupported.

## Related questions

- [Reward coverage of each complete training centerline](loss-five-nonlinear-head-layout.md)
- [Five regions · Does nonlinear feature mixing help?](five-nonlinear-head.md)
- [Compare centerline and uniform foreground supervision · both grids](foreground-five-nonlinear-head-grids.md)
