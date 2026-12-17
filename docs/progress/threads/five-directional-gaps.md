# Do opposing tips recover more marked membrane than intensity alone?

[Research map](../research-map.md) · Encoder and learned features · [Open in the dashboard](http://127.0.0.1:8765/research?area=representation&thread=five-directional-gaps)

**Discard** · 32 conditions failed. Overlap vs late · Dice +0.00047 pp, matched held recall +0.00005 pp, omission +0.00000 nm, T28 +0.00000 nm (+0.0009% relative Dice).

## What would distinguish the explanations?

Opposing aligned tips will preferentially recover marked internal gaps beyond intensity alone, strictly shortening mean regional, T28 and every leave-one-region-out mean longest omission against both controls on both grids, while preserving overlap Dice and matched-training-recall held recall.

Compare paired results against unchanged late averaging and an otherwise identical intensity-only correction with the same training-selected pixel budget. Use identical frozen predictions, masks and physical distances on both grids. Calibrate each arm exclusively on training drawings under the registered operating rule and separately match training recall within 0.000001. Report all five regions and leave-one-region-out omission differences.

## Why this comparison was opened

- All five exclusion folds have bounded marked omissions in training and evaluation on both grids.
- T28 · 50 on original, 47 on overlap.
- The signed routing audit recovered both unchanged heads. No examples changed weights.
- Each training fold sets one physical rule and fits one shared strength.

[Evidence and literature](../maps/directional-gaps.md) · [Study protocol](../cycles/late-correction/protocol.md)

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Direction vs intensity | Five regions · Original | 50.69% | 50.69% | +0.002 pp | +0.004% | +0.002 pp | +0.002 pp | 1/5 |
| Direction vs late | Five regions · Original | 50.69% | 50.69% | +0.001 pp | +0.001% | -0.001 pp | +0.003 pp | 2/5 |
| Direction vs intensity | Five regions · Overlap | 52.30% | 52.30% | +0.00 pp | +0.00% | +0.00 pp | +0.00 pp | 0/5 |
| Direction vs late | Five regions · Overlap | 52.30% | 52.30% | +0.000 pp | +0.001% | -0.000 pp | +0.002 pp | 2/5 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| Direction vs intensity | Five regions · Original | +0.00 pp | +0.00 pp | +0.00 pp | +0.00 pp |
| Direction vs late | Five regions · Original | +0.00 pp | +0.00 pp | +0.00 pp | +0.00 pp |
| Direction vs intensity | Five regions · Overlap | +0.00 pp | +0.00 pp | +0.00 pp | +0.00 pp |
| Direction vs late | Five regions · Overlap | +0.00 pp | +0.00 pp | +0.00 pp | +0.00 pp |

[Trial protocol](../experiments/five-directional-gaps/protocol.md) · [Matched inputs](../experiments/five-directional-gaps/registration.json) · [Measurements](../experiments/five-directional-gaps/results.json)

[Score-triggered screening and next intervention](../cycles/late-correction/interruptions/screening.json)

## Observed outcomes

Each omission difference must be negative. Ties fail. Keep the unchanged and equal-area controls separate.

| Grid | Control | Region | Dice Δ | Omission Δ (nm) | Mean without region (nm) |
| --- | --- | --- | --- | --- | --- |
| original | intensity | T01 | +0.000 pp | +0.000 | +0.000 |
| original | intensity | T24 | +0.010 pp | +0.000 | +0.000 |
| original | intensity | T28 | +0.000 pp | +0.000 | +0.000 |
| original | intensity | T32 | +0.000 pp | +0.000 | +0.000 |
| original | intensity | T40 | +0.000 pp | +0.000 | +0.000 |
| original | late | T01 | +0.000 pp | +0.000 | +0.000 |
| original | late | T24 | +0.005 pp | +0.000 | +0.000 |
| original | late | T28 | +0.000 pp | +0.000 | +0.000 |
| original | late | T32 | -0.007 pp | +0.000 | +0.000 |
| original | late | T40 | +0.005 pp | +0.000 | +0.000 |
| overlap | intensity | T01 | +0.000 pp | +0.000 | +0.000 |
| overlap | intensity | T24 | +0.000 pp | +0.000 | +0.000 |
| overlap | intensity | T28 | +0.000 pp | +0.000 | +0.000 |
| overlap | intensity | T32 | +0.000 pp | +0.000 | +0.000 |
| overlap | intensity | T40 | +0.000 pp | +0.000 | +0.000 |
| overlap | late | T01 | +0.000 pp | +0.000 | +0.000 |
| overlap | late | T24 | +0.008 pp | +0.000 | +0.000 |
| overlap | late | T28 | +0.000 pp | +0.000 | +0.000 |
| overlap | late | T32 | -0.006 pp | +0.000 | +0.000 |
| overlap | late | T40 | +0.000 pp | +0.000 | +0.000 |

[Source records](../experiments/five-directional-gaps/results.json)

## Next decision

Eligible for a feasibility check · Generate a shared set of curved paths between frozen prediction endpoints using a fixed spatial corridor and curvature bound independent of drawings and image orientation. Rank paths by native transverse ridge contrast alone or by the identical score plus agreement between successive path tangents and local image orientations. Keep candidate generation identical. This isolates distributed orientation scoring from the prior straight-chord intervention.

[Screened literature and proposals](../literature/representation/README.md) · [Screening decisions](../literature/representation/screening.json)

**Future protocol** · [Can curvature-adaptive paths recover marked internal gaps beyond contrast alone without increasing false bridges? Compare curvature-constrained paths with equal-budget contrast-only paths, straight directional chords and frozen late averaging on independent acquisitions. Freeze calibration and proposal budgets before evaluation. Measure proposal coverage, longest omission, matched held recall and independently adjudicated false bridges on both grids. Assess native transverse intensity profiles separately from blinded anatomical tracing, retaining abstentions and terminal and whole-chain misses.](../literature/agenda.md#after-five-directional-gaps)

Verify access to aligned clean images, drawings, frozen predictions, physical pixel scales and region assignments. Before scoring, verify that shared candidates reach marked internal misses and permit competing routes on both grids. If absent, defer the ranking test and report proposal failure. Independent acquisitions and blinded anatomical adjudication of proposed connections are required before claiming generalization or unchanged false-bridge frequency.

## Worklog

### Do opposing tips recover more marked membrane than intensity alone?

2026-12-17 · 19:39 UTC · Evidence review · [Full entry](../cycles/journal.md#five-directional-gaps-screening)

All five exclusion folds have bounded marked omissions in training and evaluation on both grids.

### Assess Do opposing tips recover more marked membrane than intensity alone?

2026-12-17 · 19:39 UTC · Investigator · [Full entry](../cycles/journal.md#five-directional-gaps-assignment)

Admit the controlled exploratory comparison. Endpoint direction adds a distinct test beyond depth mixing and native contrast. Late averaging reached 52.30% overlap Dice, gaining 3.497 percentage points over the middle head while increasing mean longest omission by 71.34 nm. T28 lost 396.44 nm on the original grid and 174.80 nm on overlap. T32 and T40 also lost extent on both grids. The audit resolved assignment provenance and confirmed registered inputs, training separation and bounded misses throughout, including 50/47 held T28 spans. Frozen late averaging and equal-budget intensity-only correction adequately control the comparison. Preserve the shared training-only increment, calibration and prediction lock.

### Opposing endpoints and native contrast

2026-12-17 · 19:39 UTC · Registration · [Full entry](../cycles/journal.md#five-directional-gaps-registration)

Opposing aligned tips will preferentially recover marked internal gaps beyond intensity alone, strictly shortening mean regional, T28 and every leave-one-region-out mean longest omission against both controls on both grids, while preserving overlap Dice and matched-training-recall held recall.

### Do opposing tips recover more marked membrane than intensity alone?

2026-12-17 · 20:21 UTC · Measured result · [Full entry](../cycles/journal.md#five-directional-gaps-result)

Original vs intensity · Dice +0.00202 pp, matched held recall +0.00237 pp, omission +0.00000 nm, T28 +0.00000 nm (+0.0040% relative Dice).

### Do opposing tips recover more marked membrane than intensity alone?

2026-12-17 · 20:22 UTC · Interpretation · [Full entry](../cycles/journal.md#five-directional-gaps-interpretation)

Close the directional recovery claim under the signed decision. On the original grid, directional correction changed Dice by +0.00000728 against late averaging and +0.00002019 against intensity alone. Corresponding held recall differences at matched training recall were −0.00000430 and +0.00002368. On the overlapping grid, Dice differences were +0.00000471 and 0, with matched held recall differences of +0.00000052 and −0.00000667. Mean longest omission, every regional omission and every leave-one-region-out mean changed by 0 nm against both controls on both grids. Route preference and faint-site differences were zero throughout.

### Opposing endpoints and native contrast · propose

2026-12-17 · 20:23 UTC · Literature review · [Full entry](../cycles/journal.md#five-directional-gaps-followup)

The prior directional claim remains closed. Every regional longest omission was unchanged on both grids. The only two newly covered chain sites against late averaging had no advantage against intensity alone. Focal abstention despite numerous bounded misses also implicates proposal coverage. The strongest alternative is that contrast and thresholding explain apparent recovery, consistent with the bundled gap-closing method in 25143802. Curved extraction (26956730), orientation correlation (17116405) and anisotropic voting (24625523) motivate testing whether orientation along a path adds information once curved routes are equally available to both arms. Ridge modeling (23085430) motivates a competitive local contrast score.

### Eligible for a feasibility check · Do opposing tips recover more marked membrane than intensity alone?

2026-12-17 · 20:23 UTC · Source decision · [Full entry](../cycles/journal.md#five-directional-gaps-inputs)

The curved paths are candidate model outputs constrained by observed prediction endpoints. They do not insert anatomy or fabricate image examples. Ranking uses acquired image information and derived orientation scores, with shuffled fields as an allowed control. The test depends on candidate coverage of annotated misses. Independent acquisitions and blinded adjudication are required only for subsequent biological claims.

### Can equally sized bends reach different marked misses?

2026-12-17 · 20:43 UTC · Evidence review · [Full entry](../cycles/journal.md#curved-route-opportunity-screening)

Straight correction failed 32 conditions.

### Assess Can equally sized bends reach different marked misses?

2026-12-17 · 20:43 UTC · Investigator · [Full entry](../cycles/journal.md#curved-route-opportunity-assignment)

Admit the controlled geometry census only. The earlier directional method changed longest omission by 0 nm against intensity in all five regions on both grids. It gained zero original and two overlap chain sites against late averaging, with no advantage over intensity. Both T28 comparisons abstained. Original T28 training recall failed for both methods, and region means, T28, leave-one-region-out and some matched-recall criteria failed. These results motivate testing whether equal-cost curved choices can reach different misses. The released T28 replay found 87 original and 75 overlap matched contests, with 86 and 111 differential sites respectively. Mirrored alternatives control endpoints, digital length and added area. The full census remains necessary.

### Count competing routes through missed marks

2026-12-17 · 20:43 UTC · Registration · [Full entry](../cycles/journal.md#curved-route-opportunity-registration)

Across the nine frozen fields, at least one distinct marked internal missed site on each grid will be reached by exactly one member of a matched pair. Seal all 18 geometry records before opening drawings. Retain zero opportunities, exclusions, abstentions and regional concentration.

### Can equally sized bends reach different marked misses?

2026-12-17 · 21:09 UTC · Measured result · [Full entry](../cycles/journal.md#curved-route-opportunity-result)

Original · 1,658 competing pairs reached 62 of 293 bounded spans. 955 marked pixels could distinguish the two routes across 5 regions.

### Can equally sized bends reach different marked misses?

2026-12-17 · 21:10 UTC · Interpretation · [Full entry](../cycles/journal.md#curved-route-opportunity-interpretation)

The geometry census passed the signed opportunity criterion on both grids. Among 1,658 original and 1,603 overlap contests, matched bends differentially reached 955/9,998 (0.0955) and 1,214/9,580 (0.1267) internal missed sites, respectively. They distinguished 62/293 (0.2116) and 77/283 (0.2721) bounded spans. Opportunities occurred in eight of nine original fields and all nine overlap fields, spanning all five regions on both grids. The decision permits separate review of scoring feasibility only.

### Count competing routes through missed marks · propose

2026-12-17 · 21:10 UTC · Literature review · [Full entry](../cycles/journal.md#curved-route-opportunity-followup)

Test whether coherent native tangent alignment across a bend improves held-out route preference beyond transverse intensity contrast. Directional grouping is plausible (21421432, 2111.11322v1), and orientation can be perturbed independently of position (29026194). Grouping may improve without comparable pixelwise gains (27168599). Existing clean images and incomplete drawings support a distinct retrospective scoring experiment on the frozen contests. The census established opportunities only.

### Does the complete two-head training comparison fit its allowance?

2026-12-17 · 21:18 UTC · Evidence review · [Full entry](../cycles/journal.md#spatial-head-cost-screening)

Original · Mean vs block 6 · Dice +2.578 pp · Longest omissions +165.05 nm.

### Assess Does the complete two-head training comparison fit its allowance?

2026-12-17 · 21:18 UTC · Investigator · [Full entry](../cycles/journal.md#spatial-head-cost-assignment)

Admit the training-only cost comparison on T24, the largest training fold after tie-breaking. Authorize two paired fits and twelve calibration jobs, with no evaluation scoring. The frozen mean shows repeated gains over both constituents. Against block 6, original and overlap Dice rose 2.578 and 3.497 percentage points while mean longest omission increased 165.052 and 71.335 nm. T01 and T28 lost recall on both grids. Directional correction shortened no regional omission. These failures motivate testing whether adjacent depth responses add information beyond center-only recalibration and fixed smoothing. The nine calibrated fields, five exclusions, matched-capacity rival, frozen mean, fixed stencil, both Gaussians and archived W+E provide adequate exploratory controls. The six-plane sealing and assessment witness is complete.

### Training cost for two five-parameter readouts

2026-12-17 · 21:18 UTC · Registration · [Full entry](../cycles/journal.md#spatial-head-cost-registration)

The sole learned spatial candidate will exceed every control in equal-region overlap Dice. Against the frozen mean it will improve at least three regions and every one-region deletion, improve original and matched-training-recall overlap Dice, shorten overlap mean longest omission and preserve aggregate overlap precision and recall.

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

### Do adjacent responses at two depths recover drawn membrane beyond pointwise mixing?

2026-12-17 · 22:56 UTC · Interpretation · [Full entry](../cycles/journal.md#five-spatial-head-interpretation)

Do not advance the spatial readout. The signed forecast failed seven criteria. Equal-region Dice was 0.507187 original and 0.521574 overlap. Candidate-minus-control Dice deltas (original, overlap) were frozen mean (+0.000246, −0.001464), equal-capacity pointwise (+0.000617, −0.001095), uniform (+0.019572, +0.026348), Gaussian 50 nm (+0.039544, +0.051945), Gaussian 100 nm (+0.103956, +0.113720) and archive (+0.096782, +0.085718). Corresponding overlap longest-omission deltas were +64.63, +36.40, −118.14, −259.97, −418.89 and −294.82 nm. Against the frozen mean, overlap precision fell 0.001712 and recall rose 0.001253. Only one of five regions gained Dice. Every single-region deletion retained a deficit. Original Dice and overlap recall passed their criteria.

### Spatial readout on frozen native logits · defer

2026-12-17 · 22:57 UTC · Literature review · [Full entry](../cycles/journal.md#five-spatial-head-followup)

The defensible hypothesis is that native ridge orientation selectively validates proposed membrane continuations beyond information already encoded in contextual responses. Orientation correlation and differential ridge models motivate this distinction. The strongest external counterevidence is reported improvement from probability maps alone (1506.05849v1). Locally, the previous spatial model lost overlap Dice against matched pointwise mixing even at training-matched recall, with longer omissions against the mean. Its advantage over fixed smoothing therefore fails to establish useful learned spatial integration.

## Related questions

- [Can one head use two depths without losing T40?](five-split-depth.md)
- [Do the same two frozen heads produce measurable internal omissions in both training and held fields?](late-gap-inventory.md)
- [Can equally sized bends reach different marked misses?](curved-route-opportunity.md)
- [Does the complete two-head training comparison fit its allowance?](spatial-head-cost.md)
- [Do adjacent responses at two depths recover drawn membrane beyond pointwise mixing?](five-spatial-head.md)
