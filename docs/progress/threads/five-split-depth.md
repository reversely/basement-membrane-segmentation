# Can one head use two depths without losing T40?

[Research map](../research-map.md) · Encoder and learned features · [Open in the dashboard](http://127.0.0.1:8765/research?area=representation&thread=five-split-depth)

**Mixed** · Overlap Dice 48.81% → 51.77% (+2.966 pp, +6.08% relative). Precision +2.724 pp and recall +1.600 pp. Mean longest omission changed by +131.43 nm. The primary did not beat overlap-late. Averaging the two single-depth scores reached 52.30% Dice (+3.497 pp vs the parent). It was a registered control. All three trained arms inherited the original weights, so no weight reassignment was required. Recovery passed the field and region checks. Reversing the initialized columns changed Dice by +3.077 pp.

## What would distinguish the explanations?

The fixed 8+8 split will beat the parent and every required comparator on unrounded equal-region overlap Dice. Against the parent, T38 and T46 recall will increase under both calibration rules, T46 Dice will improve, and neither T32 nor T40 will lose regional Dice. Reversed assignment will retain a positive gain over the parent.

Keep 16 hidden units. Compare the split against both single depths, averaging before the head and averaging two trained outputs. Reverse the split to check initialization.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| original-split vs original-archive | Five regions · Original | 41.04% | 50.11% | +9.07 pp | +22.10% | +15.69 pp | +3.76 pp | 5/5 |
| original-split vs original-linear | Five regions · Original | 41.07% | 50.11% | +9.04 pp | +22.00% | +15.64 pp | +3.73 pp | 5/5 |
| original-split vs original-head | Five regions · Original | 44.10% | 50.11% | +6.01 pp | +13.63% | +8.72 pp | +4.82 pp | 5/5 |
| original-split vs original-centerline | Five regions · Original | 44.98% | 50.11% | +5.13 pp | +11.40% | +8.23 pp | +2.32 pp | 5/5 |
| original-split vs original-course-depth-examples-head | Five regions · Original | 47.55% | 50.11% | +2.56 pp | +5.38% | +3.08 pp | +1.34 pp | 4/5 |
| original-split vs original-centerline-depth-examples-head | Five regions · Original | 48.02% | 50.11% | +2.09 pp | +4.36% | +2.78 pp | +0.92 pp | 4/5 |
| original-split vs original-centerline-course-examples-head | Five regions · Original | 45.76% | 50.11% | +4.35 pp | +9.51% | +6.72 pp | +3.56 pp | 5/5 |
| original-split vs original-centerline-course-depth-head | Five regions · Original | 47.28% | 50.11% | +2.83 pp | +5.99% | +3.59 pp | +0.56 pp | 4/5 |
| original-split vs original-reversed | Five regions · Original | 49.85% | 50.11% | +0.26 pp | +0.52% | +0.37 pp | +0.10 pp | 3/5 |
| original-split vs original-early | Five regions · Original | 49.56% | 50.11% | +0.56 pp | +1.12% | +2.71 pp | -1.63 pp | 3/5 |
| original-split vs original-late | Five regions · Original | 50.69% | 50.11% | -0.58 pp | -1.15% | -4.05 pp | +1.76 pp | 1/5 |
| original-split vs original-centerline-course-depth-examples-head | Five regions · Original | 48.12% | 50.11% | +2.00 pp | +4.15% | +2.51 pp | +0.98 pp | 4/5 |
| overlap-split vs overlap-archive | Five regions · Overlap | 43.59% | 51.77% | +8.19 pp | +18.78% | +12.69 pp | +4.09 pp | 5/5 |
| overlap-split vs overlap-linear | Five regions · Overlap | 43.60% | 51.77% | +8.17 pp | +18.73% | +12.62 pp | +4.12 pp | 5/5 |
| overlap-split vs overlap-head | Five regions · Overlap | 45.79% | 51.77% | +5.98 pp | +13.06% | +7.15 pp | +4.59 pp | 5/5 |
| overlap-split vs overlap-centerline | Five regions · Overlap | 46.78% | 51.77% | +5.00 pp | +10.68% | +6.74 pp | +2.54 pp | 5/5 |
| overlap-split vs overlap-course-depth-examples-head | Five regions · Overlap | 48.40% | 51.77% | +3.37 pp | +6.97% | +3.50 pp | +1.77 pp | 5/5 |
| overlap-split vs overlap-centerline-depth-examples-head | Five regions · Overlap | 48.64% | 51.77% | +3.13 pp | +6.43% | +2.86 pp | +1.78 pp | 4/5 |
| overlap-split vs overlap-centerline-course-examples-head | Five regions · Overlap | 47.39% | 51.77% | +4.38 pp | +9.25% | +5.57 pp | +3.19 pp | 5/5 |
| overlap-split vs overlap-centerline-course-depth-head | Five regions · Overlap | 48.08% | 51.77% | +3.70 pp | +7.69% | +4.20 pp | +0.62 pp | 4/5 |
| overlap-split vs overlap-reversed | Five regions · Overlap | 51.88% | 51.77% | -0.11 pp | -0.21% | +0.54 pp | -0.68 pp | 3/5 |
| overlap-split vs overlap-early | Five regions · Overlap | 51.34% | 51.77% | +0.43 pp | +0.83% | +2.35 pp | -1.28 pp | 3/5 |
| overlap-split vs overlap-late | Five regions · Overlap | 52.30% | 51.77% | -0.53 pp | -1.02% | -3.23 pp | +0.65 pp | 2/5 |
| overlap-split vs overlap-centerline-course-depth-examples-head | Five regions · Overlap | 48.81% | 51.77% | +2.97 pp | +6.08% | +2.72 pp | +1.60 pp | 5/5 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| original-split vs original-archive | Five regions · Original | +14.70 pp | +12.93 pp | +3.97 pp | +11.67 pp |
| original-split vs original-linear | Five regions · Original | +14.66 pp | +12.95 pp | +3.90 pp | +8.81 pp |
| original-split vs original-head | Five regions · Original | +9.93 pp | +10.02 pp | +3.15 pp | -1.21 pp |
| original-split vs original-centerline | Five regions · Original | +7.70 pp | +7.62 pp | +0.053 pp | +9.64 pp |
| original-split vs original-course-depth-examples-head | Five regions · Original | +2.61 pp | -1.46 pp | +4.91 pp | +18.33 pp |
| original-split vs original-centerline-depth-examples-head | Five regions · Original | +1.52 pp | -0.67 pp | +4.82 pp | +4.87 pp |
| original-split vs original-centerline-course-examples-head | Five regions · Original | +6.62 pp | +6.33 pp | +0.95 pp | +3.81 pp |
| original-split vs original-centerline-course-depth-head | Five regions · Original | +1.89 pp | +0.34 pp | +3.84 pp | +6.97 pp |
| original-split vs original-reversed | Five regions · Original | +0.34 pp | +0.52 pp | +1.39 pp | +12.38 pp |
| original-split vs original-early | Five regions · Original | +0.74 pp | -2.15 pp | +1.09 pp | +7.48 pp |
| original-split vs original-late | Five regions · Original | -2.76 pp | -3.00 pp | +0.97 pp | +10.33 pp |
| original-split vs original-centerline-course-depth-examples-head | Five regions · Original | +1.18 pp | -1.09 pp | +4.55 pp | +15.86 pp |
| overlap-split vs overlap-archive | Five regions · Overlap | +13.07 pp | +7.76 pp | +5.59 pp | +4.67 pp |
| overlap-split vs overlap-linear | Five regions · Overlap | +12.94 pp | +7.81 pp | +5.59 pp | +2.17 pp |
| overlap-split vs overlap-head | Five regions · Overlap | +9.52 pp | +6.30 pp | +4.15 pp | -12.24 pp |
| overlap-split vs overlap-centerline | Five regions · Overlap | +7.53 pp | +5.09 pp | +2.93 pp | -10.02 pp |
| overlap-split vs overlap-course-depth-examples-head | Five regions · Overlap | +3.61 pp | -0.15 pp | +7.45 pp | +5.29 pp |
| overlap-split vs overlap-centerline-depth-examples-head | Five regions · Overlap | +2.29 pp | -0.018 pp | +5.11 pp | +2.43 pp |
| overlap-split vs overlap-centerline-course-examples-head | Five regions · Overlap | +6.40 pp | +4.50 pp | +2.36 pp | +0.70 pp |
| overlap-split vs overlap-centerline-course-depth-head | Five regions · Overlap | +2.54 pp | +0.27 pp | +4.07 pp | +5.10 pp |
| overlap-split vs overlap-reversed | Five regions · Overlap | +0.088 pp | -0.35 pp | +1.91 pp | -9.38 pp |
| overlap-split vs overlap-early | Five regions · Overlap | +0.74 pp | -1.94 pp | +2.62 pp | +5.34 pp |
| overlap-split vs overlap-late | Five regions · Overlap | -2.02 pp | -3.71 pp | +0.41 pp | -1.05 pp |
| overlap-split vs overlap-centerline-course-depth-examples-head | Five regions · Overlap | +2.29 pp | -0.50 pp | +5.25 pp | -9.04 pp |

[Trial protocol](../experiments/five-split-depth/protocol.md) · [Matched inputs](../experiments/five-split-depth/registration.json) · [Measurements](../experiments/five-split-depth/results.json)

## Observed outcomes

Changes use the active joint classifier as control. Matched recall uses a second training-only cutoff. Negative gap changes indicate shorter omissions. Fields are reused.

| Grid | Region | Field | Dice Δ | Precision Δ | Recall Δ | Matched recall Δ | Gap Δ nm |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Original | T01 | T05 | -2.470 pp | -1.953 pp | -2.897 pp | -10.044 pp | -5.79 |
| Original | T01 | T11 | +6.449 pp | +10.199 pp | -1.166 pp | -8.244 pp | +81.39 |
| Original | T01 | T17 | +5.778 pp | +14.746 pp | -13.251 pp | -23.410 pp | +128.89 |
| Original | T24 | T26 | +2.142 pp | -5.793 pp | +10.642 pp | +5.395 pp | -20.50 |
| Original | T28 | T28 | -3.067 pp | +0.590 pp | -4.331 pp | -8.351 pp | +408.13 |
| Original | T32 | T38 | +1.871 pp | +0.947 pp | +7.003 pp | +0.818 pp | +58.36 |
| Original | T32 | T39 | +4.746 pp | +7.976 pp | -5.767 pp | -13.281 pp | +123.73 |
| Original | T40 | T44 | -0.175 pp | -4.126 pp | +1.396 pp | -4.024 pp | +91.14 |
| Original | T40 | T46 | +8.858 pp | +15.338 pp | +6.062 pp | +1.779 pp | -49.95 |
| Overlap | T01 | T05 | -1.789 pp | -1.099 pp | -3.977 pp | -11.497 pp | -117.81 |
| Overlap | T01 | T11 | +7.008 pp | +9.819 pp | +1.258 pp | -5.473 pp | +57.88 |
| Overlap | T01 | T17 | +4.413 pp | +15.739 pp | -16.230 pp | -24.778 pp | +175.58 |
| Overlap | T24 | T26 | +2.867 pp | -3.231 pp | +8.903 pp | +4.704 pp | -7.25 |
| Overlap | T28 | T28 | +0.143 pp | +1.304 pp | -0.361 pp | -5.550 pp | +308.82 |
| Overlap | T32 | T38 | +2.052 pp | +0.934 pp | +8.595 pp | +4.217 pp | -20.19 |
| Overlap | T32 | T39 | +4.524 pp | +8.525 pp | -7.173 pp | -13.385 pp | +478.89 |
| Overlap | T40 | T44 | +0.127 pp | -5.550 pp | +2.329 pp | -2.146 pp | +75.02 |
| Overlap | T40 | T46 | +10.517 pp | +10.875 pp | +7.801 pp | +3.466 pp | +100.31 |

[Source records](../../../artifacts/reports/five-split-depth/results.json)

## Next decision

Internal omissions were verified in both partitions on both grids. Investigate · Register a separate controlled protocol for the exact proposed correction. The completed audit authorizes no fit. Preserve frozen inputs, training-only parameter selection and calibration, unchanged late averaging and the equal-budget intensity-only control. Match training recall within 0.000001. Against either control on either grid, close for nonnegative mean regional, T28 or any leave-one-region-out omission difference, negative overlap Dice difference or negative matched-training-recall evaluation recall difference. Preserve every failure without threshold rescue.

[Screened literature and proposals](../literature/representation/README.md) · [Screening decisions](../literature/representation/screening.json)

**Future protocol** · [Can local contrast guide depth selection where fixed mixing misses faint continuations? Test a single contrast-dependent gate between frozen depth predictions, calibrated exclusively on training drawings. Compare against constant late averaging on both grids using the existing drawings and signed masks. Require lower regional omission without sacrificing Dice or matched recall, especially in T28. Close this hypothesis if constant averaging matches or exceeds it.](../literature/agenda.md#after-five-split-depth)

Register a separate controlled protocol for the exact proposed correction. The completed audit authorizes no fit. Preserve frozen inputs, training-only parameter selection and calibration, unchanged late averaging and the equal-budget intensity-only control. Match training recall within 0.000001. Against either control on either grid, close for nonnegative mean regional, T28 or any leave-one-region-out omission difference, negative overlap Dice difference or negative matched-training-recall evaluation recall difference. Preserve every failure without threshold rescue.

## Worklog

### Can one head use two depths without losing T40?

2026-12-17 · 16:35 UTC · Evidence review · [Full entry](../cycles/journal.md#five-split-depth-screening)

The active model reached 48.81% Dice on nine reused drawings in five regions. Precision was 54.61% and recall 53.23%.

### Review the representation comparison

2026-12-17 · 16:35 UTC · Investigator · [Full entry](../cycles/journal.md#five-split-depth-admit)

Admit the registered 15-fit comparison. Block 6 raises mean Dice by 1.417 points with centerline supervision and 2.054 without it, while recall falls in T24, T32 and T40 under both objectives. T46 particularly motivates preserving separate projections because block 12 improves both precision and recall there. The two frozen depths, matched training evidence and released heads support the exact intervention. Five fits each for split, reversed assignment and early averaging distinguish routing, initialization sensitivity and premature mixing. The frozen late ensemble adds no fits. This is an informative use of the budget on the reused panel.

### Separate depth projections · 15 fits

2026-12-17 · 16:35 UTC · Registration · [Full entry](../cycles/journal.md#five-split-depth-registered)

Locked primary split. Newly scored arms include split, reversed, early, late.

### Can one head use two depths without losing T40?

2026-12-17 · 17:45 UTC · Measured result · [Full entry](../cycles/journal.md#five-split-depth-measured)

The primary did not beat overlap-late. Averaging the two single-depth scores reached 52.30% Dice (+3.497 pp vs the parent). It was a registered control. All three trained arms inherited the original weights, so no weight reassignment was required. Recovery passed the field and region checks. Reversing the initialized columns changed Dice by +3.077 pp.

### Review the representation result

2026-12-17 · 17:45 UTC · Interpretation · [Full entry](../cycles/journal.md#five-split-depth-interpret)

Retain the signed mask decision. The split is unsupported on both grids. On nine reused drawings, overlap Dice, precision and recall were 0.51773, 0.57331 and 0.54828. Candidate-minus-incumbent effects were +0.02966, +0.02724 and +0.01600, with relative Dice +0.06077. Against the archive they were +0.08187, +0.12689 and +0.04087, with relative Dice +0.18784. All five regions gained overlap Dice, and the minimum leave-one-region-out gain was +0.02377. However, the frozen late ensemble won. Split-minus-late effects were −0.00531 Dice, −0.03230 precision and +0.00653 recall. Its greater fitted capacity complicates attribution but does not waive the registered comparison. No efficacy claim follows.

### Follow the representation evidence

2026-12-17 · 17:46 UTC · Valency review · [Full entry](../cycles/journal.md#five-split-depth-followup)

Test whether directional agreement across short gaps identifies missing drawn filament extent beyond what local contrast alone predicts. Orientation-based extraction motivates this mechanism (33859868), and topology-sensitive proofreading motivates measuring individual interruptions (1612.08036v2). The strongest counterevidence is that constant late averaging already beat the split by 0.00531 Dice and 0.03230 precision. T28 lost 308.82 nm of extent despite improved precision, while matched-recall evaluation exposed a 0.03168 Dice loss. Reversing the earlier assignment also slightly improved Dice. These observations undermine any presumed advantage from depth specialization.

### Can annotated local references recover the correct course?

2026-12-17 · 18:19 UTC · Evidence review · [Full entry](../cycles/journal.md#five-local-references-screening)

Hard-example weighting changed mean Dice by +0.731 pp and recall by -0.977 pp.

### Assess Can annotated local references recover the correct course?

2026-12-17 · 18:19 UTC · Investigator · [Full entry](../cycles/journal.md#five-local-references-assignment)

The matched comparison supports admission. M improved equal-region Dice by 0.731 percentage points and precision by 1.476 points, while recall fell 0.977 points and route preference fell 1.180 points. T01, T28 and T32 meet the joint failure criterion, exceeding the required two regions. T28 also lost 0.307 Dice points. The cutoff-independent route losses motivate testing whether spatially aligned local references recover missed courses. This question is distinct from depth averaging, hidden-interval completion and prompted segmentation. The nine drawings, frozen features, regional exclusions and nine competing controls support a controlled exploratory comparison.

### Local examples from training drawings

2026-12-17 · 18:19 UTC · Registration · [Full entry](../cycles/journal.md#five-local-references-registration)

The registered local primary, the equal average of ranked M and N, will achieve strictly higher unrounded equal-region Dice than every control and improve both recall and route preference over M in at least two of T01, T28 and T32.

### Do separate depth projections and local ranks reinforce each other?

2026-12-17 · 18:24 UTC · Evidence review · [Full entry](../cycles/journal.md#five-split-ranking-screening)

Representation changed Dice by +2.966 pp. The required comparisons failed against overlap-late.

### Needs additional evidence · Can one head use two depths without losing T40?

2026-12-17 · 18:28 UTC · Source decision · [Full entry](../cycles/journal.md#five-split-depth-inputs)

The missing assignment record is consequential because reproducing the frozen inputs requires recovering the original assignments. The proposal does not establish whether they can be recovered from supplied observations or verifiable derived products. Inventing assignments would be impermissible. The marked gaps must already exist. Independent adjudicated tracing is needed only for subsequent claims.

### Do the same two frozen heads produce measurable internal omissions in both training and held fields?

2026-12-17 · 18:39 UTC · Registration · [Full entry](../cycles/journal.md#late-gap-inventory-registration)

The strongest frozen average beat the registered split on both grids.

### Can annotated local references recover the correct course?

2026-12-17 · 18:46 UTC · Measured result · [Full entry](../cycles/journal.md#five-local-references-result)

Recovered recall and route preference in no target region. Failed Dice comparisons · overlap-archive, overlap-centerline-course-depth-examples-head, overlap-centerline-course-depth-head, overlap-late, overlap-paired, overlap-rank.

### Can annotated local references recover the correct course?

2026-12-17 · 18:47 UTC · Interpretation · [Full entry](../cycles/journal.md#five-local-references-interpretation)

Reject the registered forecast. Local fusion failed six of nine Dice comparisons and recovered joint recall and route preference in zero of three triggered regions, against two required. Candidate-minus-control changes below are percentage points in Dice, precision, recall, P and faint reach, respectively, followed by relative Dice change and regional Dice wins out of five.

Weighted classifier −12.17, −18.08, −8.77, −5.14, −9.07 | −24.94% | 0
Unweighted classifier −11.44, −16.60, −9.75, −6.32, −8.31 | −23.80% | 0
Late depth average −15.67, −24.03, −9.72, −9.97, −12.29 | −29.96% | 0
Archived overlap −6.95, −8.11, −6.28, −4.80, −0.82 | −15.94% | 1
Mean similarity fusion +4.88, +9.33, −1.78, +3.01, −1.43 | +15.38% | 5
Shifted retrieval fusion +20.62, +19.83, +22.58, +7.18, +38.52 | +128.70% | 5
Paired classifiers −12.04, −13.53, −13.22, −6.00, −8.54 | −24.73% | 0
Ranked classifier −12.31, −13.76, −13.37, −5.88, −9.07 | −25.14% | 0
Retrieval alone +16.15, +20.24, +2.00, +10.24, +21.18 | +78.85% | 5

### Local examples from training drawings · propose

2026-12-17 · 18:48 UTC · Literature review · [Full entry](../cycles/journal.md#five-local-references-followup)

Test whether spatially coherent reference matches can resolve ambiguous classifier rankings. Patch querying supports candidate discovery, while non-local correlation suggests that relationships among matches may help distinguish continuous structures. The strongest counterevidence is local. Previous fusion lost 15.67 Dice points and 9.97 route-preference points against late depth averaging. Even where route preference improved against the weighted classifier, omission lengthened. Better retrieval alignment alone therefore provides little justification for another additive fusion test.

### How much work does an independent pairing cost?

2026-12-17 · 19:02 UTC · Evidence review · [Full entry](../cycles/journal.md#depth-pair-cost-trigger)

Original grid · Late average 50.69% Dice. Change against the middle head +2.578 pp, final head +4.934 pp and split head +0.582 pp.

### How much work does an independent pairing cost?

2026-12-17 · 19:02 UTC · Registration · [Full entry](../cycles/journal.md#depth-pair-cost-registered)

Ten archived heads and six training maps. No held prediction or new fit.

### Internal omissions in marked chains

2026-12-17 · 19:07 UTC · Measured result · [Full entry](../cycles/journal.md#late-gap-inventory-result)

Internal omissions were verified in both partitions on both grids.

### Internal omissions in marked chains · investigate

2026-12-17 · 19:08 UTC · Reassessment · [Full entry](../cycles/journal.md#late-gap-inventory-assessment)

The supplied audit resolves the assignment concern. All fifteen routed fits retained their recorded parent weights. Both original classifier state hashes are recorded per fold. Late averaging uses the two parent logits before thresholding. No reassignment or reconstruction is needed. The audit confirms frozen provenance, separated training and evaluation, calibration, registered drawings, physical scales and signed masks. Distinct bounded marked omissions occur in every fold and partition on both grids. T28 has 50 original and 47 overlap held spans, with training coverage confirmed. The acquired images and drawings support investigating intensity profiles, training-only correction and calibration. The controls are derivable from the frozen inputs.

### How much work does an independent pairing cost?

2026-12-17 · 19:13 UTC · Measured result · [Full entry](../cycles/journal.md#depth-pair-cost-result)

The rehearsal verified 6 operating points. The projected 100 fits and 900 held score planes fit within the allowance.

### Does averaging two depths beat two heads at one depth?

2026-12-17 · 19:14 UTC · Cost review · [Full entry](../cycles/journal.md#five-depth-pairing-screen)

Original grid · Late average 50.69% Dice. Change against the middle head +2.578 pp, final head +4.934 pp and split head +0.582 pp.

### Does averaging two depths beat two heads at one depth?

2026-12-17 · 19:14 UTC · Investigator · [Full entry](../cycles/journal.md#five-depth-pairing-review)

The controlled protocol addresses a distinct attribution question. The released late blend beats M, F, split, reversed and early on both grids. Original/overlap Dice gains in percentage points are respectively 2.578/3.497, 4.934/4.914, 0.582/0.531, 0.841/0.420 and 1.138/0.959. T01, T24 and T32 satisfy the common-region trigger. Matched supervision and schedules support the comparison. Both same-depth ensembles, crossed orientations, shared schedules and singles adequately control for ordinary ensembling. The training pilot and margin-inclusive reservation of 32,429 CPU seconds, 32,629 wall seconds and 22,929,155,310 bytes fit the caps for 100 fits.

### Does averaging two depths beat two heads at one depth?

2026-12-17 · 19:14 UTC · Registration · [Full entry](../cycles/journal.md#five-depth-pairing-registered)

100 reserved fits and 69,120 updates. Ten fixed schedules.

### Do opposing tips recover more marked membrane than intensity alone?

2026-12-17 · 19:39 UTC · Evidence review · [Full entry](../cycles/journal.md#five-directional-gaps-screening)

All five exclusion folds have bounded marked omissions in training and evaluation on both grids.

### Assess Do opposing tips recover more marked membrane than intensity alone?

2026-12-17 · 19:39 UTC · Investigator · [Full entry](../cycles/journal.md#five-directional-gaps-assignment)

Admit the controlled exploratory comparison. Endpoint direction adds a distinct test beyond depth mixing and native contrast. Late averaging reached 52.30% overlap Dice, gaining 3.497 percentage points over the middle head while increasing mean longest omission by 71.34 nm. T28 lost 396.44 nm on the original grid and 174.80 nm on overlap. T32 and T40 also lost extent on both grids. The audit resolved assignment provenance and confirmed registered inputs, training separation and bounded misses throughout, including 50/47 held T28 spans. Frozen late averaging and equal-budget intensity-only correction adequately control the comparison. Preserve the shared training-only increment, calibration and prediction lock.

### Opposing endpoints and native contrast

2026-12-17 · 19:39 UTC · Registration · [Full entry](../cycles/journal.md#five-directional-gaps-registration)

Opposing aligned tips will preferentially recover marked internal gaps beyond intensity alone, strictly shortening mean regional, T28 and every leave-one-region-out mean longest omission against both controls on both grids, while preserving overlap Dice and matched-training-recall held recall.

### Can visible flanks rank hidden TEM windows that contain a marked course?

2026-12-17 · 20:13 UTC · Evidence review · [Full entry](../cycles/journal.md#censored-tem-ranking-screening)

W reached 5 of 36 slots (13.89% pooled, 17.50% with equal region weights).

### Assess Can visible flanks rank hidden TEM windows that contain a marked course?

2026-12-17 · 20:13 UTC · Investigator · [Full entry](../cycles/journal.md#censored-tem-ranking-assignment)

Admit the controlled exploratory comparison. The distinct question is whether reranking improves access to drawn marks under the unchanged review budget. The verified depth comparison meets eligibility. Late Dice was 0.5230, with gains of 0.0350 over middle, 0.0491 over final, 0.0053 over split, 0.0042 over reversed and 0.0096 over early. T01, T24 and T32 met the common regional criterion. W reached only 5/36 slots (13.89% pooled, 17.50% equal-region), with 521/15,660 marked pixels and no hits in T01 or T28. Replay recovered all 52 selections and censored hashes. The 144 drawn opportunities support paired comparison. Keep the 64 repeat opportunities descriptive. W remains the active control, middle and final diagnostic controls, and late versus W the sole primary.

### Rank censored TEM windows using opposing flanks

2026-12-17 · 20:13 UTC · Registration · [Full entry](../cycles/journal.md#censored-tem-ranking-registration)

At four slots per field, late will gain more hits than it loses against W, improve the equal-region mean, improve at least three regions and retain positive means after omitting each region, even under adverse cutoff ties.

### Do opposing tips recover more marked membrane than intensity alone?

2026-12-17 · 20:21 UTC · Measured result · [Full entry](../cycles/journal.md#five-directional-gaps-result)

Original vs intensity · Dice +0.00202 pp, matched held recall +0.00237 pp, omission +0.00000 nm, T28 +0.00000 nm (+0.0040% relative Dice).

### Do opposing tips recover more marked membrane than intensity alone?

2026-12-17 · 20:22 UTC · Interpretation · [Full entry](../cycles/journal.md#five-directional-gaps-interpretation)

Close the directional recovery claim under the signed decision. On the original grid, directional correction changed Dice by +0.00000728 against late averaging and +0.00002019 against intensity alone. Corresponding held recall differences at matched training recall were −0.00000430 and +0.00002368. On the overlapping grid, Dice differences were +0.00000471 and 0, with matched held recall differences of +0.00000052 and −0.00000667. Mean longest omission, every regional omission and every leave-one-region-out mean changed by 0 nm against both controls on both grids. Route preference and faint-site differences were zero throughout.

### Opposing endpoints and native contrast · propose

2026-12-17 · 20:23 UTC · Literature review · [Full entry](../cycles/journal.md#five-directional-gaps-followup)

The prior directional claim remains closed. Every regional longest omission was unchanged on both grids. The only two newly covered chain sites against late averaging had no advantage against intensity alone. Focal abstention despite numerous bounded misses also implicates proposal coverage. The strongest alternative is that contrast and thresholding explain apparent recovery, consistent with the bundled gap-closing method in 25143802. Curved extraction (26956730), orientation correlation (17116405) and anisotropic voting (24625523) motivate testing whether orientation along a path adds information once curved routes are equally available to both arms. Ridge modeling (23085430) motivates a competitive local contrast score.

### Does a transposed view add recognition beyond either orientation alone?

2026-12-17 · 20:42 UTC · Evidence review · [Full entry](../cycles/journal.md#five-axis-exchange-screening)

Overlap changed Dice by +1.610 pp and recall by +2.002 pp.

### Assess Does a transposed view add recognition beyond either orientation alone?

2026-12-17 · 20:42 UTC · Investigator · [Full entry](../cycles/journal.md#five-axis-exchange-assignment)

All three admission gates pass. Overlap improves equal-region Dice by 1.610 points and recall by 2.002 points, with joint gains in all five regions. Against block 6, the late average gains 2.578 and 3.497 Dice points while increasing mean omission by 165.052 and 71.335 nm on original and overlap grids respectively. T01 and T28 lose recall on both grids. T32 also loses 0.226 precision points with overlap. These persistent failures motivate testing orientation complementarity independently of grid placement and depth averaging. The nine fields, five exclusions, frozen heads, acquired and transpose controls, and shared-cutoff evaluation support the controlled exploratory comparison. Retain the prescribed 3,249 additional encoder passes and all existing limits.

### Test a second orientation on the same pixels

2026-12-17 · 20:43 UTC · Registration · [Full entry](../cycles/journal.md#five-axis-exchange-registration)

The completed-logit mean will strictly outperform both individual orientations in equal-region overlap Dice, with distributed gains against acquired that survive the shared cutoff and original-grid comparison, without lower overlap recall or longer mean chain omissions.

### Can visible flanks rank hidden TEM windows that contain a marked course?

2026-12-17 · 21:06 UTC · Measured result · [Full entry](../cycles/journal.md#censored-tem-ranking-result)

Late reached 20 of 36 slots against 5 for W. Equal-region hit rate 17.50% → 65.00% (+47.500 pp, +271.43% relative).

### Can visible flanks rank hidden TEM windows that contain a marked course?

2026-12-17 · 21:06 UTC · Interpretation · [Full entry](../cycles/journal.md#censored-tem-ranking-interpretation)

Support the primary forecast for access to hidden marks. At four reviews per field, the late average reached 20/36 hits versus 5/36 for the original localizer. Pooled recognition increased by 0.4167 and the equal-region mean by 0.4750. Regional changes were +0.2500, +0.5000, +0.7500, +0.2500 and +0.6250. Leave-one-region-out gains ranged from +0.4063 to +0.5313. No cutoff ties occurred. Against the middle readout, the average gained 0.0278 pooled and 0.0167 equal-region. Against the final readout, it lost 0.0278 and 0.0250 respectively. Both diagnostic readouts improved all five regions over the original localizer.

### Rank censored TEM windows using opposing flanks · propose

2026-12-17 · 21:07 UTC · Literature review · [Full entry](../cycles/journal.md#censored-tem-ranking-followup)

Test whether positional agreement across visible flanks adds hidden-mark yield after preserving each flank's entire score distribution. Contextual prediction and gap completion make this plausible. The strongest counterevidence is that the final readout recovered 21/36 versus 20/36 for the average despite the latter's superior whole-image overlap. The average also sampled 2,606 marked pixels versus 521 originally and displaced three original hits. A one-pixel hit rule could reward extensive drawings alone. No supplied abstract establishes this ranking mechanism.

### Does the complete two-head training comparison fit its allowance?

2026-12-17 · 21:18 UTC · Evidence review · [Full entry](../cycles/journal.md#spatial-head-cost-screening)

Original · Mean vs block 6 · Dice +2.578 pp · Longest omissions +165.05 nm.

### Assess Does the complete two-head training comparison fit its allowance?

2026-12-17 · 21:18 UTC · Investigator · [Full entry](../cycles/journal.md#spatial-head-cost-assignment)

Admit the training-only cost comparison on T24, the largest training fold after tie-breaking. Authorize two paired fits and twelve calibration jobs, with no evaluation scoring. The frozen mean shows repeated gains over both constituents. Against block 6, original and overlap Dice rose 2.578 and 3.497 percentage points while mean longest omission increased 165.052 and 71.335 nm. T01 and T28 lost recall on both grids. Directional correction shortened no regional omission. These failures motivate testing whether adjacent depth responses add information beyond center-only recalibration and fixed smoothing. The nine calibrated fields, five exclusions, matched-capacity rival, frozen mean, fixed stencil, both Gaussians and archived W+E provide adequate exploratory controls. The six-plane sealing and assessment witness is complete.

### Training cost for two five-parameter readouts

2026-12-17 · 21:18 UTC · Registration · [Full entry](../cycles/journal.md#spatial-head-cost-registration)

The sole learned spatial candidate will exceed every control in equal-region overlap Dice. Against the frozen mean it will improve at least three regions and every one-region deletion, improve original and matched-training-recall overlap Dice, shorten overlap mean longest omission and preserve aggregate overlap precision and recall.

### Does a transposed view add recognition beyond either orientation alone?

2026-12-17 · 22:13 UTC · Measured result · [Full entry](../cycles/journal.md#five-axis-exchange-result)

Original vs transpose · 52.2040% Dice (+1.299 pp, +2.551% relative) · Shared cutoff +2.423 pp · Longest miss +46.07 nm.

### Does a transposed view add recognition beyond either orientation alone?

2026-12-17 · 22:14 UTC · Interpretation · [Full entry](../cycles/journal.md#five-axis-exchange-interpretation)

Reject the signed forecast. The orientation mean improved overlap Dice by 0.002745 against acquired and 0.015680 against transpose. Corresponding precision changes were −0.009689 and +0.057023, recall changes +0.017907 and −0.016918, and omission changes −30.126 and +39.008 nm. On the original grid, Dice improved by 0.015098 and 0.012986, precision changed by −0.012840 and +0.053166, recall by +0.041771 and −0.014238, and omission by −64.511 and +46.069 nm, respectively. Five of eight signed conditions passed.

### Test a second orientation on the same pixels · propose

2026-12-17 · 22:15 UTC · Literature review · [Full entry](../cycles/journal.md#five-axis-exchange-followup)

Test whether averaging promotes drawn structures in the spatial ranking at equal prediction area. The strongest counterevidence is the common-cutoff overlap Dice loss of 0.009096 against acquired, accompanied by reversal of both precision and recall changes. Only two of five regions improved independently calibrated Dice, and removing the strongest region reversed the mean gain. Complementarity remains unestablished. Ensemble error diversity (38978709) supplies a possible mechanism, while calibration effects (2209.09563v1) supply a competing explanation.

### Does the complete two-head training comparison fit its allowance?

2026-12-17 · 22:23 UTC · Measured result · [Full entry](../cycles/journal.md#spatial-head-cost-result)

The forecast fits the reservation. The remaining eight fits require a new decision.

### Do adjacent responses at two depths recover drawn membrane beyond pointwise mixing?

2026-12-17 · 22:27 UTC · Evidence review · [Full entry](../cycles/journal.md#five-spatial-head-screening)

Original · Mean vs block 6 · Dice +2.578 pp · Longest omissions +165.05 nm.

### Assess Do adjacent responses at two depths recover drawn membrane beyond pointwise mixing?

2026-12-17 · 22:27 UTC · Investigator · [Full entry](../cycles/journal.md#five-spatial-head-assignment)

The controlled experiment asks a distinct question about the incremental information in neighboring frozen responses. The mean beat both constituents in all five regions, with overlap Dice of 52.304% versus 51.77% for the trainable split. Against block 6, Dice improved by 2.578 and 3.497 percentage points on original and overlap grids, while mean longest omission worsened by 165.052 and 71.335 nm. T01 and T28 lost recall twice. Directional correction shortened no regional omission on either grid. These failures motivate an ungated spatial test. The equal-capacity pointwise head, frozen mean, uniform stencil, both Gaussians and archived W+E provide adequate competing controls. The completed T24 pilot supports the forecast including the 1.5 margin. All four resource ceilings pass. Admit eight additional fits with identical pilot reuse.

### Spatial readout on frozen native logits

2026-12-17 · 22:27 UTC · Registration · [Full entry](../cycles/journal.md#five-spatial-head-registration)

The sole learned spatial primary will exceed every control in equal-region overlap Dice, beat the frozen mean in at least three regions and after every single-region deletion, improve original and matched-recall overlap Dice, and shorten overlap mean longest omission without reducing aggregate overlap precision or recall.

### Do adjacent responses at two depths recover drawn membrane beyond pointwise mixing?

2026-12-17 · 22:55 UTC · Measured result · [Full entry](../cycles/journal.md#five-spatial-head-result)

Original vs archive · Dice 50.7187% · +9.678 pp (+23.582% relative) · Longest miss -272.87 nm.

### Can a cutoff travel between acquisitions after centering each score field?

2026-12-17 · 22:55 UTC · Evidence review · [Full entry](../cycles/journal.md#five-field-centering-screening)

Repeated excess on both grids. Area ratios on overlap · T05 1.93×, T38 3.29×.

### Assess Can a cutoff travel between acquisitions after centering each score field?

2026-12-17 · 22:56 UTC · Investigator · [Full entry](../cycles/journal.md#five-field-centering-assignment)

The failure supports a distinct test of field-wide cutoff transfer. Both grids meet the count inequalities for excess selection in T05 and T38 and deficient selection in T28, T44 and T46 across four regions. T38 and T28 share pitch. Overlap improves Dice in all nine fields, yet T38 precision falls from 25.48% to 25.45%, T39 from 41.37% to 40.95% and T46 from 87.24% to 87.21%. The frozen late, opposite-shift and midrank controls address the relevant alternatives. Eligibility stands, but the controlled protocol requires 36 verified fold-specific training projection pairs. Their completed publication and ledger/hash verification are not established by the supplied release. Defer pending that evidence, without commissioning replacement projections.

### Do adjacent responses at two depths recover drawn membrane beyond pointwise mixing?

2026-12-17 · 22:56 UTC · Interpretation · [Full entry](../cycles/journal.md#five-spatial-head-interpretation)

Do not advance the spatial readout. The signed forecast failed seven criteria. Equal-region Dice was 0.507187 original and 0.521574 overlap. Candidate-minus-control Dice deltas (original, overlap) were frozen mean (+0.000246, −0.001464), equal-capacity pointwise (+0.000617, −0.001095), uniform (+0.019572, +0.026348), Gaussian 50 nm (+0.039544, +0.051945), Gaussian 100 nm (+0.103956, +0.113720) and archive (+0.096782, +0.085718). Corresponding overlap longest-omission deltas were +64.63, +36.40, −118.14, −259.97, −418.89 and −294.82 nm. Against the frozen mean, overlap precision fell 0.001712 and recall rose 0.001253. Only one of five regions gained Dice. Every single-region deletion retained a deficit. Original Dice and overlap recall passed their criteria.

### Spatial readout on frozen native logits · defer

2026-12-17 · 22:57 UTC · Literature review · [Full entry](../cycles/journal.md#five-spatial-head-followup)

The defensible hypothesis is that native ridge orientation selectively validates proposed membrane continuations beyond information already encoded in contextual responses. Orientation correlation and differential ridge models motivate this distinction. The strongest external counterevidence is reported improvement from probability maps alone (1506.05849v1). Locally, the previous spatial model lost overlap Dice against matched pointwise mixing even at training-matched recall, with longer omissions against the mean. Its advantage over fixed smoothing therefore fails to establish useful learned spatial integration.

### Does median centering transfer with verified training projections?

2026-12-17 · 23:16 UTC · Evidence review · [Full entry](../cycles/journal.md#five-verified-centering-screening)

Reopened after the missing evidence was checked. Verified 36 training field and fold pairs and 144 map hashes before review.

### Assess Does median centering transfer with verified training projections?

2026-12-17 · 23:16 UTC · Investigator · [Full entry](../cycles/journal.md#five-verified-centering-assignment)

The controlled protocol tests a distinct question about field-wide cutoff transfer using frozen scores. Both grids satisfy the integer area inequalities for excess selection in T05 and T38 and deficient selection in T28, T44 and T46 across four distinct regions. T38 and T28 share pitch. Overlap improves Dice in all nine fields, but precision falls in T38, T39 and T46. The verified bank resolves the earlier deferral with 36 fold-specific training pairs and 144 hash-verified native maps, matched to ledger receipts and excluded-group parents. Frozen late, opposite shift and midrank adequately control baseline performance, shift direction and area equalization. Retain zero new fits or projections, 40 training cutoffs and all ten raw replay checks.

### Transfer a training cutoff between acquisitions

2026-12-17 · 23:16 UTC · Registration · [Full entry](../cycles/journal.md#five-verified-centering-registration)

Median subtraction, the sole primary, will strictly outperform all three controls on region-balanced overlap Dice. Its gain over late will remain positive on the original grid and after each overlap region omission, without reducing overlap mean precision or recall or increasing mean longest omission.

### Does median centering transfer with verified training projections?

2026-12-17 · 23:33 UTC · Measured result · [Full entry](../cycles/journal.md#five-verified-centering-result)

Original vs archive · Dice 51.1099% · +10.069 pp (+24.535% relative) · Longest miss -213.13 nm.

### Does median centering transfer with verified training projections?

2026-12-17 · 23:34 UTC · Interpretation · [Full entry](../cycles/journal.md#five-verified-centering-interpretation)

Close the forecast without retuning. Median subtraction produced small recognition gains over the frozen baseline but failed four prespecified requirements. Candidate minus control effects below give Dice, precision, recall and longest omission in nm, respectively.

Overlap grid
Frozen baseline +0.00651, +0.00643, −0.02190, +73.48
Opposite shift +0.02593, +0.01728, −0.04422, +112.42
Midrank −0.00165, +0.07022, −0.11111, +139.45

Original grid
Frozen baseline +0.00416, +0.00259, −0.02524, +49.41
Opposite shift +0.01986, +0.01549, −0.05402, +112.00
Midrank −0.00517, +0.07294, −0.11777, +173.04

Separately, against the archive, overlap effects were +0.09369, +0.16562, +0.01244, −285.97. Original effects were +0.10069, +0.20001, −0.00524, −213.13.

### Transfer a training cutoff between acquisitions · propose

2026-12-17 · 23:35 UTC · Literature review · [Full entry](../cycles/journal.md#five-verified-centering-followup)

Hypothesis: changing surrounding membrane representation alone can suppress recognition of an unchanged drawn membrane through a field-wide percentile cutoff. Joint score mass determines threshold-dependent confusion counts (2611.14279v1). Systematic drawing preferences can distort apparent class proportions (2111.13410v3). Neither abstract establishes this mechanism in lung TEM.

### Does averaging two depths beat two heads at one depth?

2026-12-18 · 00:08 UTC · Measured result · [Full entry](../cycles/journal.md#five-depth-pairing-result)

Cross-depth pairing changed overlap Dice by +3.869 pp (+8.04% relative). The paired 95% interval was +3.629 pp to +4.109 pp. Withheld for original/matched_recall_vs_u, original/omission_nm_vs_u, original/T28_omission_nm_vs_u, original/omission_nm_vs_m, original/T28_omission_nm_vs_m, overlap/matched_recall_vs_u, overlap/omission_nm_vs_u, overlap/T28_omission_nm_vs_u, overlap/omission_nm_vs_m, overlap/T28_omission_nm_vs_m.

### Does averaging two depths beat two heads at one depth?

2026-12-18 · 00:09 UTC · Interpretation · [Full entry](../cycles/journal.md#five-depth-pairing-interpretation)

Recognition improved, but advancement is withheld. Original/overlap Dice deltas were +0.03586/+0.03869 against balanced same-depth ensembles, +0.02595/+0.03431 against middle-depth ensembles, +0.04576/+0.04307 against final-depth ensembles, +0.02735/+0.03607 against middle singles and +0.04685/+0.04344 against final singles. Shared schedules yielded −0.00022/−0.00025. Against the two crossed orientations, deltas were +0.00015/+0.00030 and −0.00015/−0.00030. The five overlap paired effects were +0.03630, +0.03870, +0.04170, +0.03826 and +0.03849, with 95% Student interval [0.03629, 0.04109]. All five regions and every leave-one-region-out mean were positive on both grids.

### Does averaging two depths beat two heads at one depth?

2026-12-18 · 00:09 UTC · Literature review · [Full entry](../cycles/journal.md#five-depth-pairing-literature)

Test whether unequal logit scales allow one depth to suppress faint segments supported by the other. Multiscale EM boundary detection motivates complementary information (1703.08493v2). Boundary ambiguity can distort confidence (42959760), while ensemble recovery depends on shared positive evidence (38978709). Calibration does not reliably improve sensitivity (2209.09563v1). These abstract-level claims motivate a hypothesis only.

## Related questions

- [Can centerline supervision improve the joint classifier?](centerline-joint-t28-0.md)
- [Do separate depth projections and local ranks reinforce each other?](five-split-ranking.md)
- [Does a transposed view add recognition beyond either orientation alone?](five-axis-exchange.md)
- [Can visible flanks rank hidden TEM windows that contain a marked course?](censored-tem-ranking.md)
- [How much work does an independent pairing cost?](depth-pair-cost.md)
- [Does averaging two depths beat two heads at one depth?](five-depth-pairing.md)
- [Do the same two frozen heads produce measurable internal omissions in both training and held fields?](late-gap-inventory.md)
- [Can annotated local references recover the correct course?](five-local-references.md)
- [Do opposing tips recover more marked membrane than intensity alone?](five-directional-gaps.md)
- [Does the complete two-head training comparison fit its allowance?](spatial-head-cost.md)
- [Do adjacent responses at two depths recover drawn membrane beyond pointwise mixing?](five-spatial-head.md)
- [Can a cutoff travel between acquisitions after centering each score field?](five-field-centering.md)
- [Does median centering transfer with verified training projections?](five-verified-centering.md)
