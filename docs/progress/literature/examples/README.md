# Which unmarked examples should influence training?

[Map](../../maps/examples.md) · [Protocol](protocol.md) · [Trial design](../../experiments/example-selection/protocol.md) · [Sources and proposal](findings.json)

**Test one bounded change to the influence of unmarked rows.** The
original W+E classifier predicted 645,714 pixels outside the drawing on
the eight development fields with T28 excluded. A high score there
could represent a confusing lookalike, a slight shift or an unmarked
part of the same structure. The [original receipts](../../../../artifacts/reports/inner01/inner-receipts.json)
measure agreement with paint. They cannot distinguish these explanations.

## Screening

Two [registered Valency MCP queries](queries.json) returned 16 distinct IDs
on 17 December 2026 UTC. All 16 were new to the prior reviews. Each query
requested PubMed, arXiv and bioRxiv. The search warned of similar matches
and low DOI coverage for the mining query. We retained records by relevance.

| Receipt | Hits | Retained abstracts | Background | Excluded | Duplicate versions |
|---|---:|---:|---:|---:|---:|
| [Hard examples](searches/hard-mining.json) | 8 | 3 | 2 | 2 | 1 |
| [Incomplete labels](searches/incomplete-labels.json) | 8 | 2 | 3 | 2 | 1 |

The [screening record](screening.json) identifies each preprint and
journal pair. Two retained abstracts were from PubMed and three from
arXiv. No retrieved abstract isolates this exact intervention on a fixed
linear head. No external labels or images enter the trial.

## Evidence for and against

[Lee and colleagues](https://pubmed.ncbi.nlm.nih.gov/38116763/) used
mistakes from an initial classifier to inform another round of training
in histopathology. [Xiao and colleagues](https://arxiv.org/abs/2305.08462)
reported a 1.37% average mIoU improvement using learned pixel difficulty
weights. Both change more than the assignment tested here. They motivate
a control that holds the representation and total class weights fixed.

Three observations argue for caution. [Gland segmentation](https://arxiv.org/abs/2206.06665)
benefited from emphasizing credible examples in noisy weak supervision.
[Cell detection](https://arxiv.org/abs/2302.08050) improved across four
datasets when treating unannotated locations as uncertain. In a
[retinal vessel study](https://pubmed.ncbi.nlm.nih.gov/41868213/),
performance deteriorated with increasing label displacement. An increase
in precision could come from suppressing real but lightly marked structures.
Keep missed paint, faint-site reach and recall visible.

The selected trial freezes difficulty after the original fit and assigns
the expected influence of choosing the higher-scoring of two unmarked
rows. The specific pair rule is a local design choice that avoids selecting
a mining threshold or discarding easy rows. A permutation tests whether
the assignment itself matters.
