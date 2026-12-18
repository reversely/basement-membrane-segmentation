# At which depth does the encoder help trace a membrane?

The [representation review](../../literature/representation/findings.json)
motivates a direct, fixed-capacity comparison. This is an exploratory study
of the first development draw with T28 excluded. The original W+E maps
were already observed. The alternatives have no role in the existing
sealed decisions. All four folds must finish before release.

## Prediction

The middle readout should improve mean whole-field Dice and marked-route
preference over **both** the late readout and the final parent. The late
readout separates the specific middle-depth prediction from a benefit of
leaving the final block. A mask gain with worse route choice remains a
trade-off. A loss to either comparator on either check fails the joint
prediction.

## What changes

| Arm | One-based block | Width | Role |
|---|---:|---:|---|
| Original W+E | 12 | 384 | Archived first-draw parent |
| Late | 9 | 384 | Active control |
| Middle | 6 | 384 | Candidate |

Read the midpoint, the point halfway from there to the final block, and
the final block of the same frozen DINOv2 ViT-S/14. The equally spaced
depths are a design choice. Apply the same pretrained final LayerNorm
to each residual output and exclude the class token. Extract all three
in one pass and require the final cropped tokens to equal the archived
original-grid cache on every tile. Store both intermediate feature grids
once per clean field. No labels, fold-specific adaptation or learned
fusion enter extraction.

## Controls and measurement

Retain [Phase 4](../../../NOMAD_Phase_4.md) image normalization, reflected
112-pixel halo, 448-pixel tile, 224-pixel stride, zero origin, token crop
7 through 24 inclusive, and original bilinear interpolation. Do not mix in
overlap, input harmonization, alternate losses or sampling changes.

Keep T01, T24, T32 and T40 intact. Rotate each through validation, fitting
on the other three. Reproduce each training field's first draw of 4,096
painted and 4,096 unmarked pixels. Verify the coordinate digest against
the original W+E record. Keep the nine native channels. Refit the standard
scaler and 393-input logistic head on training rows only with the existing
L2, C = 1 and LBFGS settings. Recalibrate independently by the original
tied-score training sweep. Seal clean validation scores and proposals
before the evaluator opens validation drawings for scoring.

Average fields equally within regions and regions equally. Report signed
Dice differences and changes relative to each comparator, precision and
recall, then marked-route preference, recovery, faint reach and retrieval.
Require strictly positive unrounded differences on Dice and route preference
against both controls. Undefined evidence cannot satisfy the prediction.
Retain losses by field and region even if the mean improves.

Budget 800 original-grid tiles, eight fits and 16 new validation maps.
The [design](design.json) bounds time, storage and attempts. An incomplete
fit, a changed parent or a cache mismatch blocks interpretation.
