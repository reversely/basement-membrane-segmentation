# Five regions · Recover long missed stretches

[Research map](../research-map.md) · Continuity and measurement · [Open in the dashboard](http://127.0.0.1:8765/research?area=morphology&thread=five-course-weighting)

**Supported** · 44.20% Dice across all five studied regions. +0.618 pp against archived overlap (+1.42% relative). Precision +0.370 pp, recall +0.617 pp. Dice increased in 4 of five regions.

## What would distinguish the explanations?

Overlapping course will exceed archived W+E overlap in mean Dice and beat both fresh W+E and permuted overlap in Dice while shortening mean longest missed runs against both fresh comparators.

Use identical training pixels, classifier, scaling, features, tile geometry and class-weight totals across matched fits. Compare inverse occupancy per represented skeleton location with uniform W+E and seeded within-field permutation of the same positive weights.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| overlap-course vs original-archive | Fixed · Five regions | 41.04% | 44.20% | +3.16 pp | +7.71% | +4.95 pp | +1.18 pp | 5/5 |
| overlap-course vs original-course | Fixed · Five regions | 41.74% | 44.20% | +2.47 pp | +5.91% | +4.54 pp | +0.52 pp | 4/5 |
| overlap-course vs original-linear | Fixed · Five regions | 41.07% | 44.20% | +3.13 pp | +7.62% | +4.90 pp | +1.16 pp | 5/5 |
| overlap-course vs original-permuted | Fixed · Five regions | 40.88% | 44.20% | +3.32 pp | +8.12% | +4.99 pp | +1.40 pp | 5/5 |
| overlap-course vs overlap-linear | Fixed · Five regions | 43.60% | 44.20% | +0.60 pp | +1.37% | +0.30 pp | +0.65 pp | 4/5 |
| overlap-course vs overlap-permuted | Fixed · Five regions | 43.23% | 44.20% | +0.97 pp | +2.24% | +0.34 pp | +1.18 pp | 5/5 |
| overlap-course vs overlap-archive | Fixed · Five regions | 43.59% | 44.20% | +0.62 pp | +1.42% | +0.37 pp | +0.62 pp | 4/5 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| overlap-course vs original-archive | Fixed · Five regions | +3.58 pp | +6.05 pp | -2.21 pp | +2.78 pp |
| overlap-course vs original-course | Fixed · Five regions | +3.24 pp | +6.10 pp | -1.35 pp | +2.42 pp |
| overlap-course vs original-linear | Fixed · Five regions | +3.55 pp | +6.07 pp | -2.28 pp | -0.079 pp |
| overlap-course vs original-permuted | Fixed · Five regions | +3.76 pp | +6.25 pp | -2.65 pp | +10.63 pp |
| overlap-course vs overlap-linear | Fixed · Five regions | +0.001 pp | -0.053 pp | -1.68 pp | +0.99 pp |
| overlap-course vs overlap-permuted | Fixed · Five regions | +0.38 pp | -0.096 pp | -0.66 pp | +2.38 pp |
| overlap-course vs overlap-archive | Fixed · Five regions | +0.13 pp | -0.10 pp | -1.68 pp | +3.49 pp |

[Trial protocol](../experiments/five-course-weighting/protocol.md) · [Matched inputs](../experiments/five-course-weighting/registration.json) · [Measurements](../experiments/five-course-weighting/results.json)

## Next decision

Does correctly aligned morphology information improve Dice at matched precision while preserving route preference, faint reach and omission length, particularly in T40?

[Screened literature and proposals](../literature/morphology/README.md) · [Screening decisions](../literature/morphology/screening.json)

**Trigger absent** · [Training proposal · overlap-course](../literature/agenda.md#method-five-course-weighting)

Defer · None. Defer the screened hard-alternative route-ranking loss. Persistent route failures justify the concern, but the completed comparison supplies no evidence that hard alternative selection addresses their cause or preserves faint reach. The screened connectivity precedents remain indirect.

## Worklog

### Test all regions · Recover long missed stretches

2026-12-17 · 05:21 UTC · Five-region assignment · [Full entry](../cycles/journal.md#model-investigations-assignment-course-weighting)

Equal centreline weighting raised equal-region Dice by 0.425 percentage points over W+E and 0.635 over permuted weights. Mean longest missed runs shortened by 15.38 and 23.06 nm respectively. The joint improvement supports testing geometry-specific weighting. Gains concentrate in regions 2 and 3, with small Dice losses in regions 1 and 4 against both comparators. Against W+E, recall rose 0.879 percentage points while precision fell 0.038. Region 4 image 8 is the critical counterexample. Dice fell 0.949 percentage points, precision fell 2.554 points and missed length increased 151.74 nm despite higher recall.

### Result · Five regions · Recover long missed stretches

2026-12-17 · 05:43 UTC · Measured result · [Full entry](../cycles/journal.md#model-investigations-result-five-course-weighting)

44.20% Dice across all five studied regions. +0.618 pp against archived overlap (+1.42% relative). Precision +0.370 pp, recall +0.617 pp. Dice increased in 4 of five regions.

### Interpret · Five regions · Recover long missed stretches

2026-12-17 · 05:43 UTC · Five-region interpretation · [Full entry](../cycles/journal.md#model-investigations-report-five-course-weighting)

With equal region weights, overlap-course improved Dice from 0.435856 to 0.442036 versus archived overlap (+0.006180), with precision +0.003698 and recall +0.006165. Four of five regions improved, led by T28 (+0.012887) and T24 (+0.012695). Dice also improved against matched permuted (+0.009698) and linear refit (+0.005992). Against archive, route preference P fell 0.016825 and faint reach F fell 0.001030. Both also declined against permuted and refit. Omission length decreased in seven of nine fields.

### Match training precision · overlap-course

2026-12-17 · 06:05 UTC · Follow-up question · [Full entry](../cycles/journal.md#question-five-course-weighting)

overlap-archive/P · T01 -2.210 pp, T32 -3.571 pp, T40 -2.632 pp

### Research · Match training precision · overlap-course

2026-12-17 · 06:06 UTC · Valency review · [Full entry](../cycles/journal.md#screen-five-course-weighting)

Aligned morphology gained mean Dice against archive, refit and permutations, but equal-area route preference declined in T01, T32 and T40 against both archive and refit. Retained evidence supports examining this discrepancy. No supplied abstract establishes precision matching as a calibration test.

### Result · Match training precision · overlap-course

2026-12-17 · 06:28 UTC · Measured result · [Full entry](../cycles/journal.md#matched-result-five-course-weighting)

Validation Dice 44.13%, +0.820 pp against the matched control (+1.89% relative). Held-out precision changed by +0.459 pp. This is a threshold diagnostic.

### Interpret · Match training precision · overlap-course

2026-12-17 · 06:28 UTC · Investigator · [Full entry](../cycles/journal.md#matched-report-five-course-weighting)

Training precision was matched to the fresh logistic refit separately in each fold. Targets were T01 0.607960, T24 0.536167, T28 0.529009, T32 0.594273 and T40 0.524254. Ref it residuals were zero, and absolute residuals for aligned and permuted arms were below 0.000000316. Validation precision nevertheless increased by 0.004594 against permutations and 0.004106 against refit, with recall gains of 0.009494 and 0.004340. Mean Dice gained 0.008203 and 0.005214 respectively, satisfying the fixed overlap support criterion against both controls. Dice also gained 0.005401 against archive but declined 0.000779 against the original aligned operating point. This sensitivity analysis cannot select a new benchmark winner.

### Implementation review · match-five-course-weighting

2026-12-17 · 06:46 UTC · Eligibility · [Full entry](../cycles/journal.md#model-investigations-implementation-five-course-weighting)

None. Defer the screened hard-alternative route-ranking loss. Persistent route failures justify the concern, but the completed comparison supplies no evidence that hard alternative selection addresses their cause or preserves faint reach. The screened connectivity precedents remain indirect.

## Related questions

- [Recover long missed stretches](course-weighting.md)
- [Controlled combinations](interactions.md)
- [Five regions · Which combinations transfer?](five-joint-t28-0.md)
- [Match training precision · overlap-course](match-five-course-weighting.md)
