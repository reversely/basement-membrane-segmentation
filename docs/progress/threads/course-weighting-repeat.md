# Second draw · Recover long missed stretches

[Research map](../research-map.md) · Continuity and measurement · [Open in the dashboard](http://127.0.0.1:8765/research?area=morphology&thread=course-weighting-repeat)

**Supported** · Course changed Dice by +0.161 pp against the parent (+0.41% relative) and +0.224 pp against permuted. Mean longest missed length changed by -23.0 nm against the parent and -6.9 nm against permutation.

## What would distinguish the explanations?

Course weighting will again increase equal-region Dice and shorten mean longest missed runs against both comparators. Recovery and route preference should improve directionally. These data cannot establish that apparent gaps require anatomical reconnection.

Use qualifying W+E with uniform weights and a seeded within-field permutation of inverse-occupancy positive weights. Share training rows, classifier, scaling, features, tile geometry and total class weights across arms. Recompute occupancy for the new draw.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Permuted vs parent | T28 excluded · Overlapping grid · Draw 2 | 39.39% | 39.33% | -0.063 pp | -0.16% | -0.061 pp | +0.087 pp | 2/4 |
| Permuted vs parent | T28 excluded · Original grid · Draw 2 | 37.05% | 36.84% | -0.21 pp | -0.56% | -0.26 pp | -0.042 pp | 1/4 |
| Course vs parent | T28 excluded · Original grid · Draw 2 | 37.05% | 37.22% | +0.17 pp | +0.46% | +0.18 pp | +0.083 pp | 2/4 |
| Course vs permuted | T28 excluded · Original grid · Draw 2 | 36.84% | 37.22% | +0.38 pp | +1.02% | +0.44 pp | +0.13 pp | 3/4 |
| Course vs permuted | T28 excluded · Overlapping grid · Draw 2 | 39.33% | 39.55% | +0.22 pp | +0.57% | +0.29 pp | -0.11 pp | 3/4 |
| Course vs parent | T28 excluded · Overlapping grid · Draw 2 | 39.39% | 39.55% | +0.16 pp | +0.41% | +0.23 pp | -0.027 pp | 3/4 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| Course vs permuted | T28 excluded · Overlapping grid · Draw 2 | -0.24 pp | -0.40 pp | -2.40 pp | +7.29 pp |
| Course vs parent | T28 excluded · Overlapping grid · Draw 2 | -0.19 pp | -0.24 pp | -1.47 pp | -4.79 pp |

[Trial protocol](../experiments/course-weighting-repeat/protocol.md) · [Matched inputs](../experiments/course-weighting-repeat/registration.json) · [Measurements](../experiments/course-weighting-repeat/results.json)

## Observed outcomes

Negative values indicate shorter missed stretches. These are model omissions along the drawing.

| Region | vs uniform (nm) | vs permutation (nm) |
| --- | --- | --- |
| T01 | -76.2 | -7.5 |
| T24 | -23.7 | -22.1 |
| T32 | +10.5 | +10.8 |
| T40 | -2.7 | -8.9 |

[Source records](../../../artifacts/reports/inner01/grid-interventions.json)

## Next decision

Reopen only if independent review of the existing development fields identifies a reproducible class of annotated bends or faint stretches where weighting consistently rescues missed runs without worsening route selection. Review changed predictions outside drawings separately as unresolved unless adjudicated. Avoid forced reconnection because genuine basal-lamina gaps are possible.

[Screened literature and proposals](../literature/morphology/README.md) · [Screening decisions](../literature/morphology/screening.json)

## Worklog

### Replicate · Recover long missed stretches

2026-12-17 · 05:07 UTC · Investigator · [Full entry](../cycles/journal.md#model-investigations-decision-course-weighting)

Equal centreline weighting merits one independent pixel draw. Equal-region Dice rose from 39.35% to 39.78%, gaining 0.43 percentage points over W+E and 0.64 over permuted weights. Mean longest missed runs shortened by 15.38 and 23.06 nm respectively. Both comparisons support the geometry prediction. The modest effect and substantial field reversals make replication worthwhile before combining interventions.

### Result · Second draw · Recover long missed stretches

2026-12-17 · 05:21 UTC · Measured result · [Full entry](../cycles/journal.md#model-investigations-result-course-weighting-repeat)

Course changed Dice by +0.161 pp against the parent (+0.41% relative) and +0.224 pp against permuted. Mean longest missed length changed by -23.0 nm against the parent and -6.9 nm against permutation.

### Close · Second draw · Recover long missed stretches

2026-12-17 · 05:22 UTC · Investigator · [Full entry](../cycles/journal.md#model-investigations-decision-course-weighting-repeat)

Close centreline weighting as a standalone direction because of diminishing returns. The repeat supports the original prediction. Equal-region Dice rose by 0.161 percentage points over W+E and 0.224 points over permuted weights. Mean longest missed runs shortened by 23.02 and 6.93 nm respectively. Both endpoints improved against both comparators in three of four regions. However, both Dice advantages shrank from the first draw, and only four of eight fields improved on both endpoints against both comparators. These draws reuse the same images. The evidence supports a modest geometry-specific effect, with insufficient evidence for broader continuity improvement.

## Related questions

- [Recover long missed stretches](course-weighting.md)
- [Controlled combinations](interactions.md)
