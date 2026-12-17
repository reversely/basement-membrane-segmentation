# Tile context and continuity

**Decision — investigate the source of the gain before changing the model.**
The first development draw gained almost the same Dice at registered seams
and in the interior. Preference for the drawn route fell at seams. A
stitching artifact and a wrong turn are distinct failures. The original
prediction of better route choice at seams failed. The two questions
below have not been run.

## What evidence did the search recover?

On 17 December 2026 UTC, Valency searched PubMed, arXiv and bioRxiv with
the [registered questions](protocol.md) and [four calls](queries.json).
The [EM context search](searches/em-context.json) returned 10 records,
[patch blending](searches/patch-blending.json) six,
[window weighting](searches/window-control.json) four and
[thin structures](searches/thin-routes.json) ten. The title search timed
out once and succeeded on the same request. Valency reported semantic
expansion and weak matches. Two speech and audio papers were excluded.

Of 30 hits, 28 had distinct record IDs. A preprint and its journal article
shared a DOI, leaving 27 distinct works. The [screening log](screening.json)
retains six for detailed abstract review, keeps five as background and
excludes sixteen. Common exclusions were different training objectives,
3D context unavailable here and tasks that do not separate patch position
from model changes. These are abstract-level findings from a bounded search.
No score on a different task is a target for lung segmentation.

| Prior evidence | What it changes here |
|---|---|
| [Pielawski and Wählby](https://pubmed.ncbi.nlm.nih.gov/32163435/) compared averaging with four windows for overlapping predictions. Hann led on structural similarity. They also reported fewer edge errors using Dice. | Compare where weight is placed on the **same predictions**. Whole-field Dice leadership and preservation of bends were not established. |
| [Carrara et al.](https://arxiv.org/abs/2607.18990v1) assessed seam gradients in fluorescence reconstruction. | Test a localized jump in the score field independently from the drawn route. The source task involved image splitting and included stochastic predictions. |
| [Buglakova et al.](https://arxiv.org/abs/2503.19545v1) found that normalization could produce tiling artifacts in microscopy pipelines. | Keep an alternative to spatial context open. The [frozen transformer](../../../../third_party/dinov2/dinov2/models/vision_transformer.py) uses LayerNorm. Replacing it with BatchRenorm has no direct support here. |
| [Seyedhosseini et al.](https://pubmed.ncbi.nlm.nih.gov/22003676/) used multiscale spatial context for neuron membrane detection. | Wider context can affect a membrane classifier far from a seam. Several features changed together in that study. |
| [Shi et al.](https://pubmed.ncbi.nlm.nih.gov/37505461/) observed that EM readers were sensitive to structure and tolerated small shifts. [Berger et al.](https://arxiv.org/abs/2412.14619v1) found that connectivity conventions and reference artifacts could change rankings. | Keep Dice, route choice and displacement visible together. Joining every gap might bridge a real opening or follow a neighboring structure. |

## What could discriminate the explanations?

**1. Check whether a discontinuity actually moves.** Compare the same
saved scores before and after overlap. Within every complete 224-pixel
period, measure the absolute one-pixel score jump across each line normal
to the grid. Compare the original boundary at phase 0 and the added boundary
at phase 112 to the mean of the other 14-pixel-aligned phases. Keep whole
periods with both adjacent pixels in bounds. Pair positions across maps.
Show the same measurements on clean image intensities separately.

If the original excess falls while the half-stride excess rises, the
artifact may have moved. If the original excess falls without a new one
and turns still worsen, a smoother join did not solve the routing error.
This is a proposed descriptive adaptation of the gradient idea. It needs
no new fits or labels and would not change the segmentation ranking.

**2. Test where to put trust inside overlapping cores.** If the first
check supports a location-dependent artifact, take the same frozen heads
and cached token arrays. Keep equal averaging as the parent. Apply a
separable Hann window to the **224-pixel output core** after cropping the
input halo. Sample at pixel centers and divide each weight by the local
sum so that single-coverage pixels retain their original prediction.

For the matched control, swap the two weights wherever both positions
cover a pixel along each axis. With one contributing position leave that
axis unchanged. This reverses which core receives the greatest weight
while preserving the contributors and the sum of squared weights at each
pixel. The reversal is our proposed control. The source paper did not
establish its effect. A gain over equal weighting alone would leave open
whether central predictions are better.

Both arms would use the same native features, heads and folds. Recalibrate
each on training fields only. Test Dice, precision and recall across all
four development regions, then examine exactly the prior seam routes and
the competing interior, recovery, displacement and review results. Retain
a Dice gain with a route loss as a trade-off. This would cost two
map-only arms, each with 24 training and eight validation appearances,
and no new model fits. The weighting experiment is beyond the existing
uniform-overlap action in [Phase 5](../../../NOMAD_Phase_5.md).
It requires a prospective policy decision.

The [structured findings](findings.json) link each proposal to the
retrieved records, controls, rejection rules and costs.
