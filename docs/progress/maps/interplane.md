# INTERPLANE evidence map

[Document of record](../../INTERPLANE.md) · [Acquisition audit](../../NOMAD_Phase_1.md) · [Localization results](../five-region.md) · [Microscopy runs](../microscopy-join.md) · [Current state](../../handoff/CURRENT.md)

> Can AI learn how basement membrane morphology is expressed across different electron microscopy techniques, and use that relationship to improve the automated quantification and discovery of structural variations?

The [eight source studies](interplane-literature.md) explain why localization,
boundary measurement and conditional prediction need different controls.

Follow the released [sampling comparison](ranking-result.md), the
[coverage limits of flank prediction](flank-result.md) and the
[two-head training proposal](depth-pairing.md) separately. These studies
answer different parts of the recognition and measurement questions.

## The test that decides the claim

Reserve part of a TEM observation **before** using the surrounding morphology to choose a reference. Predict the reserved part. Measure how much the prediction adds over the acquired image, ordinary continuation and a TEM-only library. A closer fit on points used to retrieve a section cannot answer that question.

The acquisition audit reports **846,152 marked pixels out of 37,748,736** across nine TEM images. Different brush widths occur in the drawings. Seven serial SBF-SEM planes share a 7 nm in-plane pitch. Only plane 0031 carries a drawing. The modalities are unpaired. Nominal section thickness and distance between serial acquisitions are different quantities. The step in depth remains unverified.

## Which result supports which claim?

| Question | Evidence available on 17 December 2026 | Next evidence required |
|---|---|---|
| Can the model localize marked basal lamina? | The [supported parent](../threads/centerline-joint-t28-0.md) reached 48.81% Dice. [Frozen averaging](depth-readouts-result.md) reached 52.30% as a control on the same nine drawings. | Test [reference recognition](reference-recognition.md) against both. Require a released prospective estimate and external comparison before claiming a ranking. |
| Where are the physical edges? | Native greyscale profiles and mask intercepts can be inspected. Brush widths can differ even at similar contrast. | Compare [two-edge predictions](native-boundary-evidence.md) against a reserved intensity profile. Keep calibration, edge locations and abstentions. Independent anatomical boundaries are unavailable. |
| Can the serial stack supply useful geometries? | The [earlier detector](../microscopy-join.md) scored 9.26% Dice on 0031. A second detector reached 4.87%. None of four automatic traces reaching that face touched its drawing. | [Test frozen recognition](../cycles/serial-recognition/protocol.md), then verify trace identity, drift and support across faces. Keep drawing-guided tracking separate. |
| Can a projected example resemble TEM? | The [previous search](../microscopy-ui.md) compared whole profiles. The interval selection and ranking both had access to the part being compared. | Retain those runs as descriptive studies. For prediction, freeze disjoint context and target before retrieval. |
| Does depth add predictive information? | The [first masked study](../microscopy-interplane.md) locked 52 predictions. Across 36 scored windows, serial predictions reached 6.73% pooled Dice, interpolation 5.39% and an other-region TEM library 0%. Only five windows contained marks. | Establish serial identity and increase the yield of informative sites without looking at their targets. Reassess all methods at the same sites. |
| Does guidance improve the mask? | Pooled Dice fell from 42.42% on the acquired mask to 42.39% after guidance. Geometric and linear guidance tied. | Keep both controls and retain each changed pixel. The full-field 48.81% TEM score uses a different model, sampling frame and aggregation. |
| Can a proposed change be justified? | A gap can be a detection failure or an observation worth retaining. | Compare original pixels with the frozen proposal. Preserve unsupported gaps and unresolved cases for review. |

## What sent the investigation back to recognition?

The [held-interval measurements](../microscopy-interplane.json) preserved
the predictions before revealing target evidence. Three of the four
automatic serial crops reaching 0031 contained ink, yet none of their
tracked masks overlapped it. Selecting patches with the drawing raised
a different question. That exploratory intervention reached 6.62% on
the TEM windows and spent the only available serial reference.

The [controlled comparison](../cycles/serial-recognition/protocol.md)
transfers ten fitted heads with their original training cutoffs. Its
eligibility follows from the [matched TEM result](../threads/centerline-joint-t28-0.md).

```mermaid
flowchart TD
  A["Middle readout gained 1.42 Dice points over final on TEM"] --> B["Check five folds, source weights and controls"]
  H["T40 lost 2.98 points in that comparison"] --> B
  B --> C{"Investigator accepts matched comparison?"}
  C -->|No| D["Publish deferral and reason"]
  C -->|Yes| E["Seven clean serial faces • No training"]
  E --> F["Middle and final readouts × original and overlap grids"]
  F --> G["Seal per-fold scores, votes and masks on every face"]
  G --> I["Open 0031 mark and prior detector mask in evaluator"]
  I --> J{"Middle overlap beats all three controls?"}
  J -->|Yes| K["Investigate whether tracked contours reach the marked structure"]
  J -->|No| L["Locate failed factor, recovered marks and losses"]
  K --> M["Screen mechanism and alternative using two literature queries"]
  L --> M
  M --> N["Record testable change, deferral or closure"]
```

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
