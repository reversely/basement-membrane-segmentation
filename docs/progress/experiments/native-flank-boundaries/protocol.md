# Can two flanks predict the native edges between them?

17 December 2026 · [Plan](../../cycles/flank-boundaries/plan.json) · [Evidence and Valency searches](../../maps/native-boundary-evidence.md) · [Method](../../../INTERPLANE.md) · [Prior masked comparison](../../microscopy-interplane.md)

## Why measure this now?

Two training draws of the [directional test](../../threads/directional-continuity.md)
increased Dice against the shuffled control at matched recall. Both
increased contrast error across fields and on the shared sites. The
numerical trigger uses the field comparison. In the prior masked comparison,
unguided native examination at T38-1 reduced mismatch from 63.56% to
41.92% and reduced intersection from 74 to 39 of 74 marked pixels.
The supervisor reconstructs these comparisons. Admission needs the same
direction of change in both draws and at least one interval with fewer
mismatches alongside lost marked pixels. An investigator must then accept
the exact experiment, available evidence and competing explanations.

**Prediction.** Allowing a local background slope during edge selection
will improve the fit to an unseen transverse intensity profile and the
support for its two predicted transitions. An affine fit can also absorb
features of neighbouring tissue. Better profile fit alone is insufficient.

## What is fixed before accessing the centre?

Use the original 52 automatic TEM windows from the [released study](../../microscopy-interplane.json).
This is a development comparison on known windows selected for bilateral
support. The prior outcomes are public. The centre is hidden from this
operator, with no claim of a fresh test cohort.

Bind the study, station and packet locks, source array and manifest
digests, centre, native pitch and original transverse sampling. Choose the
nearest recorded context row on each side by physical distance. Neither
can be a reserved centre row. Never select a replacement row by contrast.
Read only the two authorized native lines for that station. Preserve the
mean absolute difference between exterior strip medians, 200–400 nm on
either side, as a descriptive measure of asymmetry.

| Method | Selection on each flank |
|---|---|
| Sloping band, primary | Choose the unique least-squares minimum of a positive dark band on a line. |
| Flat band | Choose endpoints by the same criterion on a constant background. |
| Gradient | Use the actual archived gradient pair or abstention from the source context. |
| Line only | Estimate background intercept and slope without an edge or a width. |

For the band searches enumerate the original native inter-pixel midpoints.
Keep edges in ±200 nm, spacing 15–200 nm and absolute centre offset at
most 60 nm. Apply these limits to the gradient pair too. Reject ambiguous,
rank-deficient and nonpositive-depth solutions. With endpoints fixed,
use the same affine readout for all three bands. Fit
`a + b x − d 1[L ≤ x < R]` on the complete flank. Interpolate its
parameters and endpoints by actual distance to the target row. Retain
both flank fits, endpoint brackets, reasons for abstaining and the final
predictions. The [operator](../../../../src/interplane/boundary.py)
uses exact integer comparisons for the search and native pixel brackets.

The original and current microscopy source hashes differ. Before admission
the current operator reproduced every stored pair or abstention on 104
flanks. The gradient arm consumes the archived decisions. No guide, image
classifier, drawing or central intensity enters the fit.

```mermaid
flowchart TD
  A[Two directional draws and the released windows] --> B{Score trigger and admission}
  B -->|Defer| C[Record missing evidence]
  B -->|Compare| D[Two locked flank rows per site]
  D --> E[Three band estimators and a line]
  E --> F[Seal predictions for every field]
  F --> G[Read central profiles once for assessment]
  G --> H{At least one common site per field}
  H -->|No| I[Unresolved with field names and coverage]
  H -->|Yes| J[Compare errors and transition signs]
  J --> K[Check supported pairs across all sites]
  K --> L[Publish every outcome and both search records]
```

## How the result is decided

The separate evaluator opens the centre only after all prediction jobs
are committed. It binds every measurement to the complete prediction
seal. Compute mean absolute intensity error within ±200 nm. Test the
immediate adjacent pixel difference across each predicted boundary.
A supported pair falls on entry and rises on exit. Never search along
the target row to improve placement. Report both signs, joint support,
apparent width in nm, per-field coverage and each abstention reason.

Average common sites within fields, fields within regions and regions
equally. If any field lacks common support, report unresolved. Otherwise
require strictly lower error than all three controls, strictly higher
joint support than either band control and at least as many supported
pairs as either band control across **all 52 sites**. A tie in a strict
comparison fails. Order paired differences by observed asymmetry without
choosing a subgroup after assessment.

No fit to training labels and no change to any segmentation is authorized.
Width here is a horizontal intercept. Physical boundary accuracy, genuine
interruptions and anatomical identity require independent evidence.
The numerical limit is one hour elapsed, two CPU hours and 2 GB, with
at most two attempts per job. After scoring, the investigator must address
the strongest competing explanation and screen two distinct public
queries before recording a successor, deferral or closure.

[Signed admission](../../cycles/flank-boundaries/boundaries/assignment.json)
