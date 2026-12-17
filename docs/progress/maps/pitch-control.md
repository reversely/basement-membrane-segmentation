# Does a common working pitch improve segmentation?

[Sampling evidence](robustness.md#pixel-pitch-or-lost-detail) · [Phase 5 §5.3](../../NOMAD_Phase_5.md#53-the-agents-permitted-changes) · [Operator](../../../src/nomad_harness/pitch_control.py) · [Checks](../../../tests/test_pitch_control.py)

**The original observations do not warrant an S refit.** Only the search
with T40 sealed had a loss specific to the coarser grid, and that loss was
confined to T01. The operator is available if the condition recurs in a
second development region within the same search. There is no held-out
effect estimate for training at a common pitch.

## What would authorize training?

The [frozen probe](../../../artifacts/reports/inner01/sampling-evidence.json)
compares each candidate to its parent on the same fine field. The relevant
quantity is the change in their Dice difference after resampling. For
example, with T40 excluded, adding native features to the encoder gained
0.327 points at the original pitch in T01. It lost 0.120 points after
coarsening and gained 1.069 points when that coarsened image was returned
to its original grid. In T24 both transformations reduced the gain. Loss
of detail remains a plausible explanation there.

```mermaid
flowchart TD
    A["Opposing regional effects<br/>W vs L, W+E vs W or W+E vs E"] --> B["Verify original frozen fits<br/>and the fine-field measurements"]
    B --> C{"Candidate loses relative to parent<br/>only on the coarse grid?"}
    C -->|No| D["Record no relative loss or a loss<br/>also seen on the round trip"]
    C -->|Yes| E{"At least two distinct regions<br/>within one search?"}
    E -->|No| F["Keep the observation and defer"]
    E -->|Yes| G["Reserve both 5.510 nm fits<br/>in each of four development folds"]
    G --> H["Match native training sites<br/>and refit both branches"]
    H --> I["Calibrate on restored training maps<br/>then seal native inference maps"]
    I --> J["Compare Dice, precision and recall<br/>for every branch and field"]
    J --> K["Subtract the original paired difference<br/>from the fixed-pitch difference"]
```

## How are the sites matched?

The implementation uses the actual NeXus steps. For a square image with
side `n` pixels at `p` nm, the working side is `round(n × p / 5.510)`.
The realized pitch preserves the extent, `n × p / working side`.

| Original field set | Working shape | Input operation |
|---|---:|---|
| T17, T26, T44, T46 | 1,255 × 1,255 | Integrate the area of original cells inside each coarser pixel. |
| T11, T28, T38, T39 | 2,048 × 2,048 | Keep the native bytes and the actual 5.510343 nm pitch. |
| T05 | 5,802 × 5,802 | Interpolate pixel centers with nearest border extension. This adds no measured detail. |

Each training sample keeps its original label. A native coordinate `i`
maps to `(i + 0.5) × working side / n − 0.5` on the feature raster.
Interpolate the neighboring feature vectors bilinearly. At a tile seam,
each contributing pixel uses its own tile's tokens. The new head uses
the same training scaler and logistic fitting procedure as the native
control. Refit the scaler on its own training rows. Restore signed scores
to the native grid before threshold selection or evaluation. Drawings
and original-image contrast never pass through the resampler.

## Controller and worker boundaries

1. The controller calls `eligibility` with the signed source observations
   for one search. It reconstructs the native comparisons, sample digests,
   identity controls, physical geometry and coarsening effects. When two
   regions qualify, the scheduler still needs to reserve all eight fits
   and the corresponding inference and measurement work.
2. For E and W+E, `prepare_tokens` accepts clean inputs only. It verifies
   the pinned checkpoint and encoder identity. The frozen cache key covers
   the exact working image, shape, tile recipe, runtime, weights and precision.
   `grid` verifies those cached bytes and records both physical grids.
   A missing or corrupted matching cache blocks that projection.
3. `fit_fold` reads only the three training regions. It verifies the sampled
   positions against the native coordinate digest before fitting. It saves
   coordinates, fitted numeric state and the training receipt. During
   calibration, the direct projections at sampled rows must agree with
   the restored dense logits within absolute and relative tolerance 0.00002.
4. `load` verifies the model and method. Each `predict` call accepts one
   clean image and its pitch, the fitted head, the registered arm and the
   matching cache when needed. A separate evaluator owns drawing access.
5. `paired` requires all four development folds and both changed branches.
   It compares matched native and fixed-pitch methods, retaining field
   measurements, regional effects and the change in the candidate–parent
   difference. It also reports the mean Dice interaction after dropping
   each region once. A favorable interaction can coexist with two weaker
   masks. The common segmentation decision still uses Dice against W.

## Evidence from 17 December 2026

The attached Windows workspace ran
`./interplane.cmd submit test -q --tb=short tests/test_pitch_control.py`.
Five checks passed in 16.06 seconds. They reconstructed the five recorded
eligibility decisions, checked all twenty private partitions and verified
the three physical transformations on original image crops. The archived
T17 logits reproduced native field counts for L, W, E and W+E and the
coarse counts for E and W+E. A single-drawing W+E operator check on T26
verified physical feature sampling, numeric state replay and identical dense
scores. This check measured implementation behavior only. The complete
paired training and release path remains unexercised pending eligibility.
