# Does intensity alignment help before the frozen encoder?

[Proposal](../../literature/agenda.md#encoder-alignment) · [Focused review](../../literature/robustness/rounds/encoder-intensities/README.md) · [Six matched arms](../../threads/interaction.md) · [Registration inputs](design.json)

## Reason for this comparison

The original W+E experiment standardized a new native feature after the input to the encoder was fixed. It gave a −0.036 percentage point mean Dice change against W+E with T40 excluded. The same change on native features alone gained 0.385 points. Its effect diminished in three of four regions after adding E.

The [existing contrast probe](../../../../artifacts/reports/inner01/contrast-evidence.json) found that reducing contrast on the unchanged joint model lowered **both Dice and faint-site reach** in T01 and T24. T28 gained Dice and lost faint reach. T32 gained both. These are observations from one development search. They motivate a test of sensitivity. They cannot establish that camera settings caused the errors.

This prospective comparison changes the encoder input while retaining every native feature. It is a separately registered development investigation. It consumes no T40 images or results, alters no prior decisions, and makes no deployment selection.

## Mechanism and controls

```mermaid
flowchart TD
    Train["Clean training fields only"] --> Ref["Equal-region gray-level reference"]
    Image["One original field"] --> W["Unchanged native W"]
    Image --> Raw["Original encoder input"]
    Image --> A["Affine scaling and shift"]
    Image --> H["Monotone histogram mapping"]
    Ref --> A
    Ref --> H
    A --> Check["Record clipping and merged gray levels"]
    H --> Check
    Check --> E["Frozen encoder on each changed input"]
    E --> Joint["Pair each representation with the same W"]
    W --> Joint
    Joint --> Fit["Matched training coordinates and training-only cutoffs"]
    Fit --> Seal["Seal all changed validation scores"]
    Raw --> Parent["Verified original W+E scores"]
    Parent --> Compare["Compare all three on original drawings and profiles"]
    Seal --> Compare
```

**Prediction.** If the distribution shape matters beyond global shift and scale, a monotone match to a training reference should improve clean-field Dice and faint-site reach over both the original joint model and the affine control. Similar outcomes after both mappings would also be compatible with a simpler exposure effect. A failure of both would leave redundancy, tissue composition, quantization and non-intensity causes open.

## Freeze the data and training draw

Use `inner01`, T40 excluded, first draw with seed offset zero, and the [original W+E receipts](../../../../artifacts/reports/inner01/inner-receipts.json). The ranked candidate and affine control use all four validation splits. T44 and T46 never enter this investigation.

| Validation region | Validation originals | Training originals |
|---|---|---|
| T01 | T05, T11, T17 | T26, T28, T38, T39 |
| T24 | T26 | T05, T11, T17, T28, T38, T39 |
| T28 | T28 | T05, T11, T17, T26, T38, T39 |
| T32 | T38, T39 | T05, T11, T17, T26, T28 |

Each region contributes one third of its split's training reference. Within a region, average the normalized 256-bin histograms of its original, clean, 8-bit training fields equally. Store the exact integer frequency weights, training image digests, reference mean and population standard deviation, and a digest binding them to the search and fold. Never pool validation fields or use their drawings to estimate a mapping. A validation image contributes only its own observed input histogram for mapping that image.

## Two transformations

1. **Affine.** Subtract the field mean, divide by its population standard deviation, multiply by the reference standard deviation and add the reference mean.
2. **Histogram.** For each input level, add half its mass to the mass strictly below it. Divide by the field's pixel count. Map this midrank to the first reference gray level whose cumulative probability reaches it. Use exact integer comparisons at ties and preserve tied input pixels.

For both arms, clip to 0–255, round to nearest with ties to even and store unsigned 8-bit values. Reject constant input, a constant result or an invalid reference. Use one mapping over the whole field before tiling. Keep a full lookup table per field and split. Do not write over the input. Compare the maps and validate the source, reference, transformed image and token digests.

**Clipping and composition.** Count pixels mapped below zero and above 255 before clipping. Report the number of occupied input levels lost, the number of pixels sharing a mapped level with a different occupied input level, and the original and mapped distances to the training histogram. Distance is the sum of absolute cumulative probability differences in gray-level units. These diagnostics describe changes to the input, independent of segmentation. Improvement confined to fields where affine clipping occurs leaves clipping as a competing explanation. Matching whole-image distributions can suppress genuine variation in tissue composition. The data provide no separate compartment masks or independent acquisition experiment to rule that out.

## Fit, calibrate and score

Use the pinned DINOv2 ViT-S/14, native 224-pixel core stride and 112-pixel reflected halo. Retain the original grayscale image for W at every location. For each arm, concatenate nine native features and 384 token features. Fit the original scaler and regularized logistic head on the original coordinates, 4,096 drawn and 4,096 unmarked pixels per training field. The controller must match the complete coordinate digest to the corresponding first-draw W+E receipt. Reject failed convergence and different partitions. Save the numeric head.

Choose one cutoff per fit by the exact equal-region training Dice sweep in [Phase 4](../../../NOMAD_Phase_4.md). Use the higher cutoff on a tie. Fresh validation prediction receives the saved head, matching image-only token cache and original clean field. Save native-resolution float32 decision scores. Keep evaluation drawings inaccessible to the fitting and prediction steps for that fold. Complete every paired arm and split before scoring the validation predictions. A failed or incomplete arm cannot win.

Report whole-field Dice, precision and recall for every field. Average fields within each validation region, then weight the four regions equally. Report differences in percentage points and the relative Dice change against each nonzero comparator mean. Count a region gain only on a strictly positive unrounded difference. Report recovery, faint-site reach at 2% selected area and preference for the marked route as explanations. Use the original image contrast strata and positions for both arms and their parent. Record any available shared-site profile error separately from unmeasured or undefined endpoints.

## Prespecified decision

- Support the proposed segmentation and faint-recovery benefit only when histogram mapping beats **both** original and affine on **both** mean Dice and mean faint-site reach. An unavailable endpoint leaves the mechanism unresolved. Ties do not qualify.
- A Dice gain with worse faint reach, course preference or shared-site error remains a documented trade-off. Report the separate paired gain even if the mechanism fails. A gain over the parent alone cannot establish an advantage of matching distribution shape.
- When both transformations lose Dice to the parent, retain the original procedure for this comparison. Do not tune the transform, cutoffs or sampling from validation outcomes. A further intervention requires its own reviewed control, budget and authorization.

## Resources and limits

The two arms require eight fits, 56 field encodings, 42 training-field calibration maps and 14 validation score maps. The four parent jobs are reused. The contract allows 8 CPU hours, 14,400 seconds elapsed, 20 GB of storage and two attempts per job. Stop with a documented block if a complete comparison no longer fits. This comparison neither repeats confirmation nor releases an adaptive outer score.
