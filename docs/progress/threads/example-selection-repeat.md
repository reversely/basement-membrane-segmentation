# Second draw · Learning from difficult unmarked tissue

[Research map](../research-map.md) · Supervision and example selection · [Open in the dashboard](http://127.0.0.1:8765/research?area=examples&thread=example-selection-repeat)

**Supported** · Hard changed Dice by +0.365 pp against the parent (+0.99% relative) and +1.083 pp against permuted. Precision changed by +0.306 pp against the parent and +1.054 pp against permuted.

## What would distinguish the explanations?

On the independent draw, hard weighting will exceed both uniform and permuted weighting in equal-region Dice and precision.

Use the draw-specific uniform W+E parent and a within-field permutation of the hard weights. Hold training coordinates and class mass fixed across arms within the draw.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Permuted vs parent | T28 excluded · Original grid · Draw 2 | 37.05% | 36.33% | -0.72 pp | -1.94% | -0.75 pp | -0.31 pp | 0/4 |
| Hard vs permuted | T28 excluded · Original grid · Draw 2 | 36.33% | 37.41% | +1.08 pp | +2.98% | +1.05 pp | -0.31 pp | 4/4 |
| Hard vs parent | T28 excluded · Original grid · Draw 2 | 37.05% | 37.41% | +0.37 pp | +0.99% | +0.31 pp | -0.62 pp | 4/4 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| Hard vs permuted | T28 excluded · Original grid · Draw 2 | +0.54 pp | -0.64 pp | -1.47 pp | -1.04 pp |
| Hard vs parent | T28 excluded · Original grid · Draw 2 | -0.35 pp | -0.12 pp | -1.27 pp | +0.42 pp |

[Trial protocol](../experiments/example-selection-repeat/protocol.md) · [Matched inputs](../experiments/example-selection-repeat/registration.json) · [Measurements](../experiments/example-selection-repeat/results.json)

## Next decision

After reviewing positive-unlabeled segmentation methods, test a nonnegative positive-unlabeled risk estimator using painted pixels as positives and unmarked pixels as unlabeled. Prespecify a class-prior sensitivity range using training annotations and a blinded audit of sampled unmarked training locations. Freeze the representation, pixel coordinates, fitting budget and evaluation procedure. Evaluate both existing draws separately.

[Screened literature and proposals](../literature/examples/README.md) · [Screening decisions](../literature/examples/screening.json)

**Deferred** · [Development proposal · example-selection-repeat](../literature/agenda.md#method-example-selection-repeat)

The screened prior requires a blinded, independent audit of unmarked training locations with positive, negative and unresolved judgments. No such adjudications are available.

## Worklog

### Replicate · Learning from difficult unmarked tissue

2026-12-17 · 05:12 UTC · Investigator · [Full entry](../cycles/journal.md#model-investigations-decision-example-selection)

Score-based weighting merits one independent training-pixel draw. Equal-region Dice increased by 0.279 percentage points over uniform W+E and 0.779 over permuted weights. Precision improved by 0.208 and 0.653 points respectively, meeting both predictions. Dice improved over W+E in all four regions and six of eight fields. The gain is modest, but its regional breadth and superiority to both controls justify replication before combining interventions. Costs include a 0.362-point reduction in faint reach and 0.104 fewer Q10 hits against W+E. Recall was nearly unchanged overall despite substantial regional reversals.

### Result · Second draw · Learning from difficult unmarked tissue

2026-12-17 · 06:09 UTC · Measured result · [Full entry](../cycles/journal.md#model-investigations-result-example-selection-repeat)

Hard changed Dice by +0.365 pp against the parent (+0.99% relative) and +1.083 pp against permuted. Precision changed by +0.306 pp against the parent and +1.054 pp against permuted.

### Research · Second draw · Learning from difficult unmarked tissue

2026-12-17 · 06:10 UTC · Investigator · [Full entry](../cycles/journal.md#model-investigations-decision-example-selection-repeat)

Score-based weighting replicated its modest, geographically broad mask benefit. Equal-region Dice improved by 0.365 percentage points over W+E and 1.083 over permuted weights. Precision improved by 0.306 and 1.054 points respectively. Both predictions held on both pixel draws. Dice improved in all four regions and six of eight fields against both controls. However, field 6 lost Dice against W+E, and field 8 lost against both controls despite improved recall. Against W+E, recall fell 0.619 points, faint reach fell 0.124 points, route preference fell 1.265 points and recovery fell 0.352 points. Profile error improved by 0.154, while Q10 was essentially unchanged. Commission a focused review of incomplete-annotation learning to investigate whether uncertainty-aware supervision can preserve the mask benefit while reducing missed membrane. The two draws reuse the same images.

### Research · Second draw · Learning from difficult unmarked tissue

2026-12-17 · 06:10 UTC · Valency review · [Full entry](../cycles/journal.md#model-investigations-review-example-selection-repeat)

Three distinct relevant studies support treating unmarked pixels as potentially positive. They offer complementary approaches to class-prior estimation, background discrimination and uncertainty over plausible masks. The local precision and Dice gains alongside reduced recall, faint reach and route preference justify testing whether hard supervision suppresses plausible membrane.

### Two training draws · example-selection-repeat

2026-12-17 · 07:31 UTC · Deferred · [Full entry](../cycles/journal.md#model-investigations-paired-example-selection-repeat-screen)

The screened prior requires a blinded, independent audit of unmarked training locations with positive, negative and unresolved judgments. No such adjudications are available.

## Related questions

- [Learning from difficult unmarked tissue](example-selection.md)
- [Controlled combinations](interactions.md)
