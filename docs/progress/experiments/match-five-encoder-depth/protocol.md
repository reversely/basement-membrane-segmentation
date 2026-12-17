# Match training recall · five-encoder-depth

[Original score](../five-encoder-depth/results.json) · [Shared protocol](../../cycles/model-investigations/continuations.md) · [Investigator review](../../cycles/model-investigations/continuations/five-encoder-depth/review.json)

## Trigger

overlap-late/recall

## Evidence

Middle gained 0.01578 mean Dice and 0.02945 precision over late, with recall down 0.00227 on average and declining in three regions. A conservative operating point remains plausible. Retained comparisons motivate testing but do not establish matched-recall superiority.

## Limitations

Matching training recall tests whether the advantage survives a common training operating point. It cannot fully separate calibration from ranking because validation recall may drift and one operating point cannot establish ranking dominance. Equal-area R, F and P remain invariant under threshold changes alone. These five regions provide no independent validation.

## Prediction

Middle retains positive mean paired validation Dice gains against late and the fresh logistic refit, with higher precision than late and no increase in mean omission length.

## Controls

Within each fold use the existing fresh unweighted logistic refit's training recall as the common target. Select middle and late thresholds on training drawings alone using nearest attainable recall with a fixed tie rule. Freeze all scores and thresholds without further fitting. Keep the refit at its reference operating point. Weight five validation regions equally and report paired Dice, precision, achieved recall, route preference, faint reach and omission length, including regional harms.

## Falsifier

Reject superiority if mean Dice gain is nonpositive against either comparator or precision gain against late is nonpositive. Increased mean omission length defeats omission safety. Material achieved-recall differences leave the ranking explanation unresolved.

The shared protocol determines the matched-rate decision. Higher equal-region Dice than both the matched control and the local logistic refit is required. The investigator may state stricter requirements for a proposed mechanism. The archive and original masks remain fixed.
