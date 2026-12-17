# Where hard training examples help and where recall drops

17 December 2026 · [Research map](../research-map.md) · [Examples](examples.md) · [Five-region results](../five-region.md)

**Controller input only.** The current leader gains Dice from weighting difficult unmarked pixels, yet loses recall on **all seven fields outside T40**. Both T40 fields gain recall. The next useful question is whether concentrating negative weight in a few local areas contributes to that trade-off. This review used published measurements only. No trial was registered, fitted or scored.

**The proposed test** would change where the existing training weights fall, hold their distribution fixed and compare against both the current leader and a control that ignores location. A cheap concentration check comes before the ten proposed fits. [Jump to the design and stop rules](#one-proposed-comparison-for-a-new-assignment).

## What changed between the published studies

The five-region [untreated matrix](../experiments/five-joint-t28-0/results.json) was released at 08:02 UTC. Its registered primary was `overlap-examples-head`. Its highest-scoring combination **U** was `overlap-course-depth-examples-head` at 48.398% Dice, 53.829% precision and 53.057% recall. The [centerline matrix](../experiments/centerline-joint-t28-0/results.json) followed at 14:58 UTC. Its registered primary **C** was `overlap-centerline-course-depth-examples-head` at **48.807% Dice**, 54.607% precision and 53.227% recall. Adding centerline supervision gained 0.408 percentage points of Dice (+0.84% relative), with gains in two regions. The [investigator](../cycles/model-investigations/objective-matrix/centerline-joint-t28-0/report.json) rejected the predicted positive interaction. The increment was 0.577 points below the additive prediction.

I compared the two publications' nine common overlap arms on all nine fields. The reported Dice, precision, recall, faint reach, route preference, recovery, longest omission and site and route counts agree for each shared arm. This is an agreement check on released numbers. Any future training job must independently verify input, state and map hashes.

The source for the tables is each release's `results.fields[field].metrics[arm].whole` and `extra[arm]`. Pair within field, average fields within region and weight the five regions equally. All changes use unrounded values. A positive change in the longest omission means more missing course. A percentage point is abbreviated pp.

### Every evaluated field

The [audited inputs](../../reference/nomad_inputs.json) contain nine marked 2,048 × 2,048 TEM fields. Each row below corresponds to `TEM_nxs_files/Os80_IIb_NN.nxs` with the numeric suffix of the field. The [export description](../../NOMAD_Phase_1.md#L76) records one shared sample name, `Os80_IIb`, and no specimen map. These are five exclusion groups of shared tissue. The number of independent specimens is unknown.

U and C columns give Dice as a percentage. C precision and recall are percentages. The last three columns remove only `examples` from the corresponding combination and report the effect of adding it back in pp. Sites and routes are the published denominators for faint reach and route preference.

| Region | Field | nm/px | Sites / routes | U Dice | C Dice | C precision | C recall | U Δ recall | C Δ recall | C Δ Dice |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| T01 | T05 | 15.610 | 377 / 96 | 29.60 | 29.35 | 20.81 | 49.82 | −1.212 | −2.303 | +0.562 |
| T01 | T11 | 5.510 | 283 / 22 | 46.92 | 46.01 | 38.09 | 58.09 | −1.329 | −2.330 | −0.217 |
| T01 | T17 | 3.377 | 195 / 9 | 42.40 | 43.05 | 32.79 | 62.68 | −2.635 | −3.584 | +1.012 |
| T24 | T26 | 3.377 | 303 / 17 | 64.96 | 64.07 | 67.39 | 61.06 | +0.311 | −1.763 | +0.216 |
| T28 | T28 | 5.510 | 327 / 31 | 57.19 | 59.03 | 74.15 | 49.03 | −2.255 | −1.532 | −0.307 |
| T32 | T38 | 5.510 | 163 / 14 | 36.39 | 35.62 | 23.54 | 73.17 | −2.265 | −2.252 | +0.555 |
| T32 | T39 | 5.510 | 234 / 20 | 40.75 | 41.32 | 31.10 | 61.56 | −0.216 | −1.157 | −0.431 |
| T40 | T44 | 3.377 | 339 / 19 | 56.94 | 58.50 | 79.06 | 46.42 | +2.647 | +3.130 | +3.061 |
| T40 | T46 | 3.377 | 190 / 10 | 26.32 | 27.48 | 68.16 | 17.21 | +1.163 | +2.578 | +3.401 |

T46 is the weakest field. It loses 16.527 pp Dice and 24.130 pp recall against the archive despite a 21.113 pp precision gain and 52.95 nm shorter longest omission. T44, at the same pitch, gains 11.004 pp Dice against archive. T38 and T39 also split on recall against archive (−13.999 and +8.528 pp). Pitch alone cannot distinguish these outcomes. T46's present example weights partially recover the loss.

### Which changes recur

**C − U** isolates the centerline objective. **U examples** compares U with `overlap-course-depth-head`. **C examples** compares C with `overlap-centerline-course-depth-head`. Each pair keeps the other interventions fixed. Every delta is in pp except the last column.

| Region | C − U Dice | C − U recall | U examples Dice | U examples recall | C examples Dice | C examples precision | C examples recall | C examples route preference | C examples omission nm |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| T01 | −0.170 | −0.689 | +0.533 | −1.725 | +0.452 | +1.191 | −2.739 | −2.210 | +48.01 |
| T24 | −0.886 | −3.787 | +1.046 | +0.311 | +0.216 | +2.472 | −1.763 | 0 | +32.02 |
| T28 | +1.837 | +2.480 | −1.303 | −2.255 | −0.307 | +2.358 | −1.532 | −6.452 | −35.31 |
| T32 | −0.099 | +1.851 | −0.439 | −1.241 | +0.062 | +0.251 | −1.704 | −2.500 | +44.07 |
| T40 | +1.359 | +0.996 | +1.725 | +1.905 | +3.231 | +1.106 | +2.854 | +5.263 | −11.64 |
| Equal regions | +0.408 | +0.170 | +0.312 | −0.601 | +0.731 | +1.476 | −0.977 | −1.180 | +15.43 |

* **Examples** cost recall in T01, T28 and T32 in both matrices, on both the original and overlap grids, and in the five-region head-only contrast. C gains precision in every region. Its longest omission grows in T01, T24 and T32, on all six constituent fields. Its route preference falls in three regions despite a mean faint-reach gain of 0.765 pp. These are repeated contrasts on shared images.
* **Depth** also costs recall. Adding block 6 in place of the final block while retaining course, examples and head costs 0.927, 2.469 and 10.844 pp recall at T24, T32 and T40 in U and 5.073, 2.801 and 5.605 pp in C. Both shorten omissions in all five regions. T40 therefore needs separate reporting when studying the examples factor.
* **Concentration** matters. Leaving out T01, T24, T28, T32 or T40 in order gives C's examples Dice effects of +0.801, +0.860, +0.990, +0.898 and +0.106 pp. For U these are +0.257, +0.129, +0.716, +0.500 and −0.041 pp. Without T40 the corresponding recall effects are −1.934 and −1.227 pp. The C versus U Dice effects remain positive at +0.553, +0.732, +0.051, +0.535 and +0.171 pp.

## What the earlier questions actually permit

The [example operator](../../../src/nomad_harness/example_trial.py) ranks 4,096 sampled **unmarked** rows within each training field using the fold's original W+E teacher. The ascending average rank r receives weight (2r − 1)/N. The method preserves the sampled coordinates. It never measures morphological diversity. The [five-region transfer](../../../src/nomad_harness/transfer_trial.py) retains the linear teacher even when the candidate changes depth and head.

| Evidence and signed question | Status on the available material |
|---|---|
| [First draw](../experiments/example-selection/results.json) and [second draw](../experiments/example-selection-repeat/results.json) with T28 excluded | Hard weighting gained +0.279 and +0.365 pp Dice against uniform, +0.779 and +1.083 against permutation. The [proposed positive–unlabeled model](../cycles/model-investigations/reviews/example-selection-repeat.json) needs an independently adjudicated prevalence range. Its [screen](../cycles/model-investigations/refinements/example-selection-repeat/screening.json) records zero authorized fits. |
| [Development interaction](../cycles/model-investigations/matrices/joint-t28-0/report.json) between examples and head | With course and depth disabled, (examples-head − head) − (examples − parent) was +0.26765 pp. On [five regions](../experiments/five-joint-t28-0/protocol.md) the same contrast against the fresh linear parent was −0.14936 pp. Examples-head lost 0.210 pp Dice and 1.084 pp recall against head. The proposed diversity-by-head factorial requires actual diverse and redundant sets, matched quality, repeated paired seeds and held-out specimens. Those sets and specimen identities are unavailable. A region bootstrap cannot satisfy its paired specimen confidence-interval rule. |
| [Five-region hard versus permuted](../cycles/model-investigations/reports/example-selection.json) at matched recall | Technically measurable on existing maps. The [continuation decision](../cycles/model-investigations/continuations/five-example-selection/screening.json) closed it after Dice losses against archive, fresh refit and permutation (−0.042, −0.060 and −0.081 pp). No authority to reopen it. |
| [Single-depth report](../cycles/model-investigations/reports/encoder-depth.json) and [matched recall](../cycles/model-investigations/continuations/five-encoder-depth/report.json) | Already executed. Middle beat late by 1.578 pp Dice before matching and 1.609 pp after matching training recall. Validation recall still differed by +2.917 pp. T28 and T32 lost 10.562 and 5.673 pp recall. The [weakest-quarter follow-up](../threads/loss-five-encoder-depth.md) lost 0.592 pp Dice versus zero weight. |
| [Five-region joint review](../cycles/model-investigations/transfers/joint-t28-0/report.json) and [centerline joint review](../cycles/model-investigations/objective-matrix/centerline-joint-t28-0/report.json) | The first requests previously unstudied fields for a precision-matched two-grid depth comparison. The second requires independent drawings, repeated seeds and all six comparisons with centerline, uniform foreground and zero weight. Neither data condition holds. The [foreground crossing](../threads/foreground-joint-t28-0.md) separately failed eligibility. |

No unexecuted signed question above is both authorized and runnable as written. The design below would require its own review, authorization and registration.

## Literature screen

At 16:13 UTC I ran two Valency MCP `semantic_search_papers` queries with relevance ordering, no corpus filter, abstracts included and a six-result limit for each. Both returned `ambiguous_match`. I screened all 12 hits in rank order, 11 unique records. I retained evidence about spatial redundancy, difficulty weighting, competing explanations or how to distinguish them. The judgments below use titles and abstracts. None estimates a lung TEM effect.

### Does spreading influence across space add anything to teacher hardness?

> Spatial diversity and redundancy of hard negative training pixels for dense semantic segmentation, balancing informative similar regions in medical images

Valency request `ad0a3bca4d1045dbad68dd3ee201d15d`

| Record | Screening decision and transfer limit |
|---|---|
| [PMID 34665728](https://pubmed.ncbi.nlm.nih.gov/34665728/) | Include. Region selection benefits from a spatial criterion alongside uncertainty. Cityscapes and PASCAL VOC measure annotation acquisition. We would reweight existing rows with no additional labels. |
| [2305.08462v1](https://arxiv.org/abs/2305.08462) | Include. Thin structures can benefit from persistent pixel difficulty. Preserve within-area ordering and test against global ordering. The paper learns an extra hardness branch on urban scenes. A frozen teacher measures something different. |
| [2506.15744v1](https://arxiv.org/abs/2506.15744) | Exclude. Pixel modulation changes Dice loss and difficulty together. It gives no spatial grouping control for a fixed weighted classifier. |
| [2604.13479v2](https://arxiv.org/abs/2604.13479) | Exclude. The histology intervention changes learned class attention in a mask decoder. This head has no class-query attention. |
| [2102.10365v1](https://arxiv.org/abs/2102.10365) | Include as a rival explanation. Foreground logits can shift between training and evaluation under imbalance. Report calibration drift. The study does not establish drift in our class-balanced sampled rows. |
| [2604.24276v1](https://arxiv.org/abs/2604.24276) | Exclude. Component-aware weighting assumes identifiable lesion instances. Unmarked lung tissue has no corresponding instance map. |

### Could difficult negatives instead be unreliable supervision?

> When hard negative mining hurts recall under incomplete annotations in semantic segmentation, false negative pixels and partial labels in medical images

Valency request `a3bada7383824e2687486222112e9019`

| Record | Screening decision and transfer limit |
|---|---|
| [2305.08462v1](https://arxiv.org/abs/2305.08462) | Duplicate of the first search's second hit. Count once. Supports retaining hard examples as a competing explanation. |
| [2106.14917v2](https://arxiv.org/abs/2106.14917) | Include as a warning. Recall-weighted training can move the precision trade-off. Preserve equal class mass and report precision. The study changes class weights on semantic scene data. |
| [2110.03740v2](https://arxiv.org/abs/2110.03740) | Exclude. The correction relies on category-specific learning histories and partly simulated label corruption. Neither supplies independent evidence on these unmarked rows. |
| [2508.18186v2](https://arxiv.org/abs/2508.18186) | Exclude. The method assumes affirmative background drawings as well as positive drawings. The current export supplies no certified negative masks. |
| [PMID 31945841](https://pubmed.ncbi.nlm.nih.gov/31945841/) | Include as a competing explanation. A threshold alone can move the observed error trade-off. Check equal-area route preference and faint reach independently. The paper does not test spatial weighting. |
| [2206.06665v3](https://arxiv.org/abs/2206.06665) | Include as contrary evidence. Favoring easier examples can reduce harm from unreliable pseudo-masks in gland histology. Existing TEM drawings have different provenance. The abstract cannot label any disagreement here as missed membrane. |

## One proposed comparison for a new assignment

**Does ranking unmarked rows locally recover recall while retaining the current overlap Dice advantage?** This asks about the spatial distribution of influence. The tissue morphology of any omitted membrane remains unknown. No additional image, synthetic perturbation, encoder pass, label correction or search over spatial scales is needed.

```mermaid
flowchart TD
    A["Verify released folds, coordinates, weights, states and grid scores"] --> B{"Complete paired evidence?"}
    B -->|No| X["Stop and record missing input"]
    B -->|Yes| C["Retain C and C without examples as fixed controls"]
    C --> D["Order the same unmarked rows within original encoder cores"]
    C --> E["Order the same rows within equally sized sample-order groups"]
    D --> F{"Less weight concentration on real cores?"}
    E --> F
    F -->|No| Y["Stop before fitting"]
    F -->|Yes| G["Fit two assignments across five folds with identical updates"]
    G --> H["Seal both grids and all fields before score comparison"]
    H --> I{"Dice beats all controls and recall recovers?"}
    I -->|No| J["Close or report a trade-off"]
    I -->|Yes| K["Review T40, route choice and omissions before interpretation"]
```

1. **Freeze the controls.** Verify and reuse C at its signed fold-specific cutoffs as the active comparator, plus `overlap-centerline-course-depth-head` (48.076% Dice) as the exact examples removal. Retain U and archive for context. Use the same sampled coordinates, course weights, block 6, 393 inputs, 16-unit tanh head, centerline loss with coefficient one and registered training draw as [C](../experiments/centerline-joint-t28-0/registration.json). Reproduce the five-region teacher weights and original hashes first. The registered offset and initialization seed are both zero. AdamW uses learning rate 0.001 and weight decay 0.01.
2. **Change one assignment.** For each training field, group unmarked coordinates by original encoder core `(y // 224, x // 224)`, including the clipped edge cores. They are the actual units of the [frozen feature grid](../../../src/nomad_harness/encoder.py). For a group of size n, order its rows by teacher score and compute (average rank − 0.5)/n. Sort all unmarked rows by that percentile, breaking ties by teacher score and then original flat pixel index. Assign the original unmarked weight multiset in ascending order. No rows enter or leave. Preserve the painted weights, total class mass and effective row count exactly.
3. **Control for weakening global hardness.** Use the same size list in row-major core order, partitioning the [existing randomly sampled unmarked sequence](../../../src/nomad_harness/methods.py) into consecutive groups of those sizes without consulting coordinates. Apply the identical percentile and weight rule. This control tests local ranking without spatial grouping. It preserves group sizes and the weight histogram. It may change the weighted mean teacher logit differently, so publish that value for all arms. One grouping cannot establish a general spatial mechanism.
4. **Make the manipulation checkable.** For the real cores compute `sum(abs(core_weight − core_row_count)) / (2 × N)` within each training field, where N counts its unmarked rows. Uniform influence per row gives zero. Before any fit require a strictly smaller mean concentration for the spatial assignment than both C and the sample-order control in each fold. Record row, group and weight digests plus mean weighted teacher logit. Stop on a missing source, identical assignment or failed manipulation. No threshold may use held-out fields.
5. **Keep measurement paired.** Preserve unweighted scaling, initialization, permutations, optimizer, full skeleton support and grid-specific training Dice calibration. Seal all ten models' predictions before reading evaluation targets. Report field and equal-region changes, the five leave-one-region-out means, precision, recall, faint reach, route preference, Q10, profile error and longest omission on both grids. Report training and held-out recall separately. Use overlap as primary and original spacing for grid sensitivity.
6. **Falsifier proposed for review.** Reject a Dice improvement unless the spatial assignment strictly beats C, the sample-order control and the examples removal in equal-region overlap Dice. Reject the recall explanation unless mean recall improves over C and the sample-order control, with positive regional recall changes against C in at least two of T01, T28 and T32. Treat a loss of T40 Dice or recall against C, worse mean route preference or a longer mean omission as a trade-off. Show T46 separately. Distinguish a failed hypothesis from missing evidence. The design cannot test independent transfer, a head interaction or the biological status of unmarked pixels.

### Training-only manipulation check

On 17 December the [allocation operator](../../../src/nomad_harness/frontier_weights.py)
recovered all five teacher states, paired training arrays and weight digests.
The [independent ordering check](../../../tests/test_frontier_weights.py)
passed all five folds in attached job `6945c`. Each row averages the training
fields available when the named region is excluded. Lower concentration means
the fraction of unmarked weight in each core is closer to its fraction of rows.

| Excluded | Existing concentration | Spatial | Ordered | Spatial minus ordered weighted teacher logit |
|---|---:|---:|---:|---:|
| T01 | 0.210451 | 0.000313 | 0.205349 | −1.925 |
| T24 | 0.196979 | 0.000294 | 0.192576 | −1.512 |
| T28 | 0.197736 | 0.000300 | 0.193271 | −1.778 |
| T32 | 0.199928 | 0.000299 | 0.195132 | −1.634 |
| T40 | 0.194649 | 0.000296 | 0.190319 | −1.630 |

All five interventions pass the proposed manipulation rule. Redistributing
the same weights also reduces measured difficulty. Any later benefit could
come from emphasizing easier negatives. No classifier ran for this check
and it supplies no evidence about Dice.

### Compute bound and registration

One paired draw requires **at most ten new fits**, five per assignment, using the actual [training operator](../../../src/nomad_harness/objective_worker.py) shape. The [support receipts](../experiments/loss-five-nonlinear-head-layout/results.json) give 25,925, 34,947, 34,564, 33,099 and 31,105 training skeleton sites in T01, T24, T28, T32 and T40 exclusion order. The registered 12 epochs and 1,024 rows per batch yield 576, 768, 768, 672 and 672 updates respectively. Each update evaluates the entire training skeleton. This dominates the cost.

* Per assignment the total is 115,001,280 row evaluations including training batches and skeleton sites. Charging six operations per matrix weight per row for forward and both backward products gives at most `115001280 × 6 × (393 × 16 + 16)` or **4.350 TFLOP** of training matrix products.
* The [two-grid projection](../../../src/nomad_harness/five_models.py) shares a pass. Across 36 training and nine validation field appearances per assignment, each field has 361 tiles of 18 × 18 retained tokens and 15,872,256 pixel appearances including overlap. Projection and direct training-row checks add **0.297 TFLOP** per assignment. The two assignments together require **6,912 updates and under 9.30 TFLOP of classifier matrix products** for one successful execution. This excludes interpolation, nonlinear functions, scaling, optimizer, ranking, threshold sweeps, measurement, input verification and any failed attempts. Wall time and total CPU use would need separate limits and measurement.
* The existing [training verifier](../../../src/nomad_harness/objective_fitting.py) and [trial controller](../../../src/nomad_harness/objective_trial.py) require the original weight digest. A new registered comparison must verify both derived assignments independently, keep the current contracts intact and charge all work. There is no registered operator for this proposal. A controller would need a scoped implementation and evaluation decision before it could run.
