# Does a transposed view add recognition beyond either orientation alone?

[Plan](../../cycles/axis-exchange/plan.json) · [Measured trigger](../../maps/orientation.md) · [Valency screening](../../literature/orientation/README.md) · [Two-depth result](../../threads/five-split-depth.md)

## A forecast about recognition

The question is whether presenting the *same* tissue to a frozen encoder with its two axes exchanged changes which marked pixels are lost. On whole acquisitions, the average of the acquired and transformed responses should outperform both individual views on the overlap grid. An improvement caused only by choosing a different cutoff, a stronger single view or one favorable region fails to establish the forecast.

Use the nine originally drawn TEM fields and the original five regional exclusions. Reuse gives an exploratory comparison. A second view provides no new tissue and no evidence of an anatomical boundary, independent generalization, or masked conditional correspondence.

## When the supervisor may open the comparison

Reconstruct the matched heads, fold assignments, calibration cutoffs and earlier field counts. Require all three observations on the released late average.

1. Overlap improves equal-region Dice and recall over the original grid. Both must improve in a majority of regions.
2. The average beats its block 6 constituent on Dice and has longer mean omissions on both grids.
3. At least two of the same regions lose recall relative to block 6 on both grids.

The investigator receives the measured evidence, the mapped proposal and this protocol. A deferral ends the branch. A decision to compare authorizes just the signed test below. No fit, extra orientation, field selection or test-time optimization is allowed.

## What changes

| Arm | Construction | Analysis |
|---|---|---|
| Acquired | Original block 6 and block 12 heads, averaged after nonlinear prediction and view accumulation | Reproduce all archived cutoffs and score bytes |
| Transpose | Exchange the two pixel axes within each reflected tile, undo on each token plane, then follow the same projection | Check whether using only this view explains any apparent benefit |
| Mean | Average the two completed float32 logit maps point by point | Only overlap mean is primary |

Verify square lateral sampling in each field. Preserve reflected pixels, original view anchors, 448 px support, 112 px halo, 224 px cores and 112 px overlap stride. A single frozen DINOv2 pass on each exchanged view supplies the normalized token crop for both blocks. Verify the reversed exchange restores every input tile exactly. Restore the axes of the 18 × 18 token crops before applying the frozen scaler and native-grid head. Native W filters operate on unchanged acquired pixels. Retain the original bilinear expansion, tile accumulation order, tanh heads and partial cores. There is no rotation interpolation of source pixels.

Store one verified label-free bank per field and reuse it across group exclusions. The nine fields require 3,249 additional encoder passes. Each dense bank contains all 100 original anchors. Keep the acquired, transpose, mean and absolute logit difference maps and the identities of all inputs. The five calibration jobs use 36 training field assignments. Every cutoff maximizes training Dice with equal weights across training regions, preserving tied scores and the higher-cutoff tie rule. Apply each policy to the excluded fields. Also score each view at the same acquired cutoff for its fold and grid. Lock all maps and both cutoff policies for all nine held assignments before opening any held drawing for the comparison.

```mermaid
flowchart TD
    E["Reproduce the three prior observations"] --> A{"Independent admission?"}
    A -->|Defer| D["Log the unresolved assumption"]
    A -->|Compare| B["Nine acquired images and ten frozen heads"]
    B --> C["Exchange axes on the original reflected support"]
    C --> F["Verify 9 feature banks and 5 training calibrations"]
    F --> G["Replay acquired scores and seal all 9 predictions"]
    G --> H["Measure 18 field and grid pairs"]
    H --> I{"All overlap and original checks pass?"}
    I -->|No| J["Record failed criteria and losses"]
    I -->|Yes| K["Enter supported fixed comparisons"]
    K --> L["Investigator interprets the evidence"]
    J --> L
    L --> M["Screen competing explanations in Valency"]
```

## Decision and report

Compare masks against the released drawing at the exact native pixel locations. Average fields within region and then regions equally. Use unrounded measurements for every test. Require all eight conditions.

- Mean overlap Dice strictly exceeds acquired overlap Dice.
- Mean overlap Dice strictly exceeds transpose overlap Dice.
- At least three regions gain overlap Dice against acquired.
- Every leave-one-region-out mean gain against acquired is positive.
- Original grid mean Dice beats acquired on that grid.
- Overlap Dice beats acquired with the common acquired cutoff.
- Overlap recall does not fall against acquired.
- The regional mean longest missed length per chain does not increase against acquired.

The archive is an additional reproducibility anchor. Keep both confusion counts, section-specific measurements, seam and interior changes, recall, precision, Dice, absolute and relative effects and all exclusions. Identify precision declines and repeat the recall comparison against block 6 for each previously affected region. Report both views positive, acquired only, transpose only and both negative, with marked and selected counts. For each cutoff policy compare mean absolute disagreement on covered and missed marks and count newly covered and lost marks. These describe sensitivity to the exchange. They cannot calibrate a biological probability. Preserve all other segmentations.

The plan limits retries, time and storage. A missing result, inexact replay or changed input stops the comparison. A completed release requires a separate investigator to review the strongest alternative, request competing literature searches and state a falsifiable next question or reason to stop.

[Signed admission](../../cycles/axis-exchange/orientation/assignment.json)
