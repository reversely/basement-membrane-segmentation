# Can annotated local references recover the correct course?

[Research map](../research-map.md) · Encoder and learned features · [Open in the dashboard](http://127.0.0.1:8765/research?area=representation&thread=five-local-references)

**Registered** · The matched comparison supports admission. M improved equal-region Dice by 0.731 percentage points and precision by 1.476 points, while recall fell 0.977 points and route preference fell 1.180 points. T01, T28 and T32 meet the joint failure criterion, exceeding the required two regions. T28 also lost 0.307 Dice points. The cutoff-independent route losses motivate testing whether spatially aligned local references recover missed courses. This question is distinct from depth averaging, hidden-interval completion and prompted segmentation. The nine drawings, frozen features, regional exclusions and nine competing controls support a controlled exploratory comparison.

## What would distinguish the explanations?

The registered local primary, the equal average of ranked M and N, will achieve strictly higher unrounded equal-region Dice than every control and improve both recall and route preference over M in at least two of T01, T28 and T32.

Match source rows, projections and aggregation. Compare the nearest bank with pooled, displaced, rank-only, two-classifier and late-average controls.

## Why this comparison was opened

- Hard-example weighting changed mean Dice by +0.731 pp and recall by -0.977 pp.
- Regions losing recall and route preference despite higher precision · T01, T28, T32.
- The separate score-average control reached 52.30% Dice.

[Evidence and literature](../maps/reference-recognition.md) · [Study protocol](../cycles/training-references/protocol.md)

[Trial protocol](../experiments/five-local-references/protocol.md) · [Matched inputs](../experiments/five-local-references/registration.json)

[Score-triggered screening and next intervention](../cycles/training-references/references/screening.json)

## Next decision

Verify all measurements after the prediction lock.

[Screened literature and proposals](../literature/representation/README.md) · [Screening decisions](../literature/representation/screening.json)

## Worklog

### Can annotated local references recover the correct course?

2026-12-17 · 18:19 UTC · Evidence review · [Full entry](../cycles/journal.md#five-local-references-screening)

Hard-example weighting changed mean Dice by +0.731 pp and recall by -0.977 pp.

### Assess Can annotated local references recover the correct course?

2026-12-17 · 18:19 UTC · Investigator · [Full entry](../cycles/journal.md#five-local-references-assignment)

The matched comparison supports admission. M improved equal-region Dice by 0.731 percentage points and precision by 1.476 points, while recall fell 0.977 points and route preference fell 1.180 points. T01, T28 and T32 meet the joint failure criterion, exceeding the required two regions. T28 also lost 0.307 Dice points. The cutoff-independent route losses motivate testing whether spatially aligned local references recover missed courses. This question is distinct from depth averaging, hidden-interval completion and prompted segmentation. The nine drawings, frozen features, regional exclusions and nine competing controls support a controlled exploratory comparison.

### Local examples from training drawings

2026-12-17 · 18:19 UTC · Registration · [Full entry](../cycles/journal.md#five-local-references-registration)

The registered local primary, the equal average of ranked M and N, will achieve strictly higher unrounded equal-region Dice than every control and improve both recall and route preference over M in at least two of T01, T28 and T32.

## Related questions

- [Can centerline supervision improve the joint classifier?](centerline-joint-t28-0.md)
- [Can one head use two depths without losing T40?](five-split-depth.md)
