# Which transformer block follows the drawing?

[Research map](../research-map.md) · Encoder and learned features · [Open in the dashboard](http://127.0.0.1:8765/research?area=representation&thread=encoder-depth)

**Supported** · Middle changed Dice by +2.446 pp against the parent (+6.56% relative) and +3.865 pp against late. Route preference changed by +0.257 pp against the parent and +1.925 pp against late.

## What would distinguish the explanations?

Features from block 6 improve Dice and route preference over both later blocks.

Read blocks 6 and 9 from one forward pass. Check block 12 against the existing cache. Keep width, normalization, native features, original grid, samples and classifier fixed.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Late vs parent | T28 excluded · Original grid | 37.28% | 35.86% | -1.42 pp | -3.80% | +3.00 pp | +0.51 pp | 3/4 |
| Middle vs late | T28 excluded · Original grid | 35.86% | 39.73% | +3.86 pp | +10.78% | +6.69 pp | -0.32 pp | 4/4 |
| Middle vs parent | T28 excluded · Original grid | 37.28% | 39.73% | +2.45 pp | +6.56% | +9.69 pp | +0.19 pp | 3/4 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| Middle vs late | T28 excluded · Original grid | +4.27 pp | +1.43 pp | +1.93 pp | +20.56 pp |
| Middle vs parent | T28 excluded · Original grid | +7.74 pp | +4.50 pp | +0.26 pp | +15.76 pp |

[Trial protocol](../experiments/encoder-depth/protocol.md) · [Matched inputs](../experiments/encoder-depth/registration.json) · [Measurements](../experiments/encoder-depth/results.json)

## Next decision

Repeat all three frozen-block arms with one independent training-pixel draw from the same images, sharing the draw across arms. Preserve field evaluation and equal-region aggregation. Report every regional and field reversal alongside precision, recall, recovery, faint reach, displacement, profile error and review hits. Assess the repeat separately before considering combinations.

[Screened literature and proposals](../literature/representation/README.md) · [Screening decisions](../literature/representation/screening.json)

**Measured** · [Compare frozen blocks 6, 9 and 12 with a matched linear head](../literature/agenda.md#encoder-depth)

Middle changed Dice by +2.446 pp against the parent (+6.56% relative) and +3.865 pp against late. Route preference changed by +0.257 pp against the parent and +1.925 pp against late.

## Worklog

### Register three direct tests of the model

2026-12-17 · 00:00 ET · Design · [Full entry](../research-journal.md#2026-12-17--0000-et--register-three-direct-tests-of-the-model)

Three area workers screened Valency records for separate questions. All three comparisons use the same original W+E heads on the original grid, the same training pixels and four validation regions, excluding T28. Each reserves eight new fits. The fixed five-region overlap score would be an unmatched comparator here.

### Result · Which transformer block follows the drawing?

2026-12-17 · 05:24 UTC · Measured result · [Full entry](../cycles/journal.md#model-investigations-result-encoder-depth)

Middle changed Dice by +2.446 pp against the parent (+6.56% relative) and +3.865 pp against late. Route preference changed by +0.257 pp against the parent and +1.925 pp against late.

### Replicate · Which transformer block follows the drawing?

2026-12-17 · 05:24 UTC · Investigator · [Full entry](../cycles/journal.md#model-investigations-decision-encoder-depth)

Block 6 merits one independent training-pixel draw before combining interventions. Equal-region Dice reached 39.73%, gaining 2.446 percentage points over block 12 and 3.865 over block 9. Route preference improved by 0.257 and 1.925 points respectively, meeting the joint prediction. Dice improved against both comparators in three of four regions and four of eight fields. Recovery improved by 7.737 and 4.265 points, faint reach by 4.500 and 1.427 points, and Q10 by 0.158 and 0.206 hits. These gains justify replication despite the fragile route advantage over block 12. Frozen encoder depth is distinct from the previously tested weighting and head changes.

### Test all regions · Which transformer block follows the drawing?

2026-12-17 · 05:25 UTC · Five-region assignment · [Full entry](../cycles/journal.md#model-investigations-assignment-encoder-depth)

Block 6 reached 39.73% equal-region Dice, gaining 2.446 percentage points over block 12 and 3.865 over block 9. The broadest gain is measured precision, up 9.691 and 6.689 points respectively, with little aggregate recall change. Dice beat both comparators in three of four regions and four of eight fields. Route preference improved by only 0.257 points over block 12 and 1.925 over block 9. The mask result warrants the authorized exploratory evaluation. The route explanation remains fragile.

### Identify interactions · joint-t28-0

2026-12-17 · 05:38 UTC · Interaction design · [Full entry](../cycles/journal.md#plan-joint-t28-0)

Skeleton-location weighting and intermediate features are promising complements. Weighting primarily improves recall (+0.00719), while intermediate features primarily improve precision (+0.09691). In the region where intermediate features lose the most recall (−0.17222), weighting independently recovers recall (+0.01218). Their combination could preserve spatial coverage while improving discrimination.

### Result · Five regions · Which transformer block follows the drawing?

2026-12-17 · 06:10 UTC · Measured result · [Full entry](../cycles/journal.md#model-investigations-result-five-encoder-depth)

45.29% Dice across all five studied regions. +1.701 pp against archived overlap (+3.90% relative). Precision +4.159 pp, recall +1.754 pp. Dice increased in 4 of five regions.

### Interpret · Five regions · Which transformer block follows the drawing?

2026-12-17 · 06:11 UTC · Five-region interpretation · [Full entry](../cycles/journal.md#model-investigations-report-five-encoder-depth)

Across five equally weighted regions, overlap-middle improved Dice from 0.43586 to 0.45286 (+0.01701, 4/5 wins). Precision rose 0.04159 and recall 0.01754. Route preference P rose 0.01431 and faint reach F rose 0.03229. Against the linear refit, Dice improved 0.01682. Against matched overlap-late, Dice improved 0.01578 and precision 0.02945, while recall fell 0.00227. P rose only 0.00189 and F fell 0.00483. Omission length decreased in seven of nine fields, but increased in T05 (+58 nm) and T38 (+37 nm).

### Result · Second draw · Which transformer block follows the drawing?

2026-12-17 · 06:16 UTC · Measured result · [Full entry](../cycles/journal.md#model-investigations-result-encoder-depth-repeat)

Middle changed Dice by +2.008 pp against the parent (+5.42% relative) and +3.139 pp against late. Route preference changed by +3.222 pp against the parent and +3.985 pp against late.

### Two training draws · encoder-depth-repeat

2026-12-17 · 07:31 UTC · Eligibility · [Full entry](../cycles/journal.md#model-investigations-paired-encoder-depth-repeat-screen)

Both draws improved mean Dice and reproduced the same regional loss.

### Proposal fit · execute · encoder-depth-repeat

2026-12-17 · 07:31 UTC · Investigator · [Full entry](../cycles/journal.md#model-investigations-paired-encoder-depth-repeat-assigned)

Both unrounded releases satisfy admission. Block 6 improves equal-region Dice over block 12 by 2.4464 and 2.0080 percentage points and over block 9 by 3.8648 and 3.1390 points. T40 alone loses both Dice and recall against block 12 twice, with recall deficits of 17.2223 and 21.0021 points. T44 loses Dice against block 9 by 1.9279 and 7.4176 points. T40 and T44 correspond to blinded region 4 and image 7. Report T46 alongside T44. The frozen contrast-percentile gate, separate normalization, native-width fusion, unchanged linear estimator, matched pixels and six arms implement the proposal. Existing drawings and frozen representations suffice for 32 new fits across four folds and two draws, excluding T28. The screened studies motivate this experiment without establishing lung TEM complementarity.

### Local contrast fusion · both draws

2026-12-17 · 07:31 UTC · Controlled comparison · [Full entry](../cycles/journal.md#model-investigations-paired-encoder-depth-repeat-registered)

Test a parameter-free spatial gate distinct from uniform averaging. Separately normalize and align frozen blocks 6 and 12. Compute each block's local feature contrast as the Euclidean distance between its feature vector and the mean of its eight neighboring vectors. Convert contrasts to percentiles using training-pixel distributions. Weight block 12 by its percentile divided by the sum of both percentiles, using equal weights when both vanish. Fuse at native width and train the unchanged linear head. Freeze the rule before evaluation.

### Local contrast fusion · offset 0

2026-12-17 · 08:00 UTC · Measured result · [Full entry](../cycles/journal.md#model-investigations-paired-encoder-depth-repeat-result-fusion-encoder-depth)

40.35% Dice, +0.627 pp versus middle (+1.58% relative). Precision -4.600 pp, recall +3.599 pp. 2 of 4 regions improved. Failed the registered mechanism test. Worse on F, P, Q10, Err.

### Local contrast fusion · common comparison

2026-12-17 · 12:56 UTC · Decision · [Full entry](../cycles/journal.md#model-investigations-paired-encoder-depth-repeat-decision)

Stop promotion. At least one draw failed to beat every required Dice control.

### Local contrast fusion · interpret both draws

2026-12-17 · 12:57 UTC · Investigator · [Full entry](../cycles/journal.md#model-investigations-paired-encoder-depth-repeat-interpretation)

Do not advance. Gated fusion improved Dice over the middle block by 0.63 and 0.47 percentage points and over the final block by 3.07 and 2.48 points. Neither draw established the required mask gain across all controls. Target-region recall and T44 Dice improved over the middle block twice, but route preference declined on the first draw.

### Local contrast fusion · propose

2026-12-17 · 12:57 UTC · Literature review · [Full entry](../cycles/journal.md#model-investigations-paired-encoder-depth-repeat-followup)

Test whether directional continuity improves localization along drawn membrane profiles at fixed marked-region recall. TEM continuity enhancement and directional context motivate this mechanism (19169423, 22003676). Perceptual and connectivity studies motivate separate structural evaluation (37505461, 30483069). None establishes efficacy in lung TEM.

### Does spatial weighting improve block 6 and 9 fusion?

2026-12-17 · 13:16 UTC · Eligibility · [Full entry](../cycles/journal.md#model-investigations-adjacent-encoder-depth-repeat-screen)

Gated 6 + 9 beat gated 6 + 12 and both single blocks twice. The gains over block 6 persisted at matched training recall. The paired uniform and shuffled controls are missing.

### Does spatial weighting improve block 6 and 9 fusion?

2026-12-17 · 13:16 UTC · Investigator · [Full entry](../cycles/journal.md#model-investigations-adjacent-encoder-depth-repeat-plan)

With blocks 6 and 9 fixed, does spatially aligned gating outperform uniform averaging and spatially shuffled gating on both draws while preserving membrane profile fidelity?

### Does spatial weighting improve block 6 and 9 fusion? · compare

2026-12-17 · 13:17 UTC · Valency review · [Full entry](../cycles/journal.md#model-investigations-adjacent-encoder-depth-repeat-review)

The included abstracts provide indirect methodological support. None establishes an aligned-gating advantage in lung TEM. The observed Dice gains justify testing whether complementary representations alone explain the improvement.

### Does spatial weighting improve block 6 and 9 fusion?

2026-12-17 · 13:17 UTC · Controlled comparison · [Full entry](../cycles/journal.md#model-investigations-adjacent-encoder-depth-repeat-registered)

Aligned 6 + 9 will strictly outperform both fusion controls on native Dice and uniform averaging at matched training recall on both draws, while preserving membrane profile fidelity.

### Does spatial weighting improve block 6 and 9 fusion? · offset 0

2026-12-17 · 13:25 UTC · Measured result · [Full entry](../cycles/journal.md#model-investigations-adjacent-encoder-depth-repeat-result-controls-fusion-encoder-depth)

41.39% Dice. +1.662 pp over block 6. Native mask comparisons passed. Matched uniform comparison passed.

### Does spatial weighting improve block 6 and 9 fusion? · offset 10000

2026-12-17 · 13:28 UTC · Measured result · [Full entry](../cycles/journal.md#model-investigations-adjacent-encoder-depth-repeat-result-controls-fusion-encoder-depth-repeat)

40.92% Dice. +1.867 pp over block 6. Native mask comparisons failed. Matched uniform comparison failed.

### Does spatial weighting improve block 6 and 9 fusion?

2026-12-17 · 13:28 UTC · Paired decision · [Full entry](../cycles/journal.md#model-investigations-adjacent-encoder-depth-repeat-decision)

Five-region promotion closed.

### Does spatial weighting improve block 6 and 9 fusion? · close

2026-12-17 · 13:28 UTC · Investigator · [Full entry](../cycles/journal.md#model-investigations-adjacent-encoder-depth-repeat-report)

Close the gated 6 + 9 investigation. The final deterministic decision is mask_eligible=false, mechanism=false and eligible=false. Across the two draws, Dice improved over middle by +0.01662 and +0.01867, with only 2/4 regional wins each, and over late by +0.05526 and +0.05006, with 4/4 wins each. The original T40 region gained +0.06458 and +0.11103 over middle. Its target T44 gained +0.08132 and +0.12315 over middle, yet only +0.001405 and −0.001345 over uniform. The target benefit therefore does not establish a gating advantage.

## Related questions

- [Frozen features and local context](encoder.md)
- [Wider native support](native.md)
- [Does nonlinear feature mixing help?](nonlinear-head.md)
- [Patch origin and seam errors](grid.md)
- [Second draw · Which transformer block follows the drawing?](encoder-depth-repeat.md)
- [Five regions · Which transformer block follows the drawing?](five-encoder-depth.md)
- [Which changes work together? · T28 excluded](joint-t28-0.md)
- [Local contrast fusion · offset 0](fusion-encoder-depth.md)
- [Local contrast fusion · offset 10000](fusion-encoder-depth-repeat.md)
- [Does spatial weighting improve block 6 and 9 fusion? · offset 0](controls-fusion-encoder-depth.md)
- [Does spatial weighting improve block 6 and 9 fusion? · offset 10000](controls-fusion-encoder-depth-repeat.md)
