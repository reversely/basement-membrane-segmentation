# Second draw · Does nonlinear feature mixing help?

[Research map](../research-map.md) · Classifier and optimization · [Open in the dashboard](http://127.0.0.1:8765/research?area=classifier&thread=nonlinear-head-repeat)

**Registered** · Repeat the same intervention and controls with new training pixels in every fold.

## What would distinguish the explanations?

Tanh will again exceed both controls in equal-region Dice. The incremental advantage over identity will be predominantly precision-driven.

Share the new training pixels across all arms. Match identity and tanh on all 393 features, width 16, initialization, batch order, AdamW updates and calibration recipe. Change only the hidden activation. Retain original W+E as the second comparator.

[Trial protocol](../experiments/nonlinear-head-repeat/protocol.md) · [Matched inputs](../experiments/nonlinear-head-repeat/registration.json)

## Next decision

Reject a reproducible nonlinear advantage if tanh ties or loses equal-region Dice against either control on the independent draw. If Dice improves with lower recall or poorer anatomy, retain the trade-off designation and withhold an unconditional recommendation to combine interventions.

[Screened literature and proposals](../literature/classifier/README.md) · [Screening decisions](../literature/classifier/screening.json)

## Worklog

### Replicate · Does nonlinear feature mixing help?

2026-12-17 · 05:12 UTC · Investigator · [Full entry](../cycles/journal.md#model-investigations-decision-nonlinear-head)

Tanh improved equal-region Dice from 37.28% to 40.48% against W+E, a gain of 3.201 percentage points (8.59% relative). Against matched identity, the gain narrowed to 0.488 points (1.22% relative). Tanh beat both controls in three of four regions and six of eight fields. The activation-specific gain merits one independent pixel draw before combining interventions. Its mechanism is distinct from the previously tested weighting changes. Against identity, precision rose 3.398 points, route preference rose 2.126 points, recovery rose 3.700 points and profile error fell 0.0544. Costs included 1.032 points of recall, 0.329 points of faint reach and 0.296 nm greater displacement. Q10 improved only 0.00625 hits, while Q5 fell 0.03125. Region 4 reversed the Dice advantage in both fields, losing 3.865 points overall against identity despite a 6.760-point precision gain and a 7.150-point recall loss. This is a precision-led trade-off. Unmarked tissue remains of unknown status.

## Related questions

- [Does nonlinear feature mixing help?](nonlinear-head.md)
- [Controlled combinations](interactions.md)
