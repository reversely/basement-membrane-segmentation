# Centerline versus painted support · Draw 2

[Research map](../research-map.md) · Classifier and optimization · [Open in the dashboard](http://127.0.0.1:8765/research?area=classifier&thread=paired-draws-2)

**Measured** · Centerline minus equal-count painted support changed the mean longest omission by -59.93 nm. Dice changed +0.866 pp (+1.91% relative), precision +1.049 pp and recall +0.852 pp.

## What would distinguish the explanations?

Across five fresh draws, the mean centerline-minus-foreground equal-region longest missed run on the overlapping grid will be negative in nm. Concentrating supervision along thin structures may reduce extended gaps. Separately, predict a positive equal-region overlap Dice difference.

Preserve the registered five draws, five folds and four fits per fold. Match coordinates, initialization, batches, scaler, optimization and per-field support counts while varying support location as registered. Record shared samples, verify ordinary versus zero-weight reproduction and the archived comparator, and calibrate each arm using training fields only. Verify all nine fields, both grids and all scored arms. Retain registered secondary metrics, field weighting, omitted-region estimates, grid interaction and explicit T40 reporting.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Centerline vs original-archive | Draw 2 · Original | 41.04% | 44.35% | +3.31 pp | +8.06% | +5.45 pp | +2.18 pp | 5/5 |
| Centerline vs original-unchanged | Draw 2 · Original | 43.94% | 44.35% | +0.40 pp | +0.92% | +0.77 pp | +1.71 pp | 3/5 |
| Centerline vs original-foreground | Draw 2 · Original | 43.76% | 44.35% | +0.59 pp | +1.35% | +1.09 pp | +0.87 pp | 4/5 |
| Centerline vs overlap-archive | Draw 2 · Overlap | 43.59% | 46.26% | +2.67 pp | +6.14% | +3.91 pp | +2.94 pp | 4/5 |
| Centerline vs overlap-unchanged | Draw 2 · Overlap | 45.83% | 46.26% | +0.43 pp | +0.94% | +1.10 pp | +1.11 pp | 3/5 |
| Centerline vs overlap-foreground | Draw 2 · Overlap | 45.39% | 46.26% | +0.87 pp | +1.91% | +1.05 pp | +0.85 pp | 5/5 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| Centerline vs original-archive | Draw 2 · Original | +4.75 pp | +4.28 pp | +0.18 pp | -2.50 pp |
| Centerline vs original-unchanged | Draw 2 · Original | +0.67 pp | +0.76 pp | -1.00 pp | +2.98 pp |
| Centerline vs original-foreground | Draw 2 · Original | +0.80 pp | +1.19 pp | +3.22 pp | -5.36 pp |
| Centerline vs overlap-archive | Draw 2 · Overlap | +5.01 pp | +1.18 pp | +1.57 pp | +7.40 pp |
| Centerline vs overlap-unchanged | Draw 2 · Overlap | +0.95 pp | +1.14 pp | +0.96 pp | +4.55 pp |
| Centerline vs overlap-foreground | Draw 2 · Overlap | +1.28 pp | +1.95 pp | +0.46 pp | +4.52 pp |

[Trial protocol](../experiments/paired-draws-2/protocol.md) · [Matched inputs](../experiments/paired-draws-2/registration.json) · [Measurements](../experiments/paired-draws-2/results.json)

## Next decision

Interpret only after all registered draws finish.

[Screened literature and proposals](../literature/classifier/README.md) · [Screening decisions](../literature/classifier/screening.json)

## Worklog

### Reserve all matched training draws

2026-12-17 · 14:12 UTC · Registration · [Full entry](../cycles/journal.md#paired-draws-registration)

100 fits across 5 paired draws. All comparisons use the same nine fields.

### Centerline versus painted support · Draw 2

2026-12-17 · 15:04 UTC · Measured result · [Full entry](../cycles/journal.md#paired-draws-2-result)

Centerline minus equal-count painted support changed the mean longest omission by -59.93 nm. Dice changed +0.866 pp (+1.91% relative), precision +1.049 pp and recall +0.852 pp.

## Related questions

- [Does centerline support shorten omissions across training draws?](paired-draws.md)
- [Compare centerline and uniform foreground supervision · both grids](foreground-five-nonlinear-head-grids.md)
