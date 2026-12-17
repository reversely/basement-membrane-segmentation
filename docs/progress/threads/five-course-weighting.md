# Five regions · Recover long missed stretches

[Research map](../research-map.md) · Continuity and measurement · [Open in the dashboard](http://127.0.0.1:8765/research?area=morphology&thread=five-course-weighting)

**Registered** · Compare both grids in all five folds against the archived overlap score, a fresh logistic fit and the matched active control.

## What would distinguish the explanations?

Overlapping course will exceed archived W+E overlap in mean Dice and beat both fresh W+E and permuted overlap in Dice while shortening mean longest missed runs against both fresh comparators.

Use identical training pixels, classifier, scaling, features, tile geometry and class-weight totals across matched fits. Compare inverse occupancy per represented skeleton location with uniform W+E and seeded within-field permutation of the same positive weights.

[Trial protocol](../experiments/five-course-weighting/protocol.md) · [Matched inputs](../experiments/five-course-weighting/registration.json)

## Next decision

A nonpositive overlap Dice delta against archived W+E fails the primary comparison. A tie or loss against either fresh overlap comparator defeats the specific weighting claim. Without shorter missed runs against both fresh comparators, withhold the proposed mechanism even if Dice improves. Recurrence of the image 8 pattern of lower Dice and precision with longer omissions would restrict interpretation to a heterogeneous average benefit. If removing region 2 image 4 eliminates the missed-length advantage, regard continuity evidence as field-dependent. Auxiliary gains cannot rescue failed Dice comparisons.

[Screened literature and proposals](../literature/morphology/README.md) · [Screening decisions](../literature/morphology/screening.json)

## Worklog

### Test all regions · Recover long missed stretches

2026-12-17 · 05:21 UTC · Five-region assignment · [Full entry](../cycles/journal.md#model-investigations-assignment-course-weighting)

Equal centreline weighting raised equal-region Dice by 0.425 percentage points over W+E and 0.635 over permuted weights. Mean longest missed runs shortened by 15.38 and 23.06 nm respectively. The joint improvement supports testing geometry-specific weighting. Gains concentrate in regions 2 and 3, with small Dice losses in regions 1 and 4 against both comparators. Against W+E, recall rose 0.879 percentage points while precision fell 0.038. Region 4 image 8 is the critical counterexample. Dice fell 0.949 percentage points, precision fell 2.554 points and missed length increased 151.74 nm despite higher recall.

## Related questions

- [Recover long missed stretches](course-weighting.md)
- [Controlled combinations](interactions.md)
