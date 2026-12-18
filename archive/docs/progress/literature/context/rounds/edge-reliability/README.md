# Are central predictions more reliable?

**Open question.** The join moved and became weaker. No result yet
establishes which overlapping prediction was closer to the drawing.
The next useful comparison would examine the individual predictions
before averaging. No method change or model run was authorized here.

## What changed since the first review

[The earlier proposal](../../README.md) compared equal averaging with
central and reversed weighting. The [measured diagnostic](../../../../experiments/moving-seam/results.json)
now shows partial redistribution in all eight development fields.

| Mean absolute logit jump | Original grid | Uniform overlap |
|---|---:|---:|
| Mean at the fourteen reference phases | 0.205 | 0.177 |
| Excess at the original join above that mean | 2.981 | 1.289 |
| Excess at the added half-stride join | −0.007 | 1.299 |
| Sum of both excesses | 2.974 | 2.588 |

The sum fell 12.98%. Ordinary jumps fell too. When some contributors
continue across a join and others change, averaging can soften the jump
even if neither location predicts the membrane better. The two-phase sum
is a diagnostic of model scores. It does not measure an error rate.
On this [development draw](../../../../threads/overlap.md), uniform
overlap gained 2.07 Dice points while seam route preference lost 1.57
points. The route comparison uses bands and the jump comparison uses lines.

## What the new sources can distinguish

* **A halo can suffice in some architectures.** [Possolo and Bajcsy](https://pubmed.ncbi.nlm.nih.gov/39015626/)
  established exact stitching under model-specific receptive-field and
  stride conditions. [Reina et al.](https://pubmed.ncbi.nlm.nih.gov/32116512/)
  found adverse tiling effects on other configurations. [Huang et al.](https://arxiv.org/abs/1805.12219v3)
  varied input size at inference and reported modest accuracy gains. None
  establishes exactness for a transformer attending across a crop.
* **Contributor selection and averaging answer different questions.**
  [Bullinger et al.](https://arxiv.org/abs/2306.00823v2) describe replacing
  predictions with limited context in overlapping terrain tiles. Their
  overall system also changed training. [Wang et al.](https://pubmed.ncbi.nlm.nih.gov/31595105/)
  found that multiple transformed views could help MRI segmentation
  without a preference for central pixels. The individual contributors
  need their own matched comparison.
* **Token phase and token position differ.** [Ercan](https://arxiv.org/abs/2606.08132v1)
  reported modest gains from varying grid phase against a compute-matched
  shift control. Here the stride spans exactly eight tokens, preserving
  phase. A pixel still changes position within the input. [Yang et al.](https://arxiv.org/abs/2401.02957v2)
  traced artifacts in dense transformer features to positional embeddings.
  [Mannes](https://arxiv.org/abs/2606.00124v1) also found that positional
  references could stabilize features under shifts. Neither finding
  identifies the source of errors at this particular interface.

## The proposed control

Retain the [448-pixel input with 112 pixels of context](../../../../../../src/nomad_harness/grid_features.py)
around each core. [The 18 × 18 token crop](../../../../../../src/nomad_harness/encoder.py)
contains the interpolation support for a 224-pixel output. An edge of this
output is already well inside the input tile. Cropping the token array
after encoding does not restrict which pixels informed the attention.

For each common target, pair cores separated by 112 pixels along one
axis and sharing the other origin. Compare the two scores **before
blending** using the same frozen head, native contribution and original
training threshold. Define proximity using the pixel center relative to
the full core, including when the final core is clipped by the field.

* In paint, count cases where only the central contributor recovered
  the pixel and cases where only the peripheral contributor did.
* Off the drawing, count predictions removed and added by the more
  central contributor. Unmarked pixels have no adjudicated anatomy.
* Report ties, the number of eligible pairs and the number of target
  pixels in each class. Average the available orthogonal pairs for
  each pixel before counting its contribution to a field. Keep axes
  and directions visible, then weight fields within regions and regions
  equally. Preserve any unavailable stratum.
* Use pairs with both original input tiles fully in bounds for the
  central comparison. Report pairs touching reflected input separately.
  A single available contributor on an axis gives no pair there. Do not
  invent a preceding core or recenter a truncated one.

A consistent gain on one class with no loss on the other would support
further investigation. Opposing signs between classes or regions remain
trade-offs. Even a positive result would leave altered context and
position encoding entangled. This comparison does not change any
segmentation or reopen a selection. The existing uniform and reversed
weight controls would still be required before attributing a gain from
weighted inference to centrality.

## Search record

The [brief](brief.json), [protocol](protocol.md), [five calls](queries.json)
and [registration](registration.json) precede retrieval. Valency returned
50 hits on 17 December 2026 UTC. Five repeated IDs left 45 unique IDs.
Four were already catalogued by the previous context review. One of those
also occurred in the robustness review. One further preprint matched a
new journal record by DOI. Of the remaining 40 works, eight were retained
for comparison, ten were background and 22 were excluded. All claims
about papers here use abstracts and metadata. The primary comparisons
did not report error for individual contributors under this exact halo.

[Crop distance](searches/crop-distance-errors.json) ·
[Adverse tiling effects](searches/tiling-adverse-effects.json) ·
[Exact inference](searches/halo-equivalence.json) ·
[Transformer position](searches/transformer-crop-position.json) ·
[Boundary attenuation](searches/boundary-attenuation.json)

The title query used Valency's semantic expansion. Unrelated optimization
papers were excluded. Several results lacked DOIs. The [screening record](screening.json)
lists every decision and [structured findings](findings.json) record
the limits, proposed controls and cost.
