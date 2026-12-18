# Which changes work together? · T28 excluded

[Research map](../research-map.md) · Experiment design and execution · [Open in the dashboard](http://127.0.0.1:8765/research?area=harness&thread=joint-t28-0)

**Supported** · The full combination changed Dice by +0.947 pp against head. 7 combinations beat the strongest single and every immediate subset.

## What would distinguish the explanations?

Predict a negative intermediate-depth × tanh interaction on Dice. Both may preferentially retain high-confidence positives, compounding missed detections in region four. Predict a positive skeleton-weighting × intermediate-depth interaction if skeleton emphasis restores weak true positives while retaining discrimination. Hard-example sampling may attenuate that benefit by concentrating training on ambiguous pixels. Overall, I predict the full combination will fail to reliably beat tanh alone.

Same original grid and training coordinates. Compare each of 16 cells with the parent, strongest single (head) and every immediate subset.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| course vs parent | T28 excluded · Original grid | 37.28% | 37.63% | +0.35 pp | +0.94% | -0.067 pp | +0.72 pp | 4/4 |
| course vs head | T28 excluded · Original grid | 40.48% | 37.63% | -2.85 pp | -7.04% | -7.56 pp | +0.21 pp | 1/4 |
| course-depth vs parent | T28 excluded · Original grid | 37.28% | 39.81% | +2.53 pp | +6.79% | +10.03 pp | +0.14 pp | 3/4 |
| course-depth vs head | T28 excluded · Original grid | 40.48% | 39.81% | -0.67 pp | -1.65% | +2.54 pp | -0.37 pp | 3/4 |
| course-depth-examples vs parent | T28 excluded · Original grid | 37.28% | 40.15% | +2.87 pp | +7.71% | +10.75 pp | -0.22 pp | 3/4 |
| course-depth-examples vs head | T28 excluded · Original grid | 40.48% | 40.15% | -0.33 pp | -0.81% | +3.25 pp | -0.73 pp | 3/4 |
| course-depth-head vs parent | T28 excluded · Original grid | 37.28% | 40.76% | +3.48 pp | +9.35% | +13.83 pp | -0.027 pp | 3/4 |
| course-depth-head vs head | T28 excluded · Original grid | 40.48% | 40.76% | +0.28 pp | +0.70% | +6.33 pp | -0.53 pp | 3/4 |
| course-examples vs parent | T28 excluded · Original grid | 37.28% | 37.92% | +0.64 pp | +1.71% | +0.042 pp | +0.93 pp | 4/4 |
| course-examples vs head | T28 excluded · Original grid | 40.48% | 37.92% | -2.56 pp | -6.33% | -7.45 pp | +0.43 pp | 1/4 |
| course-examples-head vs parent | T28 excluded · Original grid | 37.28% | 41.07% | +3.79 pp | +10.17% | +7.98 pp | -0.12 pp | 4/4 |
| course-examples-head vs head | T28 excluded · Original grid | 40.48% | 41.07% | +0.59 pp | +1.46% | +0.48 pp | -0.63 pp | 3/4 |
| course-head vs parent | T28 excluded · Original grid | 37.28% | 40.59% | +3.31 pp | +8.88% | +7.57 pp | +0.54 pp | 3/4 |
| course-head vs head | T28 excluded · Original grid | 40.48% | 40.59% | +0.11 pp | +0.28% | +0.073 pp | +0.036 pp | 3/4 |
| depth vs parent | T28 excluded · Original grid | 37.28% | 39.73% | +2.45 pp | +6.56% | +9.69 pp | +0.19 pp | 3/4 |
| depth vs head | T28 excluded · Original grid | 40.48% | 39.73% | -0.75 pp | -1.86% | +2.20 pp | -0.31 pp | 2/4 |
| depth-examples vs parent | T28 excluded · Original grid | 37.28% | 40.21% | +2.93 pp | +7.85% | +10.54 pp | -0.23 pp | 3/4 |
| depth-examples vs head | T28 excluded · Original grid | 40.48% | 40.21% | -0.27 pp | -0.67% | +3.04 pp | -0.73 pp | 2/4 |
| depth-examples-head vs parent | T28 excluded · Original grid | 37.28% | 41.27% | +3.99 pp | +10.71% | +13.36 pp | +0.25 pp | 3/4 |
| depth-examples-head vs head | T28 excluded · Original grid | 40.48% | 41.27% | +0.79 pp | +1.96% | +5.87 pp | -0.26 pp | 3/4 |
| depth-head vs parent | T28 excluded · Original grid | 37.28% | 40.63% | +3.35 pp | +8.99% | +13.29 pp | +0.29 pp | 3/4 |
| depth-head vs head | T28 excluded · Original grid | 40.48% | 40.63% | +0.15 pp | +0.37% | +5.80 pp | -0.21 pp | 3/4 |
| examples vs parent | T28 excluded · Original grid | 37.28% | 37.56% | +0.28 pp | +0.75% | +0.21 pp | +0.014 pp | 4/4 |
| examples vs head | T28 excluded · Original grid | 40.48% | 37.56% | -2.92 pp | -7.22% | -7.29 pp | -0.49 pp | 1/4 |
| examples-head vs parent | T28 excluded · Original grid | 37.28% | 41.03% | +3.75 pp | +10.05% | +8.12 pp | -0.47 pp | 4/4 |
| examples-head vs head | T28 excluded · Original grid | 40.48% | 41.03% | +0.55 pp | +1.35% | +0.62 pp | -0.97 pp | 2/4 |
| head vs parent | T28 excluded · Original grid | 37.28% | 40.48% | +3.20 pp | +8.59% | +7.50 pp | +0.51 pp | 3/4 |
| course-depth-examples-head vs parent | T28 excluded · Original grid | 37.28% | 41.43% | +4.15 pp | +11.13% | +13.39 pp | +0.36 pp | 3/4 |
| course-depth-examples-head vs head | T28 excluded · Original grid | 40.48% | 41.43% | +0.95 pp | +2.34% | +5.89 pp | -0.15 pp | 3/4 |

[Trial protocol](../experiments/joint-t28-0/protocol.md) · [Matched inputs](../experiments/joint-t28-0/registration.json) · [Measurements](../experiments/joint-t28-0/results.json)

## Next decision

Test whether morphological diversity among examples drives their positive interaction with head. Compare diverse versus morphologically redundant example sets with head enabled and disabled, using repeated paired training seeds and held-out specimens. Estimate the difference in Dice gains from diversity between the two head conditions.

## Worklog

### Identify interactions · joint-t28-0

2026-12-17 · 05:38 UTC · Interaction design · [Full entry](../cycles/journal.md#plan-joint-t28-0)

Skeleton-location weighting and intermediate features are promising complements. Weighting primarily improves recall (+0.00719), while intermediate features primarily improve precision (+0.09691). In the region where intermediate features lose the most recall (−0.17222), weighting independently recovers recall (+0.01218). Their combination could preserve spatial coverage while improving discrimination.

### Screen the interaction evidence · joint-t28-0

2026-12-17 · 05:38 UTC · Valency review · [Full entry](../cycles/journal.md#evidence-joint-t28-0)

All four candidates improve aggregate Dice over both parent and matched control. The tanh head is the strongest observed single against the parent (+0.03201), although its advantage over identity is only +0.00488. Intermediate features and tanh both sacrifice recall in region four. Skeleton weighting improves recall there, while hard examples show mixed regional effects.

### Result · Which changes work together? · T28 excluded

2026-12-17 · 06:15 UTC · Measured result · [Full entry](../cycles/journal.md#result-joint-t28-0)

The full combination changed Dice by +0.947 pp against head. 7 combinations beat the strongest single and every immediate subset.

### Combination eligibility · joint-t28-0

2026-12-17 · 06:15 UTC · Eligibility · [Full entry](../cycles/journal.md#transfer-screen-joint-t28-0)

examples-head gained at least +0.547 pp against the best single and each one-factor removal.

### Interpret the interactions · joint-t28-0

2026-12-17 · 06:15 UTC · Investigator · [Full entry](../cycles/journal.md#report-joint-t28-0)

The primary course-depth-examples-head achieved the highest Dice (0.414277), beating head, the best single (0.404807), by 0.009470. Precision increased by 0.058893 and recall decreased by 0.001501. All four additions were positive, with head contributing most (+0.012734), followed by examples (+0.006635), depth (+0.003559) and course (+0.001543). These are descriptive results without uncertainty estimates.

### Assess combinations on all regions · joint-t28-0

2026-12-17 · 06:16 UTC · Five-region assignment · [Full entry](../cycles/journal.md#transfer-plan-joint-t28-0)

7 candidates. The primary is examples-head. 55 fits are required after all single-factor results are released.

### Results · Five regions · Which combinations transfer?

2026-12-17 · 08:02 UTC · Measured result · [Full entry](../cycles/journal.md#transfer-result-joint-t28-0)

Primary result · overlap-examples-head reached 45.58% Dice. +1.995 pp against archive (+4.58% relative). 4 regions improved. -0.210 pp against the strongest required comparison, overlap-head. 6 of 7 combinations supported. Best supported secondary · overlap-course-depth-examples-head at 48.40% Dice, 53.83% precision and 53.06% recall.

### Interpret · Five regions · Which combinations transfer?

2026-12-17 · 08:03 UTC · Five-region interpretation · [Full entry](../cycles/journal.md#transfer-report-joint-t28-0)

The registered overlap-examples-head primary is unsupported. Dice reaches 0.4558 versus 0.4359 (+0.0200), but loses 0.0021 to head alone despite beating depth by 0.0029 and examples by 0.0204. Precision rises from 0.4464 to 0.5016 while recall falls from 0.5074 to 0.4915. Precision improves everywhere, recall only at T24. Dice improves in four regions, reversing at T28 (−0.0126). Missed stretches lengthen at T24 (+137 nm) and T32 (+134 nm).

## Related questions

- [Controlled combinations](interactions.md)
- [Recover long missed stretches](course-weighting.md)
- [Learning from difficult unmarked tissue](example-selection.md)
- [Does nonlinear feature mixing help?](nonlinear-head.md)
- [Which transformer block follows the drawing?](encoder-depth.md)
- [Five regions · Which combinations transfer?](five-joint-t28-0.md)
