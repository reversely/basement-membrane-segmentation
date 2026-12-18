# Centerline versus painted support · Draw 1

[Research map](../research-map.md) · Classifier and optimization · [Open in the dashboard](http://127.0.0.1:8765/research?area=classifier&thread=paired-draws-1)

**Measured** · Centerline minus equal-count painted support changed the mean longest omission by -88.17 nm. Dice changed +0.533 pp (+1.18% relative), precision +1.434 pp and recall +0.316 pp.

## What would distinguish the explanations?

Across five fresh draws, the mean centerline-minus-foreground equal-region longest missed run on the overlapping grid will be negative in nm. Concentrating supervision along thin structures may reduce extended gaps. Separately, predict a positive equal-region overlap Dice difference.

Preserve the registered five draws, five folds and four fits per fold. Match coordinates, initialization, batches, scaler, optimization and per-field support counts while varying support location as registered. Record shared samples, verify ordinary versus zero-weight reproduction and the archived comparator, and calibrate each arm using training fields only. Verify all nine fields, both grids and all scored arms. Retain registered secondary metrics, field weighting, omitted-region estimates, grid interaction and explicit T40 reporting.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Centerline vs original-archive | Draw 1 · Original | 41.04% | 44.40% | +3.36 pp | +8.18% | +4.77 pp | +1.72 pp | 5/5 |
| Centerline vs original-unchanged | Draw 1 · Original | 44.14% | 44.40% | +0.26 pp | +0.59% | +0.96 pp | +0.54 pp | 2/5 |
| Centerline vs original-foreground | Draw 1 · Original | 43.55% | 44.40% | +0.85 pp | +1.95% | +1.33 pp | +0.73 pp | 5/5 |
| Centerline vs overlap-archive | Draw 1 · Overlap | 43.59% | 45.77% | +2.18 pp | +5.00% | +3.00 pp | +2.12 pp | 4/5 |
| Centerline vs overlap-unchanged | Draw 1 · Overlap | 45.36% | 45.77% | +0.41 pp | +0.90% | +1.20 pp | +0.67 pp | 3/5 |
| Centerline vs overlap-foreground | Draw 1 · Overlap | 45.23% | 45.77% | +0.53 pp | +1.18% | +1.43 pp | +0.32 pp | 4/5 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| Centerline vs original-archive | Draw 1 · Original | +6.05 pp | +4.18 pp | +3.41 pp | -2.50 pp |
| Centerline vs original-unchanged | Draw 1 · Original | +1.65 pp | +1.35 pp | +2.53 pp | +2.50 pp |
| Centerline vs original-foreground | Draw 1 · Original | +1.51 pp | +0.98 pp | +2.35 pp | -5.36 pp |
| Centerline vs overlap-archive | Draw 1 · Overlap | +5.33 pp | +2.20 pp | +3.52 pp | +14.55 pp |
| Centerline vs overlap-unchanged | Draw 1 · Overlap | +1.13 pp | +1.29 pp | +2.04 pp | +5.62 pp |
| Centerline vs overlap-foreground | Draw 1 · Overlap | +1.50 pp | +1.93 pp | +0.39 pp | +12.72 pp |

[Trial protocol](../experiments/paired-draws-1/protocol.md) · [Matched inputs](../experiments/paired-draws-1/registration.json) · [Measurements](../experiments/paired-draws-1/results.json)

## Next decision

Interpret only after all registered draws finish.

[Screened literature and proposals](../literature/classifier/README.md) · [Screening decisions](../literature/classifier/screening.json)

## Worklog

### Reserve all matched training draws

2026-12-17 · 14:12 UTC · Registration · [Full entry](../cycles/journal.md#paired-draws-registration)

100 fits across 5 paired draws. All comparisons use the same nine fields.

### Centerline versus painted support · Draw 1

2026-12-17 · 15:04 UTC · Measured result · [Full entry](../cycles/journal.md#paired-draws-1-result)

Centerline minus equal-count painted support changed the mean longest omission by -88.17 nm. Dice changed +0.533 pp (+1.18% relative), precision +1.434 pp and recall +0.316 pp.

## Related questions

- [Does centerline support shorten omissions across training draws?](paired-draws.md)
- [Compare centerline and uniform foreground supervision · both grids](foreground-five-nonlinear-head-grids.md)
