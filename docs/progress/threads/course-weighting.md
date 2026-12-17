# Recover long missed stretches

[Research map](../research-map.md) · Continuity and measurement · [Open in the dashboard](http://127.0.0.1:8765/research?area=morphology&thread=course-weighting)

**Supported** · Course changed Dice by +0.425 pp against the parent (+1.08% relative) and +0.635 pp against permuted. Mean longest missed length changed by -15.4 nm against the parent and -23.1 nm against permutation.

## What would distinguish the explanations?

Giving represented centerline locations equal training weight improves Dice and shortens the mean longest missed stretch compared with both uniform and permuted weights.

Match training coordinates and class mass in every field. Permute only the positive weights within each training image. Compare both changes on original and overlapping grids.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Permuted vs parent | T28 excluded · Overlapping grid | 39.35% | 39.14% | -0.21 pp | -0.53% | -0.17 pp | -0.39 pp | 0/4 |
| Permuted vs parent | T28 excluded · Original grid | 37.28% | 37.17% | -0.11 pp | -0.30% | -0.26 pp | +0.11 pp | 1/4 |
| Course vs parent | T28 excluded · Original grid | 37.28% | 37.63% | +0.35 pp | +0.94% | -0.067 pp | +0.72 pp | 4/4 |
| Course vs permuted | T28 excluded · Original grid | 37.17% | 37.63% | +0.46 pp | +1.24% | +0.19 pp | +0.61 pp | 3/4 |
| Course vs permuted | T28 excluded · Overlapping grid | 39.14% | 39.78% | +0.64 pp | +1.62% | +0.13 pp | +1.27 pp | 2/4 |
| Course vs parent | T28 excluded · Overlapping grid | 39.35% | 39.78% | +0.43 pp | +1.08% | -0.038 pp | +0.88 pp | 2/4 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| Course vs permuted | T28 excluded · Overlapping grid | +0.14 pp | +0.23 pp | +0.38 pp | +6.25 pp |
| Course vs parent | T28 excluded · Overlapping grid | +0.18 pp | +0.059 pp | +0.47 pp | +2.50 pp |

[Trial protocol](../experiments/course-weighting/protocol.md) · [Matched inputs](../experiments/course-weighting/registration.json) · [Measurements](../experiments/course-weighting/results.json)

## Observed outcomes

Negative values indicate shorter missed stretches. These are model omissions along the drawing.

| Region | vs uniform (nm) | vs permutation (nm) |
| --- | --- | --- |
| T01 | -9.3 | -32.2 |
| T24 | -94.4 | -98.2 |
| T32 | -32.8 | -37.4 |
| T40 | +74.9 | +75.6 |

[Source records](../../../artifacts/reports/inner01/grid-interventions.json)

## Next decision

Repeat all three arms with an independent training-pixel draw from the same development images. Preserve the original evaluation and equal-region aggregation. Report Dice, precision, recall, longest missed runs and shared-site endpoints. Inspect actual bends and changed predictions outside drawings, treating unmarked tissue as unknown. Examine image 8 specifically, where missed length increased 151.74 nm and precision fell 2.55 percentage points despite higher recall. Check whether region 2 again dominates missed-length improvement. In region 3, image 5 shortened misses despite slightly lower Dice, while image 6 improved Dice without shortening misses. Region 1 also lost a little Dice.

[Screened literature and proposals](../literature/morphology/README.md) · [Screening decisions](../literature/morphology/screening.json)

**Measured** · [Give represented centreline locations equal training weight](../literature/agenda.md#course-weighting)

Course changed Dice by +0.425 pp against the parent (+1.08% relative) and +0.635 pp against permuted. Mean longest missed length changed by -15.4 nm against the parent and -23.1 nm against permutation.

## Worklog

### Start two matched training comparisons

2026-12-16 · 23:44 ET · Training · [Full entry](../research-journal.md#2026-12-16--2344-et--start-two-matched-training-comparisons)

Commit e4d06d6 fixed two exploratory protocols before either trial started. With T40 excluded, compare a training-region histogram reference with affine scaling and unchanged encoder input. The two altered arms require 56 field encodings, eight matched fits and fourteen predictions. Only the frozen encoder sees the intensity change. Clipping and merged gray levels are retained in every transformation record.

### Course weighting helped on average and lengthened one region's gaps

2026-12-16 · 23:53 ET · Result · [Full entry](../research-journal.md#2026-12-16--2353-et--course-weighting-helped-on-average-and-lengthened-one-regions-gaps)

With T28 excluded, eight fits completed on the original training draw. On the overlapping grid, Dice rose from 39.354% to 39.780% (+0.425 points, +1.08% relative). The gain over the shuffled weights was 0.635 points. Versus uniform weights, precision fell 0.038 points and recall increased 0.879 points. Mean longest omission fell 15.4 nm relative to uniform weights and 23.1 nm relative to shuffled weights. Both registered checks passed.

### Replicate · Recover long missed stretches

2026-12-17 · 05:07 UTC · Investigator · [Full entry](../cycles/journal.md#model-investigations-decision-course-weighting)

Equal centreline weighting merits one independent pixel draw. Equal-region Dice rose from 39.35% to 39.78%, gaining 0.43 percentage points over W+E and 0.64 over permuted weights. Mean longest missed runs shortened by 15.38 and 23.06 nm respectively. Both comparisons support the geometry prediction. The modest effect and substantial field reversals make replication worthwhile before combining interventions.

### Test all regions · Recover long missed stretches

2026-12-17 · 05:21 UTC · Five-region assignment · [Full entry](../cycles/journal.md#model-investigations-assignment-course-weighting)

Equal centreline weighting raised equal-region Dice by 0.425 percentage points over W+E and 0.635 over permuted weights. Mean longest missed runs shortened by 15.38 and 23.06 nm respectively. The joint improvement supports testing geometry-specific weighting. Gains concentrate in regions 2 and 3, with small Dice losses in regions 1 and 4 against both comparators. Against W+E, recall rose 0.879 percentage points while precision fell 0.038. Region 4 image 8 is the critical counterexample. Dice fell 0.949 percentage points, precision fell 2.554 points and missed length increased 151.74 nm despite higher recall.

### Result · Second draw · Recover long missed stretches

2026-12-17 · 05:21 UTC · Measured result · [Full entry](../cycles/journal.md#model-investigations-result-course-weighting-repeat)

Course changed Dice by +0.161 pp against the parent (+0.41% relative) and +0.224 pp against permuted. Mean longest missed length changed by -23.0 nm against the parent and -6.9 nm against permutation.

### Identify interactions · joint-t28-0

2026-12-17 · 05:38 UTC · Interaction design · [Full entry](../cycles/journal.md#plan-joint-t28-0)

Skeleton-location weighting and intermediate features are promising complements. Weighting primarily improves recall (+0.00719), while intermediate features primarily improve precision (+0.09691). In the region where intermediate features lose the most recall (−0.17222), weighting independently recovers recall (+0.01218). Their combination could preserve spatial coverage while improving discrimination.

### Result · Five regions · Recover long missed stretches

2026-12-17 · 05:43 UTC · Measured result · [Full entry](../cycles/journal.md#model-investigations-result-five-course-weighting)

44.20% Dice across all five studied regions. +0.618 pp against archived overlap (+1.42% relative). Precision +0.370 pp, recall +0.617 pp. Dice increased in 4 of five regions.

### Interpret · Five regions · Recover long missed stretches

2026-12-17 · 05:43 UTC · Five-region interpretation · [Full entry](../cycles/journal.md#model-investigations-report-five-course-weighting)

With equal region weights, overlap-course improved Dice from 0.435856 to 0.442036 versus archived overlap (+0.006180), with precision +0.003698 and recall +0.006165. Four of five regions improved, led by T28 (+0.012887) and T24 (+0.012695). Dice also improved against matched permuted (+0.009698) and linear refit (+0.005992). Against archive, route preference P fell 0.016825 and faint reach F fell 0.001030. Both also declined against permuted and refit. Omission length decreased in seven of nine fields.

## Related questions

- [Overlapping encoder tiles](overlap.md)
- [Finding faint stretches for review](retrieval.md)
- [Controlled combinations](interactions.md)
- [Which tile prediction is right?](contributors.md)
- [Second draw · Recover long missed stretches](course-weighting-repeat.md)
- [Five regions · Recover long missed stretches](five-course-weighting.md)
- [Which changes work together? · T28 excluded](joint-t28-0.md)
