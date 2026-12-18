# Can opposing predicted tips recover more marked extent than intensity alone?

17 December 2026 · [Signed question](../cycles/shared-readouts/representation/followup/review.json) · [Eligibility decision](../cycles/omission-check/assessment.json) · [Operator](../../../src/interplane/directional_gaps.py) · [Checks](../../../tests/test_directional_gaps.py)

**Eligible for a separately registered comparison.** The investigator verified the inputs at 19:08 UTC. The inventory authorized no fit. The hypothesis is that two predicted tips pointing into the same short, dark interruption identify useful extra pixels beyond the signal available from the clean intensity profile alone. This page describes how to test it. No correction gain has been measured here.

## Which observations led here?

1. **17:45 UTC, the [depth release](../experiments/five-split-depth/results.json).** Constant averaging of the block 6 and final block 12 logits reached 52.30% overlap Dice. Relative to the middle head, Dice rose 3.497 percentage points while mean longest omission grew 71.34 nm. On T28, omission grew 396.44 nm on the original grid and 174.80 nm on overlap. T32 and T40 also lost extent on both grids. [Region and field audit](depth-readouts-result.md).
2. **17:46 UTC, the [investigator review](../cycles/shared-readouts/representation/followup/review.json).** The earlier split lost 308.82 nm on T28 overlap despite improved precision. Late averaging beat the split by 0.531 Dice points and 3.230 precision points. A reversed split slightly improved Dice. These are counterexamples to a simple depth-specialization explanation. Freeze the two late parents and their mean.
3. **18:28 UTC, the [input review](../cycles/shared-readouts/representation/followup/inputs.json).** An apparently missing assignment caused deferral. The [registered check](../cycles/omission-check/protocol.md) verified all 15 routed fits retained parent weights. The empty reassignment list is expected. The check reproduced both frozen classifiers, training-only cutoffs, signed grids, physical registration and held omission.
4. **19:08 UTC, the [signed reassessment](../cycles/omission-check/assessment.json).** Every partition had bounded missed spans. The decision permits investigation under the original controls. A separate admission must precede correction or fitting.

The [inventory](../experiments/late-gap-inventory/results.json) counts distinct missed runs bounded by recovered samples at different pixels on one **marked chain**. Counts below are original / overlap. Training folds reuse drawings, so summing the training column would count a drawing repeatedly.

| Held region | Training spans | Held spans |
|---|---:|---:|
| T01 | 83 / 91 | 118 / 129 |
| T24 | 252 / 221 | 31 / 20 |
| T28 | 257 / 227 | 50 / 47 |
| T32 | 167 / 158 | 43 / 38 |
| T40 | 226 / 193 | 51 / 49 |

A marked run can sit beside a continuous prediction or two unrelated fragments. Its length may exceed the useful support of either endpoint. The only inventory input to the operator is the identity of the verified positive assessment and its release. Coordinates, individual lengths and marked counts are excluded from parameter selection.

## How the test separates direction from intensity

```mermaid
flowchart TD
    A[Original two parent states per fold] --> B[Verify cutoffs and both late grids]
    B --> C{Signed omission assessment permits investigation?}
    C -->|No| D[Retain the deferral or close]
    C -->|Yes| E{Separate protocol and resource admission?}
    E -->|No| F[No intervention]
    E -->|Yes| G[Observe training images and late logits only]
    G --> H[Measure tip support, mutual distances and signed contrast]
    H --> I[Freeze one policy for both grids in this fold]
    I --> J[Find one uninterrupted background run between separate components]
    J --> K{Predicted width and full clean profile support it?}
    K -->|No| L[Record exclusion]
    K -->|Yes| M[Reject conflicting routes]
    M --> N[Intensity pool]
    M --> O{Both outward tangents align and oppose?}
    O -->|Yes| P[Directional pool]
    O -->|No| Q[Exclude from directional pool]
    P --> R[Match pixel count and use identical intensity ordering]
    N --> R
    R --> S{Any directional support?}
    S -->|No| T[Both corrections abstain]
    S -->|Yes| U[Apply one training-selected logit increment]
    T --> V[Keep unchanged late as a third arm]
    U --> V
    V --> W[Calibrate and match recall on training drawings]
    W --> X[Freeze all choices and seal all held predictions]
    X --> Y[Measure both grids against both controls]
    Y --> Z{All omission, Dice and recall conditions met?}
    Z -->|No| AA[Close and publish every failure]
    Z -->|Yes| AB[Report exploratory marked-extent evidence]
```

### Acquired inputs and route construction

The controller authenticates the two released heads and their calibration for this fold. For a training field it projects both heads from this fold, even if another fold has a cached held prediction of that image. It supplies clean uint8 pixels, the native float32 mean logit map, signed isotropic pitch and the original late cutoff for that grid. The operator verifies image bytes, role, pitch and dimensions. It uses no drawing. Both grids retain the original lattice.

* Threshold with `score >= cutoff`. Use [Phase 4 thinning and chain order](../../../src/nomad_harness/geometry.py), including the diagonal-neighbor rule. A tip occurs once among the ends of maximal chains. A junction occurs more than once. Stop the inward support at the first junction. Closed cycles and isolated pixels provide no tips.
* Label the original predicted mask with eight-connectivity. Search across distinct components within twice the [Phase 4 C](../../NOMAD_Phase_4.md) tangent radius of 175 nm. This ceiling allows each side to extrapolate at most one maximum window to the midpoint. Admit only reciprocal, unique nearest tips. Resolve equal squared distances by excluding the tie. Do not search for a different partner when intensity or alignment fails.
* Draw the straight chord at one sample per step of its longer coordinate, rounding to nearest native pixels with half ties to even. Require exactly one consecutive background run with only the first and second components on its respective sides. Reject intervening foreground and multiple gaps. This is distinct from the [Phase 4 B reference routes](../../NOMAD_Phase_4.md), which reflect a marked path and cannot supply proposals.
* Determine width from the two predicted cross-sections. Translate the digital chord in each normal direction in integer pitch increments up to 100 nm. Round each translation once, skip duplicate translations and stop when either end leaves its original component. Retain adjacent supported lanes from the centre outward. No measured biological thickness enters this choice.
* Use the [registered clean-image contrast](../../../src/nomad_harness/evidence.py). Apply a reflected Gaussian with 10 nm standard deviation. At every background pixel and both immediately bounding foreground pixels, bilinearly sample the two flanks 100 nm along the chord normal. Take their mean minus the centre intensity. A positive value indicates a darker centre. Require both flanks inside the acquired plane. The weakest sample determines continuity. A bright break anywhere can disqualify the lane.

### Freeze the physical rule using training evidence

These choices operationalize the signed question. The papers supplied no validated lung cutoff. The local witness records every tip, chain prefix, partner tie, candidate lane, exclusion, sampled contrast and source digest. Each statistic below starts within a field and grid. Take the median over available grids, then over fields of each region, then over represented training regions. Retain missing supports and sample counts. One fold uses one rule for both grids.

| Frozen quantity | Derivation |
|---|---|
| Tangent window | Median available inward arc length up to 175 nm over tips with a resolved principal axis. Require at least seven samples and leading variance strictly above four times the second, using the same PCA check as [native proposals](../../../src/nomad_harness/proposals.py). |
| Maximum tip distance | Median Euclidean tip separation of measurable single-run central chords, capped at twice the learned tangent window. Physical distance spans the two predicted tips. It differs from the marked missing arc length. |
| Intensity floor | Among short central chords with a strictly positive minimum contrast, take the observed lower quartile, sorted index `floor((n−1)/4)` from zero, then apply the regional medians above. Require every accepted lane to equal or exceed the floor. This retains weak but continuously dark profiles for testing. |
| Pixel budget | Count distinct directional pixels after filtering and conflict removal. Use the floor of the hierarchical median on fields and grids with positive support. Preserve every zero in the support trace. Absent training support at any required step makes the fold abstain. |

For each tip, estimate the axis on the prefix inside the learned arc window. Orient it away from the prefix centroid. An unresolved axis, an ambiguous sign, or an outward direction whose forward projection fails to exceed its absolute transverse projection fails the directional test. The two signed outward axes must also have negative dot product. The intensity arm skips this test. Both arms discard any routes from different pairs competing for the same pixel.

Rank eligible pixels by descending minimum lane contrast, then descending pixel contrast, then native row and column. For duplicate pixels in one pair retain the strongest lane. Both arms select the smaller of the training cap and available directional count. The intensity pool contains every directional option. No directional pixels means zero changes on both arms. Identical selections remain a legitimate tie. Record the common count, intersection, mask hashes, abstentions and exclusions. Full coordinates stay in local products.

### What would refute the hypothesis?

The operator returns boolean selections only. The controller fits one positive correction strength on training drawings and adds it at selected pixels. The original late arm remains unchanged. A selected pixel can remain below threshold. Never overwrite a frozen logit map, draw a forced connection or infer that unmarked tissue is background.

Calibrate each arm on training drawings, separately matching training recall within **0.000001**. Preserve residuals. Insufficient matching evidence cannot support a pass. Seal all held predictions before opening held drawings. Compute candidate minus control on identical fields and grids, average fields within regions and weight regions equally. Compare with unchanged late and equal-budget intensity separately.

* Mean longest marked omission, T28 omission and each leave-one-region-out mean omission must all be **strictly negative** in nm on both grids. Include terminal and whole-chain losses in the endpoint.
* Overlap Dice difference and held recall difference under training-recall matching must be nonnegative under the signed rule. Report both grids and all failures. No threshold rescue or sign reversal.
* Examine whether recovery concentrates at marked interruptions with aligned predicted tips. A gain confined to unaligned sites or matched by the intensity control weakens the directional explanation. Record cases where a dense nearby structure, a curved course or a junction competes with the straight path.

The two [original Valency searches](../cycles/shared-readouts/representation/followup/queries.json) returned six records each. The [mechanism search](../cycles/shared-readouts/representation/followup/search-1.json) retained [Liu et al. on terminus pairing](https://pubmed.ncbi.nlm.nih.gov/33859868/). The [rival search](../cycles/shared-readouts/representation/followup/search-2.json) retained [Mosinska et al. on curvilinear proofreading](https://arxiv.org/abs/1612.08036v2) and [Uchida on sparse annotations](https://arxiv.org/abs/2611.06624v1). They motivate testing interruptions and treating unmarked continuations cautiously. None establishes pulmonary TEM efficacy, an anatomical bridge, a false-bridge rate or a noise-robustness claim. Independent complete tracing and adjudicated junctions would be needed for those connectivity claims.
