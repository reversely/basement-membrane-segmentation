# INTERPLANE evidence map

[Document of record](../../INTERPLANE.md) · [Acquisition audit](../../NOMAD_Phase_1.md) · [Localization results](../five-region.md) · [Microscopy runs](../microscopy-join.md) · [Current state](../../handoff/CURRENT.md)

> Can AI learn how basement membrane morphology is expressed across different electron microscopy techniques, and use that relationship to improve the automated quantification and discovery of structural variations?

The [eight source studies](interplane-literature.md) explain why localization,
boundary measurement and conditional prediction need different controls.

## The test that decides the claim

Reserve part of a TEM observation **before** using the surrounding morphology to choose a reference. Predict the reserved part. Measure how much the prediction adds over the acquired image, ordinary continuation and a TEM-only library. A closer fit on points used to retrieve a section cannot answer that question.

The acquisition audit reports **846,152 marked pixels out of 37,748,736** across nine TEM images. Different brush widths occur in the drawings. Seven serial SBF-SEM planes share a 7 nm in-plane pitch. Only plane 0031 carries a drawing. The modalities are unpaired. Nominal section thickness and distance between serial acquisitions are different quantities. The step in depth remains unverified.

## Which result supports which claim?

| Question | Evidence available on 17 December 2026 | Next evidence required |
|---|---|---|
| Can the model localize marked basal lamina? | The [five-region result](../threads/centerline-joint-t28-0.md) reached 48.81% Dice. This is a fixed comparison on the nine reused fields. | A released prospective estimate and an external comparison before claiming a ranking. |
| Where are the physical edges? | Native greyscale profiles and mask intercepts can be inspected. Brush widths can differ even at similar contrast. | Preserve paired edge estimates, native intensities, physical calibration and abstentions. Independent anatomical boundaries are unavailable. |
| Can the serial stack supply useful geometries? | [Six candidate patches](../microscopy-join.md) from one stack. The earlier detector scored 9.26% Dice on the single marked face. | Verify trace identity, drift, support on consecutive faces and sensitivity to assumed spacing. Separate testing on 0031 from using its marks as a reference. |
| Can a projected example resemble TEM? | The [previous search](../microscopy-ui.md) compared whole profiles. The interval selection and ranking both had access to the part being compared. | Retain those runs as descriptive studies. For prediction, freeze disjoint context and target before retrieval. |
| Does depth add predictive information? | The previous match scores cannot measure this. | Test on the same withheld sites as both 2D controls. Publish coverage, ties, disagreements and losses alongside gains. |
| Can a proposed change be justified? | A gap can be a detection failure or an observation worth retaining. | Compare original pixels with the frozen proposal. Preserve unsupported gaps and unresolved cases for review. |

## How a site moves through the study

```mermaid
flowchart TD
  A["Calibrated TEM acquisition"] --> B["Localize basal lamina and retain original scores"]
  B --> I["1 · Image-derived segmentation"]
  I --> E["Estimate native edges and record uncertain profiles"]
  A --> Q["Declare site, sampling frame, two flanks C and withheld region U"]
  Q --> C["Construct descriptors on C only"]
  Q --> U["Hold out target pixels and drawing"]
  S["Serial acquisitions"] --> T["Trace local contours and retain face support"]
  T --> F{"Enough serial evidence?"}
  F -->|No| X["Record unsupported geometry"]
  F -->|Yes| V["Project local surfaces under recorded poses"]
  V --> R["Rank by context distance and weight distinct parents"]
  C --> R
  C --> L["Interpolate between flanks"]
  C --> D["Retrieve TEM examples outside the held region"]
  R --> P["2 · Geometry-derived prediction in U"]
  L --> K["Freeze predictions, ranking and controls"]
  D --> K
  P --> K
  K --> Z["Reveal U to the evaluator"]
  U --> Z
  I --> Z
  E --> Z
  Z --> M["Compare controls with geometry on identical sites"]
  Z --> G{"Native evidence supports a change?"}
  G -->|Yes| H["3 · Image-supported refinement in a new mask"]
  G -->|No or ambiguous| N["Keep the original and record the discrepancy"]
  H --> J["Review and export evidence and decisions"]
  N --> J
  M --> J
  X --> J
```

The flowchart describes the required method. The evidence table distinguishes measured results from open tests.

## What must be stored and kept separate?

1. **Recognition.** Retain input array identity, coordinate transforms, reference acquisitions, split membership, probability field, threshold and localization mask. A reference from an overlapping view of the held region leaks evidence.
2. **Delineation.** Estimate edges across the native image along the local normal. Export their positions, apparent width in nm and support or rejection reason. Annotated pixels can test localization. They cannot certify physical thickness.
3. **Correspondence.** Retain context coordinates, target coordinates, descriptor definition, projected mask, contributing contours, parent surface, orientation, slab and sampling. Separate observed contours from interpolation. Label any assumed spacing.
4. **Prediction.** Exclude the target from site selection, coordinate fitting, normalization, feature receptive fields, ranking and weights. Keep predictions and controls immutable before scoring. Repeated poses of one surface must not turn it into independent evidence. Agreement is a property of the retrieved set.
5. **Evaluation.** Compare identical sites under the same support rules. Count missing predictions and report each field and acquisition group. Measure localization against drawings and boundary support against native evidence separately. A disagreement with a drawing cannot establish an aperture.
6. **Review.** Show which diagnosis or action changed and why. Record any additional references, context changes, overlap checks, serial faces, section settings or alternative edge method. A post-reveal change is an exploratory branch. Keep the original prediction and the option to leave the case unresolved.

One stack cannot establish a population distribution of three-dimensional anatomy. A failed geometry comparison still leaves the acquired image, localization, apparent widths, serial provenance and disagreement locations available for inspection.
