# Five-region comparison for nonlinear-head

[Source trial](../nonlinear-head/protocol.md) · [Development scores](../nonlinear-head/results.json) · [Assignment](../../cycles/model-investigations/assignments/nonlinear-head.json) · [Shared protocol](../../cycles/model-investigations/five-region.md)

The common protocol fixes admission, training, controls, endpoints and reporting for every area. This investigator interpretation was recorded before fitting.

## Evidence

Tanh raised equal-region Dice from 37.28% to 40.48% against W+E (+3.201 percentage points, 8.59% relative), but only from 39.99% against identity (+0.488 points, 1.22% relative). It beat both comparators in three of four regions and six of eight fields. Against identity, precision gained 3.398 points while recall lost 1.032 points. Both region 4 fields reversed the Dice benefit. Image 8 fell from 42.53% to 38.48% against identity, with recall falling from 34.42% to 27.35%. This supports evaluating a precision-led trade-off. Unmarked tissue remains of unknown status.

## Alternative explanation

The matched linear head accounts for most of the apparent improvement over W+E. Shared fitting choices could explain that improvement without a nonlinear advantage. Against identity, route preference gained 2.126 points, recovery gained 3.700 points and profile error fell 0.0544, but faint reach lost 0.329 points and displacement increased 0.296 nm. Q10 gained only 0.00625 hits and Q5 lost 0.03125. These auxiliary outcomes do not establish broader membrane recovery.

## Investigation

Run the fixed exploratory five-region comparison. In each rotation fit tanh, identity and fresh W+E on four groups and validate on the remaining group, holding out each group once. Evaluate original and overlapping grids for every fitted method, calibrating each method and grid separately using training groups only. Freeze the comparison before measurement. Average fields within regions and weight all five regions equally. Report paired Dice differences in percentage points and relative terms, every field reversal, precision, recall, faint reach, route preference, recovery, missed length, displacement, profile error and retrieval. Keep the development pixel-draw repeat separate.

## Prediction

Overlapping tanh will exceed archived W+E overlap in equal-region Dice and also exceed fresh W+E and identity on overlap. Original-grid results will indicate whether the advantage depends on grid choice. A persistent recall deficit would qualify any Dice gain as a trade-off.

## Matched control

Match tanh and identity on all 393 features, width 16, initialization, training pixels, batch order, AdamW updates and calibration procedure. Change only the hidden activation. Fit fresh W+E on the same training groups and matched pixels to assess whether refitting explains the archived comparison.

## Rejection rule

Reject the primary improvement if overlapping tanh ties or loses to archived W+E overlap. Withhold the specific nonlinear advantage if it ties or loses to either fresh W+E or identity on overlap, even if the primary comparison passes. Original-grid or auxiliary gains cannot rescue a failed overlap comparison. A repeated image 8 Dice loss against both controls accompanied by lower recall would rule out interpreting a positive mean as broadly improved recovery. Retain image 7 and any new reversals in the assessment.
