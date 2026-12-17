# Match training precision · five-course-weighting

[Original score](../five-course-weighting/results.json) · [Shared protocol](../../cycles/model-investigations/continuations.md) · [Investigator review](../../cycles/model-investigations/continuations/five-course-weighting/review.json)

## Trigger

overlap-archive/P

## Evidence

Aligned morphology gained mean Dice against archive, refit and permutations, but equal-area route preference declined in T01, T32 and T40 against both archive and refit. Retained evidence supports examining this discrepancy. No supplied abstract establishes precision matching as a calibration test.

## Limitations

Training precision matching tests sensitivity to operating point. It cannot cleanly separate calibration from ranking because validation precision may drift and a single precision target does not characterize the ranking. Thresholds alone cannot alter equal-area R, F or P. These five reused regions provide no independent validation.

## Prediction

If morphology improves discrimination beyond an operating-point shift, mean Dice and recall advantages should persist at comparable achieved precision. Existing equal-area route losses already weaken a broad structural recovery claim.

## Controls

Within each fold use the existing fresh unweighted logistic refit's training precision as the common target. Select each frozen arm's nearest attainable training precision, breaking ties by higher recall then higher threshold. Freeze before validation. Compare aligned morphology with repeated matched permutations and refit, retaining archive. Report achieved precision, recall, Dice, omissions and unchanged equal-area structural diagnostics per region with equal regional weights. Average permutation repeats within region. No refitting or validation tuning.

## Falsifier

Reject the overlap success criterion if mean validation Dice gain is nonpositive against either permutations or refit. Persistent route losses falsify uniform route recovery even with positive Dice. Divergent validation precision leaves operating-point attribution unresolved.

The shared protocol determines the matched-rate decision. Higher equal-region Dice than both the matched control and the local logistic refit is required. The investigator may state stricter requirements for a proposed mechanism. The archive and original masks remain fixed.
