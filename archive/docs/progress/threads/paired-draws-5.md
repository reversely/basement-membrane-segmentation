# Centerline versus painted support · Draw 5

[Research map](../research-map.md) · Classifier and optimization · [Open in the dashboard](http://127.0.0.1:8765/research?area=classifier&thread=paired-draws-5)

**Measured** · Centerline minus equal-count painted support changed the mean longest omission by -60.26 nm. Dice changed +1.025 pp (+2.27% relative), precision +1.453 pp and recall +0.886 pp.

## What would distinguish the explanations?

Across five fresh draws, the mean centerline-minus-foreground equal-region longest missed run on the overlapping grid will be negative in nm. Concentrating supervision along thin structures may reduce extended gaps. Separately, predict a positive equal-region overlap Dice difference.

Preserve the registered five draws, five folds and four fits per fold. Match coordinates, initialization, batches, scaler, optimization and per-field support counts while varying support location as registered. Record shared samples, verify ordinary versus zero-weight reproduction and the archived comparator, and calibrate each arm using training fields only. Verify all nine fields, both grids and all scored arms. Retain registered secondary metrics, field weighting, omitted-region estimates, grid interaction and explicit T40 reporting.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Centerline vs original-archive | Draw 5 · Original | 41.04% | 44.04% | +3.00 pp | +7.32% | +6.14 pp | +1.80 pp | 5/5 |
| Centerline vs original-unchanged | Draw 5 · Original | 43.66% | 44.04% | +0.39 pp | +0.89% | +1.91 pp | -0.14 pp | 3/5 |
| Centerline vs original-foreground | Draw 5 · Original | 43.37% | 44.04% | +0.67 pp | +1.55% | +1.41 pp | +0.44 pp | 5/5 |
| Centerline vs overlap-archive | Draw 5 · Overlap | 43.59% | 46.17% | +2.58 pp | +5.93% | +5.21 pp | +2.85 pp | 4/5 |
| Centerline vs overlap-unchanged | Draw 5 · Overlap | 45.79% | 46.17% | +0.38 pp | +0.83% | +1.82 pp | -0.006 pp | 3/5 |
| Centerline vs overlap-foreground | Draw 5 · Overlap | 45.14% | 46.17% | +1.03 pp | +2.27% | +1.45 pp | +0.89 pp | 5/5 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| Centerline vs original-archive | Draw 5 · Original | +5.75 pp | +4.83 pp | +0.68 pp | +0.00 pp |
| Centerline vs original-unchanged | Draw 5 · Original | +1.63 pp | +0.95 pp | +0.59 pp | +5.48 pp |
| Centerline vs original-foreground | Draw 5 · Original | +1.74 pp | +1.73 pp | +0.35 pp | +2.10 pp |
| Centerline vs overlap-archive | Draw 5 · Overlap | +5.56 pp | +2.80 pp | +2.18 pp | +6.90 pp |
| Centerline vs overlap-unchanged | Draw 5 · Overlap | +1.28 pp | +0.50 pp | +2.99 pp | -6.33 pp |
| Centerline vs overlap-foreground | Draw 5 · Overlap | +1.78 pp | +1.29 pp | +3.13 pp | -4.17 pp |

[Trial protocol](../experiments/paired-draws-5/protocol.md) · [Matched inputs](../experiments/paired-draws-5/registration.json) · [Measurements](../experiments/paired-draws-5/results.json)

## Next decision

Interpret only after all registered draws finish.

[Screened literature and proposals](../literature/classifier/README.md) · [Screening decisions](../literature/classifier/screening.json)

## Worklog

### Reserve all matched training draws

2026-12-17 · 14:12 UTC · Registration · [Full entry](../cycles/journal.md#paired-draws-registration)

100 fits across 5 paired draws. All comparisons use the same nine fields.

### Centerline versus painted support · Draw 5

2026-12-17 · 16:33 UTC · Measured result · [Full entry](../cycles/journal.md#paired-draws-5-result)

Centerline minus equal-count painted support changed the mean longest omission by -60.26 nm. Dice changed +1.025 pp (+2.27% relative), precision +1.453 pp and recall +0.886 pp.

## Related questions

- [Does centerline support shorten omissions across training draws?](paired-draws.md)
- [Compare centerline and uniform foreground supervision · both grids](foreground-five-nonlinear-head-grids.md)
