# Two encoder depths improved Dice and missed longer stretches

17 December 2026 · [Research question](frontier-representation.md) · [Protocol](../experiments/five-split-depth/protocol.md) · [Five-region scores](../five-region.md) · [INTERPLANE](../../INTERPLANE.md)

**Keep the supported 48.81% parent.** The registered split reached **51.77%**
overlap Dice, up 2.97 percentage points (+6.08% relative). Averaging two
frozen classifiers reached **52.30%**. This control beat the split on
both grids and used twice the fitted parameters. The comparison leaves
open how much of its advantage came from that extra capacity.

The recovery and reversal checks passed. The split failed advancement.
The [combination with local ranks](../cycles/shared-readouts/plan.json)
requires both registered single changes to succeed, so this split cannot
enter it. The next signed question concerns interruptions in the late
ensemble's masks. Evidence of eligible internal gaps is still missing.

```mermaid
flowchart TD
    A["Nine reused TEM drawings across five regions"] --> B["Retain example weights and centerline objective"]
    B --> C["Five fits each for split, reversed and early"]
    B --> D["Reuse both single-depth heads for late averaging"]
    C --> E["Training-only cutoffs on original and overlap grids"]
    D --> E
    E --> F["Seal four arms and score the same held fields"]
    F --> G["T38 and T46 recovery passed"]
    F --> H["Late beat split on both grids"]
    H --> I["Close split advancement and its combination"]
    F --> J["T28 lost marked extent despite higher precision"]
    J --> K{"Marked internal gaps verified in training and evaluation, including T28?"}
    K -->|Unconfirmed| L["Defer fitting and record missing evidence"]
    K -->|Confirmed| M["Seek admission for directional versus intensity-only correction and unchanged late"]
```

## What the release contains

At 16:35 UTC the [investigator](../cycles/shared-readouts/representation/assignment.json)
approved a fixed routing test. The [commission](../cycles/shared-readouts/representation/registration.json)
links that decision to the [registration](../experiments/five-split-depth/registration.json).
The [result](../experiments/five-split-depth/results.json) closed at 17:45 UTC
after 94 committed jobs and 4,279.78 CPU seconds. The
[interpretation](../cycles/shared-readouts/representation/interpretation.json)
then reported a missing assignment. **The routing and example weights are
both accounted for.** This release audit corrects that inference while
preserving the signed interpretation.

| Question | Evidence |
|---|---|
| Which units received which depth? | The [design](../experiments/five-split-depth/design.json) records `models[arm].routing`. In the [worker](../../../src/nomad_harness/frontier_worker.py) the split sends block 6 to units 1–8 and block 12 to 9–16. Reversal exchanges them. Both use one 16-unit tanh head. [Early averaging](../../../src/nomad_harness/frontier_fitting.py) averages raw features before fitting the scaler and head. |
| Why are `assignments` and `allocation_summary` empty? | All three models declare `assignment = parent`. The [trial](../../../src/nomad_harness/frontier_trial.py) computes allocations only for changed training weights. The [review packet](../../../src/nomad_harness/frontier_measure.py) calls this summary `assignments`. It describes the example-ranking intervention. Routing is stored in each fitted model record. |
| What was verified? | All 48 registered source hashes and the protocol match the checkout under [source normalization](../../../src/nomad_harness/trial_control.py). All 15 released fits carry the intended model and their fold's parent weight hash, state reference, training inputs, coordinate digest, train/test fields, initialization, permutations, seed and iteration count. Mass hashes agree within each fold. |
| Where is the late model? | [Late prediction](../../../src/nomad_harness/frontier_prediction.py) averages the two [parent fits](../experiments/centerline-joint-t28-0/results.json) in logit space before thresholding. All five late identities equal the canonical SHA-256 of the map from `baseline` and `alternate` arm names to their respective state hashes. All 72 field × arm × grid cutoffs agree with the fold calibrations. |

The 94 jobs comprise 15 fits, five parent checks, 20 calibrations, 36
two-grid predictions and 18 field/grid evaluations. No private arrays,
state files or prospective searches were opened for this audit.

## What changed on each grid

The parent is `centerline-course-depth-examples-head` from
[centerline-joint-t28-0](../threads/centerline-joint-t28-0.md). Scores
use the training Dice optimum for each fold and grid. Original stride
is 224 pixels and overlap uses 112. Changes compare with the same-grid
parent. Positive omission changes mean longer missed stretches.

| Grid | Readout | Dice | Precision | Recall | Dice change | Relative Dice change | Omission change |
|---|---|---:|---:|---:|---:|---:|---:|
| Original | Parent, block 6 | 48.116% | 53.249% | 52.951% | — | — | — |
| Original | Alternate, block 12 | 45.760% | 49.038% | 50.369% | −2.356 pp | −4.897% | +218.50 nm |
| Original | Split, primary | 50.112% | 55.755% | 53.929% | +1.996 pp | +4.148% | +113.49 nm |
| Original | Reversed | 49.853% | 55.382% | 53.828% | +1.737 pp | +3.610% | +152.92 nm |
| Original | Early average | 49.556% | 53.046% | 55.560% | +1.440 pp | +2.993% | +115.85 nm |
| Original | Late average | **50.694%** | 59.808% | 52.173% | +2.578 pp | +5.358% | +165.05 nm |
| Overlap | Parent, block 6 | 48.807% | 54.607% | 53.227% | — | — | — |
| Overlap | Alternate, block 12 | 47.390% | 51.760% | 51.641% | −1.417 pp | −2.903% | +201.84 nm |
| Overlap | Split, primary | 51.773% | 57.331% | 54.828% | +2.966 pp | +6.077% | +131.43 nm |
| Overlap | Reversed | 51.884% | 56.793% | 55.509% | +3.077 pp | +6.304% | +87.79 nm |
| Overlap | Early average | 51.345% | 54.978% | 56.109% | +2.538 pp | +5.199% | +92.99 nm |
| Overlap | Late average | **52.304%** | 60.560% | 54.175% | +3.497 pp | +7.165% | +71.34 nm |

Split beat the 43.586% overlap archive by 8.187 pp (+18.784% relative).
Against late, split gained 0.653 pp recall but lost 3.230 pp precision
and 0.531 pp Dice. On the original grid it lost 0.582 pp Dice.
Late was the only required control that beat the primary. Reversed
was a diagnostic. Its 0.111 pp overlap advantage over split cannot
replace the registered primary. Neither control was eligible for promotion.

## Which regions gained and which lost extent?

The highest overall score hides a regional reversal. Late averaging
led T01, T24 and T32 on both grids. Split led T40. Early averaging
led T28 on both grids but still lengthened its omission by 230.75 nm
on original and 148.94 nm on overlap. Each pair below gives the Dice
change against the parent in percentage points, original / overlap.

| Region | Split | Reversed | Early average | Late average |
|---|---:|---:|---:|---:|
| T01 | +3.252 / +3.211 | +2.679 / +3.064 | −0.257 / +1.071 | +4.044 / +4.814 |
| T24 | +2.142 / +2.867 | +2.551 / +3.549 | −0.932 / +1.671 | +3.169 / +4.039 |
| T28 | −3.067 / +0.143 | −1.617 / +1.557 | +2.573 / +2.610 | −2.178 / −0.176 |
| T32 | +3.308 / +3.288 | +1.896 / +1.999 | +3.853 / +3.822 | +6.281 / +5.040 |
| T40 | +4.342 / +5.322 | +3.176 / +5.215 | +1.963 / +3.513 | +1.573 / +3.769 |

The second table separates precision from recall. Dice, precision and
recall are split minus parent in percentage points. The omission columns
compare each named arm with the same parent.

| Region and held fields | Original Δ Dice / precision / recall | Overlap Δ Dice / precision / recall | Split Δ omission, original / overlap (nm) | Late Δ omission, original / overlap (nm) |
|---|---:|---:|---:|---:|
| T01 · T05, T11, T17 | +3.25 / +7.66 / −5.77 | +3.21 / +8.15 / −6.32 | +68.17 / +38.55 | +69.87 / −4.63 |
| T24 · T26 | +2.14 / −5.79 / +10.64 | +2.87 / −3.23 / +8.90 | −20.50 / −7.25 | −40.29 / +41.46 |
| T28 · T28 | −3.07 / +0.59 / −4.33 | +0.14 / +1.30 / −0.36 | +408.13 / +308.82 | +396.44 / +174.80 |
| T32 · T38, T39 | +3.31 / +4.46 / +0.62 | +3.29 / +4.73 / +0.71 | +91.04 / +229.35 | +200.46 / +99.09 |
| T40 · T44, T46 | +4.34 / +5.61 / +3.73 | +5.32 / +2.66 / +5.07 | +20.60 / +87.67 | +198.79 / +45.96 |

Leaving out T01, T24, T28, T32 and T40 in turn gives overlap Dice
gains of +2.905, +2.991, +3.672, +2.885 and +2.377 pp. Even leaving
out T28, mean omission worsens by 87.08 nm on overlap and 39.83 nm on
the original grid. On overlap, recovery and route preference gained
2.295 and 5.250 pp. Faint reach lost 0.499 pp, Q10 retrieval lost
9.040 pp and profile error rose 0.113 grey levels. Original-grid Q10
gained 15.857 pp and profile error fell 0.074 grey levels.

**T28 makes the trade-off visible.** On overlap, split reduced the
predicted area from 111,308 to 108,579 pixels and recovered 81,927
of 168,338 marked pixels, down from 82,535. Dice still rose by 0.143 pp.
The parent, split and late omission values were 848.55, 1,157.36 and
1,023.35 nm. On the original grid they were 625.35, 1,033.48 and
1,021.79 nm. Each change is calculated before rounding.

### Training recall and held recall differ

The [extra cutoff](../../../src/nomad_harness/matched_rate.py) matched
the parent on the **training** drawings. Across ten fold/grid comparisons
the largest absolute residual was 0.0000008475. Only the primary received
this diagnostic. The held-field changes at that cutoff were as follows.

| Grid | Split Δ Dice | Δ precision | Δ recall | T28 Δ Dice | T28 Δ recall |
|---|---:|---:|---:|---:|---:|
| Original | +0.671 pp | +6.258 pp | −4.842 pp | −5.734 pp | −8.351 pp |
| Overlap | +1.668 pp | +6.214 pp | −3.737 pp | −3.168 pp | −5.550 pp |

T38 and T46 gained overlap recall at both cutoffs. T38 gained
8.595 pp at the operating cutoff and 4.217 pp when matched.
T46 gained 7.801 and 3.466 pp respectively, with operating Dice up
10.517 pp. Both regional checks passed. The published matched counts
contain no matched omission measurement or matched late cutoff.

## What the signed follow-up still needs

The [first](../cycles/shared-readouts/representation/followup/search-1.json)
and [second](../cycles/shared-readouts/representation/followup/search-2.json)
Valency searches returned six records each. The [completed review](../cycles/shared-readouts/representation/followup/review.json)
retained [endpoint pairing](https://pubmed.ncbi.nlm.nih.gov/33859868/),
[topology-sensitive proofreading](https://arxiv.org/abs/1612.08036v2)
and [sparse-label limitations](https://arxiv.org/abs/2611.06624v1).
They motivate an image-supported endpoint test and caution against treating
unmarked tissue as a negative. They supply no validated lung gap labels.
The review moved from the interpreter's contrast gate to a directional
correction of fixed late logits.

**Defer the fit.** [Longest missed length](../../../src/nomad_harness/course_trial.py)
averages the longest consecutive missing run on each drawing skeleton
chain, weighting samples by half the adjacent segment lengths in nm.
An end loss or an entirely missed chain contributes too. The reported
T28 lengths cannot establish a marked interruption flanked by predicted
endpoints. [Field details](../../../src/nomad_harness/map_evidence.py)
are represented by hashes. [Training calibration](../../../src/nomad_harness/frontier_prediction.py)
retains cutoffs, aggregate rates and projection checks. Training maps are
computed in memory. The release contains no per-gap supervision or
fold-specific confirmation of internal gaps.

1. Verify both frozen heads, signed evaluation masks, image and drawing
   registration and physical pitch. Recover each fold's own training
   projections from its two frozen states and reproduce calibration.
   Reusing a different fold's held predictions for training could import
   the target region through that fold's fitted model.
2. Before fitting, independently confirm marked internal gaps in training
   and evaluation, including T28, on both grids. Record the chain, bounding
   endpoints, missed span, pitch, fold and exclusion reasons. Keep held
   coordinates and outcomes out of training. Unknown support remains
   unresolved. The review supplies no numerical gap cutoff.
3. If admitted, freeze physical distance, tangent window, intensity rule,
   correction strength and pixel budget from training only. Compare the
   directional correction with unchanged late and intensity-only correction
   at the same budget. Preserve signed originals and disputed gaps.
4. Against each control require strictly shorter regional mean and T28
   omission on both grids and a negative omission difference in every
   leave-one-region-out comparison. Require no overlap Dice loss and no
   evaluation recall loss under training-recall matching within 0.000001.
   Close on failure. Independent complete tracing and adjudicated junctions
   remain necessary to assess true connectivity or erroneous bridges.

## Reproduce the arithmetic from the release

Use `registration.inputs[group].test` for field membership. In
`results.fields[field].metrics[grid + "-" + arm].whole`, let `t`, `p`
and `m` be intersection, predicted and painted pixel counts. Compute
Dice as `2t/(p+m)`, precision as `t/p` and recall as `t/m`. For the
diagnostic use `matched[grid].whole` for split only. Read omission from
`extra[grid + "-" + arm]`. Average field values within each region and
then average regions equally. Subtract the same-grid comparator before
rounding. Divide the Dice difference by comparator Dice for relative gain.
For leave-one-out means remove one region and average the remaining four.
