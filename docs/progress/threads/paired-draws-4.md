# Centerline versus painted support · Draw 4

[Research map](../research-map.md) · Classifier and optimization · [Open in the dashboard](http://127.0.0.1:8765/research?area=classifier&thread=paired-draws-4)

**Measured** · Centerline minus equal-count painted support changed the mean longest omission by -54.67 nm. Dice changed +0.789 pp (+1.72% relative), precision +1.373 pp and recall +0.508 pp.

## What would distinguish the explanations?

Across five fresh draws, the mean centerline-minus-foreground equal-region longest missed run on the overlapping grid will be negative in nm. Concentrating supervision along thin structures may reduce extended gaps. Separately, predict a positive equal-region overlap Dice difference.

Preserve the registered five draws, five folds and four fits per fold. Match coordinates, initialization, batches, scaler, optimization and per-field support counts while varying support location as registered. Record shared samples, verify ordinary versus zero-weight reproduction and the archived comparator, and calibrate each arm using training fields only. Verify all nine fields, both grids and all scored arms. Retain registered secondary metrics, field weighting, omitted-region estimates, grid interaction and explicit T40 reporting.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Centerline vs original-archive | Draw 4 · Original | 41.04% | 44.98% | +3.94 pp | +9.60% | +5.73 pp | +3.05 pp | 5/5 |
| Centerline vs original-unchanged | Draw 4 · Original | 44.96% | 44.98% | +0.021 pp | +0.046% | +0.74 pp | +0.94 pp | 3/5 |
| Centerline vs original-foreground | Draw 4 · Original | 44.22% | 44.98% | +0.76 pp | +1.72% | +0.90 pp | +1.25 pp | 4/5 |
| Centerline vs overlap-archive | Draw 4 · Overlap | 43.59% | 46.81% | +3.23 pp | +7.40% | +4.69 pp | +3.05 pp | 4/5 |
| Centerline vs overlap-unchanged | Draw 4 · Overlap | 46.79% | 46.81% | +0.023 pp | +0.050% | +0.99 pp | +0.78 pp | 2/5 |
| Centerline vs overlap-foreground | Draw 4 · Overlap | 46.02% | 46.81% | +0.79 pp | +1.72% | +1.37 pp | +0.51 pp | 4/5 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| Centerline vs original-archive | Draw 4 · Original | +5.84 pp | +4.09 pp | -0.44 pp | -5.83 pp |
| Centerline vs original-unchanged | Draw 4 · Original | +0.62 pp | -0.51 pp | -1.69 pp | -1.19 pp |
| Centerline vs original-foreground | Draw 4 · Original | +0.38 pp | +1.21 pp | +0.66 pp | -9.80 pp |
| Centerline vs overlap-archive | Draw 4 · Overlap | +5.68 pp | +1.96 pp | +1.43 pp | +6.07 pp |
| Centerline vs overlap-unchanged | Draw 4 · Overlap | +0.41 pp | -0.097 pp | -1.06 pp | -7.72 pp |
| Centerline vs overlap-foreground | Draw 4 · Overlap | +1.21 pp | +1.22 pp | +0.10 pp | -8.33 pp |

[Trial protocol](../experiments/paired-draws-4/protocol.md) · [Matched inputs](../experiments/paired-draws-4/registration.json) · [Measurements](../experiments/paired-draws-4/results.json)

## Next decision

Interpret only after all registered draws finish.

[Screened literature and proposals](../literature/classifier/README.md) · [Screening decisions](../literature/classifier/screening.json)

## Worklog

### Reserve all matched training draws

2026-12-17 · 14:12 UTC · Registration · [Full entry](../cycles/journal.md#paired-draws-registration)

100 fits across 5 paired draws. All comparisons use the same nine fields.

### Centerline versus painted support · Draw 4

2026-12-17 · 15:56 UTC · Measured result · [Full entry](../cycles/journal.md#paired-draws-4-result)

Centerline minus equal-count painted support changed the mean longest omission by -54.67 nm. Dice changed +0.789 pp (+1.72% relative), precision +1.373 pp and recall +0.508 pp.

## Related questions

- [Does centerline support shorten omissions across training draws?](paired-draws.md)
- [Compare centerline and uniform foreground supervision · both grids](foreground-five-nonlinear-head-grids.md)
