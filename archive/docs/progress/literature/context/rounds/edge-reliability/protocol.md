# Are predictions near a cropped core edge less reliable?

## Observation that opened this review

[The first context review](../../README.md) motivated a test of whether a
visible join disappears or moves. The [registered comparison](../../../../experiments/moving-seam/protocol.md)
measured jumps on the same eight development fields. [All eight](../../../../experiments/moving-seam/results.json)
showed partial redistribution. Across four equally weighted regions,
excess logit jumps fell from 2.981 to 1.289 at the original boundary and
rose from −0.007 to 1.299 at the added one. Their sum fell 12.98%.
Even the mean jump on the fourteen reference phases fell from 0.205 to
0.177. Uniform attenuation of spatial variation remains an alternative
to better reliability near the center.

The [grid code](../../../../../../src/nomad_harness/grid_features.py) uses
448-pixel inputs, a 112-pixel halo around each 224-pixel core and a
112-pixel stride under overlap. The [encoder](../../../../../../src/nomad_harness/encoder.py)
retains tokens 7 through 24 inclusive on each axis for interpolation.
The step preserves the 14-pixel token phase. At the start of an axis
there is no preceding core. The last core may be partially visible.
A result about raw patch boundaries, an infinite grid or a convolutional
receptive field may transfer poorly.

## Questions and search order

1. Are predictions at different crop positions ever compared on the same
   target pixels against the same reference? Which errors worsen near an edge?
2. Which studies compare tiling, full-field inference and aggregation,
   including adverse or negligible effects?
3. Under which assumptions does a halo suffice for exact tiling?
4. Can crop position or positional embeddings change a dense transformer
   output even when pixel and token grids stay aligned?
5. Can smoothing or disagreement attenuation improve apparent continuity
   without improving boundary accuracy?

Use only the installed Valency MCP through the harness. The
[five new queries](queries.json) use public search terms, in order, with
at most 50 returned records in total across PubMed, arXiv, bioRxiv and
medRxiv. Do not repeat earlier searches. Save service warnings and identify
any failed call. An interrupted request can resume under its unchanged ID.

## Screening and decision

Screen every distinct returned ID. Identify previous records and versions
across the three prior area reviews using ID, DOI or normalized title.
Keep the journal version when a new study appears in multiple forms.
Set aside narrative reviews and new training objectives without informative
controls. Prioritize within-model comparisons, per-location measurements,
matched grid changes and negative findings. Distinguish evidence about
segmentation accuracy, map consistency and reconstruction fidelity.
Identify the evidence level of each extracted claim. Retain missing
comparators and unreported effects explicitly.

The prior weighting proposal already compares central and reversed
weights with uniform blending. Repeating it adds no new content. Recommend
a distinct test only if a retrieved primary study identifies a way to
distinguish reliability from attenuation. Otherwise keep the alternatives
open. Any new proposal must state label access, matched controls, cost,
counterevidence and transfer limits. [Phase 5](../../../../../NOMAD_Phase_5.md)
remains in force. This review authorizes no training, inference, access to
drawings or change to the segmentation endpoint.
