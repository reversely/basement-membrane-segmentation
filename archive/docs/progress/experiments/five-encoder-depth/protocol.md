# Five-region comparison for encoder-depth

[Source trial](../encoder-depth/protocol.md) · [Development scores](../encoder-depth/results.json) · [Assignment](../../cycles/model-investigations/assignments/encoder-depth.json) · [Shared protocol](../../cycles/model-investigations/five-region.md)

The common protocol fixes admission, training, controls, endpoints and reporting for every area. This investigator interpretation was recorded before fitting.

## Evidence

Block 6 reached 39.73% equal-region Dice, gaining 2.446 percentage points over block 12 and 3.865 over block 9. The broadest gain is measured precision, up 9.691 and 6.689 points respectively, with little aggregate recall change. Dice beat both comparators in three of four regions and four of eight fields. Route preference improved by only 0.257 points over block 12 and 1.925 over block 9. The mask result warrants the authorized exploratory evaluation. The route explanation remains fragile.

## Alternative explanation

A more selective calibrated mask could explain the Dice gain without consistently improving marked-route recognition. Region 2 gained 6.307 Dice points over block 12 while losing 5.882 route-preference points. Region 4 gained 21.280 precision points but lost 17.222 recall points and 8.750 Dice points. Image 7 lost Dice to both controls. Image 8 beat block 9 but lost 13.013 Dice points to block 12. Image 2 lost to block 12 and image 6 lost to block 9. Unmarked tissue cannot automatically be classified as negative.

## Investigation

Run the fixed five-region exploratory comparison. Rotate each region into validation once, fitting frozen block 6, frozen block 9 and fresh block 12 W+E on the other four groups. Evaluate original and overlapping grids for every arm, calibrating each arm and grid exclusively on its training groups. Average fields within regions and weight all five regions equally. Preserve paired field and regional results, including reversals. Keep the development repeat separate.

## Prediction

Overlapping block 6 will improve equal-region Dice over archived W+E overlap, fresh W+E overlap and block 9 overlap. The joint representation explanation additionally predicts improved marked-route preference over both fresh controls. Report original-grid effects, precision, recall, recovery, faint reach, review hits, error and displacement separately. Auxiliary gains cannot rescue a failed primary comparison.

## Matched control

Keep native channels, final normalization, linear-head capacity, estimator recipe, training-pixel selection and calibration procedure matched across fresh arms. Archived W+E overlap anchors the primary comparison. Fresh W+E tests whether refitting explains the gain. Block 9 tests depth specificity. Within-arm grid comparisons assess sensitivity to overlap.

## Rejection rule

A nonpositive overlapping Dice delta against archived W+E fails the primary prediction. A tie or loss against either fresh overlap control withholds the block-specific claim even if the archive is beaten. Failure to improve route preference against either fresh control limits any surviving claim to mask performance. If image 8 again loses at least 13 Dice points against fresh W+E with lower recall, interpret an aggregate win as a selective tradeoff with a substantial field-level failure. Retain image 7's dual-control reversal and all other counterexamples regardless of the mean.
