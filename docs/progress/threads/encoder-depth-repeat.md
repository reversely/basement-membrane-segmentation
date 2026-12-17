# Second draw · Which transformer block follows the drawing?

[Research map](../research-map.md) · Encoder and learned features · [Open in the dashboard](http://127.0.0.1:8765/research?area=representation&thread=encoder-depth-repeat)

**Supported** · Middle changed Dice by +2.008 pp against the parent (+5.42% relative) and +3.139 pp against late. Route preference changed by +3.222 pp against the parent and +3.985 pp against late.

## What would distinguish the explanations?

Block 6 again exceeds both block 9 and block 12 on equal-region Dice and marked-route preference. The small route advantage over block 12 is the most vulnerable prediction.

Retain original W+E block 12 and equally wide block 9. Apply identical final normalization, native channels, linear head and estimator recipe across all arms.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Late vs parent | T28 excluded · Original grid · Draw 2 | 37.05% | 35.91% | -1.13 pp | -3.05% | +3.84 pp | -1.64 pp | 3/4 |
| Middle vs late | T28 excluded · Original grid · Draw 2 | 35.91% | 39.05% | +3.14 pp | +8.74% | +6.89 pp | -1.46 pp | 3/4 |
| Middle vs parent | T28 excluded · Original grid · Draw 2 | 37.05% | 39.05% | +2.01 pp | +5.42% | +10.73 pp | -3.10 pp | 3/4 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| Middle vs late | T28 excluded · Original grid · Draw 2 | +4.57 pp | +0.058 pp | +3.99 pp | -1.67 pp |
| Middle vs parent | T28 excluded · Original grid · Draw 2 | +8.72 pp | +2.48 pp | +3.22 pp | +14.37 pp |

[Trial protocol](../experiments/encoder-depth-repeat/protocol.md) · [Matched inputs](../experiments/encoder-depth-repeat/registration.json) · [Measurements](../experiments/encoder-depth-repeat/results.json)

## Next decision

Test a fixed equal-weight average of separately normalized, spatially aligned frozen block 6 and block 12 features before the unchanged linear head. Preserve native feature width, estimator recipe, training pixels and evaluation fields. Compare equal-region Dice, route preference and recall, retaining regional and field results. Evaluate a prespecified threshold sweep to distinguish complementary features from operating-point changes.

[Screened literature and proposals](../literature/representation/README.md) · [Screening decisions](../literature/representation/screening.json)

**Measured** · [Development proposal · encoder-depth-repeat](../literature/agenda.md#method-encoder-depth-repeat)

40.35% Dice, +0.627 pp versus middle (+1.58% relative). Precision -4.600 pp, recall +3.599 pp. 2 of 4 regions improved. Failed the registered mechanism test. Worse on F, P, Q10, Err. 39.52% Dice, +0.470 pp versus middle (+1.20% relative). Precision -3.634 pp, recall +3.813 pp. 2 of 4 regions improved. Failed the registered mechanism test. Worse on Err.

## Worklog

### Replicate · Which transformer block follows the drawing?

2026-12-17 · 05:24 UTC · Investigator · [Full entry](../cycles/journal.md#model-investigations-decision-encoder-depth)

Block 6 merits one independent training-pixel draw before combining interventions. Equal-region Dice reached 39.73%, gaining 2.446 percentage points over block 12 and 3.865 over block 9. Route preference improved by 0.257 and 1.925 points respectively, meeting the joint prediction. Dice improved against both comparators in three of four regions and four of eight fields. Recovery improved by 7.737 and 4.265 points, faint reach by 4.500 and 1.427 points, and Q10 by 0.158 and 0.206 hits. These gains justify replication despite the fragile route advantage over block 12. Frozen encoder depth is distinct from the previously tested weighting and head changes.

### Result · Second draw · Which transformer block follows the drawing?

2026-12-17 · 06:16 UTC · Measured result · [Full entry](../cycles/journal.md#model-investigations-result-encoder-depth-repeat)

Middle changed Dice by +2.008 pp against the parent (+5.42% relative) and +3.139 pp against late. Route preference changed by +3.222 pp against the parent and +3.985 pp against late.

### Research · Second draw · Which transformer block follows the drawing?

2026-12-17 · 06:16 UTC · Investigator · [Full entry](../cycles/journal.md#model-investigations-decision-encoder-depth-repeat)

Block 6 replicated the joint prediction on a new training-pixel draw from the same images. Equal-region Dice reached 39.054%, gaining 2.008 percentage points over block 12 and 3.139 over block 9. Route preference rose 3.222 and 3.985 points respectively. Recovery improved by 8.719 and 4.575 points. Dice beat both controls in three of four regions and five of eight fields. The strongest remaining question is whether complementary information across depths can recover lost membrane while retaining these gains. Commission a focused Valency review of capacity-matched multilevel feature fusion.

### Research · Second draw · Which transformer block follows the drawing?

2026-12-17 · 06:17 UTC · Valency review · [Full entry](../cycles/journal.md#model-investigations-review-encoder-depth-repeat)

SAFViT reports that spatially selective fusion improves nucleus segmentation, with gains concentrated in a minority class. The EM study supports frozen-backbone segmentation within individual domains while exposing substantial domain mismatch. Together these motivate testing whether selective fusion can recover locally missed membrane without sacrificing block 6's broader advantage.

### Two training draws · encoder-depth-repeat

2026-12-17 · 07:31 UTC · Eligibility · [Full entry](../cycles/journal.md#model-investigations-paired-encoder-depth-repeat-screen)

Both draws improved mean Dice and reproduced the same regional loss.

### Proposal fit · execute · encoder-depth-repeat

2026-12-17 · 07:31 UTC · Investigator · [Full entry](../cycles/journal.md#model-investigations-paired-encoder-depth-repeat-assigned)

Both unrounded releases satisfy admission. Block 6 improves equal-region Dice over block 12 by 2.4464 and 2.0080 percentage points and over block 9 by 3.8648 and 3.1390 points. T40 alone loses both Dice and recall against block 12 twice, with recall deficits of 17.2223 and 21.0021 points. T44 loses Dice against block 9 by 1.9279 and 7.4176 points. T40 and T44 correspond to blinded region 4 and image 7. Report T46 alongside T44. The frozen contrast-percentile gate, separate normalization, native-width fusion, unchanged linear estimator, matched pixels and six arms implement the proposal. Existing drawings and frozen representations suffice for 32 new fits across four folds and two draws, excluding T28. The screened studies motivate this experiment without establishing lung TEM complementarity.

### Local contrast fusion · both draws

2026-12-17 · 07:31 UTC · Controlled comparison · [Full entry](../cycles/journal.md#model-investigations-paired-encoder-depth-repeat-registered)

Test a parameter-free spatial gate distinct from uniform averaging. Separately normalize and align frozen blocks 6 and 12. Compute each block's local feature contrast as the Euclidean distance between its feature vector and the mean of its eight neighboring vectors. Convert contrasts to percentiles using training-pixel distributions. Weight block 12 by its percentile divided by the sum of both percentiles, using equal weights when both vanish. Fuse at native width and train the unchanged linear head. Freeze the rule before evaluation.

### Local contrast fusion · offset 10000

2026-12-17 · 12:56 UTC · Measured result · [Full entry](../cycles/journal.md#model-investigations-paired-encoder-depth-repeat-result-fusion-encoder-depth-repeat)

39.52% Dice, +0.470 pp versus middle (+1.20% relative). Precision -3.634 pp, recall +3.813 pp. 2 of 4 regions improved. Failed the registered mechanism test. Worse on Err.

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

- [Which transformer block follows the drawing?](encoder-depth.md)
- [Controlled combinations](interactions.md)
- [Local contrast fusion · offset 0](fusion-encoder-depth.md)
- [Local contrast fusion · offset 10000](fusion-encoder-depth-repeat.md)
- [Does spatial weighting improve block 6 and 9 fusion? · offset 0](controls-fusion-encoder-depth.md)
- [Does spatial weighting improve block 6 and 9 fusion? · offset 10000](controls-fusion-encoder-depth-repeat.md)
