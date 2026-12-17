# Can annotated local references recover the correct course?

[Research map](../research-map.md) · Encoder and learned features · [Open in the dashboard](http://127.0.0.1:8765/research?area=representation&thread=five-local-references)

**Discard** · Compared with overlap-centerline-course-depth-examples-head · 48.81% → 36.64% Dice (-12.171 pp, -24.94% relative). Recovered recall and route preference in no target region. Failed Dice comparisons · overlap-archive, overlap-centerline-course-depth-examples-head, overlap-centerline-course-depth-head, overlap-late, overlap-paired, overlap-rank.

## What would distinguish the explanations?

The registered local primary, the equal average of ranked M and N, will achieve strictly higher unrounded equal-region Dice than every control and improve both recall and route preference over M in at least two of T01, T28 and T32.

Match source rows, projections and aggregation. Compare the nearest bank with pooled, displaced, rank-only, two-classifier and late-average controls.

## Why this comparison was opened

- Hard-example weighting changed mean Dice by +0.731 pp and recall by -0.977 pp.
- Regions losing recall and route preference despite higher precision · T01, T28, T32.
- The separate score-average control reached 52.30% Dice.

[Evidence and literature](../maps/reference-recognition.md) · [Study protocol](../cycles/training-references/protocol.md)

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| overlap-local vs overlap-centerline-course-depth-head | Five regions · Overlap | 48.08% | 36.64% | -11.44 pp | -23.80% | -16.60 pp | -9.75 pp | 0/5 |
| overlap-local vs overlap-late | Five regions · Overlap | 52.30% | 36.64% | -15.67 pp | -29.96% | -24.03 pp | -9.72 pp | 0/5 |
| overlap-local vs overlap-archive | Five regions · Overlap | 43.59% | 36.64% | -6.95 pp | -15.94% | -8.11 pp | -6.28 pp | 1/5 |
| overlap-local vs overlap-mean | Five regions · Overlap | 31.75% | 36.64% | +4.88 pp | +15.38% | +9.33 pp | -1.78 pp | 5/5 |
| overlap-local vs overlap-shift | Five regions · Overlap | 16.02% | 36.64% | +20.62 pp | +128.70% | +19.83 pp | +22.58 pp | 5/5 |
| overlap-local vs overlap-paired | Five regions · Overlap | 48.67% | 36.64% | -12.04 pp | -24.73% | -13.53 pp | -13.22 pp | 0/5 |
| overlap-local vs overlap-rank | Five regions · Overlap | 48.94% | 36.64% | -12.31 pp | -25.14% | -13.76 pp | -13.37 pp | 0/5 |
| overlap-local vs overlap-nearest | Five regions · Overlap | 20.48% | 36.64% | +16.15 pp | +78.85% | +20.24 pp | +2.00 pp | 5/5 |
| overlap-local vs overlap-centerline-course-depth-examples-head | Five regions · Overlap | 48.81% | 36.64% | -12.17 pp | -24.94% | -18.08 pp | -8.77 pp | 0/5 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| overlap-local vs overlap-centerline-course-depth-head | Five regions · Overlap | -18.33 pp | -8.31 pp | -6.32 pp | -3.99 pp |
| overlap-local vs overlap-late | Five regions · Overlap | -22.89 pp | -12.29 pp | -9.97 pp | -10.14 pp |
| overlap-local vs overlap-archive | Five regions · Overlap | -7.80 pp | -0.82 pp | -4.80 pp | -4.43 pp |
| overlap-local vs overlap-mean | Five regions · Overlap | +9.91 pp | -1.43 pp | +3.01 pp | +14.05 pp |
| overlap-local vs overlap-shift | Five regions · Overlap | +23.98 pp | +38.52 pp | +7.18 pp | +24.26 pp |
| overlap-local vs overlap-paired | Five regions · Overlap | -18.65 pp | -8.54 pp | -6.00 pp | -11.61 pp |
| overlap-local vs overlap-rank | Five regions · Overlap | -18.58 pp | -9.07 pp | -5.88 pp | -18.13 pp |
| overlap-local vs overlap-nearest | Five regions · Overlap | +20.08 pp | +21.18 pp | +10.24 pp | +20.24 pp |
| overlap-local vs overlap-centerline-course-depth-examples-head | Five regions · Overlap | -18.58 pp | -9.07 pp | -5.14 pp | -18.13 pp |

[Trial protocol](../experiments/five-local-references/protocol.md) · [Matched inputs](../experiments/five-local-references/registration.json) · [Measurements](../experiments/five-local-references/results.json)

[Score-triggered screening and next intervention](../cycles/training-references/references/screening.json)

## Observed outcomes

Changes are against the frozen classifier on the same fields. Shorter omissions are better.

| Region | Dice Δ | Precision Δ | Recall Δ | Route Δ | Omission Δ (nm) |
| --- | --- | --- | --- | --- | --- |
| T01 | -9.560 pp | -9.256 pp | -6.567 pp | +2.883 pp | 98.468 |
| T24 | -19.229 pp | -21.786 pp | -16.959 pp | -23.529 pp | 349.635 |
| T28 | -16.775 pp | -20.730 pp | -14.081 pp | -3.226 pp | 51.578 |
| T32 | -4.986 pp | -4.102 pp | -3.711 pp | +6.071 pp | 78.942 |
| T40 | -10.304 pp | -34.519 pp | -2.528 pp | -7.895 pp | 211.606 |

[Source records](../experiments/five-local-references/results.json)

## Next decision

Close · Close this exact proposal as infeasible before permutation. Zero of 100 permutations ran. Neither the predicted benefit nor its empirical rejection criterion was evaluated. No conclusion about native-edge accuracy follows.

[Screened literature and proposals](../literature/representation/README.md) · [Screening decisions](../literature/representation/screening.json)

**Withheld** · [Does retrieval add native edge evidence beyond complementary depths? On independent acquisition regions, compare frozen depth averaging with and without aligned retrieval and a shifted retrieval control at identical predicted area. Prespecify lower native edge error and shorter omission against both controls, using blinded independent boundary annotations and retaining route preference as a recognition endpoint.](../literature/agenda.md#after-five-local-references)

Close this exact proposal as infeasible before permutation. Zero of 100 permutations ran. Neither the predicted benefit nor its empirical rejection criterion was evaluated. No conclusion about native-edge accuracy follows.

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

### Can annotated local references recover the correct course?

2026-12-17 · 18:46 UTC · Measured result · [Full entry](../cycles/journal.md#five-local-references-result)

Recovered recall and route preference in no target region. Failed Dice comparisons · overlap-archive, overlap-centerline-course-depth-examples-head, overlap-centerline-course-depth-head, overlap-late, overlap-paired, overlap-rank.

### Can annotated local references recover the correct course?

2026-12-17 · 18:47 UTC · Interpretation · [Full entry](../cycles/journal.md#five-local-references-interpretation)

Reject the registered forecast. Local fusion failed six of nine Dice comparisons and recovered joint recall and route preference in zero of three triggered regions, against two required. Candidate-minus-control changes below are percentage points in Dice, precision, recall, P and faint reach, respectively, followed by relative Dice change and regional Dice wins out of five.

Weighted classifier −12.17, −18.08, −8.77, −5.14, −9.07 | −24.94% | 0
Unweighted classifier −11.44, −16.60, −9.75, −6.32, −8.31 | −23.80% | 0
Late depth average −15.67, −24.03, −9.72, −9.97, −12.29 | −29.96% | 0
Archived overlap −6.95, −8.11, −6.28, −4.80, −0.82 | −15.94% | 1
Mean similarity fusion +4.88, +9.33, −1.78, +3.01, −1.43 | +15.38% | 5
Shifted retrieval fusion +20.62, +19.83, +22.58, +7.18, +38.52 | +128.70% | 5
Paired classifiers −12.04, −13.53, −13.22, −6.00, −8.54 | −24.73% | 0
Ranked classifier −12.31, −13.76, −13.37, −5.88, −9.07 | −25.14% | 0
Retrieval alone +16.15, +20.24, +2.00, +10.24, +21.18 | +78.85% | 5

### Local examples from training drawings · propose

2026-12-17 · 18:48 UTC · Literature review · [Full entry](../cycles/journal.md#five-local-references-followup)

Test whether spatially coherent reference matches can resolve ambiguous classifier rankings. Patch querying supports candidate discovery, while non-local correlation suggests that relationships among matches may help distinguish continuous structures. The strongest counterevidence is local. Previous fusion lost 15.67 Dice points and 9.97 route-preference points against late depth averaging. Even where route preference improved against the weighted classifier, omission lengthened. Better retrieval alignment alone therefore provides little justification for another additive fusion test.

### Eligible for a feasibility check · Can annotated local references recover the correct course?

2026-12-17 · 18:48 UTC · Source decision · [Full entry](../cycles/journal.md#five-local-references-inputs)

The investigation requires recoverable reference matches and classifier maps linked to supplied images and drawn routes across five regions. Permuting existing coordinates produces a derived control without fabricating examples. Independent acquisition regions and blinded boundary annotations are reserved for a subsequent claim and are not required for this exploratory measurement.

### Can the proposed equal-area exchange draw its registered band from the frozen late masks?

2026-12-17 · 19:13 UTC · Feasibility · [Full entry](../cycles/journal.md#correspondence-capacity-proof)

The required band exceeds both selection budgets in every region.

### Can the proposed equal-area exchange draw its registered band from the frozen late masks?

2026-12-17 · 19:13 UTC · Reassessment · [Full entry](../cycles/journal.md#correspondence-capacity-review)

The controller’s infeasibility decision is correct. A symmetric 5% band requires at least floor(N/20) pixels on each side. The selected side binds in all nine fields and all five regions. Even rounding the requirement down, deployed regional shortfalls are T01 380,761, T24 79,134, T28 109,905, T32 219,572 and T40 282,104 pixels, totaling 1,071,476. Even the closest field has only 130,581 of 209,715 required pixels. At fixed 2% area, rounding selection up gives 83,887 per field, still 125,828 short. Regional shortfalls total 1,132,456, or 1,132,452 with independent field rounding.

## Related questions

- [Can centerline supervision improve the joint classifier?](centerline-joint-t28-0.md)
- [Can one head use two depths without losing T40?](five-split-depth.md)
- [Can the proposed equal-area exchange draw its registered band from the frozen late masks?](correspondence-capacity.md)
