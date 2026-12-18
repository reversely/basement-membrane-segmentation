# Independent training draw for course-weighting

[Original protocol](../course-weighting/protocol.md) · [Original scores](../course-weighting/results.json) · [Decision](../../cycles/model-investigations/decisions/course-weighting.json)

## Why repeat it?

Equal centreline weighting merits one independent pixel draw. Equal-region Dice rose from 39.35% to 39.78%, gaining 0.43 percentage points over W+E and 0.64 over permuted weights. Mean longest missed runs shortened by 15.38 and 23.06 nm respectively. Both comparisons support the geometry prediction. The modest effect and substantial field reversals make replication worthwhile before combining interventions.

## Locked comparison

Apply the original design to the same images, excluding T28. Change only the training-coordinate draw to the numeric field seed plus 10000. Use the corresponding archived parent maps and cutoffs. Recompute training-dependent weights on those rows. Keep the same rules for calibration, validation, averaging and acceptance. The new draw measures sensitivity to training coordinates on already studied fields.

## What to inspect

Repeat all three arms with an independent training-pixel draw from the same development images. Preserve the original evaluation and equal-region aggregation. Report Dice, precision, recall, longest missed runs and shared-site endpoints. Inspect actual bends and changed predictions outside drawings, treating unmarked tissue as unknown. Examine image 8 specifically, where missed length increased 151.74 nm and precision fell 2.55 percentage points despite higher recall. Check whether region 2 again dominates missed-length improvement. In region 3, image 5 shortened misses despite slightly lower Dice, while image 6 improved Dice without shortening misses. Region 1 also lost a little Dice.

## Decision criterion

A gain confined to recall or matched by the shuffled weights fails the geometry prediction. A positive Dice difference with no reduction in missed length leaves the proposed mechanism unsupported.

The original registered endpoints and controls decide support. Field-level observations explain a failure or motivate another study. They cannot change that decision.

Original protocol digest f766ce22de9199f7778bb4682c276d9226d36d5856e5b7f7e58ffc5ce9749525.
