# Can local ranks recover recall without losing the T40 gain?

[Research map](../research-map.md) · Supervision and example selection · [Open in the dashboard](http://127.0.0.1:8765/research?area=examples&thread=five-local-ranking)

**Registered** · The matched examples contrasts satisfy admission. Hard weighting gains 0.731 pp Dice with centerline supervision and 0.312 pp without it, while recall falls in T01, T28 and T32 under both objectives. The registered spatial and ordered assignments use the available rows, preserve weight distributions and marked supervision, and isolate the assignment change at ten paired fits across five folds. All five training checks show substantially lower real-core concentration under spatial ranking than under either comparator. The ordered control makes this an informative test of whether spatial grouping adds value beyond regrouping alone. The bounded cost is justified for this exploratory question.

## What would distinguish the explanations?

Spatial ranking will improve equal-region overlap Dice over every registered control, including the active parent, ordered ranking and removal of hard weighting. Mean recall will exceed both active and ordered controls, with recovery against the parent in at least two of T01, T28 and T32.

Preserve every training row and weight. Compare ranking within image cores against the same group sizes in sample order, the original teacher ranks and removal of hard weighting.

[Trial protocol](../experiments/five-local-ranking/protocol.md) · [Matched inputs](../experiments/five-local-ranking/registration.json)

## Next decision

Complete every fit and seal both prediction grids before measuring agreement.

[Screened literature and proposals](../literature/examples/README.md) · [Screening decisions](../literature/examples/screening.json)

## Worklog

### Can local ranks recover recall without losing the T40 gain?

2026-12-17 · 17:46 UTC · Evidence review · [Full entry](../cycles/journal.md#five-local-ranking-screening)

The active model reached 48.81% Dice on nine reused drawings in five regions. Precision was 54.61% and recall 53.23%.

### Review the sampling comparison

2026-12-17 · 17:46 UTC · Investigator · [Full entry](../cycles/journal.md#five-local-ranking-admit)

The matched examples contrasts satisfy admission. Hard weighting gains 0.731 pp Dice with centerline supervision and 0.312 pp without it, while recall falls in T01, T28 and T32 under both objectives. The registered spatial and ordered assignments use the available rows, preserve weight distributions and marked supervision, and isolate the assignment change at ten paired fits across five folds. All five training checks show substantially lower real-core concentration under spatial ranking than under either comparator. The ordered control makes this an informative test of whether spatial grouping adds value beyond regrouping alone. The bounded cost is justified for this exploratory question.

### Local teacher ranks · 10 fits

2026-12-17 · 17:46 UTC · Registration · [Full entry](../cycles/journal.md#five-local-ranking-registered)

Locked primary spatial. Newly scored arms include spatial, ordered.

## Related questions

- [Can centerline supervision improve the joint classifier?](centerline-joint-t28-0.md)
