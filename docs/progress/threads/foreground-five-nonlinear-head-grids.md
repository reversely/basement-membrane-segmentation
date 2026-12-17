# Compare centerline and uniform foreground supervision · both grids

[Research map](../research-map.md) · Classifier and optimization · [Open in the dashboard](http://127.0.0.1:8765/research?area=classifier&thread=foreground-five-nonlinear-head-grids)

**Mixed** · 46.05% Dice across all five studied regions. +2.464 pp against archived overlap (+5.65% relative). Precision +5.117 pp, recall +0.688 pp. Dice increased in 4 of five regions. Centerline omissions were shorter against matched foreground supervision (-80.99 nm, equal regions).

## What would distinguish the explanations?

Centerline minus matched-foreground mean longest omission will be strictly negative on the overlap grid, averaging paired field differences within regions and then weighting all five regions equally. General positive supervision could instead produce equivalent or better foreground recovery.

Commission the registered five fits. Per training drawing, uniformly sample distinct painted positions without replacement equal to its thinned count, allowing chance centerline overlap. Use registered PCG64 seeds, row-major sorting, caching and digest checks. Hold inputs, features, folds, coordinates, eligible drawings, unit weight, normalization, binary cross-entropy, scaler, initialization, permutations, batches, optimizer, updates, calibration and decision rules fixed. Preserve zero-weight tanh and all reference maps and cutoffs. Seal predictions before scoring. Report nine paired changes, field mean, leave-one-region-out effects, secondary grid and all registered secondary metrics separately.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| overlap-foreground vs overlap-centerline | Fixed · Five regions | 46.78% | 46.05% | -0.73 pp | -1.55% | -0.83 pp | -0.86 pp | 0/5 |
| overlap-foreground vs overlap-linear | Fixed · Five regions | 43.60% | 46.05% | +2.45 pp | +5.61% | +5.05 pp | +0.72 pp | 4/5 |
| overlap-foreground vs overlap-unchanged | Fixed · Five regions | 45.79% | 46.05% | +0.26 pp | +0.56% | -0.43 pp | +1.19 pp | 3/5 |
| overlap-foreground vs overlap-archive | Fixed · Five regions | 43.59% | 46.05% | +2.46 pp | +5.65% | +5.12 pp | +0.69 pp | 4/5 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| overlap-foreground vs overlap-centerline | Fixed · Five regions | -1.26 pp | -1.17 pp | -2.40 pp | +4.19 pp |
| overlap-foreground vs overlap-linear | Fixed · Five regions | +4.15 pp | +1.54 pp | +0.26 pp | +16.37 pp |
| overlap-foreground vs overlap-unchanged | Fixed · Five regions | +0.73 pp | +0.032 pp | -1.18 pp | +1.97 pp |
| overlap-foreground vs overlap-archive | Fixed · Five regions | +4.27 pp | +1.49 pp | +0.26 pp | +18.87 pp |

[Trial protocol](../experiments/foreground-five-nonlinear-head-grids/protocol.md) · [Matched inputs](../experiments/foreground-five-nonlinear-head-grids/registration.json) · [Measurements](../experiments/foreground-five-nonlinear-head-grids/results.json)

## Next decision

Propose · Repeat the paired centerline versus foreground comparison across independently randomized training draws and matched initialization seeds. Prespecify equal-region overlap longest omission as primary, with five-region Dice, original-grid interaction, T40 and all registered secondary metrics retained.

[Screened literature and proposals](../literature/classifier/README.md) · [Screening decisions](../literature/classifier/screening.json)

## Worklog

### Which training sites mattered? · loss-five-nonlinear-head-layout

2026-12-17 · 07:59 UTC · Eligibility · [Full entry](../cycles/journal.md#model-investigations-sites-five-nonlinear-head-eligibility)

Compare the existing unit-weight skeleton penalty with a unit-weight penalty applied to an equal number of uniformly sampled foreground pixels per drawing, using existing training masks. Predefine mean omission change as the primary mechanistic endpoint and retain Dice, F, P and Q10 as secondary outcomes.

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

### Can foreground supervision improve the joint classifier?

2026-12-17 · 13:11 UTC · Eligibility · [Full entry](../cycles/journal.md#model-investigations-interaction-foreground-joint-t28-0-screen)

The objective did not pass its original comparisons and review.

### Does centerline support shorten omissions across training draws?

2026-12-17 · 14:12 UTC · Evidence review · [Full entry](../cycles/journal.md#paired-draws-screening)

The first matched draw changed the equal-region longest missed run by -80.99 nm and Dice by +0.727 pp against equal-count painted support.

### Frame the paired training test

2026-12-17 · 14:12 UTC · Investigator · [Full entry](../cycles/journal.md#paired-draws-proposal)

Does centerline sampling reproducibly shorten the longest segmentation omissions on these exact lung TEM images across independently randomized training draws? The current single draw supports the registered direction. Repeated paired draws can estimate the effect and its uncertainty conditional on these images and the training protocol. They cannot establish generalization to independent tissue, specimens or imaging conditions, or prove the underlying biological mechanism. Reused grids and leave-one-region-out analyses provide sensitivity checks, not independent replications.

### Screen the evidence for replication

2026-12-17 · 14:12 UTC · Valency review · [Full entry](../cycles/journal.md#paired-draws-review)

Connectivity-aware supervision can reduce discontinuities in elongated structures, and training randomness can produce apparently significant segmentation differences. Neither abstract establishes the registered effect directly. The local matched control supplies the strongest justification. Centerline minus foreground averaged −80.986 nm on overlap, favoring seven of nine fields and four of five regions. Every omitted-region mean remained negative. The original-grid mean was −68.140 nm. Separately, overlap Dice increased by 0.007272, or 0.727 percentage points and 1.58% relative to foreground, across all five regions.

### Reserve all matched training draws

2026-12-17 · 14:12 UTC · Registration · [Full entry](../cycles/journal.md#paired-draws-registration)

100 fits across 5 paired draws. All comparisons use the same nine fields.

### Centerline versus painted support · Draw 2

2026-12-17 · 15:04 UTC · Measured result · [Full entry](../cycles/journal.md#paired-draws-2-result)

Centerline minus equal-count painted support changed the mean longest omission by -59.93 nm. Dice changed +0.866 pp (+1.91% relative), precision +1.049 pp and recall +0.852 pp.

### Centerline versus painted support · Draw 1

2026-12-17 · 15:04 UTC · Measured result · [Full entry](../cycles/journal.md#paired-draws-1-result)

Centerline minus equal-count painted support changed the mean longest omission by -88.17 nm. Dice changed +0.533 pp (+1.18% relative), precision +1.434 pp and recall +0.316 pp.

### Centerline versus painted support · Draw 4

2026-12-17 · 15:56 UTC · Measured result · [Full entry](../cycles/journal.md#paired-draws-4-result)

Centerline minus equal-count painted support changed the mean longest omission by -54.67 nm. Dice changed +0.789 pp (+1.72% relative), precision +1.373 pp and recall +0.508 pp.

### Centerline versus painted support · Draw 3

2026-12-17 · 15:56 UTC · Measured result · [Full entry](../cycles/journal.md#paired-draws-3-result)

Centerline minus equal-count painted support changed the mean longest omission by -32.86 nm. Dice changed +1.118 pp (+2.49% relative), precision +1.190 pp and recall +1.676 pp.

### Centerline versus painted support · Draw 5

2026-12-17 · 16:33 UTC · Measured result · [Full entry](../cycles/journal.md#paired-draws-5-result)

Centerline minus equal-count painted support changed the mean longest omission by -60.26 nm. Dice changed +1.025 pp (+2.27% relative), precision +1.453 pp and recall +0.886 pp.

### Does centerline support shorten omissions across training draws?

2026-12-17 · 16:33 UTC · Replication · [Full entry](../cycles/journal.md#paired-draws-result)

Across 5 new draws, the equal-region change in longest omission was -59.18 nm (95% interval -83.66 to -34.70). Dice changed +0.866 pp (+1.91% relative).

### Interpret the independent training draws

2026-12-17 · 16:33 UTC · Investigator · [Full entry](../cycles/journal.md#paired-draws-decision)

Close as supported under the registered decision. Equal-region overlap omission averaged −59.18 nm, with a 95% interval of [−83.66, −34.70] nm. The five paired draws were −88.17, −59.93, −32.86, −54.67 and −60.26 nm. All favored centerline placement. All 25 leave-one-region-out estimates remained favorable, including those excluding T32.

## Related questions

- [Compare centerline and uniform foreground supervision](foreground-five-nonlinear-head.md)
- [Reward coverage of each complete training centerline](loss-five-nonlinear-head-layout.md)
- [Five regions · Does nonlinear feature mixing help?](five-nonlinear-head.md)
- [Can foreground supervision improve the joint classifier?](foreground-joint-t28-0.md)
- [Does centerline support shorten omissions across training draws?](paired-draws.md)
