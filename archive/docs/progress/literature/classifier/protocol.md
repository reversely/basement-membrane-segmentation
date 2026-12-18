# How much does the pixel classifier matter?

Registered on 16 December 2026, Toronto, before retrieval. Search only public scientific abstracts through Valency MCP. The [requests](queries.json) use PubMed, arXiv and bioRxiv with eight results each in provider order. Three searches, 24 slots total, no follow-up calls.

## Questions and controls

The [original review](../../../NOMAD_Phase_2.md) describes intensity-specific forests and a linear sum of native statistics and frozen features. [Phase 4](../../../NOMAD_Phase_4.md) fixes regularized logistic regression for comparing those features. A separate exploratory trial can compare decision functions while holding the representation and observations fixed. It leaves those earlier results intact.

1. Does a nonlinear head on frozen dense visual features improve segmentation over a linear head on the same features?
2. Which evidence transfers to dense microscopy prediction with limited labels? Look for biological microscopy and electron microscopy first.
3. Can changes to the fitting procedure or probe capacity alone explain apparent gains? Look for matched linear and nonlinear probes, conflicting findings and underperformance.

## Screening and decision

Keep every retrieved identifier and query receipt. Link versions by DOI, title and authors. Screen abstracts for target, frozen representation, training unit, changed head, comparator, evaluation and direction. Include direct comparisons and studies that isolate a material control. Mark related pipelines with multiple simultaneous changes as background. Exclude unrelated domains or tasks without evidence about the classifier. Record missing comparisons, unsupported transfer and contrary results.

For any proposed controlled trial specify the unchanged W+E parent, matched training-row and validation comparisons, capacity control, compute, endpoints and rejection rule. Prefer a trainable shallow nonlinear function and the same parameterization with a linear activation. Keep the encoder, sampling, scaling and original 224-pixel grid unchanged. Do not infer efficacy from another dataset or optimize with validation annotations. The [Phase 5](../../../NOMAD_Phase_5.md) benchmark and the separate trial have distinct scopes.
