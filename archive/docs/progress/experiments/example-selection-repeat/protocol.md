# Independent training draw for example-selection

[Original protocol](../example-selection/protocol.md) · [Original scores](../example-selection/results.json) · [Decision](../../cycles/model-investigations/decisions/example-selection.json)

## Why repeat it?

Score-based weighting merits one independent training-pixel draw. Equal-region Dice increased by 0.279 percentage points over uniform W+E and 0.779 over permuted weights. Precision improved by 0.208 and 0.653 points respectively, meeting both predictions. Dice improved over W+E in all four regions and six of eight fields. The gain is modest, but its regional breadth and superiority to both controls justify replication before combining interventions. Costs include a 0.362-point reduction in faint reach and 0.104 fewer Q10 hits against W+E. Recall was nearly unchanged overall despite substantial regional reversals.

## Locked comparison

Apply the original design to the same images, excluding T28. Change only the training-coordinate draw to the numeric field seed plus 10000. Use the corresponding archived parent maps and cutoffs. Recompute training-dependent weights on those rows. Keep the same rules for calibration, validation, averaging and acceptance. The new draw measures sensitivity to training coordinates on already studied fields.

## What to inspect

Repeat all three arms using an independent training-pixel draw from the same images. Refit the scoring model for that draw and apply the original expected two-row selection weights. Preserve the original representation, fitting procedure, evaluation grid and equal-region aggregation. Report paired field and region results, separately auditing changed unmarked predictions, missed paint, faint reach and review hits. Assess replication before combining with centreline weighting. This measures sensitivity to pixel sampling within the development images.

## Decision criterion

If Dice does not exceed both controls the method cannot advance. A precision loss against either leaves the precision prediction unsupported.

The original registered endpoints and controls decide support. Field-level observations explain a failure or motivate another study. They cannot change that decision.

Original protocol digest 1e4999c5963a63c476950bfaa8647d5a4a3adafa3baeb96b47b711e4cf0e70fb.
