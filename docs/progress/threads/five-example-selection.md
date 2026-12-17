# Five regions · Learning from difficult unmarked tissue

[Research map](../research-map.md) · Supervision and example selection · [Open in the dashboard](http://127.0.0.1:8765/research?area=examples&thread=five-example-selection)

**Discard** · 43.54% Dice across all five studied regions. -0.042 pp against archived overlap (-0.10% relative). Precision +0.345 pp, recall -0.367 pp. Dice increased in 3 of five regions.

## What would distinguish the explanations?

Overlapping hard will exceed archived W+E, fresh W+E and permuted overlap on equal-region Dice. Precision will exceed both fresh controls. A repeated image 4 loss against permutation accompanied by lower recall and faint reach would qualify even a mean win as a field-dependent tradeoff. A loss there against fresh W+E too would strengthen concern about suppressing useful membrane predictions.

Use identical folds, training coordinates, class mass, representation, fitting procedure and calibration protocol across fresh arms. Permute the same weights within each field to isolate score assignment. Fresh uniform W+E tests whether refitting explains an advantage over the archive. Keep archived overlap unchanged.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| overlap-hard vs original-archive | Fixed · Five regions | 41.04% | 43.54% | +2.50 pp | +6.10% | +4.92 pp | +0.20 pp | 4/5 |
| overlap-hard vs original-hard | Fixed · Five regions | 41.16% | 43.54% | +2.38 pp | +5.79% | +4.25 pp | +0.77 pp | 4/5 |
| overlap-hard vs original-linear | Fixed · Five regions | 41.07% | 43.54% | +2.47 pp | +6.01% | +4.87 pp | +0.17 pp | 4/5 |
| overlap-hard vs original-permuted | Fixed · Five regions | 41.04% | 43.54% | +2.51 pp | +6.11% | +5.04 pp | -0.14 pp | 4/5 |
| overlap-hard vs overlap-linear | Fixed · Five regions | 43.60% | 43.54% | -0.060 pp | -0.14% | +0.28 pp | -0.34 pp | 3/5 |
| overlap-hard vs overlap-permuted | Fixed · Five regions | 43.62% | 43.54% | -0.081 pp | -0.19% | +0.71 pp | -0.83 pp | 2/5 |
| overlap-hard vs overlap-archive | Fixed · Five regions | 43.59% | 43.54% | -0.042 pp | -0.096% | +0.34 pp | -0.37 pp | 3/5 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| overlap-hard vs original-archive | Fixed · Five regions | +3.89 pp | +6.35 pp | +0.69 pp | +13.33 pp |
| overlap-hard vs original-hard | Fixed · Five regions | +3.42 pp | +5.97 pp | +1.77 pp | +3.33 pp |
| overlap-hard vs original-linear | Fixed · Five regions | +3.86 pp | +6.37 pp | +0.62 pp | +10.48 pp |
| overlap-hard vs original-permuted | Fixed · Five regions | +4.34 pp | +6.51 pp | +2.75 pp | +15.83 pp |
| overlap-hard vs overlap-linear | Fixed · Five regions | +0.31 pp | +0.24 pp | +1.21 pp | +11.55 pp |
| overlap-hard vs overlap-permuted | Fixed · Five regions | +0.52 pp | +0.065 pp | +2.35 pp | +8.21 pp |
| overlap-hard vs overlap-archive | Fixed · Five regions | +0.43 pp | +0.19 pp | +1.21 pp | +14.05 pp |

[Trial protocol](../experiments/five-example-selection/protocol.md) · [Matched inputs](../experiments/five-example-selection/registration.json) · [Measurements](../experiments/five-example-selection/results.json)

## Next decision

Does hard-example selection preserve its route and omission benefits when recall is matched, particularly in T01 and T28? Compare prespecified operating points at matched recall and examine paired regional Dice, precision, P, F and omission lengths.

[Screened literature and proposals](../literature/examples/README.md) · [Screening decisions](../literature/examples/screening.json)

## Worklog

### Test all regions · Learning from difficult unmarked tissue

2026-12-17 · 05:21 UTC · Five-region assignment · [Full entry](../cycles/journal.md#model-investigations-assignment-example-selection)

Score-based weighting improved equal-region Dice by 0.279 percentage points over W+E and 0.779 points over permuted weights. Precision improved by 0.208 and 0.653 points respectively. Dice exceeded W+E in all four regions and six of eight fields. The strongest evidence supports a modest improvement in agreement with existing paint. Against W+E, recall barely changed, faint reach fell 0.362 points and Q10 fell 0.104 hits. Lower Err and displacement are encouraging auxiliary results. The fixed five-region comparison is warranted, with the development repeat kept separate.

### Result · Five regions · Learning from difficult unmarked tissue

2026-12-17 · 06:05 UTC · Measured result · [Full entry](../cycles/journal.md#model-investigations-result-five-example-selection)

43.54% Dice across all five studied regions. -0.042 pp against archived overlap (-0.10% relative). Precision +0.345 pp, recall -0.367 pp. Dice increased in 3 of five regions.

### Interpret · Five regions · Learning from difficult unmarked tissue

2026-12-17 · 06:05 UTC · Five-region interpretation · [Full entry](../cycles/journal.md#model-investigations-report-five-example-selection)

Across five equally weighted regions, overlap-hard slightly reduced Dice versus archived overlap (0.435439 versus 0.435856, Δ−0.000418). Precision rose 0.003445 and recall fell 0.003667. Route preference P rose 0.012143 and faint reach F rose 0.001933. Dice improved in T24 (+0.000157), T32 (+0.002892) and T40 (+0.006494), and declined in T01 (−0.004389) and T28 (−0.007242). Against matched permuted control and linear refit, Dice fell 0.000810 and 0.000605 respectively. Both comparisons also showed higher precision, lower recall and positive P and F differences.

## Related questions

- [Learning from difficult unmarked tissue](example-selection.md)
- [Controlled combinations](interactions.md)
- [Five regions · Which combinations transfer?](five-joint-t28-0.md)
