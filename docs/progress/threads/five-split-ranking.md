# Do separate depth projections and local ranks reinforce each other?

[Research map](../research-map.md) · Classifier and optimization · [Open in the dashboard](http://127.0.0.1:8765/research?area=classifier&thread=five-split-ranking)

**Closed** · Representation changed Dice by +2.966 pp. The required comparisons failed against overlap-late. Sampling changed Dice by -0.256 pp. The required comparisons failed against overlap-centerline-course-depth-examples-head, overlap-centerline-depth-examples-head, overlap-ordered.

## What would distinguish the explanations?

Beat every required control on equal-region overlap Dice.

Compare the joint change with both successful singles and their shared parent. Measure the difference between the observed joint gain and the sum of both individual gains.

## Next decision

The admission criterion failed.

[Screened literature and proposals](../literature/classifier/README.md) · [Screening decisions](../literature/classifier/screening.json)

## Worklog

### Do separate depth projections and local ranks reinforce each other?

2026-12-17 · 18:24 UTC · Evidence review · [Full entry](../cycles/journal.md#five-split-ranking-screening)

Representation changed Dice by +2.966 pp. The required comparisons failed against overlap-late.

## Related questions

- [Can centerline supervision improve the joint classifier?](centerline-joint-t28-0.md)
- [Can one head use two depths without losing T40?](five-split-depth.md)
- [Can local ranks recover recall without losing the T40 gain?](five-local-ranking.md)
