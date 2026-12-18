# Independent training draw for nonlinear-head

[Original protocol](../nonlinear-head/protocol.md) · [Original scores](../nonlinear-head/results.json) · [Decision](../../cycles/model-investigations/decisions/nonlinear-head.json)

## Why repeat it?

Tanh improved equal-region Dice from 37.28% to 40.48% against W+E, a gain of 3.201 percentage points (8.59% relative). Against matched identity, the gain narrowed to 0.488 points (1.22% relative). Tanh beat both controls in three of four regions and six of eight fields. The activation-specific gain merits one independent pixel draw before combining interventions. Its mechanism is distinct from the previously tested weighting changes. Against identity, precision rose 3.398 points, route preference rose 2.126 points, recovery rose 3.700 points and profile error fell 0.0544. Costs included 1.032 points of recall, 0.329 points of faint reach and 0.296 nm greater displacement. Q10 improved only 0.00625 hits, while Q5 fell 0.03125. Region 4 reversed the Dice advantage in both fields, losing 3.865 points overall against identity despite a 6.760-point precision gain and a 7.150-point recall loss. This is a precision-led trade-off. Unmarked tissue remains of unknown status.

## Locked comparison

Apply the original design to the same images, excluding T28. Change only the training-coordinate draw to the numeric field seed plus 10000. Use the corresponding archived parent maps and cutoffs. Recompute training-dependent weights on those rows. Keep the same rules for calibration, validation, averaging and acceptance. The new draw measures sensitivity to training coordinates on already studied fields.

## What to inspect

Repeat W+E, identity and tanh on one independent training-pixel draw from the same eight images. Keep evaluation and equal-region aggregation fixed. Report paired Dice, precision, recall, anatomical endpoints and retrieval, with field-level reversals explicitly retained. Assess the replication separately before combining draws or interventions.

## Decision criterion

Reject a nonlinear advantage if tanh ties or loses mean Dice against either control. Treat a gain with lower recall or poorer anatomy as a trade-off.

The original registered endpoints and controls decide support. Field-level observations explain a failure or motivate another study. They cannot change that decision.

Original protocol digest 8a1652e1f96e48684a023e00c78fa96fa077e708c45f1e5202aa8dfd9c4fbdf6.
