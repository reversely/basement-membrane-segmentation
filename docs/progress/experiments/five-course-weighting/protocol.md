# Five-region comparison for course-weighting

[Source trial](../course-weighting/protocol.md) · [Development scores](../course-weighting/results.json) · [Assignment](../../cycles/model-investigations/assignments/course-weighting.json) · [Shared protocol](../../cycles/model-investigations/five-region.md)

The common protocol fixes admission, training, controls, endpoints and reporting for every area. This investigator interpretation was recorded before fitting.

## Evidence

Equal centreline weighting raised equal-region Dice by 0.425 percentage points over W+E and 0.635 over permuted weights. Mean longest missed runs shortened by 15.38 and 23.06 nm respectively. The joint improvement supports testing geometry-specific weighting. Gains concentrate in regions 2 and 3, with small Dice losses in regions 1 and 4 against both comparators. Against W+E, recall rose 0.879 percentage points while precision fell 0.038. Region 4 image 8 is the critical counterexample. Dice fell 0.949 percentage points, precision fell 2.554 points and missed length increased 151.74 nm despite higher recall.

## Alternative explanation

Redistributing positive weights could change the operating point independently of centreline geometry. The shuffled control weakens that explanation on this draw, but fresh fitting and calibration could explain an advantage over archived W+E. Region 3 image 6 gained Dice without shortening its missed run against W+E, while image 5 shortened its run despite losing Dice. Profile error improved against W+E but worsened against permutation. These reversals limit the mechanism claim.

## Investigation

Run the authorized fixed exploratory five-region comparison. Fit course, permuted and fresh W+E on four groups and validate on the fifth, rotating through all five. Evaluate original and overlapping grids, calibrating each method and grid exclusively on training groups. Freeze the archived W+E overlap benchmark. Average fields within regions and weight regions equally. Preserve every paired field result, including reversals. Report original-grid results and grid interactions separately. Treat precision, recall, recovery, faint reach, route preference, review hits, displacement and shared-site profile error as auxiliary. Inspect bends and predictions outside drawings without assuming unmarked tissue is negative or forcing continuity. Keep the development repeat separate.

## Prediction

Overlapping course will exceed archived W+E overlap in mean Dice and beat both fresh W+E and permuted overlap in Dice while shortening mean longest missed runs against both fresh comparators.

## Matched control

Use identical training pixels, classifier, scaling, features, tile geometry and class-weight totals across matched fits. Compare inverse occupancy per represented skeleton location with uniform W+E and seeded within-field permutation of the same positive weights.

## Rejection rule

A nonpositive overlap Dice delta against archived W+E fails the primary comparison. A tie or loss against either fresh overlap comparator defeats the specific weighting claim. Without shorter missed runs against both fresh comparators, withhold the proposed mechanism even if Dice improves. Recurrence of the image 8 pattern of lower Dice and precision with longer omissions would restrict interpretation to a heterogeneous average benefit. If removing region 2 image 4 eliminates the missed-length advantage, regard continuity evidence as field-dependent. Auxiliary gains cannot rescue failed Dice comparisons.
