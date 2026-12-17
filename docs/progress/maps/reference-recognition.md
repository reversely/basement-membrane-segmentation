# Can training examples recover the right membrane route?

17 December 2026 · Investigator proposal · [INTERPLANE §§1–2](../../INTERPLANE.md) · [Reference review](interplane-literature.md#2-reference-based-recognition)

**Test a local reference score alongside the frozen native classifier.** Hard-example weighting improved Dice but lost marked recall and preference for the drawn route together in three regions. A local match might recover those routes. This is a proposal for recognition on the reused TEM panel. There is no retrieval result, authorization, boundary measurement or new estimate of generalization here.

## Observed trigger

In the [released crossing](../experiments/centerline-joint-t28-0/results.json), compare **M** `overlap-centerline-course-depth-examples-head` with **B** `overlap-centerline-course-depth-head`. Only M gives greater weight to [high-scoring unmarked training rows](../../../src/nomad_harness/example_trial.py). Both use the centerline objective, course weighting, block 6, native pixels and the tanh head. In all five pairs, the released fits agree on coordinates, features, labels, centerline sites, initialization, permutations, update count and revision. Weight hashes differ. Each has its own training cutoff.

| Region · held fields | M Dice | Δ Dice | Δ precision | Δ recall | Δ route preference |
|---|---:|---:|---:|---:|---:|
| T01 · T05, T11, T17 | 39.472% | +0.452 | +1.191 | −2.739 | −2.210 |
| T24 · T26 | 64.072% | +0.216 | +2.472 | −1.763 | 0.000 |
| T28 · T28 | 59.028% | −0.307 | +2.358 | −1.532 | −6.452 |
| T32 · T38, T39 | 38.472% | +0.062 | +0.251 | −1.704 | −2.500 |
| T40 · T44, T46 | 42.989% | +3.231 | +1.106 | +2.854 | +5.263 |
| **Equal-region mean** | **48.807%** | **+0.731** | **+1.476** | **−0.977** | **−1.180** |

Reproduce from `results.fields[field].metrics[arm].whole` at result digest `f5440f38564e3c14f6674cad3deb1b9eb772867e6490b082643bbdbcb514d164`. Subtract B from M, average fields within each [registered](../experiments/centerline-joint-t28-0/registration.json) test group, then average groups. Deltas are percentage points. [Route preference P](../../../src/nomad_harness/geometry.py) compares mean scores over the middle half of a drawn 1 µm course and its reflection, with half credit for ties. It uses no mask cutoff.

Dice rose from 48.07591% to 48.80684% (+1.52% relative, four wins and one loss). Precision rose in five, recall fell in four. **Proposed trigger** when Δprecision > 0, Δrecall < 0 and ΔP < 0 recur in at least two regions. T01, T28 and T32 qualify. Route credits fell from 59.5 to 57.5 of 96 on T05, 25 to 23 of 31 on T28 and 15 to 14 of 20 on T39. T44 improved from 15 to 17 of 19. These are small net changes. A cutoff shift alone cannot explain P. Unmarked pixels lack independent negative adjudication.

## Proposed paired experiment

The [earlier TEM library](../microscopy-interplane.md) matched dark-mask flanks to predict hidden intervals, with 0% pooled Dice across 36 sites, only five containing marks. [CoFi](prompting.md) scored 15.10% with unpruned SAM on complete images. Here the clean target is visible for localization. Training drawings supply references automatically, with no prompts, decoder or geometric completion.

```mermaid
flowchart LR
  A[Exclude one tissue group] --> B[Training rows by field and core]
  B --> C[Painted and unmarked reference vectors]
  C --> D[Nearest or mean support similarity]
  E[Clean query block 6 tokens] --> D
  D --> F[Native overlap map and source trace]
  M[Frozen native classifier] --> G[Paired rank fusion]
  F --> G
  G --> H[Seal scores and training cutoffs]
  H --> I[Evaluate all five held groups]
```

1. **Bank.** Reuse the [joint training rows](../../../src/nomad_harness/transfer_trial.py) for each fold with their original indices, paint indicators and 384 block-6 channels. Ignore teacher weights. Normalize each descriptor to unit length. For each nonempty class in each original 224 px core, normalize its mean vector. Preserve all contributing coordinates. Within each field, compare each unit query token with the nearest painted and nearest unmarked prototype by cosine. Subtract the two similarities, average fields within source region, then weight source regions equally. Split ties equally. Require both classes per field and valid norms.
2. **Placement.** Use [verified middle views](../../../src/nomad_harness/five_depth.py), the existing 18 × 18 crop, pixel-centre bilinear interpolation and mean across overlapping 224 px cores at stride 112. Call this native map **N**. The paired **G** map averages all prototype similarities per field and class instead of taking maxima. This isolates local neighbour selection with identical references. Neither map resolves physical edges.
3. **Controls.** Define fusion as the arithmetic mean of the two maps’ within-image fractional midranks. Freeze **M + N** as primary. Compare against M, B, N alone, M + G, M + [half-field shifted](../../../src/nomad_harness/controls.py) N and M + B. The final competitor uses two strong native classifiers and the same fusion rule. Compare M’s midranks alone too, since ranks can impose an equal-area bias. Keep M and B’s original deployed cutoffs.
4. **Exclusions.** Never admit a held group to the bank, scaler, cutoff or arm selection. On each training query remove its entire region from the bank as well. M and B retain their original training exposure. Recompute their training maps and verify their cutoffs. [Calibrate](../../../src/nomad_harness/metrics.py) each new arm once per fold for equal-region training Dice. Seal every arm before evaluation. Exclude serial images, drawings, private searches and target pseudo-labels. Fail closed on missing or mismatched receipts.
5. **Trace.** Bind registration, source job, array and model hashes. Record field, region, native coordinates, pitch, physical footprint, class, compartment if known, cosine, ties and contribution through interpolation and overlap. Report exact-pitch support availability. T05 alone has 15.61 nm pixels. A 14 px token spans about 219 nm there versus 47–77 nm elsewhere. Do not infer scale invariance or select a threshold for T05.

**Cost estimate.** Zero new fits or encoder passes with verified caches. Five folds require 36 training and nine held map evaluations per arm. Excluding the held and query regions leaves 248 ordered query–support field pairs across folds. At most 200 prototypes per source × 361 views × 324 tokens × 384 channels × 248 pairs gives ≤2.23 trillion scalar multiply-accumulates. Reuse similarities for G. One float32 similarity tile against eight sources needs ≤2.08 MB. Training-map replay, calibration, ranks, traces and I/O are additional. Measure one real fold before reserving wall time.

**Falsifier.** Reject local retrieval as an improvement unless M + N beats every control on unrounded equal-region Dice and improves both recall and P over M in at least two triggered regions. Report all regional signs, precision, fixed-area skeleton recovery, faint reach and T40 separately. A tie with M + G leaves nearest-neighbour selection unsupported. A failure against M + B favors the simpler ensemble. No post-hoc selection of reference fields or blend weights.

## Valency screening

Two unfiltered `semantic_search_papers` calls, six hits each, abstract evidence only. Both returned `good_match`. Rows follow returned order. None establishes a gain on pulmonary basal lamina.

**A · Training references** · `ded1082a75c54e99851822678ddecf1b`

> Few-shot microscopy segmentation by matching frozen DINOv2 patch features to annotated support images with local foreground and background prototypes or nearest neighbours

| Record | Decision |
|---|---|
| [10.1101/2025.03.09.642092v2](https://doi.org/10.1101/2025.03.09.642092) | Exclude duplicate DINOSim preprint. |
| [42952137](https://pubmed.ncbi.nlm.nih.gov/42952137/) | Retain DINOSim for reference similarity and neighbour refinement. User prompts and pseudo-labels differ here. |
| [2609.03080v3](https://arxiv.org/abs/2609.03080) | Retain Exemplar as contrary evidence. Native filters plus a fitted readout compete strongly on sparse supervision. It uses DINOv3 and mask-selected magnification. |
| [2403.03273v1](https://arxiv.org/abs/2403.03273) | Retain DINOv2 support matching with ALPNet. Its abstract gives no thin-EM validation. |
| [2511.19953v2](https://arxiv.org/abs/2511.19953) | Exclude slide-adapted nuclear prompting and SAM. |
| [2611.09133v1](https://arxiv.org/abs/2611.09133) | Exclude fine-tuned nuclear instance flows and centres. |

**B · Native-resolution alternative** · `4816a14cecbf465fa03cfddeb5e328d1`

> Thin membrane localization in electron microscopy segmentation with high resolution multiscale convolutional networks for weak boundaries and false merges

| Record | Decision |
|---|---|
| [1810.09735v1](https://arxiv.org/abs/1810.09735) | Exclude CNN pruning. The comparison concerns inference efficiency. |
| [10.1101/2020.02.03.933127v1](https://doi.org/10.1101/2020.02.03.933127) | Retain EM-net as motivation for the competitive ensemble control. Its trained CNNs differ from these heads. |
| [1506.05849v1](https://arxiv.org/abs/1506.05849) | Defer iterative probability-map repair. It needs a separate learned refiner. |
| [28113967](https://pubmed.ncbi.nlm.nih.gov/28113967/) | Retain the full-resolution plus context alternative. Neurite segmentation cannot validate lung boundaries. |
| [10.1101/2020.01.05.895003v5](https://doi.org/10.1101/2020.01.05.895003) | Exclude 2D–3D ensembles requiring volumetric context. |
| [37505461](https://pubmed.ncbi.nlm.nih.gov/37505461/) | Retain PS-Net’s warning that structural agreement and alignment can diverge. P and Dice remain separate here. |
