# Does tile context improve a mask while obscuring the route?

The question is which part of overlapping inference changes the result. The
decision is whether an additional, distinguishable control is worth proposing.
This search does not authorize a fit or a change to the evaluation rules.

## What is already known here

The [original analysis](../../../NOMAD_Phase_2.md) distinguishes finding a
plausible region from following a specific interface. [Phase 4](../../../NOMAD_Phase_4.md)
uses the same held-out whole-field Dice for every segmentation. Route preference
compares the score on a drawn bend with that on its reflection. It is a
conditional test of the map, with no ground truth about the alternative's
anatomical identity.

With T28 excluded, changing the spacing of 224-pixel cores to 112 pixels and
averaging coincident scores produced the following first-draw changes against
the original joint native and encoder model. Values are percentage points.

| Region of the image | Dice | Precision | Recall | Route preference | Faint-site reach |
|---|---:|---:|---:|---:|---:|
| Whole field | +2.07 | +2.72 | +1.29 | −1.18 | +2.66 |
| Seam bands | +2.04 | +2.92 | +0.52 | −1.57 | +1.52 |
| Interior | +2.05 | +2.56 | +1.62 | +0.18 | +4.21 |

[First draw](../../../../artifacts/reports/inner01/grid-interventions.json)
and [second draw](../../../../artifacts/reports/inner01/grid-repeat.json) used
the same fields. The second draw gained 2.35 Dice points after calibration
and 2.30 at the original threshold. It does not establish an independent
replication of the route effect. A single region triggered the overlap test.

The [projection implementation](../../../../src/nomad_harness/grid_features.py)
uses equal weights on coincident scores. Spacing is a multiple of the
14-pixel token width. The 112-pixel input halo already discards the outer
part of the input patch. The seam bands were fixed for the original and
shifted grids. New overlap-core edges do not define the seam stratum.
Added context, averaging and the changed number of predictions at different
pixel locations remain possible explanations. A paper that merely suggests
using overlap repeats a tested action.

## Search and screen

Use only the user's Valency MCP. Queries use public technique and modality
terms. Keep private images, measurements, the identity of the fields and
repository text local. Search three complementary topics in order.

1. Electron microscopy membrane segmentation and tile-context artifacts.
2. Controlled patch blending or shift sensitivity in microscopy.
3. Learned features, sensitivity to thin structures and continuity versus Dice.

Screen at most ten distinct records per topic in service order. Deduplicate
across topics by DOI, then normalized title. Aim to inspect up to six primary
studies, prioritizing controlled comparisons, close modality and contrary
outcomes. Record empty searches and exclusions. Treat an abstract alone as
limited evidence. Separate tissue and microscope differences, architecture
changes, different training sets and metrics. Keep an unsupported mechanism
open if the search cannot discriminate it.

## Decision

Extract what the study actually changed, what stayed fixed, the endpoint,
direction of effect and limitations. Compare each proposal to existing work.
Advance at most two distinct questions to the investigator with matched
controls, predicted counterexamples, label use and incremental cost.
Any intervention beyond [Phase 5 §5.3](../../../NOMAD_Phase_5.md) needs a
separate prospective decision before it can enter an experiment.
