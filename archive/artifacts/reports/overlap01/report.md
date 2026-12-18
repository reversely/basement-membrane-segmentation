# Overlapping tiles on the fixed W+E comparison

**43.59% equal-region Dice** across the same nine marked images. The change was +2.55 pp or +6.20% relative. The comparison is exploratory. This collection has been studied already.

## What changed

Each original W+E head retained its coefficients. Frozen 224-pixel cores were evaluated every 112 pixels. Coincident predictions were averaged and the cutoff was recalibrated on the four training regions in each fold. All five folds were registered before inference. All changed predictions were saved before evaluation.

## Regions

| Region | Original Dice | Overlap Dice | Change | Relative | Precision Δ | Recall Δ |
| --- | --- | --- | --- | --- | --- | --- |
| T01 | 28.78% | 31.31% | +2.53 pp | +8.81% | +2.17 pp | +3.31 pp |
| T24 | 58.93% | 57.92% | -1.01 pp | -1.71% | +4.15 pp | -6.34 pp |
| T28 | 46.47% | 49.66% | +3.19 pp | +6.87% | +7.82 pp | +1.24 pp |
| T32 | 30.38% | 33.29% | +2.91 pp | +9.58% | +3.13 pp | -0.13 pp |
| T40 | 40.65% | 45.75% | +5.10 pp | +12.54% | +5.62 pp | +4.75 pp |
| Equal-region mean | 41.04% | 43.59% | +2.55 pp | +6.20% | +4.58 pp | +0.57 pp |

## Images

| Image | Original Dice | Overlap Dice | Change | Relative | Precision Δ | Recall Δ |
| --- | --- | --- | --- | --- | --- | --- |
| T05 | 15.74% | 19.10% | +3.37 pp | +21.40% | +2.38 pp | +5.33 pp |
| T11 | 43.71% | 48.27% | +4.57 pp | +10.45% | +3.83 pp | +5.58 pp |
| T17 | 26.88% | 26.55% | -0.33 pp | -1.24% | +0.29 pp | -0.98 pp |
| T26 | 58.93% | 57.92% | -1.01 pp | -1.71% | +4.15 pp | -6.34 pp |
| T28 | 46.47% | 49.66% | +3.19 pp | +6.87% | +7.82 pp | +1.24 pp |
| T38 | 28.72% | 30.65% | +1.92 pp | +6.69% | +1.19 pp | +4.82 pp |
| T39 | 32.04% | 35.93% | +3.90 pp | +12.16% | +5.06 pp | -5.08 pp |
| T44 | 45.33% | 47.49% | +2.16 pp | +4.77% | +1.39 pp | +2.98 pp |
| T46 | 35.97% | 44.01% | +8.04 pp | +22.35% | +9.85 pp | +6.52 pp |

## Where predictions changed

These are pixel counts. An unmarked pixel may contain genuine tissue. These totals do not have the same weighting as the primary endpoint.

| Image | Recovered marked | Lost marked | Added unmarked | Removed unmarked |
| --- | --- | --- | --- | --- |
| T05 | 5,675 | 2,388 | 34,948 | 50,252 |
| T11 | 5,808 | 2,259 | 12,721 | 17,911 |
| T17 | 1,453 | 1,895 | 5,350 | 7,081 |
| T26 | 6,056 | 14,732 | 6,856 | 23,112 |
| T28 | 9,615 | 7,525 | 5,196 | 16,557 |
| T38 | 2,700 | 931 | 26,188 | 29,601 |
| T39 | 1,437 | 4,278 | 6,659 | 41,636 |
| T44 | 12,772 | 7,572 | 19,126 | 18,418 |
| T46 | 10,033 | 3,286 | 18,540 | 31,244 |
| Total | 55,549 | 44,866 | 135,584 | 235,812 |

[Source data and fold identities](comparison.json) · [Image layers and masks](http://127.0.0.1:8765/research?area=context&thread=overlap#fields) · [Hypothesis and earlier draws](../../../docs/progress/threads/overlap.md)
