# Centerline versus painted support · Draw 3

[Research map](../research-map.md) · Classifier and optimization · [Open in the dashboard](http://127.0.0.1:8765/research?area=classifier&thread=paired-draws-3)

**Measured** · Centerline minus equal-count painted support changed the mean longest omission by -32.86 nm. Dice changed +1.118 pp (+2.49% relative), precision +1.190 pp and recall +1.676 pp.

## What would distinguish the explanations?

Across five fresh draws, the mean centerline-minus-foreground equal-region longest missed run on the overlapping grid will be negative in nm. Concentrating supervision along thin structures may reduce extended gaps. Separately, predict a positive equal-region overlap Dice difference.

Preserve the registered five draws, five folds and four fits per fold. Match coordinates, initialization, batches, scaler, optimization and per-field support counts while varying support location as registered. Record shared samples, verify ordinary versus zero-weight reproduction and the archived comparator, and calibrate each arm using training fields only. Verify all nine fields, both grids and all scored arms. Retain registered secondary metrics, field weighting, omitted-region estimates, grid interaction and explicit T40 reporting.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Centerline vs original-archive | Draw 3 · Original | 41.04% | 44.38% | +3.34 pp | +8.14% | +6.35 pp | +2.00 pp | 5/5 |
| Centerline vs original-unchanged | Draw 3 · Original | 44.41% | 44.38% | -0.033 pp | -0.075% | +0.53 pp | +1.51 pp | 3/5 |
| Centerline vs original-foreground | Draw 3 · Original | 43.70% | 44.38% | +0.68 pp | +1.55% | +1.04 pp | +0.88 pp | 3/5 |
| Centerline vs overlap-archive | Draw 3 · Overlap | 43.59% | 45.93% | +2.34 pp | +5.37% | +4.63 pp | +2.33 pp | 4/5 |
| Centerline vs overlap-unchanged | Draw 3 · Overlap | 45.95% | 45.93% | -0.021 pp | -0.046% | +0.34 pp | +1.41 pp | 2/5 |
| Centerline vs overlap-foreground | Draw 3 · Overlap | 44.81% | 45.93% | +1.12 pp | +2.49% | +1.19 pp | +1.68 pp | 5/5 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| Centerline vs original-archive | Draw 3 · Original | +5.46 pp | +3.66 pp | +1.09 pp | -0.36 pp |
| Centerline vs original-unchanged | Draw 3 · Original | +1.31 pp | +2.09 pp | +0.30 pp | -8.57 pp |
| Centerline vs original-foreground | Draw 3 · Original | +1.64 pp | +0.95 pp | +1.08 pp | -8.69 pp |
| Centerline vs overlap-archive | Draw 3 · Overlap | +5.56 pp | +0.97 pp | +1.34 pp | +8.57 pp |
| Centerline vs overlap-unchanged | Draw 3 · Overlap | +0.91 pp | +0.72 pp | -0.21 pp | +4.38 pp |
| Centerline vs overlap-foreground | Draw 3 · Overlap | +1.31 pp | +0.93 pp | +1.15 pp | +4.52 pp |

[Trial protocol](../experiments/paired-draws-3/protocol.md) · [Matched inputs](../experiments/paired-draws-3/registration.json) · [Measurements](../experiments/paired-draws-3/results.json)

## Next decision

Interpret only after all registered draws finish.

[Screened literature and proposals](../literature/classifier/README.md) · [Screening decisions](../literature/classifier/screening.json)

## Worklog

### Reserve all matched training draws

2026-12-17 · 14:12 UTC · Registration · [Full entry](../cycles/journal.md#paired-draws-registration)

100 fits across 5 paired draws. All comparisons use the same nine fields.

### Centerline versus painted support · Draw 3

2026-12-17 · 15:56 UTC · Measured result · [Full entry](../cycles/journal.md#paired-draws-3-result)

Centerline minus equal-count painted support changed the mean longest omission by -32.86 nm. Dice changed +1.118 pp (+2.49% relative), precision +1.190 pp and recall +1.676 pp.

## Related questions

- [Does centerline support shorten omissions across training draws?](paired-draws.md)
- [Compare centerline and uniform foreground supervision · both grids](foreground-five-nonlinear-head-grids.md)
