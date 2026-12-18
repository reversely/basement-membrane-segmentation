# Does a second encoder depth help more than a second head?

17 December 2026 · Training study proposed for investigator review · [Readout audit](depth-readouts-result.md) · [Five-region protocol](../experiments/five-split-depth/protocol.md) · [Earlier paired replication](replication-fit.md)

**The score trigger passes. Defer dispatch.** The released two-head average earned 52.304% overlap Dice. No released arm pairs two independently trained heads at the same depth under this objective. Attribution remains open. The existing training verifier also requires the original random schedule. This comparison needs a new registration, an independent schedule check and a separate reservation.

## What the held fields show

In the [registration](../experiments/five-split-depth/registration.json), **M** is `centerline-course-depth-examples-head` (block 6), **F** is `centerline-course-examples-head` (final block 12). **L** is `late`, the [equal mean of their logits](../../../src/nomad_harness/frontier_prediction.py) before thresholding. The [published fits](../experiments/centerline-joint-t28-0/results.json) agree in every fold on field lists, sampling coordinates, weights, mass hashes, source revision, initialization, permutations and updates. Each head has 6,321 trained parameters. L uses 12,642.

I recomputed Dice, precision and recall from the [release](../experiments/five-split-depth/results.json) for six arms × two grids × nine fields. Result digest `7673fe15641eb3a4642fa50713bb462ce75c0367db303a73a1bc4976cc5900cb`. In `results.fields[f].metrics[grid + "-" + arm].whole`, divide twice the intersection by predicted plus painted counts for Dice. Use predicted and painted counts respectively as the precision and recall denominators. Take omission from `extra` at the same key. Average field differences within each registered test region, then weight regions equally.

| L minus comparator | Dice vs M, original / overlap (pp) | Dice vs F, original / overlap (pp) | Overlap vs split (pp) | Overlap recall vs M (pp) | Overlap omission vs M (nm) |
|---|---:|---:|---:|---:|---:|
| T01 · T05, T11, T17 | +4.044 / +4.814 | +8.066 / +8.463 | +1.603 | −5.155 | −4.63 |
| T24 · T26 | +3.169 / +4.039 | +4.009 / +3.993 | +1.173 | +5.483 | +41.46 |
| T28 · T28 | −2.178 / −0.176 | +4.745 / +4.291 | −0.319 | −2.156 | +174.80 |
| T32 · T38, T39 | +6.281 / +5.040 | +9.130 / +7.031 | +1.752 | +3.469 | +99.09 |
| T40 · T44, T46 | +1.573 / +3.769 | −1.279 / +0.790 | −1.553 | +3.100 | +45.96 |
| **Mean** | **+2.578 / +3.497** | **+4.934 / +4.914** | **+0.531** | **+0.948** | **+71.34** |

**Proposed trigger.** Require L to beat both singles, split, reversed and early on unrounded equal-region Dice on both grids, and both singles in at least three of the same regions on both grids. T01, T24 and T32 qualify. L beats reversed by 0.841 / 0.420 pp and early by 1.138 / 0.959 pp. The overlap gain over M is +7.165% relative. On the original grid, removing T32 reverses L’s advantage over split to −0.015 pp.

**Counterexamples.** On overlap L beats M on six fields and F on eight. T46 gains 7.599 Dice points over M yet trails F by 7.445 points (22,737 vs 31,800 hits among 103,547 painted pixels). On T39 Dice rises 6.678 points over M while omission grows 292.98 nm. T28 loses 3,630 hits despite gaining 4.905 precision points. Omission grows versus M in four regions and shrinks versus F in all five. The [signed gap question](../cycles/shared-readouts/representation/followup/review.json) concerns internal interruptions. Here omission is a safety endpoint for localization. No endpoint pairing, gap labels, bridging or pixel corrections enter training.

## A balanced training comparison

The [five completed draws](../cycles/paired-draws/summary.json) favored centerline over equal-count foreground support by 0.866 overlap Dice points and 59.18 nm shorter omission on average. They varied coordinate sampling, support and optimization together. The proposed study fixes coordinates and supervision, varying only depth and optimization schedule. It asks about independently trained heads, with initialization and example order changing together.

1. **Freeze five fresh schedule pairs.** Derive two distinct child seeds A and B per pair with NumPy SeedSequence from a new namespace, the source registration digest and frozen policy digest. Publish the derivation, ten unique seeds and expected schedule hashes before fitting. Share each schedule across depths and folds. Exclude the motivating seed from all estimates. Freeze the nine drawings, five region exclusions and original training indices. The held group supplies no calibration or training inputs.
2. **Fit four heads per fold and pair.** Fit M-A, F-A, M-B and F-B independently with [verified training inputs](../../../src/nomad_harness/frontier_fitting.py). Require identical nine native channels, row labels, example and course weights, skeleton coordinates, drawing lengths and mass. Use each depth’s own frozen 384 channels and training scaler. Keep the signed centerline term at weight one, 393 × 16 tanh head, AdamW at 0.001 with 0.01 weight decay, 12 epochs and batches of 1,024. The fold update counts are 576, 768, 768, 672 and 672 in table order.
3. **Verify a fresh schedule independently.** [The worker](../../../src/nomad_harness/objective_worker.py) seeds initialization and epoch shuffling from one value. [The current verifier](../../../src/nomad_harness/loss_fitting.py) compares those hashes with the original fit. A new verifier must check each draw against [independently generated schedules](../../../src/nomad_harness/replication_fit.py), preserve parameter layout, verify the signed penalty, and compare dense logits to direct training-row projection. Reject duplicate schedules or a missing fit. Preserve the old verification path for the two original heads.

| Pairing | Average logits separately within each cell | Question |
|---|---|---|
| Cross-depth, independent schedules | M-A + F-B and M-B + F-A | Does depth help when both heads already vary by schedule? |
| Same-depth, independent schedules | M-A + M-B and F-A + F-B | What does a second head alone buy at either depth? |
| Cross-depth, shared schedule | M-A + F-A and M-B + F-B | Does the original pairing survive new schedules? |
| Four single heads | Keep each uncombined | How strong is each constituent before pairing? |

Use two-grid, per-view nonlinear logits with overlap stride 112 and original stride 224. Give each of the ten maps its own fold/grid [training Dice cutoff](../../../src/nomad_harness/metrics.py). Separately [match training recall](../../../src/nomad_harness/matched_rate.py) for every arm to that of the mean of the two M logits at its deployed cutoff. Save residuals and held omission at both cutoffs. The existing matched result covers split only. Seal all predictions before evaluating held drawings.

## Decision and falsifiers

For each pair of schedules let C be the mean of the **two separately scored** independent cross-depth cells. Let U and V be the two same-depth ensemble scores at blocks 6 and 12. The primary effect is **C − (U + V)/2** in overlap Dice. Every fitted model occurs exactly once on each side. Averaging the four logits before scoring would make the comparison identical by construction.

```mermaid
flowchart TD
    A[Verify released gains on both grids] --> B{Fresh verifier, independent admission and budget?}
    B -->|Missing| C[Defer and record missing prerequisite]
    B -->|Ready| D[Five pairs × five folds × four heads]
    D --> E{All fitted states and cutoffs verified?}
    E -->|No| F[Withhold aggregate]
    E -->|Yes| G[Compare crossed and same-depth ensembles]
    G --> H{Positive paired interval and both rivals beaten?}
    H -->|No| I[Report rival gains and uncertainty]
    H -->|Yes| J{Regional and morphology checks pass?}
    J -->|No| K[Retain score finding only]
    J -->|Yes| L[Seek independent-tissue confirmation]
```

- **Attribution.** Report all five paired effects and the two-sided 95% Student t interval across schedule pairs, four degrees of freedom, following the [replication protocol](../cycles/paired-draws/protocol.md). A nonpositive mean contradicts the predicted gain. An interval spanning zero leaves it unresolved. A positive lower bound with C below or tied with either U or V fails the stronger practical comparison. Show both orientations and shared-schedule results. No best-seed selection.
- **Regional stability.** Require positive mean pairing effects on both grids, in at least three common regions, and after omitting each region in turn. Show T28 and T40 and their held fields separately. Use all five schedule pairs for each estimate. The interval assumes independent approximately normal pair effects conditional on this reused panel. Fields, grids and repeated fits do not add independent specimens.
- **Morphology.** Withhold advancement if C lengthens mean or T28 omission against U or the mean of the M singles on either grid, or loses held recall against U under training-recall matching. Report fixed-area skeleton recovery, faint reach, route preference, profile error and ten-slot retrieval. Keep missing measurements unresolved. This design cannot adjudicate true thickness or establish superiority to a wider single network.

**Cost.** Five pairs × five folds × four heads = **100 new fits**, 69,120 optimizer steps. The ten original M/F fits consumed 363.84 worker CPU seconds in total, suggesting about 1.01 worker CPU hours for training alone. Five pairs × ten maps × nine fields × two grids require 900 held score planes, 15.10 GB of float32 payload. Scaling the [last four-arm run](../experiments/five-split-depth/results.json) by scored map count suggests 14.86 CPU hours and 14.30 elapsed hours before contention, extra diagnostics or retries. This is a planning estimate. Measure shared projection reuse and full storage requirements before admission. The [existing 30-fit plan](../cycles/shared-readouts/plan.json) cannot fund this comparison.

## Structured evidence screen

Valency MCP · 17 December 2026 · Two unfiltered `semantic_search_papers` requests with abstracts, six hits each. Entries follow return order. Evidence is indirect. None validates paired pulmonary TEM heads.

**Mechanism** · `2ca8551f87124f14906b972aca241ca6` · `ambiguous_match`

> Does fusing intermediate and final frozen DINO vision transformer features improve dense semantic segmentation through complementary localization and semantic information across layers?

| Hit | Decision and limit |
|---|---|
| [2602.07550v1](https://arxiv.org/abs/2602.07550) | Retain contrary evidence. DINOv3 layer selection can trail the final layer despite oracle gains. Keep F and forbid held-field selection. |
| [2210.15138v1](https://arxiv.org/abs/2210.15138) | Exclude. Fusion pairs visual and language models. |
| [42853754](https://pubmed.ncbi.nlm.nih.gov/42853754/) | Retain local versus semantic context as a hypothesis. FreeDP fuses vision-language models, a different intervention. |
| [2112.05814v3](https://arxiv.org/abs/2112.05814) | Retain. Depth-dependent positional bias motivates the two-grid check. Zero-shot correspondence cannot predict a Dice gain. |
| [2603.19531v1](https://arxiv.org/abs/2603.19531) | Exclude. Joint global and local text alignment changes training. |
| [2611.16984v1](https://arxiv.org/abs/2611.16984) | Retain shared spatial artifacts as a failure mode. Its deformation adapter changes the spatial map. |

**Rival** · `dc615d65847143eaa4c2f8551110a4fd` · `high_confidence_match`

> Deep ensembles trained independently with different random initializations of the same architecture improve predictive performance through diversity versus combining different architectures, controlling model capacity and random seeds

| Hit | Decision and limit |
|---|---|
| [2302.00704v3](https://arxiv.org/abs/2302.00704) | Retain. Predictive diversity can harm classification depending on capacity. Require measured paired gains. |
| [2202.06985v2](https://arxiv.org/abs/2202.06985) | Retain the larger-single-model rival. Its robustness and uncertainty evidence leaves segmentation open. |
| [1912.02757v2](https://arxiv.org/abs/1912.02757) | Retain. Random starts can yield distinct predictions without resampling. Test both same-depth ensembles. |
| [2006.13570v3](https://arxiv.org/abs/2006.13570) | Exclude. Hyperparameter search would change the training budget. |
| [1906.07380v2](https://arxiv.org/abs/1906.07380) | Exclude. Its uncertainty objective changes training and endpoints. |
| [2303.02484v2](https://arxiv.org/abs/2303.02484) | Exclude. Opposing symmetry objectives alter the hypotheses being paired. |
