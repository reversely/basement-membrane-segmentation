# Which changes work together? · T28 excluded

[Research map](../research-map.md) · Experiment design and execution · [Open in the dashboard](http://127.0.0.1:8765/research?area=harness&thread=joint-t28-0)

**Registered** · 44 additional fits. All four candidates improve aggregate Dice over both parent and matched control. The tanh head is the strongest observed single against the parent (+0.03201), although its advantage over identity is only +0.00488. Intermediate features and tanh both sacrifice recall in region four. Skeleton weighting improves recall there, while hard examples show mixed regional effects.

## What would distinguish the explanations?

Predict a negative intermediate-depth × tanh interaction on Dice. Both may preferentially retain high-confidence positives, compounding missed detections in region four. Predict a positive skeleton-weighting × intermediate-depth interaction if skeleton emphasis restores weak true positives while retaining discrimination. Hard-example sampling may attenuate that benefit by concentrating training on ambiguous pixels. Overall, I predict the full combination will fail to reliably beat tanh alone.

Same original grid and training coordinates. Compare each of 16 cells with the parent, strongest single (head) and every immediate subset.

[Trial protocol](../experiments/joint-t28-0/protocol.md) · [Matched inputs](../experiments/joint-t28-0/registration.json)

## Next decision

Require a positive change over the strongest single and every single-factor removal.

## Worklog

### Identify interactions · joint-t28-0

2026-12-17 · 05:38 UTC · Interaction design · [Full entry](../cycles/journal.md#plan-joint-t28-0)

Skeleton-location weighting and intermediate features are promising complements. Weighting primarily improves recall (+0.00719), while intermediate features primarily improve precision (+0.09691). In the region where intermediate features lose the most recall (−0.17222), weighting independently recovers recall (+0.01218). Their combination could preserve spatial coverage while improving discrimination.

### Screen the interaction evidence · joint-t28-0

2026-12-17 · 05:38 UTC · Valency review · [Full entry](../cycles/journal.md#evidence-joint-t28-0)

All four candidates improve aggregate Dice over both parent and matched control. The tanh head is the strongest observed single against the parent (+0.03201), although its advantage over identity is only +0.00488. Intermediate features and tanh both sacrifice recall in region four. Skeleton weighting improves recall there, while hard examples show mixed regional effects.

## Related questions

- [Controlled combinations](interactions.md)
- [Recover long missed stretches](course-weighting.md)
- [Learning from difficult unmarked tissue](example-selection.md)
- [Does nonlinear feature mixing help?](nonlinear-head.md)
- [Which transformer block follows the drawing?](encoder-depth.md)
