# Can separate readouts of blocks 6 and 12 recover the missed membrane?

**Investigator packet · 17 December 2026 · Proposal only.** The reference is
[48.80684% equal-region Dice](../threads/centerline-joint-t28-0.md) on the
nine reused drawings. Retain its 16 hidden units. Give eight access to frozen
block 6 and eight access to frozen block 12. Train one output jointly. The
question is whether retaining two distinct representations through the
nonlinearity can recover marks on T46 without undoing the gains on T44.
There is no new fit, score, authorization or change to the adaptive study.

[Representation history](representation.md) · [Classifier history](classifier.md) ·
[Fixed registration](../experiments/centerline-joint-t28-0/registration.json) ·
[Signed interpretation](../cycles/model-investigations/objective-matrix/centerline-joint-t28-0/report.json)

## Where the five-region model gives up marks

In the [released comparison](../experiments/centerline-joint-t28-0/results.json),
the arm `overlap-centerline-course-depth-examples-head` has Dice
0.48806841748594865, precision 0.5460701103032228 and recall
0.5322720316897034. The [objective ranking](../../../src/nomad_harness/objective_records.py)
verifies native counts and all controls before the [dashboard](../../../src/nomad_harness/research_map.py)
selects `best_fixed`. Average fields within a region, then the five
regions equally. Each change cell gives **Dice / precision / recall** in
percentage points, leader minus the named comparator.

| Region and drawings | Leader Dice | vs archived W+E | vs same model without centerline | vs same model using block 12 |
|---|---:|---:|---:|---:|
| T01 · T05, T11, T17 | 39.472% | +8.162 / +4.652 / +13.410 | −0.170 / +0.081 / −0.689 | +3.650 / −2.110 / +15.142 |
| T24 · T26 | 64.072% | +6.150 / +7.281 / +5.177 | −0.886 / +2.326 / −3.787 | −0.046 / +5.173 / −5.073 |
| T28 · T28 | 59.028% | +9.372 / +6.529 / +9.796 | +1.837 / +0.011 / +2.480 | +4.467 / −1.204 / +6.268 |
| T32 · T38, T39 | 38.472% | +5.183 / +4.438 / −2.735 | −0.099 / −0.444 / +1.851 | +1.991 / +1.389 / −2.801 |
| T40 · T44, T46 | 42.989% | −2.762 / +26.927 / −13.216 | +1.359 / +1.918 / +0.996 | −2.978 / +10.989 / −5.605 |

The three columns use `overlap-archive`, `overlap-course-depth-examples-head`
and `overlap-centerline-course-examples-head`, respectively, under
`results.cases[primary].comparisons[comparator].estimate.regions`.
The final contrast isolates depth most closely. All five pairs of fit
receipts agree on training and validation fields, coordinate digest, weights,
seed, initialization, permutations, update count, activation and objective
revision. Replacing block 6 everywhere with block 12 costs 1.417 points
overall. Against the archive the leader gained 5.221 points (+11.98%
relative). Adding centerline supervision improved mean Dice by 0.408 points
but fell short of the [predicted additive effect](classifier.md).

### Which losses recur?

The [single-depth comparison](../experiments/five-encoder-depth/results.json)
uses the linear head. The [training-recall check](../experiments/match-five-encoder-depth/results.json)
retains those predictions and shifts the cutoff toward the fresh logistic
refit's training recall. Both columns compare block 6 against archived
overlap. The last column uses the two matched
centerline models above. These are changes in **marked recall**, in points.

| Region | Single depth | After training-recall matching | Joint head, block 6 minus 12 |
|---|---:|---:|---:|
| T32 | −6.043 | −0.660 | −2.801 |
| T40 | −16.997 | −12.311 | −5.605 |

The contrast shrinks sharply on T32 after matching. Calibration remains a
plausible explanation there. On T40 the deficit survives the cutoff change.
On the [first](../threads/encoder-depth.md) and
[second](../threads/encoder-depth-repeat.md) development draws, block 6
also lost 17.222 and 21.002 recall points in T40 against its parent. T32
*gained* 3.899 and 3.294 points in those runs. Their original grid, training
cohorts and T28 exclusion differ from the fixed comparison.

| Field | Recall change, single depth vs archive | Recall change, joint 6 vs 12 | Precision change, joint 6 vs 12 | Dice change, joint 6 vs 12 |
|---|---:|---:|---:|---:|
| T38 | −14.511 | −12.886 | +2.850 | +2.260 |
| T39 | +2.426 | +7.284 | −0.073 | +1.722 |
| T44 | −10.813 | +2.290 | +22.943 | +9.088 |
| T46 | −23.182 | −13.499 | −0.965 | −15.044 |

**T46 offers the clearest opportunity.** In the released full-field
counts, block 6 hits 17,822 of 103,547 marked pixels and predicts 26,147.
Block 12 hits 31,800 and predicts 46,003. Both precision and recall rise.
The net difference of 13,978 hits does not identify the intersection of
the two masks. Each T40 field carries one tenth of the overall score.
The observed T46 gap contributes −1.504 points to the global depth
contrast, while T44 contributes +0.909. Those contributions explain why
the region matters. They are not an estimate of the proposed model's gain.

On T38, block 12 predicts 152,559 pixels to hit 31,568 marks. Block 6
predicts 114,013 to hit 26,841. A wider mask here can raise recall while
lowering Dice. On T11, switching to block 6 loses 5.048 Dice points even
as the T01 region improves. Follow T26 too, where the full model sacrifices
5.073 recall points for 5.173 points of precision against block 12.
No field ID, group ID or held drawing may select the depth at inference.

## Why change the readout?

1. The [6 + 12 gate](../threads/fusion-encoder-depth.md) and its
   [repeat](../threads/fusion-encoder-depth-repeat.md) collapsed the input
   channels to one weighted mixture before a linear head. Against block 6,
   T40 gained 5.608 and 7.634 Dice points while T24 lost 3.153 and 4.629.
   On T26, recall rose 9.464 and 11.151 points while precision lost 11.483
   and 14.093. Repeating the same spatial gate would leave the trade-off.
2. [Blocks 6 + 9](fusion-controls.md) gained 1.662 and 1.867 points
   against block 6 on the same four development regions. The advantage of
   contrast weighting over equal averaging was +0.080 then −0.035 points.
   These controls support testing how two representations are combined.
   They give no reproducible reason to choose that gate.
3. [Directional propagation](directional-continuity.md) improved deployed
   mean Dice by 0.427 and 0.328 points against block 6. Its
   [T40 changes](../experiments/directional-continuity/results.json) were
   −0.469 and −1.121 points. At equal marked recall, profile error exceeded
   shuffled orientations by 0.304 and 0.125 grey levels. T46 failed the
   first-draw profile check. Directional filtering therefore leaves the
   main target unresolved.

**Working hypothesis.** A scalar mixture forces each output channel to
combine corresponding coordinates from two depths before the readout can
choose its projection. Splitting the hidden units lets the classifier
learn separate projections and saturations for each depth. A shared output
can combine their responses. Both depths still see native image features.
This is an additive model over the two branches. It cannot learn a general
pixel-dependent gate. Eight units may also be too few for block 6 alone.

## Proposed controlled comparison

```mermaid
flowchart TD
    A["Verify nine drawings, five region splits and both depth receipts"] --> B["Reuse W, original sample coordinates, weights and skeleton rows"]
    B --> C["Eight tanh units see W and block 6"]
    B --> D["Eight tanh units see W and block 12"]
    C --> E["One jointly trained output"]
    D --> E
    B --> F["Run reversed assignment and pre-averaged tokens as separate controls"]
    A --> G["Replay single-depth heads and average their frozen logits"]
    E --> H["Calibrate each grid on its own training fields"]
    F --> H
    G --> H
    H --> I["Seal every validation map across all five folds"]
    I --> J{"Does the primary beat the leader and competing readouts?"}
    J -->|No| K["Retain the leader and record each failed contrast"]
    J -->|Yes| L{"Does the predicted T46 and T38 recovery survive controls?"}
    L -->|No| M["Report mask gain and unresolved explanation"]
    L -->|Yes| N["Request independent confirmation through the investigator"]
```

| Role | Inputs to the hidden units | Additional fits |
|---|---|---:|
| Primary | Units 1–8 use W + block 6. Units 9–16 use W + block 12. One output and one training loss. | 5 |
| Initialization sensitivity | Swap which eight initialized columns receive each depth. Same seed, output parameters at initialization and update order. | 5 |
| Early combination | All 16 units use W plus the channelwise arithmetic mean of the aligned 6 and 12 tokens, before fitting the training scaler. | 5 |
| Single depths | Reopen both released 16-unit centerline heads and their exact predictions, with the same weighting and examples. | 0 |
| Late combination | Average the two frozen single-depth logits equally, then calibrate this mean on training fields. This comparator has two full heads. | 0 |

The proposed primary uses the [existing head](../../../src/nomad_harness/head_models.py)
shape, with 393 weights per hidden unit, 16 unit biases, 16 output weights
and one intercept. That is 6,321 trainable parameters. Keep the same seeded
393 × 16 first matrix and route its columns to the two inputs. Fit
standardization from the original training rows separately for W, block 6
and block 12. Both branches must agree exactly on W. The two depths expose
more raw features and scaler statistics than one depth. Equal parameter
count cannot rule out an effect of the additional feature information.

* **Training.** Use the five `overlap01` folds and registered draw 0.
  Verify [row and site identities](../../../src/nomad_harness/objective_fitting.py)
  on both depths. Use the identical course and difficult-example weights,
  training-only skeleton coordinates and unit-weight per-drawing centerline
  penalty. Apply it to the shared logit on every update. Keep the
  [isolated worker recipe](../../../src/nomad_harness/objective_worker.py)
  with 12 epochs, batch size 1,024 and AdamW at 0.001 with decay 0.01.
* **Inference.** Reuse the two frozen token caches. Within each view,
  project each depth into its eight channels before bilinear expansion.
  Apply native terms, bias, tanh and output before averaging coincident
  logits, matching [the two grids](../../../src/nomad_harness/five_models.py).
  Retain the 224-pixel grid as a diagnostic. Register 112-pixel overlap
  as primary. Verify projected logits against direct sampled features.
* **Eligibility.** Require both original model states, input hashes,
  grid alignment, calibration receipts and pixel counts to reproduce.
  Seal both scalers and the depth routing in the new numeric state.
  The current single-input worker and serializer need an isolated
  implementation and independent replay before admission.
* **Measurement.** On each fold and grid use the [exact tied training
  sweep](../../../src/nomad_harness/metrics.py) for maximum equal-region
  Dice. Prefer the higher cutoff on ties. Hold all validation drawings
  until every arm is sealed. Separately [match training recall](../../../src/nomad_harness/matched_rate.py)
  to the incumbent on the same fold and grid. Choose the nearest attainable
  equal-region recall, then higher training Dice, then the higher cutoff.
  Record residuals and achieved validation recall. Never use a held
  threshold to generate a deployed mask.

**Proposed decision.** Use unrounded equal-region overlap Dice. Require the
primary to beat both single depths, early averaging, late averaging and
the incumbent's [registered control set](../experiments/centerline-joint-t28-0/protocol.md).
Keep the reversed assignment as a sensitivity check. A reversal of the
gain over the leader makes the result assignment-sensitive. Never promote
the better ordering after inspection. Report percentage points and
relative change against each comparator, the five regional signs and all
nine field changes, including unmarked predictions.

For the representation claim, predict increased recall on **both T38
and T46**, improved Dice on T46, and no loss of regional Dice in either
T32 or T40 against the leader. Check the recall signs again at matched
training recall. A loss of those signs leaves calibration as a competing
explanation. Report T44 and T39 separately, plus route preference,
faint-site reach, longest omission, profile error and review retrieval.
Improvements on these proxies cannot establish anatomical specificity
outside the drawings. A gain on this reused panel warrants confirmation
before any claim of generalization.

**Cost and boundary.** Fifteen new CPU fits, 36 training field appearances
per arm, nine validation fields per arm, two grids, no encoder training or
new image acquisition. The [five leader fits](../experiments/centerline-joint-t28-0/results.json)
record 182.89 CPU seconds in total under `results.fits[fold][arm].usage`.
The entire 35-fit crossing including preparation, calibration, prediction
and evaluation used 6,515.84 CPU seconds and 2.78 GB. These are measured
comparators. Time the new split path on a bounded field before reserving
the full block, including replay and both grids. This proposal requires
its own investigator approval under [Phase 5](../../NOMAD_Phase_5.md).

## Valency screening record

Two calls to `semantic_search_papers` on 17 December 2026 used relevance
ordering, `limit=6`, abstracts included and no source or category filter.
All 12 returned records were screened. Valency reported no DOI for these
hits. The evidence here is limited to indexed abstracts. None directly
tests a split 6/12 readout in lung electron microscopy. Retain papers
that motivate a control or a plausible mechanism. Exclude methods requiring
a different training problem with no separable readout comparison.

### A · Can separate depth information help?

> Can concatenating spatially aligned patch features from intermediate and final layers of a frozen vision transformer recover fine structures and global context in dense medical image segmentation with few labels, compared with a single layer or averaging?

Request `a35ec91684624fb190e43d495025d510` · `ambiguous_match`.
Full concatenation would change the first-layer width. The proposed
split preserves the original fan-in of each unit.

| Record in returned order | Screening and limit |
|---|---|
| [CATS v2 · 2308.06377v3](https://arxiv.org/abs/2308.06377) | Exclude. Parallel CNN and transformer encoders in 3D change the backbone and decoder together. |
| [U-DFA · 2510.00585v1](https://arxiv.org/abs/2510.00585) | Retain as indirect support for native spatial features alongside frozen DINOv2. Trained adapters and a U-Net preclude isolating feature depth. |
| [Patcher · 2206.01741v2](https://arxiv.org/abs/2206.01741) | Retain as a rationale for separate processing before combination. Its learned expert selection and overlapping transformer architecture differ from the proposed fixed routing. |
| [DINO-MVR · 2605.07221v1](https://arxiv.org/abs/2605.07221) | Retain. Lightweight probes of several frozen blocks motivate testing a readout and a late-combination control. DINOv3, multiple resolutions, augmentation and smoothing confound attribution. |
| [PatchICL · 2604.12752v2](https://arxiv.org/abs/2604.12752) | Exclude. Supervised in-context patch selection addresses a different data contract. |
| [Rare but Sufficient · 2612.14001v1](https://arxiv.org/abs/2612.14001) | Retain as contrary evidence. Sparse frozen channel sets can preserve much of a decoder's performance, so adding depth may be redundant. The support search used other data and DINOv3. |

### B · When could a single depth win?

> Evidence that combining many frozen DINOv2 layers hurts dense prediction or semantic segmentation: a single intermediate layer beats final layers, redundant channels, localization loss and spatial artifacts in vision transformers

Request `99660ea7dbca4206a191f468ea1f31ca` · `good_match`.

| Record in returned order | Screening and limit |
|---|---|
| [ElasticDino · 2611.16984v1](https://arxiv.org/abs/2611.16984) | Retain an alternative explanation. Spatial artifacts could be shared across channels and persist at both depths. Its learned deformation adapter would change alignment. |
| [Semantic Selection Gap · 2602.07550v1](https://arxiv.org/abs/2602.07550) | Retain as contrary evidence. Intermediate-layer selection heuristics can trail the final layer even with a strong oracle. Keep the complete block 12 model. The task used DINOv3 prototypes. |
| [Vision Transformers Need Better Token Interaction · 2605.23868v1](https://arxiv.org/abs/2605.23868) | Retain. Shallow locality and deeper semantics can disagree. Sparse attention during DINOv1 pretraining cannot establish a frozen-readout benefit. |
| [Deep ViT Features as Dense Visual Descriptors · 2112.05814v3](https://arxiv.org/abs/2112.05814) | Retain. Depth-dependent positional bias and localized semantics motivate checking both grids and placement. Evidence is from zero-shot DINO descriptors. |
| [DenseDINO · 2306.04654v1](https://arxiv.org/abs/2306.04654) | Exclude. Reference tokens and point-consistency supervision change pretraining. |
| [Diminishing Returns in Self-Supervised Learning · 2512.03862v2](https://arxiv.org/abs/2512.03862) | Exclude. Classification fine-tuning changes the representation itself. Both proposed branches stay frozen. |
