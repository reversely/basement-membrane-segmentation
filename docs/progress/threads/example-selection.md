# Learning from difficult unmarked tissue

[Research map](../research-map.md) · Supervision and example selection · [Open in the dashboard](http://127.0.0.1:8765/research?area=examples&thread=example-selection)

**Supported** · Hard changed Dice by +0.279 pp against the parent (+0.75% relative) and +0.779 pp against permuted. Precision changed by +0.208 pp against the parent and +0.653 pp against permuted.

## What would distinguish the explanations?

Emphasizing unmarked training pixels that score highly improves both Dice and precision over uniform weights and a within-field permutation.

Rank rows by the fitted parent from their own training split. Keep the same samples, class mass, scale and validation images in all three arms.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Permuted vs parent | T28 excluded · Original grid | 37.28% | 36.78% | -0.50 pp | -1.34% | -0.45 pp | -0.63 pp | 1/4 |
| Hard vs permuted | T28 excluded · Original grid | 36.78% | 37.56% | +0.78 pp | +2.12% | +0.65 pp | +0.65 pp | 3/4 |
| Hard vs parent | T28 excluded · Original grid | 37.28% | 37.56% | +0.28 pp | +0.75% | +0.21 pp | +0.014 pp | 4/4 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| Hard vs permuted | T28 excluded · Original grid | +1.04 pp | +0.37 pp | -0.080 pp | -5.62 pp |
| Hard vs parent | T28 excluded · Original grid | +0.13 pp | -0.36 pp | -0.048 pp | -10.42 pp |

[Trial protocol](../experiments/example-selection/protocol.md) · [Matched inputs](../experiments/example-selection/registration.json) · [Measurements](../experiments/example-selection/results.json)

## Next decision

Repeat all three arms using an independent training-pixel draw from the same images. Refit the scoring model for that draw and apply the original expected two-row selection weights. Preserve the original representation, fitting procedure, evaluation grid and equal-region aggregation. Report paired field and region results, separately auditing changed unmarked predictions, missed paint, faint reach and review hits. Assess replication before combining with centreline weighting. This measures sensitivity to pixel sampling within the development images.

[Screened literature and proposals](../literature/examples/README.md) · [Screening decisions](../literature/examples/screening.json)

**Measured** · [Emphasize high-scoring unmarked training pixels](../literature/agenda.md#example-selection)

Hard changed Dice by +0.279 pp against the parent (+0.75% relative) and +0.779 pp against permuted. Precision changed by +0.208 pp against the parent and +0.653 pp against permuted.

## Worklog

### Register three direct tests of the model

2026-12-17 · 00:00 ET · Design · [Full entry](../research-journal.md#2026-12-17--0000-et--register-three-direct-tests-of-the-model)

Three area workers screened Valency records for separate questions. All three comparisons use the same original W+E heads on the original grid, the same training pixels and four validation regions, excluding T28. Each reserves eight new fits. The fixed five-region overlap score would be an unmatched comparator here.

### Result · Learning from difficult unmarked tissue

2026-12-17 · 05:06 UTC · Measured result · [Full entry](../cycles/journal.md#model-investigations-result-example-selection)

Hard changed Dice by +0.279 pp against the parent (+0.75% relative) and +0.779 pp against permuted. Precision changed by +0.208 pp against the parent and +0.653 pp against permuted.

### Replicate · Learning from difficult unmarked tissue

2026-12-17 · 05:12 UTC · Investigator · [Full entry](../cycles/journal.md#model-investigations-decision-example-selection)

Score-based weighting merits one independent training-pixel draw. Equal-region Dice increased by 0.279 percentage points over uniform W+E and 0.779 over permuted weights. Precision improved by 0.208 and 0.653 points respectively, meeting both predictions. Dice improved over W+E in all four regions and six of eight fields. The gain is modest, but its regional breadth and superiority to both controls justify replication before combining interventions. Costs include a 0.362-point reduction in faint reach and 0.104 fewer Q10 hits against W+E. Recall was nearly unchanged overall despite substantial regional reversals.

### Test all regions · Learning from difficult unmarked tissue

2026-12-17 · 05:21 UTC · Five-region assignment · [Full entry](../cycles/journal.md#model-investigations-assignment-example-selection)

Score-based weighting improved equal-region Dice by 0.279 percentage points over W+E and 0.779 points over permuted weights. Precision improved by 0.208 and 0.653 points respectively. Dice exceeded W+E in all four regions and six of eight fields. The strongest evidence supports a modest improvement in agreement with existing paint. Against W+E, recall barely changed, faint reach fell 0.362 points and Q10 fell 0.104 hits. Lower Err and displacement are encouraging auxiliary results. The fixed five-region comparison is warranted, with the development repeat kept separate.

### Identify interactions · joint-t28-0

2026-12-17 · 05:38 UTC · Interaction design · [Full entry](../cycles/journal.md#plan-joint-t28-0)

Skeleton-location weighting and intermediate features are promising complements. Weighting primarily improves recall (+0.00719), while intermediate features primarily improve precision (+0.09691). In the region where intermediate features lose the most recall (−0.17222), weighting independently recovers recall (+0.01218). Their combination could preserve spatial coverage while improving discrimination.

### Result · Five regions · Learning from difficult unmarked tissue

2026-12-17 · 06:05 UTC · Measured result · [Full entry](../cycles/journal.md#model-investigations-result-five-example-selection)

43.54% Dice across all five studied regions. -0.042 pp against archived overlap (-0.10% relative). Precision +0.345 pp, recall -0.367 pp. Dice increased in 3 of five regions.

### Interpret · Five regions · Learning from difficult unmarked tissue

2026-12-17 · 06:05 UTC · Five-region interpretation · [Full entry](../cycles/journal.md#model-investigations-report-five-example-selection)

Across five equally weighted regions, overlap-hard slightly reduced Dice versus archived overlap (0.435439 versus 0.435856, Δ−0.000418). Precision rose 0.003445 and recall fell 0.003667. Route preference P rose 0.012143 and faint reach F rose 0.001933. Dice improved in T24 (+0.000157), T32 (+0.002892) and T40 (+0.006494), and declined in T01 (−0.004389) and T28 (−0.007242). Against matched permuted control and linear refit, Dice fell 0.000810 and 0.000605 respectively. Both comparisons also showed higher precision, lower recall and positive P and F differences.

### Result · Second draw · Learning from difficult unmarked tissue

2026-12-17 · 06:09 UTC · Measured result · [Full entry](../cycles/journal.md#model-investigations-result-example-selection-repeat)

Hard changed Dice by +0.365 pp against the parent (+0.99% relative) and +1.083 pp against permuted. Precision changed by +0.306 pp against the parent and +1.054 pp against permuted.

### Two training draws · example-selection-repeat

2026-12-17 · 07:31 UTC · Deferred · [Full entry](../cycles/journal.md#model-investigations-paired-example-selection-repeat-screen)

The screened prior requires a blinded, independent audit of unmarked training locations with positive, negative and unresolved judgments. No such adjudications are available.

## Related questions

- [Recover long missed stretches](course-weighting.md)
- [Does nonlinear feature mixing help?](nonlinear-head.md)
- [Finding faint stretches for review](retrieval.md)
- [Second draw · Learning from difficult unmarked tissue](example-selection-repeat.md)
- [Five regions · Learning from difficult unmarked tissue](five-example-selection.md)
- [Which changes work together? · T28 excluded](joint-t28-0.md)
