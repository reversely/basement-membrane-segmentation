# Can a trained spatial filter recover marked extent at two encoder depths?

17 December 2026 · [INTERPLANE](../../INTERPLANE.md) · [Valency screen](../literature/spatial-head/README.md) · [Depth](representation.md) · [Classifier](classifier.md)

**Propose one controlled training study, subject to a cost check.** This concerns recognition of the drawn basal lamina in nine marked TEM fields. It makes no new efficacy claim. Keep image estimates separate from boundary evidence and virtual sections. Smoothing across a real interruption could erase an important observation. No gap completion, thickness or cross-modal inference follows from this test.

## Evidence for admission

| Released observation | Implication |
|---|---|
| [Depth readouts](depth-readouts-result.md) on [five-split-depth](../experiments/five-split-depth/results.json) reached 52.304% overlap Dice with the mean of two frozen logits. The trainable split reached 51.77%. | Preserve the stronger pair as the starting point. Its advantage could reflect capacity. |
| [Paired measurements](orientation.md) show late minus block 6 Dice of +2.578 and +3.497 percentage points on original and overlap. Mean longest omission worsened by 165.052 and 71.335 nm. T01 and T28 lost recall on both grids. | Test whether a signed spatial contribution can reduce missing extent while retaining Dice. |
| [Local ranking](ranking-result.md) lost 0.256 overlap Dice points and changed hardness alongside dispersion. | Freeze coordinates and masses. No re-ranking. |
| [Directional correction](directional-gaps-result.md) reduced no regional longest omission. T28 received no proposal. No region met both [earlier smoothing](../threads/smoothing.md) placement criteria. | Test all pixels without an endpoint gate. Compare directly with fixed filters and retain placement diagnostics. |

**Trigger from published evidence.** Verify the registration, calibration and counts of the [depth release](../experiments/five-split-depth/registration.json). Require positive equal-region late minus block 6 Dice and increased mean omission on **both** grids, at least two common regions losing recall, and zero regions with shorter omissions after [directional correction](../experiments/five-directional-gaps/results.json) on either grid. These retrospective conditions hold. They establish a remaining problem. They do not identify its cause.

```mermaid
flowchart TD
  A["Published gain with longer omissions"] --> B{"Trigger and CPU budget pass?"}
  B -->|No| C["Record deferral"]
  B -->|Yes| D["One frozen pair per held region"]
  D --> E["Training fields only, aligned native logits"]
  E --> F["Train signed neighbor weights"]
  E --> G["Train same-size center-only head"]
  E --> H["Late, uniform cross and fixed Gaussian filters"]
  F --> I["Calibrate per grid and freeze every held prediction"]
  G --> I
  H --> I
  I --> J{"Beats every control and restores extent?"}
  J -->|No| K["Record failed contrasts and local losses"]
  J -->|Yes| L["Seek independent draw before combining"]
```

## One spatial layer

Use the two frozen W+E tanh heads from the released late pair. Preserve the native statistics, original tiles, per-view nonlinearities and within-depth logit averaging. Apply the filter **after** stitching each full field separately on the original 224 px and overlap 112 px grids. Let z6 and z12 denote those native logits and L their arithmetic mean.

For each depth take the four axial neighbors at distance r = round(50 nm / recorded pixel pitch), with half-sample symmetric reflection at true image edges. Require square pixels and r ≥ 1. Record actual distances. Let D be their mean minus the center. This is a sparse convolution with tied axial coefficients. The 50 nm distance uses the smallest [native W scale](../../../src/nomad_harness/methods.py). It is an offset, distinct from Gaussian standard deviation.

| Arm | Prediction before threshold |
|---|---|
| Frozen | L |
| Fixed stencil | Uniform mean of L at the center and four offsets |
| Fixed smoothing | Two separate Gaussian filters on L with 50 and 100 nm standard deviations, using the [prior implementation](../../../src/nomad_harness/methods.py#L109) |
| Learned pointwise | L plus bias and four fitted weights on z6, z12, tanh(z6), tanh(z12) |
| Learned spatial, sole candidate | L plus bias and four fitted weights on z6, z12, D6, D12 |

The two learned heads share center terms. Only the last two inputs change. Signed, depth-specific coefficients can suppress neighboring responses at one depth while borrowing evidence at the other. A fixed Gaussian cannot do that. Publish effective coefficients in original units per fold. A common positive averaging pattern weakens a depth-specific interpretation even if the filter wins. All upstream features already contain context. This comparison isolates the added value of sampling adjacent **responses**.

## Training and the leakage boundary

For held group g, **every** field must use the same two parent states fitted with g excluded. Verify their state hashes against the released late identity. Training rows therefore use within-training predictions. Pooling other folds' held maps would introduce parents that trained on g. Reject any such state before projection. Within-training predictions can exaggerate confidence. Report calibration versus held changes. Nested cross-fitting would require ten distinct excluded-region pairs and two depth fits per pair, plus compatible fold-specific upstream weights. Defer that separate study.

Fit once per arm and fold on original-grid training logits. Standardize each of the four input columns on the parent's sampled training rows. Reject degenerate columns. Apply those same scalers to centerline sites and both grids. Initialize all coefficients to zero. Preserve the parent weighted binary loss, centerline penalty, seed, row order, optimizer settings and update count from the [training recipe](../../../src/nomad_harness/frontier_worker.py). No held-driven stopping. Calibrate every arm separately on complete training fields per grid with the same [Dice sweep](../../../src/nomad_harness/metrics.py). Also freeze a training recall-matched comparison against late. Preserve all logits, masks, state and cutoff hashes before scoring any held label.

## Cost and essential checks

- Ten five-parameter fits. Zero encoder passes. At most 5 folds × 9 fields × 2 depths = 90 full projections producing both grids, including 72 training projections. Stream one field at a time. Caching those 90 pairs of 2048² float32 maps alone costs 2.8125 GiB. Budget extra space for calibration, policies, sealed maps and receipts.
- Projection, repeated full-grid threshold sweeps and evaluation may dominate. The [ten-fit ranking study](ranking-result.md) consumed 2,081.55 CPU seconds with fewer controls. This is context only. Before admission, time the full training-only path on the largest fold, including both fits and six arms on two grids. Record CPU, elapsed, peak memory and disk. Compare five times that fold plus nine held projections per depth and 18 field/grid evaluations at measured or documented prior costs against the available budget. Defer if costs are unknown or exceed limits. Charge any pilot fits and reuse only through signed, identical receipts.
- Require a real-data parity test. On a released training field compare sparse row and centerline gathers to dense projections at identical coordinates, including seams and true edges. Require zero-coefficient replay of both late maps and cutoffs. Reject a genuine parent from any other fold before reading its array. Verify held late hashes and reported intersection, predicted and painted counts.

## Decision after a complete release

Report every contrast, including failures. Compute Dice as twice intersection divided by predicted plus painted pixels, precision against predicted and recall against painted. Average fields within region then give each region one fifth. Report percentage points and relative Dice change, per-field recovered and lost marks, new unmarked selections, mean longest missed distance per chain in nm, and placement outcomes including undefined cases.

Advance to replication only if overlap Dice exceeds **every** control, beats late in at least three regions and under every one-region omission, and exceeds late on the original grid and at matched training recall on overlap. Require shorter mean omission against late on overlap without lower aggregate precision or recall. Report T01 and T28 separately. Record failed conditions without choosing another radius, filter or cutoff. A pointwise tie leaves recalibration or depth mixing viable. A fixed-filter tie leaves simple smoothing viable. Reused fields support exploratory comparison only.
