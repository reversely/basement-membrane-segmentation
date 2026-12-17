# Three-shot CoFi transfer on lung TEM

[Complete protocol](../../cycles/model-investigations/prompt-transfer.md) · [Source investigator](../../cycles/model-investigations/references/cofi/review.json) · [Study registration](registration.json)

## Matched folds

| Excluded region | Training images | Held-out images | Training seed |
|---|---|---|---|
| T01 | T28, T38, T46 | T05, T11, T17 | 3290593215 |
| T24 | T39, T11, T46 | T26 | 1547273344 |
| T28 | T46, T17, T39 | T28 | 1193940678 |
| T32 | T28, T26, T11 | T38, T39 | 2413654365 |
| T40 | T11, T38, T26 | T44, T46 | 396704896 |

## Which points were allowed?

For each native field, evaluate the unpruned, published and protected prompt policies on the same coarse output and clean image. Also score the raw, area-filtered and extent-filtered maps. Report absolute and relative Dice changes, precision, recall and longest misses by region.

Compare protected against source for shorter missed stretches. Dice must reach both decoder controls. The separate common-score rule requires gains against archived overlap, the initiating model, the raw coarse mask and both decoder controls.
