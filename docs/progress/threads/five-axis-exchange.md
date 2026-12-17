# Does a transposed view add recognition beyond either orientation alone?

[Research map](../research-map.md) · Encoder and learned features · [Open in the dashboard](http://127.0.0.1:8765/research?area=representation&thread=five-axis-exchange)

**Registered** · All three admission gates pass. Overlap improves equal-region Dice by 1.610 points and recall by 2.002 points, with joint gains in all five regions. Against block 6, the late average gains 2.578 and 3.497 Dice points while increasing mean omission by 165.052 and 71.335 nm on original and overlap grids respectively. T01 and T28 lose recall on both grids. T32 also loses 0.226 precision points with overlap. These persistent failures motivate testing orientation complementarity independently of grid placement and depth averaging. The nine fields, five exclusions, frozen heads, acquired and transpose controls, and shared-cutoff evaluation support the controlled exploratory comparison. Retain the prescribed 3,249 additional encoder passes and all existing limits.

## What would distinguish the explanations?

The completed-logit mean will strictly outperform both individual orientations in equal-region overlap Dice, with distributed gains against acquired that survive the shared cutoff and original-grid comparison, without lower overlap recall or longer mean chain omissions.

Compare the mean with each orientation alone, then freeze the acquired cutoff.

## Why this comparison was opened

- Overlap changed Dice by +1.610 pp and recall by +2.002 pp.
- Both rose in T01, T24, T28, T32, T40.
- Against block 6 the average lost recall on both grids in T01, T28.
- Original vs block 6 · Dice +2.578 pp · Longest omission +165.05 nm.
- Overlap vs block 6 · Dice +3.497 pp · Longest omission +71.34 nm.

[Evidence and literature](../maps/orientation.md) · [Study protocol](../cycles/axis-exchange/protocol.md)

[Trial protocol](../experiments/five-axis-exchange/protocol.md) · [Matched inputs](../experiments/five-axis-exchange/registration.json)

[Score-triggered screening and next intervention](../cycles/axis-exchange/orientation/screening.json)

## Next decision

Verify all measurements after the prediction lock.

[Screened literature and proposals](../literature/representation/README.md) · [Screening decisions](../literature/representation/screening.json)

## Worklog

### Does a transposed view add recognition beyond either orientation alone?

2026-12-17 · 20:42 UTC · Evidence review · [Full entry](../cycles/journal.md#five-axis-exchange-screening)

Overlap changed Dice by +1.610 pp and recall by +2.002 pp.

### Assess Does a transposed view add recognition beyond either orientation alone?

2026-12-17 · 20:42 UTC · Investigator · [Full entry](../cycles/journal.md#five-axis-exchange-assignment)

All three admission gates pass. Overlap improves equal-region Dice by 1.610 points and recall by 2.002 points, with joint gains in all five regions. Against block 6, the late average gains 2.578 and 3.497 Dice points while increasing mean omission by 165.052 and 71.335 nm on original and overlap grids respectively. T01 and T28 lose recall on both grids. T32 also loses 0.226 precision points with overlap. These persistent failures motivate testing orientation complementarity independently of grid placement and depth averaging. The nine fields, five exclusions, frozen heads, acquired and transpose controls, and shared-cutoff evaluation support the controlled exploratory comparison. Retain the prescribed 3,249 additional encoder passes and all existing limits.

### Test a second orientation on the same pixels

2026-12-17 · 20:43 UTC · Registration · [Full entry](../cycles/journal.md#five-axis-exchange-registration)

The completed-logit mean will strictly outperform both individual orientations in equal-region overlap Dice, with distributed gains against acquired that survive the shared cutoff and original-grid comparison, without lower overlap recall or longer mean chain omissions.

## Related questions

- [Can one head use two depths without losing T40?](five-split-depth.md)
