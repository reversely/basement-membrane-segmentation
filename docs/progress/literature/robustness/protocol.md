# Acquisition robustness · Search protocol

Prepared 16 December 2026, Toronto, before retrieving article records.

## Why investigate?

Does a change in the input image, its sampling grid or the representation explain missing faint stretches? Look for studies that isolate one of these factors while keeping the segmentation task fixed. A useful result would distinguish an effect specific to the native features from one that survives adding a frozen encoder.

The [prior review](../../../NOMAD_Phase_2.md) already covers Cao’s brightness specialists, GBMSeg, a shared head across encoders and local plus learned features. The [development record](../../research-journal.md) already tested a 500 nm standardized intensity channel against a whole-image channel, a half-contrast probe and a coarsen-and-restore probe. Repeating those experiments requires a new discriminator.

## Where the search starts and stops

1. Send the six [registered queries](queries.json) through Valency MCP. Search public PubMed, arXiv and bioRxiv partitions, without a date cutoff. Record any inaccessible partitions. Use the first 12 results per query in provider order. One title query with semantic expansion disabled checks whether the conceptual searches miss direct studies.
2. If the initial results leave a mechanism unresolved, use up to three further searches of at most 12 results each. Target the missing comparison with a more specific query or follow a relevant paper’s neighbors or citations. Record the gap and exact call. Use up to six identifier lookups for ambiguous or incomplete metadata. Keep failed or empty searches in the record.
3. Link hits by DOI, then normalized title, and check versions, year and authors before merging related preprints. Count multiple returns of the same experiment once. Keep distinct experiments from a common dataset separate and flag shared data.
4. Identify direct evidence on basement membranes in biological TEM, adjacent evidence on other biological electron microscopy segmentation targets, and indirect evidence on related microscopy under an explicitly isolated image transformation. Exclude material science, image enhancement without segmentation evidence, diagnosis alone and papers whose only overlap is terminology. Label unconfirmed details as unknown.
5. Extract the target, modality, data split, transformation, comparator, metric, observed direction and limitations. Preserve counterexamples, missing controls, and evidence that a method bundles several changes. Distinguish the authors’ results from proposed transfer. Treat abstracts as abstract-level evidence. A reported score under another task or split cannot replace the matched local comparison.

## What may enter a new proposal

Connect a source to an unresolved local observation, a falsifiable prediction, a matched control and an estimate of label and compute requirements. Retain at most two proposals with a genuinely different mechanism. Unresolved evidence may justify no proposal.

Use [Phase 4](../../../NOMAD_Phase_4.md) for training-only calibration, whole-field Dice, precision and recall. Keep original contrast strata, fixed-area reach and course measurements alongside them. [Phase 5](../../../NOMAD_Phase_5.md) governs eligibility within each search. A literature result alone cannot release a refit or widen a live search. Methods requiring new families, labels, additional images or target adaptation remain proposals for a future protocol.
