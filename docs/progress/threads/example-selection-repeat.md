# Second draw · Learning from difficult unmarked tissue

[Research map](../research-map.md) · Supervision and example selection · [Open in the dashboard](http://127.0.0.1:8765/research?area=examples&thread=example-selection-repeat)

**Registered** · Repeat the same intervention and controls with new training pixels in every fold.

## What would distinguish the explanations?

On the independent draw, hard weighting will exceed both uniform and permuted weighting in equal-region Dice and precision.

Use the draw-specific uniform W+E parent and a within-field permutation of the hard weights. Hold training coordinates and class mass fixed across arms within the draw.

[Trial protocol](../experiments/example-selection-repeat/protocol.md) · [Matched inputs](../experiments/example-selection-repeat/registration.json)

## Next decision

Stop advancement if replicated Dice fails to exceed either control. A precision loss against either control leaves the precision prediction unsupported, and a tie fails to confirm it. If both predictions replicate, assess recurrent faint-reach and review-hit costs before deciding whether combination is warranted.

[Screened literature and proposals](../literature/examples/README.md) · [Screening decisions](../literature/examples/screening.json)

## Worklog

### Replicate · Learning from difficult unmarked tissue

2026-12-17 · 05:12 UTC · Investigator · [Full entry](../cycles/journal.md#model-investigations-decision-example-selection)

Score-based weighting merits one independent training-pixel draw. Equal-region Dice increased by 0.279 percentage points over uniform W+E and 0.779 over permuted weights. Precision improved by 0.208 and 0.653 points respectively, meeting both predictions. Dice improved over W+E in all four regions and six of eight fields. The gain is modest, but its regional breadth and superiority to both controls justify replication before combining interventions. Costs include a 0.362-point reduction in faint reach and 0.104 fewer Q10 hits against W+E. Recall was nearly unchanged overall despite substantial regional reversals.

## Related questions

- [Learning from difficult unmarked tissue](example-selection.md)
- [Controlled combinations](interactions.md)
