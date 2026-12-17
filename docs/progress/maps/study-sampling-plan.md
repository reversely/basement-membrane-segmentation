# Does changing the pixel grid explain the regional reversal?

[Phase 5 §§5–7](../../NOMAD_Phase_5.md) · [Sampling measurements](../../../src/nomad_harness/sampling.py) · [Working pitch](../../../src/nomad_harness/pitch_control.py) · [Planner and evaluator](../../../src/nomad_harness/study_sampling_plan.py) · [Replay checks](../../../tests/test_study_sampling_plan.py)

Sampling (S) investigates whether a method loses its advantage because
the image has fewer pixels per unit length. A frozen head sees the
original image, the same field of view on a coarser grid and the
coarsened image restored to the original grid. The last two inputs share
the information loss. They differ in the grid supplied to the model.
This experiment cannot identify an effect of a different microscope.

## What happened with T01 excluded

The [unaltered benchmark](../../../artifacts/reports/inner01/mechanisms-evidence.json)
showed opposing regional effects for W+E against E alone. Adding the
native branch changed Dice by +2.05 percentage points in T24, +1.01 in
T28, −3.48 in T32 and +0.14 in T40. Both the gain in T28 and the loss
in T32 occurred at the coarser native pitch. Pitch alone did not
separate the signs. W against L and W+E against W gained in every
region, so neither comparison triggered a frozen sampling test.

The [recorded frozen measurements](../../../artifacts/reports/inner01/sampling-evidence.json)
give these W+E minus E Dice differences in percentage points. Each
regional mean gives equal weight to its eligible fields.

| Region and fine fields | Identity | Coarse | Round trip | Coarse change | Round-trip change |
|---|---:|---:|---:|---:|---:|
| T24, T26 | +2.05 | +3.57 | +3.18 | +1.51 | +1.13 |
| T28, none | — | — | — | — | — |
| T32, none | — | — | — | — | — |
| T40, T44 and T46 | +0.14 | +0.54 | +0.02 | +0.40 | −0.12 |

**Zero of two eligible regions showed a relative loss on the coarse
grid.** T44 alone went from −0.44 to −1.00 points. T46 went from +0.71
to +2.08. Counting T44 as an independent regional failure would change
the question. On T26, W+E's absolute Dice dropped from 47.11% to
43.81%, while E fell from 45.05% to 40.24%. The relative advantage
grew. The frozen evidence closes this refit question for this search.
It supplies no new five-region score.

## Which observations open work

```mermaid
flowchart TD
    A["Verify one released private search and its sixteen benchmark products"] --> B["Recompute regional Dice and signs within each native pitch"]
    B --> C{"Opposing signs for W vs L, W+E vs W or W+E vs E?"}
    C -->|No| X["Record each unsupported contrast"]
    C -->|Yes| D["Take the union of participating heads and all fine fields"]
    D --> E["Reserve one mandatory frozen comparison across four folds"]
    E --> F["Identity · area integration on the unchanged grid"]
    E --> G["Coarse · integrate image cells at approximately 5.510 nm"]
    E --> H["Round trip · restore the coarsened pixels to the native grid"]
    F --> I["All requested returns, original heads and thresholds"]
    G --> I
    H --> I
    I --> J{"Verified inputs, tokens, masks and identity bytes?"}
    J -->|No| Y["Reject the release"]
    J -->|Yes| K["Compute candidate-minus-comparator Dice per field and region"]
    K --> L{"Does the relative difference fall after coarsening?"}
    L -->|No| M["Retain regional dependence"]
    L -->|Yes| N{"Does it also fall after restoring the grid?"}
    N -->|Yes| O["Information loss remains compatible"]
    N -->|No| P["Grid-specific loss in this region"]
    P --> Q{"Two distinct regions for this same contrast?"}
    Q -->|No| R["Retain localized evidence"]
    Q -->|Yes| S["Propose paired fixed-pitch refits on all four splits"]
    S --> T["Measure each method against its native parent and assess the paired change"]
```

The identity transform must reproduce the original clean pixels, pitch,
native logits and thresholded mask. The other two modes keep the image
extent. For a native side length of 2048 and pitch of 3.377049552 nm,
the coarse side length is 1255 and the realized pitch is 5.510914329 nm.
The worker interpolates coarse logits at native pixel centres before
applying the unchanged threshold. The round trip interpolates image
pixels before inference. Every mode is scored against the original
drawing. Encoder features are keyed by the actual working pixels,
geometry and frozen encoder identity.

## Supervisor interface

1. Call `proposals(search, diagnostics, native=native, probes=limits)`.
   The sealed diagnostic comes from `study_evidence.diagnose`. Supply the
   exact inner job to compact-product mapping. The response carries
   `screen`, `briefs`, `plans`, `pending` and `excluded` records.
   The operation limits come from the controller. If a cold operation
   has no approved bound the scheduler withholds its timing reservation.
2. Pass the briefs into `study_policy.schedule`. The `sampling` plan
   contains the participating native jobs, head hashes, fit receipts,
   training coordinate digests, thresholds and matched control receipts.
   Its map arms have names such as `W+E@coarse`. Every arm records exact
   field IDs in each of the four folds. Empty folds remain visible and
   consume zero inference units. On this search there are six map arms
   and three fine fields. The resulting 18 requests use zero fits.
3. After reservation, call `requests(plan)`. For a map task of arm
   `a` in fold `g`, read `m = plan['probes'][a]['method']` and
   `p = plan['probes'][a]['probe']`. Each entry
   `requests(plan)[g][f][m][p]` for a reserved field `f` identifies one
   lease. Resolve the original inner fit by its `job` key, then obtain
   `kwargs = inference(plan, a, g, f, fitted)`. This checks the signed
   inner fit, split, recipe, build, training draw and threshold. It
   disables the separate W+E alignment control. Call
   `study_roles.infer(config, storage, **kwargs)`. A timing
   job permits only the field and operation in that timing reservation.
   Never fit or recalibrate these heads. An old archive without a signed
   fit receipt cannot authorize prospective inference.
4. Preserve the same nested mapping for signed prediction returns,
   including empty fold dictionaries. Pass it to
   `assess(config, storage, plan, products=products, predictions=predictions)`.
   Supply `products[g][method]` for all four original benchmark products
   per fold. The evaluator checks completeness before loading drawings,
   reopens content-addressed arrays and verifies the frozen source,
   working geometry, token library, threshold and identity. It seals
   the per-field measurements and the individual prediction receipts.
5. Rebuild proposals with `frozen=assessment`. The planner replays
   `pitch_control.eligibility` separately for each contrast. It retains
   per-fold denominators, signed changes and missing observations in
   `conditions`. Only a coarse change below zero with a round-trip
   change at least zero qualifies. At least two distinct development
   regions must meet this condition for the same pair. Positive
   `grid_loss` indicates this loss. A loss in both transformations
   retains the information-loss finding with no grid-specific sign.
   No region with zero fine fields supplies a sign.

## What a fixed-pitch result must measure

Once a complete training reservation exists, `jobs(plan)` generates
only the `fixed_pitch` refits. Each participating method appears once
per fold, even if it belongs to several eligible contrasts. Both
training and inference use the realized common pitch. Training rows
remain at the original physical locations and scored outputs return to
the native grid. The evaluator must match the original training draw,
calibration partition and control receipts in every fold.

For a candidate A and comparator B, retain both within-method effects
and compute the paired effect for every region and the equal-region
mean.

```text
native difference = Dice(A native) − Dice(B native)
fixed difference  = Dice(A fixed)  − Dice(B fixed)
paired effect     = fixed difference − native difference
```

The frozen test only asks whether the loss can be reproduced. A new fit
requires this separate comparison. Whole-field Dice across all four
regions remains the selection measure. Keep W as the segmentation
reference and report local trade-offs separately.

## Verification boundary

Run `.\interplane.cmd submit test -q --tb=short tests/test_study_sampling_plan.py`
in the attached workspace. The replay uses genuine T01-excluded maps,
archived heads, clean images, drawings and token volumes. The historical
archive predates the signed isolated-role returns. It can verify the
sampling arithmetic and exact identity predictions. A full prospective
release and any positive training authorization require their own
signed products.
