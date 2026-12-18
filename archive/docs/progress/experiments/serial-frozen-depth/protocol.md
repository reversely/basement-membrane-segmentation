# Can the frozen TEM localizer recognize a serial face?

[INTERPLANE](../../../INTERPLANE.md) · [Evidence map](../../maps/interplane.md) · [Source TEM comparison](../../threads/centerline-joint-t28-0.md) · [Serial baseline](../../microscopy-join.md) · [Plan](../../cycles/serial-recognition/plan.json)

## Recognition before reconstruction

The fixed TEM combination scored 48.81% against 43.59% archived overlap on the same nine drawings. With the centerline objective, changing only the encoder readout from its final to its middle block gained 1.42 points overall but lost 2.98 in T40. The prior serial image operator achieved 9.26% on the sole marked face. Does the middle readout help after a change of acquisition technique? A victory on TEM alone cannot settle that. The [reference studies](../../maps/interplane-literature.md) motivate testing representation transfer and describe its limits.

The [conditional prediction study](../../microscopy-interplane.md) found a concrete problem upstream of geometry. Its unfitted detector reached 4.87% Dice on 0031. Four automatic patches could be tracked to that face and none of their masks touched the drawing. Three of their crops contained some of the marking. A smoother trace alone cannot establish membrane identity.

This is a controlled transfer of existing trained models. The baseline scores are known. The drawing is excluded from fitting, inference and cutoff selection. There is one marked plane in one stack. No acquisition here is an independent biological replicate.

## Admission and cost

The controller requires a complete fixed objective comparison with a matched final-block control and a positive five-region Dice effect against both the archive and that control. It verifies the original frozen weights, ten heads, each training cutoff, exclusion groups, the acquisition identities and the earlier serial comparison. A bounded investigator reads the numbers and identifies a competing explanation before the harness can admit inference. No model fitting, adaptation or threshold optimization is authorized. Each input plane gets a single joint pass over the overlap grid, including its aligned subset. Every arm uses the same native field, pixel pitch, normalization, image statistics and five source folds.

## Factors and products

| Readout | Original tile spacing | Half-core spacing |
|---|---|---|
| Middle encoder block | Tests the benefit of overlap | Registered primary |
| Final encoder block | Shared reference for the interaction | Tests the benefit of the middle block |

A vote is a fold score at or above that fold's original training cutoff for the same grid. More than half of the five folds must vote for a pixel. Save each native score field, binary decisions, vote fraction and majority mask. Vote fraction measures agreement among related models. It is uncalibrated. No masks, intensity distributions, line widths or landmarks from the serial drawing may affect these decisions. The reported transfer is in the original native view with physical calibration for local features. The transformer retains its original pixel receptive field.

## Measurement contract

1. Predict all seven clean planes in serial order. The inference operator accepts the native image, two sets of fitted heads, their source cutoffs and sampling settings. It has no argument for a target drawing or its prior mask.
2. Seal every product under the registered attempt and verify all seven sets of product hashes. Only then may the evaluator load the earlier mask and the independent marking. Reconstruct each decision from the stored float score, cutoff and votes. Count the predicted area on every plane. The six unmarked faces have no localization score.
3. On the single marked face report true and false positives, false negatives, Dice, precision, recall, both absolute and relative changes, and paired recovered and lost marked pixels. Contrast middle against final on each grid and overlap against original within each block. Report the difference between the two grid effects. No p-value or confidence interval over pixels or source folds is appropriate.
4. The primary must beat the archived serial mask, the matched final-block overlap and its own original grid in Dice. Report recall loss or excess area separately. A win justifies a source-contour investigation. It cannot establish serial identity, physical edges or useful 3D prediction. A loss keeps the contrary evidence. No arm enters the five-region TEM leaderboard.
5. A separate investigator sees the sealed result, names a limiting mechanism and supplies two contrasting scientific queries. The controller retrieves the papers via Valency, checks each screening decision and records a controlled next question, a deferral or a close. No serial scores are used by the prospective TEM selection procedure.

[Scored admission](../../cycles/serial-recognition/recognition/assignment.json)
