# Basement membrane research map

The common question is how well a predicted lung basal lamina mask follows the supplied drawing. Every segmentation is evaluated by whole-field Dice, precision and recall. Measurements on the same stretches help explain the errors.

**41.04% → 43.59% Dice** (+2.55 pp, +6.20% relative) in the [five-region overlap comparison](../../artifacts/reports/overlap01/report.md). These fields already informed the design. The adaptive procedure has no released score.

**48.81% Dice** for [overlap-centerline-course-depth-examples-head](threads/centerline-joint-t28-0.md), +5.22 pp (+11.98% relative) over archived overlap. Precision changed by +9.97 pp, recall by +2.49 pp. 4 of 5 regions improved. [Five-region comparison table](five-region.md)

[All area diagrams](maps/README.md) · [Controller journal](cycles/journal.md) · [Open the map](http://127.0.0.1:8765/research) · [Chronological journal](research-journal.md) · [Experiment proposals](literature/agenda.md) · [Papers by area](literature/papers.md) · [Research API](../RESEARCH_API.md)

## How the investigation moves

```mermaid
flowchart TD
    observation["Paired observation and error stage"] --> review["Check existing threads and prior evidence"]
    review --> area["Area worker screens Valency records"]
    area --> idea["Prediction, alternative and matched control"]
    idea --> decision{"New information and eligible under the protocol?"}
    decision -->|No| hold["Close or defer with the reason"]
    decision -->|New scientific family| proposal["Investigator proposal for a future protocol"]
    decision -->|Yes| plan["Reserve every arm and fold, then freeze the design"]
    plan --> work["Fit, calibrate and seal clean-field predictions"]
    work --> gate{"All matched results complete?"}
    gate -->|No| fix["Recover a failed job or document a block"]
    fix -->|Within allowance| work
    gate -->|Yes| result["Evaluate, report gains and losses, update thread"]
    result -->|New failure| observation
    result -->|Two supported changes| cross["Require parent, A, B and A+B on matched splits"]
    cross --> decision
    result -->|Search closes| close["Confirm once, lock all five decisions, release together"]
```

This is the intended loop. The current implementation and the outstanding transitions are separated below.

## Encoder and learned features

How much spatial information survives the frozen encoder, and at which depth?

[Diagram and decision tree](maps/representation.md)

| Thread | Decision | Evidence |
| --- | --- | --- |
| [Which transformer block follows the drawing?](threads/encoder-depth.md) | Supported | Middle changed Dice by +2.446 pp against the parent (+6.56% relative) and +3.865 pp against late. Route preference changed by +0.257 pp against the parent and +1.925 pp against late. |
| [Second draw · Which transformer block follows the drawing?](threads/encoder-depth-repeat.md) | Supported | Middle changed Dice by +2.008 pp against the parent (+5.42% relative) and +3.139 pp against late. Route preference changed by +3.222 pp against the parent and +3.985 pp against late. |
| [Five regions · Which transformer block follows the drawing?](threads/five-encoder-depth.md) | Supported | 45.29% Dice across all five studied regions. +1.701 pp against archived overlap (+3.90% relative). Precision +4.159 pp, recall +1.754 pp. Dice increased in 4 of five regions. |
| [Match training recall · overlap-middle](threads/match-five-encoder-depth.md) | Supported | Validation Dice 45.71%, +1.609 pp against the matched control (+3.65% relative). Held-out recall changed by +2.917 pp. This is a threshold diagnostic. |
| [Train on the lowest-scoring quarter of the centerline](threads/loss-five-encoder-depth.md) | Mixed | 44.69% Dice across all five studied regions. +1.108 pp against archived overlap (+2.54% relative). Precision +2.983 pp, recall +2.795 pp. Dice increased in 3 of five regions. -0.592 pp against zero weight (-1.31% relative). Longest omission against zero weight · -48.81 nm with equal region weights. The simple mean across nine fields is -69.94 nm. Negative changes mean shorter omissions. |
| [Local contrast fusion · offset 0](threads/fusion-encoder-depth.md) | Discard | 40.35% Dice, +0.627 pp versus middle (+1.58% relative). Precision -4.600 pp, recall +3.599 pp. 2 of 4 regions improved. Failed the registered mechanism test. Worse on F, P, Q10, Err. |
| [Local contrast fusion · offset 10000](threads/fusion-encoder-depth-repeat.md) | Discard | 39.52% Dice, +0.470 pp versus middle (+1.20% relative). Precision -3.634 pp, recall +3.813 pp. 2 of 4 regions improved. Failed the registered mechanism test. Worse on Err. |
| [Does spatial weighting improve block 6 and 9 fusion? · offset 0](threads/controls-fusion-encoder-depth.md) | Supported | 41.39% Dice. +1.662 pp over block 6. Native mask comparisons passed. Matched uniform comparison passed. |
| [Does spatial weighting improve block 6 and 9 fusion? · offset 10000](threads/controls-fusion-encoder-depth-repeat.md) | Discard | 40.92% Dice. +1.867 pp over block 6. Native mask comparisons failed. Matched uniform comparison failed. |
| [Does following local tangents improve profile localization?](threads/directional-continuity.md) | Discard | Draw 1 had higher or equal profile error against shuffled (+0.3035), higher error than block 6 on T46. Draw 2 had higher or equal profile error against shuffled (+0.1248). The filter stays out of the five-region comparison. |
| [Do the TEM localization gains transfer to the marked serial face?](threads/serial-frozen-depth.md) | Measured | Face 0031 · 0.00% primary Dice. The primary missed its joint rule. |
| [Can one head use two depths without losing T40?](threads/five-split-depth.md) | Mixed | Overlap Dice 48.81% → 51.77% (+2.966 pp, +6.08% relative). Precision +2.724 pp and recall +1.600 pp. Mean longest omission changed by +131.43 nm. The primary did not beat overlap-late. Averaging the two single-depth scores reached 52.30% Dice (+3.497 pp vs the parent). It was a registered control. All three trained arms inherited the original weights, so no weight reassignment was required. Recovery passed the field and region checks. Reversing the initialized columns changed Dice by +3.077 pp. |
| [Does a transposed view add recognition beyond either orientation alone?](threads/five-axis-exchange.md) | Discard | Overlap vs acquired · 52.5783% Dice (+0.274 pp, +0.525% relative) · Shared cutoff -0.910 pp · Longest miss -30.13 nm. Precision fell. Failed · majority, every_exclusion, common_cutoff. |
| [Can visible flanks rank hidden TEM windows that contain a marked course?](threads/censored-tem-ranking.md) | Supported | Late reached 20 of 36 slots against 5 for W. Equal-region hit rate 17.50% → 65.00% (+47.500 pp, +271.43% relative). Strict regional gains in 5 groups. Decision under cutoff ties · support. |
| [How much work does an independent pairing cost?](threads/depth-pair-cost.md) | Measured | The rehearsal verified 6 operating points. The projected 100 fits and 900 held score planes fit within the allowance. |
| [Does averaging two depths beat two heads at one depth?](threads/five-depth-pairing.md) | Registered | The controlled protocol addresses a distinct attribution question. The released late blend beats M, F, split, reversed and early on both grids. Original/overlap Dice gains in percentage points are respectively 2.578/3.497, 4.934/4.914, 0.582/0.531, 0.841/0.420 and 1.138/0.959. T01, T24 and T32 satisfy the common-region trigger. Matched supervision and schedules support the comparison. Both same-depth ensembles, crossed orientations, shared schedules and singles adequately control for ordinary ensembling. The training pilot and margin-inclusive reservation of 32,429 CPU seconds, 32,629 wall seconds and 22,929,155,310 bytes fit the caps for 100 fits. |
| [Do the same two frozen heads produce measurable internal omissions in both training and held fields?](threads/late-gap-inventory.md) | Measured | Internal omissions were verified in both partitions on both grids. |
| [Can annotated local references recover the correct course?](threads/five-local-references.md) | Discard | Compared with overlap-centerline-course-depth-examples-head · 48.81% → 36.64% Dice (-12.171 pp, -24.94% relative). Recovered recall and route preference in no target region. Failed Dice comparisons · overlap-archive, overlap-centerline-course-depth-examples-head, overlap-centerline-course-depth-head, overlap-late, overlap-paired, overlap-rank. |
| [At identical areas, does averaging orientations recover more marked course than either view?](threads/five-axis-budget.md) | Discard | 0 of 6 grid and area combinations passed all criteria. |
| [Do matching positions across the visible flanks help find marked windows?](threads/visible-flank-alignment.md) | Superseded | Stopped before any prediction committed. name 'pair' is not defined |
| [Do matching positions across the visible flanks help find marked windows?](threads/visible-flank-profiles.md) | Supported | Aligned reached 21 of 36 slots. Across displacements the field-weighted expectation was 20.390 hits (+1.695 pp pooled). Equal-region yield 66.48% shifted → 67.50% aligned (+1.017 pp). Relative change +1.53%. Original final ranking reached 21 slots. Aligned minus final +0.000 pp across regions. 64 windows lack drawings. |
| [Do opposing tips recover more marked membrane than intensity alone?](threads/five-directional-gaps.md) | Discard | 32 conditions failed. Overlap vs late · Dice +0.00047 pp, matched held recall +0.00005 pp, omission +0.00000 nm, T28 +0.00000 nm (+0.0009% relative Dice). |
| [Can the proposed equal-area exchange draw its registered band from the frozen late masks?](threads/correspondence-capacity.md) | Infeasible | The required band exceeds both selection budgets in every region. |
| [Can equally sized bends reach different marked misses?](threads/curved-route-opportunity.md) | Supported | Original · 1,658 competing pairs reached 62 of 293 bounded spans. 955 marked pixels could distinguish the two routes across 5 regions. Overlap · 1,603 competing pairs reached 77 of 283 bounded spans. 1,214 marked pixels could distinguish the two routes across 5 regions. Both grids permit a ranking comparison. These are possible contacts. No segmentation has changed. |
| [Does the complete two-head training comparison fit its allowance?](threads/spatial-head-cost.md) | Measured | The forecast fits the reservation. The remaining eight fits require a new decision. |
| [Do adjacent responses at two depths recover drawn membrane beyond pointwise mixing?](threads/five-spatial-head.md) | Discard | Overlap vs late · Dice 52.1574% · -0.146 pp (-0.280% relative) · Longest miss +64.63 nm. Failed · better_late, better_pointwise, majority, every_exclusion, matched, omission, precision. |
| [Where did the paired curved paths come from?](threads/route-provenance.md) | Verified | All three inputs trace to the same frozen geometry library. The supplied replay reproduced all 18 sealed packets from native acquisition-derived scores, thresholds, predicted skeleton tips and matched geometric transforms. Every arm uses identical candidate coordinates. The parabolic arcs and reflections specify where to query existing pixels. They introduce no synthetic observations, anatomical structures or labels. Their coordinates are derived model hypotheses and provide no independent evidence of anatomical continuity. Blinded adjudication remains necessary for later continuity or false-bridge claims, but is unnecessary for establishing the exploratory measurement’s input provenance. The prerequisites classification covers the frozen library only. All other classifications remain unchanged. This reassessment authorizes no scoring, training or mask changes. |
| [How many curved paths can be compared without seeing which side wins?](threads/curved-route-denominators.md) | Supported | Original · 255 of 1,658 pairs (15.38%) reached unequal counts. Overlap · 320 of 1,603 pairs (19.96%) reached unequal counts. All ten region and grid combinations have a nonempty denominator. No ranking was tested. |
| [Do informative path pairs survive removal of the largest shared group in each field?](threads/curved-route-dependence.md) | Supported | Every region retained at least one contest on each grid. A scoring decision is still required. |

[Area review](literature/representation/README.md) · 36 searches · 178 distinct IDs · 71 retained abstracts · [13 open proposals](literature/agenda.md#representation)

## Classifier and optimization

Is the linear readout limiting the usefulness of existing features?

[Diagram and decision tree](maps/classifier.md)

| Thread | Decision | Evidence |
| --- | --- | --- |
| [Does nonlinear feature mixing help?](threads/nonlinear-head.md) | Supported | Tanh changed Dice by +3.201 pp against the parent (+8.59% relative) and +0.488 pp against identity. Dice increased in 3 of 4 regions versus the original classifier. Recall changed by +0.505 pp. |
| [Five regions · Does nonlinear feature mixing help?](threads/five-nonlinear-head.md) | Supported | 45.79% Dice across all five studied regions. +2.205 pp against archived overlap (+5.06% relative). Precision +5.543 pp, recall -0.505 pp. Dice increased in 4 of five regions. |
| [Second draw · Does nonlinear feature mixing help?](threads/nonlinear-head-repeat.md) | Supported | Tanh changed Dice by +2.320 pp against the parent (+6.26% relative) and +0.979 pp against identity. Dice increased in 3 of 4 regions versus the original classifier. Recall changed by -1.600 pp. |
| [Match training recall · overlap-tanh](threads/match-five-nonlinear-head.md) | Supported | Validation Dice 45.43%, +0.317 pp against the matched control (+0.70% relative). Held-out recall changed by -2.961 pp. This is a threshold diagnostic. |
| [Reward coverage of each complete training centerline](threads/loss-five-nonlinear-head.md) | Superseded | Raw parent logits did not reproduce on T11. |
| [Reward coverage of each complete training centerline](threads/loss-five-nonlinear-head-layout.md) | Supported | 46.78% Dice across all five studied regions. +3.191 pp against archived overlap (+7.32% relative). Precision +5.945 pp, recall +1.550 pp. Dice increased in 4 of five regions. +0.986 pp against zero weight (+2.15% relative). Longest omission against zero weight · -148.17 nm with equal region weights. The simple mean across nine fields is -158.48 nm. Negative changes mean shorter omissions. |
| [Compare centerline and uniform foreground supervision](threads/foreground-five-nonlinear-head.md) | Superseded | All fields were sealed. Aggregation lacked paired diagnostics for the original grid. |
| [Compare centerline and uniform foreground supervision · both grids](threads/foreground-five-nonlinear-head-grids.md) | Mixed | 46.05% Dice across all five studied regions. +2.464 pp against archived overlap (+5.65% relative). Precision +5.117 pp, recall +0.688 pp. Dice increased in 4 of five regions. Centerline omissions were shorter against matched foreground supervision (-80.99 nm, equal regions). |
| [Can centerline supervision improve the joint classifier?](threads/centerline-joint-t28-0.md) | Supported | Primary · overlap-centerline-course-depth-examples-head · 48.81% Dice, 54.61% precision, 53.23% recall. +5.221 pp against archive (+11.98% relative). +0.162 pp against overlap-centerline-depth-examples-head. Interaction -0.577 pp. Passed all controls. 2 of 6 passed. |
| [Can foreground supervision improve the joint classifier?](threads/foreground-joint-t28-0.md) | Closed | The objective did not pass its original comparisons and review. |
| [Boundary calibration · offset 0](threads/contour-nonlinear-head.md) | Discard | 40.48% Dice, -0.001 pp versus original-tanh (-0.00% relative). Precision +0.012 pp, recall -0.006 pp. 0 of 4 regions improved. Failed the registered mechanism test. Worse on F, P, Q10, Err. |
| [Boundary calibration · offset 10000](threads/contour-nonlinear-head-repeat.md) | Discard | 39.36% Dice, -0.005 pp versus original-tanh (-0.01% relative). Precision +0.011 pp, recall -0.010 pp. 0 of 4 regions improved. Failed the registered mechanism test. Worse on F, P, Q10, Err. |
| [Does centerline support shorten omissions across training draws?](threads/paired-draws.md) | Supported | Across 5 new draws, the equal-region change in longest omission was -59.18 nm (95% interval -83.66 to -34.70). Dice changed +0.866 pp (+1.91% relative). |
| [Centerline versus painted support · Draw 1](threads/paired-draws-1.md) | Measured | Centerline minus equal-count painted support changed the mean longest omission by -88.17 nm. Dice changed +0.533 pp (+1.18% relative), precision +1.434 pp and recall +0.316 pp. |
| [Centerline versus painted support · Draw 2](threads/paired-draws-2.md) | Measured | Centerline minus equal-count painted support changed the mean longest omission by -59.93 nm. Dice changed +0.866 pp (+1.91% relative), precision +1.049 pp and recall +0.852 pp. |
| [Centerline versus painted support · Draw 3](threads/paired-draws-3.md) | Measured | Centerline minus equal-count painted support changed the mean longest omission by -32.86 nm. Dice changed +1.118 pp (+2.49% relative), precision +1.190 pp and recall +1.676 pp. |
| [Centerline versus painted support · Draw 4](threads/paired-draws-4.md) | Measured | Centerline minus equal-count painted support changed the mean longest omission by -54.67 nm. Dice changed +0.789 pp (+1.72% relative), precision +1.373 pp and recall +0.508 pp. |
| [Centerline versus painted support · Draw 5](threads/paired-draws-5.md) | Measured | Centerline minus equal-count painted support changed the mean longest omission by -60.26 nm. Dice changed +1.025 pp (+2.27% relative), precision +1.453 pp and recall +0.886 pp. |
| [Do separate depth projections and local ranks reinforce each other?](threads/five-split-ranking.md) | Closed | Representation changed Dice by +2.966 pp. The required comparisons failed against overlap-late. Sampling changed Dice by -0.256 pp. The required comparisons failed against overlap-centerline-course-depth-examples-head, overlap-centerline-depth-examples-head, overlap-ordered. |

[Area review](literature/classifier/README.md) · 14 searches · 77 distinct IDs · 29 retained abstracts · [2 open proposals](literature/agenda.md#classifier)

## Supervision and example selection

Which training pixels carry the most useful information when drawings may be incomplete?

[Diagram and decision tree](maps/examples.md)

| Thread | Decision | Evidence |
| --- | --- | --- |
| [Learning from difficult unmarked tissue](threads/example-selection.md) | Supported | Hard changed Dice by +0.279 pp against the parent (+0.75% relative) and +0.779 pp against permuted. Precision changed by +0.208 pp against the parent and +0.653 pp against permuted. |
| [Second draw · Learning from difficult unmarked tissue](threads/example-selection-repeat.md) | Supported | Hard changed Dice by +0.365 pp against the parent (+0.99% relative) and +1.083 pp against permuted. Precision changed by +0.306 pp against the parent and +1.054 pp against permuted. |
| [Five regions · Learning from difficult unmarked tissue](threads/five-example-selection.md) | Discard | 43.54% Dice across all five studied regions. -0.042 pp against archived overlap (-0.10% relative). Precision +0.345 pp, recall -0.367 pp. Dice increased in 3 of five regions. |
| [Can local ranks recover recall without losing the T40 gain?](threads/five-local-ranking.md) | Discard | Overlap Dice 48.81% → 48.55% (-0.256 pp, -0.52% relative). Precision -0.631 pp and recall -0.320 pp. Mean longest omission changed by -41.91 nm. The primary did not beat overlap-centerline-course-depth-examples-head, overlap-centerline-depth-examples-head, overlap-ordered. The recall prediction failed. Trade-offs include dice, recall, route. |
| [Can weights be spread within narrow teacher-score intervals enough to justify the proposed training contrast?](threads/matched-dispersion-bound.md) | Withheld | The required reduction is impossible in T01, T24, T28, T32, T40. |

[Area review](literature/examples/README.md) · 5 searches · 32 distinct IDs · 10 retained abstracts · [1 open proposals](literature/agenda.md#examples)

## Few-shot segmentation and automatic prompts

Can a dense model and a point-guided decoder recover missed stretches without excluding short or faint membrane?

[Diagram and decision tree](maps/prompting.md)

| Thread | Decision | Evidence |
| --- | --- | --- |
| [What does CoFi remove before prompting?](threads/cofi.md) | Measured | The two gates removed marked pixels in 3 of 9 fields. Affected regions include T01. T05 lost 17.82%, T11 lost 17.56%, T17 lost 37.71%. |
| [Can three examples teach a dense coarse mask?](threads/cofi-coarse.md) | Measured | The raw coarse mask reached 11.17% Dice. |
| [Where do the positive and negative points land?](threads/cofi-prompts.md) | Measured | Average longest missed stretch changed by -64.6 nm against the published prompts. The registered protection hypothesis failed. |
| [Does the prompted decoder improve the coarse mask?](threads/cofi-decoder.md) | Measured | Unpruned points reached 15.10% Dice, source points 7.29% and protected points 7.09%. |
| [Can protecting rejected foreground shorten missed stretches?](threads/cofi-lung.md) | Discard | 7.09% Dice across all five studied regions. -36.498 pp against archived overlap (-83.74% relative). Precision -39.245 pp, recall -34.472 pp. Dice increased in 0 of five regions. Average longest missed stretch changed by -64.6 nm against the published prompts. The registered protection hypothesis failed. |

[Area review](literature/prompting/README.md) · 4 searches · 22 distinct IDs · 6 retained abstracts · [1 open proposals](literature/agenda.md#prompting)

## Image context and tiling

Why does more context improve overlap while some traces leave the marked course?

[Diagram and decision tree](maps/context.md)

| Thread | Decision | Evidence |
| --- | --- | --- |
| [Overlapping encoder tiles](threads/overlap.md) | Retain | Keep the mask improvement. Reject the explanation that it came from better seam routing. Interior Dice improved about as much as seam Dice, and seam route preference fell. |
| [Did overlap move the seam?](threads/moving-seam.md) | Mixed | The old jump fell and a new jump appeared halfway between the original joins. Their combined excess declined 12.98%. Every validation field showed partial redistribution. The simple seam-repair explanation failed. |
| [Which tile prediction is right?](threads/contributors.md) | Mixed | With T28 excluded, central predictions lost 2.11 percentage points of marked coverage and removed 0.27 points of unmarked predictions. All four regions showed a trade-off, even without reflected inputs. The controller withheld both weighting arms. |
| [Patch origin and seam errors](threads/grid.md) | Mixed | Only T32 with T28 excluded lost seam preference under both translations. This opened the overlap test. The evidence did not support averaging the half-token shift. |
| [Frozen features and local context](threads/encoder.md) | Retain | The encoder supplied most of the improvement. Adding W to E helped three fixed regions and hurt two. The original development leaders beat W on a second draw. |
| [Wider native support](threads/native.md) | Mixed | W improved Dice and precision while losing marked pixels. It remains the common comparator. The directional refit criterion was not met. |

[Area review](literature/context/README.md) · 9 searches · 69 distinct IDs · 14 retained abstracts · [0 open proposals](literature/agenda.md#context)

## Contrast and physical scale

Which changes recover faint stretches across different brightness and sampling conditions?

[Diagram and decision tree](maps/robustness.md)

| Thread | Decision | Evidence |
| --- | --- | --- |
| [Local brightness on native features](threads/brightness.md) | Mixed | Local scaling improved mean Dice over W in all five searches, with lower recall in every search. Faint-site retention varied by region. Keep the native result separate from its encoder extension. |
| [Brightness with the encoder](threads/joint-brightness.md) | Discard | Local scaling lost to both W+E and the matched global addition. The native result did not transfer to this parent in the one eligible search. |
| [Does the encoder change the brightness effect?](threads/interaction.md) | Mixed | With T40 excluded, the local gain shrank by 0.421 percentage points after adding the encoder. The global control reversed in the opposite direction. The local combination lost to W+E. This is a retrospective contrast in one search, with no causal claim. |
| [Align intensity before encoding](threads/encoder-alignment.md) | Discard | Histogram changed Dice by -6.157 pp against the parent (-16.55% relative) and -5.945 pp against affine. Faint reach changed by -0.908 pp against the parent and -2.562 pp against affine. |
| [Pixel pitch versus information loss](threads/sampling.md) | Inconclusive | A grid-specific loss did not recur across two regions within a search. The probe did not authorize fixed-pitch training. |
| [Can a cutoff travel between acquisitions after centering each score field?](threads/five-field-centering.md) | Deferred | The failure supports a distinct test of field-wide cutoff transfer. Both grids meet the count inequalities for excess selection in T05 and T38 and deficient selection in T28, T44 and T46 across four regions. T38 and T28 share pitch. Overlap improves Dice in all nine fields, yet T38 precision falls from 25.48% to 25.45%, T39 from 41.37% to 40.95% and T46 from 87.24% to 87.21%. The frozen late, opposite-shift and midrank controls address the relevant alternatives. Eligibility stands, but the controlled protocol requires 36 verified fold-specific training projection pairs. Their completed publication and ledger/hash verification are not established by the supplied release. Defer pending that evidence, without commissioning replacement projections. |
| [Does median centering transfer with verified training projections?](threads/five-verified-centering.md) | Registered | The controlled protocol tests a distinct question about field-wide cutoff transfer using frozen scores. Both grids satisfy the integer area inequalities for excess selection in T05 and T38 and deficient selection in T28, T44 and T46 across four distinct regions. T38 and T28 share pitch. Overlap improves Dice in all nine fields, but precision falls in T38, T39 and T46. The verified bank resolves the earlier deferral with 36 fold-specific training pairs and 144 hash-verified native maps, matched to ledger receipts and excluded-group parents. Frozen late, opposite shift and midrank adequately control baseline performance, shift direction and area equalization. Retain zero new fits or projections, 40 training cutoffs and all ten raw replay checks. |

[Area review](literature/robustness/README.md) · 13 searches · 115 distinct IDs · 18 retained abstracts · [2 open proposals](literature/agenda.md#robustness)

## Continuity and measurement

When does a better mask preserve the same course and the image evidence a reader would measure?

[Diagram and decision tree](maps/morphology.md)

| Thread | Decision | Evidence |
| --- | --- | --- |
| [Recover long missed stretches](threads/course-weighting.md) | Supported | Course changed Dice by +0.425 pp against the parent (+1.08% relative) and +0.635 pp against permuted. Mean longest missed length changed by -15.4 nm against the parent and -23.1 nm against permutation. |
| [Finding faint stretches for review](threads/retrieval.md) | Mixed | Changing order could not recover sites absent from the selected pixels. Chain diversity produced no net ten-slot improvement in any search. Overlap also lost a suppressed target on T46. |
| [Orientation on short chains](threads/tracing.md) | Discard | The larger proposal pool reduced ten-slot hits from 55 to 49. Twenty-slot hits rose from 80 to 83. Keep the original rule at the ten-slot budget. |
| [Smoothing and profile placement](threads/smoothing.md) | Discard | No region met the joint placement criteria. Three comparisons improved recovery or faint reach. Their shared-site error was unavailable and raw ten-slot retrieval was already zero. |
| [Repeat-view stability](threads/repeats.md) | Inconclusive | Reach varied by pair. The original drawings do not independently mark the repeat images or supply true anatomical thickness. |
| [Second draw · Recover long missed stretches](threads/course-weighting-repeat.md) | Supported | Course changed Dice by +0.161 pp against the parent (+0.41% relative) and +0.224 pp against permuted. Mean longest missed length changed by -23.0 nm against the parent and -6.9 nm against permutation. |
| [Five regions · Recover long missed stretches](threads/five-course-weighting.md) | Supported | 44.20% Dice across all five studied regions. +0.618 pp against archived overlap (+1.42% relative). Precision +0.370 pp, recall +0.617 pp. Dice increased in 4 of five regions. |
| [Match training precision · overlap-course](threads/match-five-course-weighting.md) | Supported | Validation Dice 44.13%, +0.820 pp against the matched control (+1.89% relative). Held-out precision changed by +0.459 pp. This is a threshold diagnostic. |
| [Can two flanks predict the native edges between them?](threads/native-flank-boundaries.md) | Unresolved | 18 of 52 sites support every comparison. No common sites in T17, T25 |

[Area review](literature/morphology/README.md) · 16 searches · 142 distinct IDs · 40 retained abstracts · [2 open proposals](literature/agenda.md#morphology)

## Experiment design and execution

Can a result lead to a distinct, controlled investigation without manual dispatch between jobs?

[Diagram and decision tree](maps/harness.md)

| Thread | Decision | Evidence |
| --- | --- | --- |
| [Controlled combinations](threads/interactions.md) | Measured | Brightness failed to add to the encoder. The Dice gain from course weighting was 0.074 points larger on overlapping tiles than on the original grid, or 0.173 points larger relative to shuffled weights. |
| [Submitted code to measured results](threads/workers.md) | Verified | Eight isolated fits and twelve fresh predictions reproduced every score and threshold. This verifies built-in execution. The external coding adapter remains unproven. |
| [Benchmark and training draws](threads/reproduction.md) | Verified | The four-method benchmark and its Windows reconstruction are recorded. The adaptive evaluation is still sealed. |
| [Which changes work together? · T28 excluded](threads/joint-t28-0.md) | Supported | The full combination changed Dice by +0.947 pp against head. 7 combinations beat the strongest single and every immediate subset. |
| [Five regions · Which combinations transfer?](threads/five-joint-t28-0.md) | Mixed | Primary result · overlap-examples-head reached 45.58% Dice. +1.995 pp against archive (+4.58% relative). 4 regions improved. -0.210 pp against the strongest required comparison, overlap-head. 6 of 7 combinations supported. Best supported secondary · overlap-course-depth-examples-head at 48.40% Dice, 53.83% precision and 53.06% recall. |

## What runs today

| Step | Owner | Output | Status |
| --- | --- | --- | --- |
| Locate the failure | Evaluator | A specific open question | Measured examples include seam errors, lost faint sites and suppression of review targets. |
| Search the literature | Area research worker | A screened evidence map | Workers have screened sources across six scientific areas. A scored failure can request a bounded Valency search and a separate synthesis turn. |
| Propose a discriminator | Investigator | A testable proposal | Proposals are documented. A paper or an agent recommendation cannot release a training job. |
| Register the experiment | Controller | A complete funded experiment brief | Separate trial registrations freeze the source, review, training coordinate digests, controls, costs and decision criteria. They cannot reopen the sealed search. |
| Run the whole comparison | Numeric workers | Maps, fitted heads and cost records | The attached job controller runs registered comparison stages and verifies their products before evaluating them. It closed the weighting branch on a trade-off. The fully isolated adaptive scheduler is still incomplete. |
| Decide and update the thread | Evaluator and controller | Evidence for a decision or a new question | The controller has commissioned second draws and five-region comparisons from released measurements. The full original adaptive release remains open. |

## Decision rules

### A method improves the mask but its explanation fails

Keep the useful result and close the contradicted prediction separately. For overlap, investigate context and weighting before changing the procedure.

### A result is negative or incomplete

Preserve negative results. Repair an invalid implementation separately. Do not advance an incomplete comparison or count missing evidence as zero.

### Two changes are supported for the same parent

Check that the second failure persists after the first change. Register the parent, each single change and their combination on matched splits. Compare against each single and report the interaction.

### A search closes

Rank complete eligible methods by mean development Dice. Confirm once under the fixed rule. Release adaptive outcomes only after all searches lock or record a block.

## Maintenance

Edit [thread definitions](research-areas.json), the [journal](research-journal.md) and the corresponding evidence files. Run `python scripts/publish_research.py` to refresh this map and the thread pages. The dashboard reads the same sources.
