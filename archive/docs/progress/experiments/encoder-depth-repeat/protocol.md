# Independent training draw for encoder-depth

[Original protocol](../encoder-depth/protocol.md) · [Original scores](../encoder-depth/results.json) · [Decision](../../cycles/model-investigations/decisions/encoder-depth.json)

## Why repeat it?

Block 6 merits one independent training-pixel draw before combining interventions. Equal-region Dice reached 39.73%, gaining 2.446 percentage points over block 12 and 3.865 over block 9. Route preference improved by 0.257 and 1.925 points respectively, meeting the joint prediction. Dice improved against both comparators in three of four regions and four of eight fields. Recovery improved by 7.737 and 4.265 points, faint reach by 4.500 and 1.427 points, and Q10 by 0.158 and 0.206 hits. These gains justify replication despite the fragile route advantage over block 12. Frozen encoder depth is distinct from the previously tested weighting and head changes.

## Locked comparison

Apply the original design to the same images, excluding T28. Change only the training-coordinate draw to the numeric field seed plus 10000. Use the corresponding archived parent maps and cutoffs. Recompute training-dependent weights on those rows. Keep the same rules for calibration, validation, averaging and acceptance. The new draw measures sensitivity to training coordinates on already studied fields.

## What to inspect

Repeat all three frozen-block arms with one independent training-pixel draw from the same images, sharing the draw across arms. Preserve field evaluation and equal-region aggregation. Report every regional and field reversal alongside precision, recall, recovery, faint reach, displacement, profile error and review hits. Assess the repeat separately before considering combinations.

## Decision criterion

If block 6 fails to beat either comparator on either primary Dice or the route check, withhold the joint explanation. Keep every regional effect and any mask-only gain.

The original registered endpoints and controls decide support. Field-level observations explain a failure or motivate another study. They cannot change that decision.

Original protocol digest 7fef03eedd8176db7e8f634f5d4e4912948cdddd1b7818e64ddc311353aaf84c.
