# Can one head use two depths without losing T40?

[Research map](../research-map.md) · Encoder and learned features · [Open in the dashboard](http://127.0.0.1:8765/research?area=representation&thread=five-split-depth)

**Registered** · Admit the registered 15-fit comparison. Block 6 raises mean Dice by 1.417 points with centerline supervision and 2.054 without it, while recall falls in T24, T32 and T40 under both objectives. T46 particularly motivates preserving separate projections because block 12 improves both precision and recall there. The two frozen depths, matched training evidence and released heads support the exact intervention. Five fits each for split, reversed assignment and early averaging distinguish routing, initialization sensitivity and premature mixing. The frozen late ensemble adds no fits. This is an informative use of the budget on the reused panel.

## What would distinguish the explanations?

The fixed 8+8 split will beat the parent and every required comparator on unrounded equal-region overlap Dice. Against the parent, T38 and T46 recall will increase under both calibration rules, T46 Dice will improve, and neither T32 nor T40 will lose regional Dice. Reversed assignment will retain a positive gain over the parent.

Keep 16 hidden units. Compare the split against both single depths, averaging before the head and averaging two trained outputs. Reverse the split to check initialization.

[Trial protocol](../experiments/five-split-depth/protocol.md) · [Matched inputs](../experiments/five-split-depth/registration.json)

## Next decision

Complete every fit and seal both prediction grids before measuring agreement.

[Screened literature and proposals](../literature/representation/README.md) · [Screening decisions](../literature/representation/screening.json)

## Worklog

### Can one head use two depths without losing T40?

2026-12-17 · 16:35 UTC · Evidence review · [Full entry](../cycles/journal.md#five-split-depth-screening)

The active model reached 48.81% Dice on nine reused drawings in five regions. Precision was 54.61% and recall 53.23%.

### Review the representation comparison

2026-12-17 · 16:35 UTC · Investigator · [Full entry](../cycles/journal.md#five-split-depth-admit)

Admit the registered 15-fit comparison. Block 6 raises mean Dice by 1.417 points with centerline supervision and 2.054 without it, while recall falls in T24, T32 and T40 under both objectives. T46 particularly motivates preserving separate projections because block 12 improves both precision and recall there. The two frozen depths, matched training evidence and released heads support the exact intervention. Five fits each for split, reversed assignment and early averaging distinguish routing, initialization sensitivity and premature mixing. The frozen late ensemble adds no fits. This is an informative use of the budget on the reused panel.

### Separate depth projections · 15 fits

2026-12-17 · 16:35 UTC · Registration · [Full entry](../cycles/journal.md#five-split-depth-registered)

Locked primary split. Newly scored arms include split, reversed, early, late.

## Related questions

- [Can centerline supervision improve the joint classifier?](centerline-joint-t28-0.md)
