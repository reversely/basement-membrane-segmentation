# Wider native support

[Research map](../research-map.md) · Image context and tiling · [Open in the dashboard](http://127.0.0.1:8765/research?area=context&thread=native)

**Mixed** · W improved Dice and precision while losing marked pixels. It remains the common comparator. The directional refit criterion was not met.

## What would distinguish the explanations?

Surrounding tissue helps distinguish plausible dark lines from the drawn membrane.

Compare intensity and 50 and 100 nm moments with the same channels plus 250 and 500 nm moments.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| W vs L | Fixed benchmark | 9.10% | 16.36% | +7.26 pp | +79.78% | +5.73 pp | -44.58 pp | 5/5 |

[native02 / results.json](../../../artifacts/reports/native02/results.json)

## Next decision

Separate changes caused by a narrower calibrated mask from lost rank or displacement on the same reference sites.

[Screened literature and proposals](../literature/context/README.md) · [Screening decisions](../literature/context/screening.json)

## Worklog

### Establishing the reference

2026-12-16 · Original benchmark · Result · [Full entry](../research-journal.md#2026-12-16--original-benchmark--establishing-the-reference)

Can a model trace the basal lamina across magnifications without losing the course a reader needs to measure? We evaluate both questions against the same human lung TEM fields. Whole-field Dice, precision and recall quantify overlap with the drawing. Route, placement and review measurements help explain why overlap changed.

### Checking the source of recognition gains

2026-12-16 · 20:16 ET · Diagnosis · [Full entry](../research-journal.md#2026-12-16--2016-et--checking-the-source-of-recognition-gains)

The evaluator compares low-contrast losses against the same reference normals. A missed location may have a strong response outside the allowed corridor, or the response may have fallen below the area cutoff. Those explanations call for different next experiments.

### Completing the 80 development fits

2026-12-16 · 20:28 ET · Result · [Full entry](../research-journal.md#2026-12-16--2028-et--completing-the-80-development-fits)

All five searches completed their four validation folds. W+E led four searches. E alone led the T01 search by just 0.069 percentage points. These are development results, so they cannot establish improvement over the 41.04% held-out benchmark.

### Reopening the recall losses

2026-12-16 · 21:02 ET · Diagnosis · [Full entry](../research-journal.md#2026-12-16--2102-et--reopening-the-recall-losses)

The first investigation flagged higher Dice with lower recall and stopped before tracing those losses. Completing that check opened a brightness comparison in all five searches for W. With T40 sealed the same pattern also recurred for W+E against W.

### Distinguishing narrower masks from lost courses

2026-12-16 · 21:52 ET · Diagnosis · [Full entry](../research-journal.md#2026-12-16--2152-et--distinguishing-narrower-masks-from-lost-courses)

The local brightness channel increased native Dice and reduced recall in all five searches. The next check follows lost painted pixels and sampled sites back to the same locations on the original image. It uses all 43 local-scaling comparisons in inner01, including the separate joint experiment. These are repeated uses of nine fields.

## Related questions

- [Local brightness on native features](brightness.md)
- [Frozen features and local context](encoder.md)
