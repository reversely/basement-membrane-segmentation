# Does centerline support shorten omissions across training draws?

[Research map](../research-map.md) · Classifier and optimization · [Open in the dashboard](http://127.0.0.1:8765/research?area=classifier&thread=paired-draws)

**Registered** · 4 of 5 matched training draws measured. The original draw is excluded.

## What would distinguish the explanations?

Across five fresh draws, the mean centerline-minus-foreground equal-region longest missed run on the overlapping grid will be negative in nm. Concentrating supervision along thin structures may reduce extended gaps. Separately, predict a positive equal-region overlap Dice difference.

Preserve the registered five draws, five folds and four fits per fold. Match coordinates, initialization, batches, scaler, optimization and per-field support counts while varying support location as registered. Record shared samples, verify ordinary versus zero-weight reproduction and the archived comparator, and calibrate each arm using training fields only. Verify all nine fields, both grids and all scored arms. Retain registered secondary metrics, field weighting, omitted-region estimates, grid interaction and explicit T40 reporting.

## Next decision

Reject the missed-length direction if the five-draw mean is nonnegative. A negative mean with a two-sided 95% Student t interval reaching zero is inconclusive. Require an upper endpoint below zero for reproducibility. Separately reject the Dice direction if its mean is nonpositive and require a lower endpoint above zero for support. Use four degrees of freedom, publish all five paired estimates and exclude the motivating draw. Flag repeated T40 harm. Withhold the aggregate for any failed or missing draw. No substitution, interim selection or early positive stopping.

[Screened literature and proposals](../literature/classifier/README.md) · [Screening decisions](../literature/classifier/screening.json)

## Worklog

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

## Related questions

- [Compare centerline and uniform foreground supervision · both grids](foreground-five-nonlinear-head-grids.md)
- [Five regions · Does nonlinear feature mixing help?](five-nonlinear-head.md)
- [Centerline versus painted support · Draw 1](paired-draws-1.md)
- [Centerline versus painted support · Draw 2](paired-draws-2.md)
- [Centerline versus painted support · Draw 3](paired-draws-3.md)
- [Centerline versus painted support · Draw 4](paired-draws-4.md)
- [Centerline versus painted support · Draw 5](paired-draws-5.md)
