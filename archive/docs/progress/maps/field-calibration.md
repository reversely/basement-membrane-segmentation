# Does one training cutoff transfer better after centering each field?

17 December 2026 · [INTERPLANE](../../INTERPLANE.md) · [Released depth comparison](../experiments/five-split-depth/results.json) · [Valency review](../literature/field-calibration/README.md)

**Proposed experiment only.** A detector may rank a course well within an image but select too much or too little tissue when a common cutoff moves between images. Test a single scalar shift of the frozen recognition scores. The released counts warrant investigating that distinction. They cannot establish score drift. There is no new performance or novelty claim.

## What we measured in the released records

The [original audit](../../NOMAD_Phase_1.md) identifies the drawings as localization evidence with variable brush widths. The [registration](../experiments/five-split-depth/registration.json) excludes the entire overlap group in each fold. The late control averages the frozen block 6 and 12 native logits before thresholding. All nine fields are reused. This is exploratory evidence.

Read pitch from the [manifest](../../reference/nomad_inputs.json) and each label's `whole` counts and stored threshold from `results.fields`. For painted area P, selected area Q and intersection H, I checked precision H/Q, recall H/P and Dice 2H/(Q+P) against all 18 released records. All rates below are percentages. Pitch is nm per pixel. The first three counts after pitch and all cutoffs and rates describe overlap. The last two columns compare **Q/P** between grids.

| Group | Field | Pitch | Paint | Selected | Hits | Cutoff | Precision | Recall | Dice | Original Q/P | Overlap Q/P |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| T01 | T05 | 15.610 | 61,658 | 119,059 | 26,120 | 2.5784 | 21.94 | 42.36 | 28.91 | 2.087 | 1.931 |
| T01 | T11 | 5.510 | 63,571 | 83,530 | 40,029 | 2.5784 | 47.92 | 62.97 | 54.42 | 1.235 | 1.314 |
| T01 | T17 | 3.377 | 45,318 | 45,795 | 22,563 | 2.5784 | 49.27 | 49.79 | 49.53 | 1.047 | 1.011 |
| T24 | T26 | 3.377 | 136,871 | 130,581 | 91,082 | 2.6829 | 69.75 | 66.55 | 68.11 | 0.977 | 0.954 |
| T28 | T28 | 5.510 | 168,338 | 99,810 | 78,905 | 2.7120 | 79.06 | 46.87 | 58.85 | 0.559 | 0.593 |
| T32 | T38 | 5.510 | 36,682 | 120,638 | 30,697 | 2.5398 | 25.45 | 83.68 | 39.02 | 3.117 | 3.289 |
| T32 | T39 | 5.510 | 55,943 | 79,220 | 32,439 | 2.5398 | 40.95 | 57.99 | 48.00 | 1.379 | 1.416 |
| T40 | T44 | 3.377 | 174,224 | 111,253 | 83,407 | 2.8096 | 74.97 | 47.87 | 58.43 | 0.612 | 0.639 |
| T40 | T46 | 3.377 | 103,547 | 26,073 | 22,737 | 2.8096 | 87.21 | 21.96 | 35.08 | 0.222 | 0.252 |

The original grid has 803,592 selected pixels and 410,772 hits. Overlap has 815,959 and 427,979 against 846,152 painted pixels. Near agreement of total areas hides opposite field errors. Rates are descriptive. The registered [50.694% and 52.304% Dice](orientation.md) average fields within each region and give each region one fifth of the total.

- **T38 and T28** have the same pitch. T38 selects over three times its painted area and T28 selects less than two thirds. Their training groups and cutoffs differ.
- **T26 and T46** also share pitch. The T46 cutoff is higher, and its recall is 21.96% versus 66.55% in T26. T44 shares the T46 fitted model, pitch and cutoff yet has substantially higher recall. Pitch or cutoff alone cannot explain the observed spread.
- T38 has 36,682 painted pixels and T44 has 174,224. This variation could reflect tissue area, brush width or incomplete annotation. Q/P also equals recall divided by precision when both are positive. It supplies no independent confirmation of bias.

## What would authorize a comparison?

**Proposed retrospective trigger.** Require both grids to show Q/P ≥ 3/2 for the same fields in at least two regions and Q/P ≤ 2/3 for the same fields in at least two other regions. Require an opposite-sign pair at identical pitch across groups. Evaluate as integer inequalities on the counts. The reciprocal bounds are a proposed materiality screen. They were chosen after reading the data. T05 and T38 pass the upper bound, T28, T44 and T46 the lower. T38 and T28 meet the pitch check. Both grids reuse the same tissue.

```mermaid
flowchart TD
  A["Verify both released late grids"] --> B{"Large opposite area errors recur?"}
  B -->|No| C["Defer field centering"]
  B -->|Yes| D["Replay each fold's training maps using its own two heads"]
  D --> E{"Raw cutoff and training rates reproduce?"}
  E -->|No| F["Stop and resolve parent identity"]
  E -->|Yes| G["Raw, median subtraction, opposite shift and rank controls"]
  G --> H["One training cutoff per method, fold and grid"]
  H --> I["Freeze all clean held maps and binary masks"]
  I --> J["Measure paired Dice, lost marks and omissions"]
  J --> K{"Centered scores clear controls and safeguards?"}
  K -->|No| L["Keep the counterexample and end this test"]
  K -->|Yes| M["Seek independent replication of the operating point"]
```

## Cheapest controlled test

[Phase 4](../../NOMAD_Phase_4.md#L50) requires one fixed training cutoff per fitted method. [Phase 5](../../NOMAD_Phase_5.md#L94) calibrates a deployable score transformation using the same inference routine as deployment. On each complete clean field and grid independently, let Z be its native late logit map and m the median across all pixels. Define m as the arithmetic mean of the two middle values computed in float64. Save each transformed map as float32 before any sweep.

| Arm | Output | Question |
|---|---|---|
| Frozen | Z | Does anything improve on the released calibration? |
| Centered, sole candidate | Z − m | Does subtracting an image-wide offset help? |
| Opposite direction | Z + m | Would amplifying the same field offset work just as well? |
| Midrank | (count below Z + half the count equal to Z) / pixel count | Would approximately equalizing area across images suffice? Keep ties intact. |

No new fits, labels, encoder passes or candidate search. Recover the same two parent states for the excluded group for **every** field in the fold. Never pool held predictions from other folds for training. Verify exact cached outputs where available. Otherwise budget up to 90 depth projections across 45 field/fold pairs, producing both grids. Share each pair between arms. There are 40 training sweeps including ten parent checks. Stream one grid and arm at a time. Training scores are in-sample and can overstate transfer.

Use the unchanged [training sweep](../../../src/nomad_harness/metrics.py) on complete training fields, grouping ties and maximizing equal-region Dice with the higher cutoff winning ties. Verify the raw replay. Freeze the thresholds and all held predictions before opening drawings. No target, painted fraction, pitch bin, evaluation group statistic or other test image may set a cutoff. Applying the fixed centered cutoff t is algebraically equivalent in exact arithmetic to comparing raw Z against t + m. Publish that effective value and ties for audit.

## Limits and falsification

This changes the operating point. It supplies no new local, three-dimensional or anatomical evidence. A scalar shift preserves ordering in exact arithmetic. Count any new ties due to float32 conversion and mask differences against the float64 comparison. Verify fixed-area skeleton recovery at 1%, 2% and 4% and record boundary ties. The midrank transform preserves order but can change interpolated profiles. Inspect any change in placement or route evidence separately. Keep the original mask.

Report every paired region and field, percentage-point and relative Dice change, precision, recall, Q/P, recovered and lost marks, newly selected unmarked area and mean longest missed chain length in nm. Show T38 precision and T46 recall even on failure. A fixed-area win would favor area regularization. A median win could still depend on brush width or training imbalance.

Seek replication only if centered overlap Dice strictly beats all controls and the gain over raw survives each region omission and the original grid. On overlap require at least the raw mean precision and recall, with no increase in mean omission. Otherwise close the proposal without tuning offsets. The [pitch study](pitch-control.md) examines spatial sampling, [intensity alignment](robustness.md) changes inputs before encoding, and the [spatial proposal](spatial-head.md) changes neighboring responses. Those interventions and matched-training-recall diagnostics leave this field-wide output question open.
