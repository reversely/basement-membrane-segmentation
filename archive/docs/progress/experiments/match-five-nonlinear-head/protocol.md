# Match training recall · five-nonlinear-head

[Original score](../five-nonlinear-head/results.json) · [Shared protocol](../../cycles/model-investigations/continuations.md) · [Investigator review](../../cycles/model-investigations/continuations/five-nonlinear-head/review.json)

## Trigger

overlap-identity/omission_nm

## Evidence

Tanh gained 0.00578 mean Dice against identity, winning three regions, with precision up 0.03544 and recall down 0.01267. Omissions increased in T24, T28, T32 and T40 by approximately 141, 28, 118 and 121 nm. Increased selectivity remains plausible.

## Limitations

Training recall matching tests whether an operating-point difference explains the advantage. It cannot uniquely separate calibration from ranking because validation recall can drift and one matched point cannot establish global ranking or probability calibration. Equal-area R, F and P are invariant to threshold changes alone. All twelve supplied records describe distinct studies with substantive abstracts. No duplicate was apparent. None establishes the result in these five reused regions.

## Prediction

A nonlinear discrimination benefit predicts positive mean Dice gains against both comparators and better route preference at comparable achieved recall, without worse faint reach or longer mean omissions. Disappearing gains favor selectivity. Persistent gaps suggest a separate continuity cost.

## Controls

Use each fold’s existing fresh unweighted logistic refit training recall as the common target. Select thresholds separately on frozen tanh and identity training scores by nearest attainable recall with a predetermined tie rule. Freeze thresholds. Report achieved validation recall and paired Dice, route preference, faint reach and omission length with equal regional weights. Inspect both Dice reversals individually. Preserve equal-area diagnostics. No refitting or validation tuning.

## Falsifier

Reject the Dice benefit if either mean validation Dice difference against identity or refit is zero or negative. Reject the broader continuity-preserving interpretation if route preference fails to improve, faint reach declines or mean omissions increase. Recall mismatch weakens attribution.

The shared protocol determines the matched-rate decision. Higher equal-region Dice than both the matched control and the local logistic refit is required. The investigator may state stricter requirements for a proposed mechanism. The archive and original masks remain fixed.
