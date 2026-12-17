# Local contrast fusion · offset 10000

[Research map](../research-map.md) · Encoder and learned features · [Open in the dashboard](http://127.0.0.1:8765/research?area=representation&thread=fusion-encoder-depth-repeat)

**Discard** · 39.52% Dice, +0.470 pp versus middle (+1.20% relative). Precision -3.634 pp, recall +3.813 pp. 2 of 4 regions improved. Failed the registered mechanism test. Worse on Err.

## What would distinguish the explanations?

Spatial gating improves equal-region Dice over both single blocks and uniform averaging, recovers region 4 recall and field 7 Dice versus block 6, and preserves block 6 route preference. Its Dice advantage persists at matched recall and exceeds shuffled gating.

Compare single blocks 6 and 12, uniform 6+12 averaging, identically gated 6+9, and 6+12 with spatially shuffled gate weights within each field. Match training pixels, normalization, estimator, feature width and evaluation fields. Prespecify a threshold sweep and compare Dice at common recall, including threshold-adjusted block 6. Report equal-region results and individual regions and fields, especially region 4 and field 7.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gate vs final | T28 excluded · training offset 10000 | 37.05% | 39.52% | +2.48 pp | +6.69% | +7.09 pp | +0.72 pp | 3/4 |
| gate vs uniform | T28 excluded · training offset 10000 | 39.51% | 39.52% | +0.017 pp | +0.044% | +0.13 pp | -0.30 pp | 2/4 |
| gate vs shuffled | T28 excluded · training offset 10000 | 39.68% | 39.52% | -0.16 pp | -0.39% | +0.033 pp | +0.061 pp | 2/4 |
| gate vs adjacent | T28 excluded · training offset 10000 | 40.92% | 39.52% | -1.40 pp | -3.41% | -2.07 pp | -0.24 pp | 1/4 |
| gate vs middle | T28 excluded · training offset 10000 | 39.05% | 39.52% | +0.47 pp | +1.20% | -3.63 pp | +3.81 pp | 2/4 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| gate vs final | T28 excluded · training offset 10000 | +7.74 pp | +3.95 pp | +5.68 pp | +22.29 pp |
| gate vs uniform | T28 excluded · training offset 10000 | +0.20 pp | -0.44 pp | -0.63 pp | -4.79 pp |
| gate vs shuffled | T28 excluded · training offset 10000 | +0.092 pp | -0.77 pp | -0.087 pp | -1.67 pp |
| gate vs adjacent | T28 excluded · training offset 10000 | -1.13 pp | -1.39 pp | +4.10 pp | +7.36 pp |
| gate vs middle | T28 excluded · training offset 10000 | -0.98 pp | +1.48 pp | +2.46 pp | +7.92 pp |

[Trial protocol](../experiments/fusion-encoder-depth-repeat/protocol.md) · [Matched inputs](../experiments/fusion-encoder-depth-repeat/registration.json) · [Measurements](../experiments/fusion-encoder-depth-repeat/results.json)

## Observed outcomes

Every field in T40, the region selected by the recurring-loss rule. These fields have equal weight within their region.

| Field | Decision | Dice | Precision | Recall |
| --- | --- | --- | --- | --- |
| T44 | middle | 33.37% | 75.48% | 21.42% |
| T44 | final | 41.68% | 46.29% | 37.91% |
| T44 | uniform | 40.02% | 63.06% | 29.31% |
| T44 | gate | 39.92% | 63.24% | 29.16% |
| T44 | shuffled | 40.77% | 63.09% | 30.12% |
| T44 | adjacent | 45.68% | 67.01% | 34.65% |
| T46 | middle | 21.11% | 47.02% | 13.61% |
| T46 | final | 38.05% | 37.02% | 39.13% |
| T46 | uniform | 30.11% | 51.05% | 21.36% |
| T46 | gate | 29.83% | 50.70% | 21.13% |
| T46 | shuffled | 30.31% | 49.84% | 21.78% |
| T46 | adjacent | 31.00% | 59.19% | 21.00% |

[Source records](../experiments/fusion-encoder-depth-repeat/results.json)

## Next decision

Stop promotion. At least one draw failed to beat every required Dice control. Propose · Freeze the middle-block predictor and apply a directional continuity filter to its score map. Estimate local tangent orientation from the clean image using a structure tensor. Average neighboring scores along the tangent, weighted by orientation agreement, with no smoothing where orientation is unreliable. Fix scale and strength using training fields only. This tests directional propagation independently of depth fusion.

[Screened literature and proposals](../literature/representation/README.md) · [Screening decisions](../literature/representation/screening.json)

**Measured** · [Development proposal · encoder-depth-repeat](../literature/agenda.md#method-encoder-depth-repeat)

40.35% Dice, +0.627 pp versus middle (+1.58% relative). Precision -4.600 pp, recall +3.599 pp. 2 of 4 regions improved. Failed the registered mechanism test. Worse on F, P, Q10, Err. 39.52% Dice, +0.470 pp versus middle (+1.20% relative). Precision -3.634 pp, recall +3.813 pp. 2 of 4 regions improved. Failed the registered mechanism test. Worse on Err.

**Future protocol** · [After two draws · Would membrane orientation and continuity cues improve profile fidelity at comparable recall? The next experiment should compare geometry-guided weighting with contrast, uniform and shuffled controls, retain adjacent-depth fusion, and measure profile error and field-level reversals alongside Dice. Independent adjudication of additional predictions would distinguish misplaced boundaries from incomplete annotation and determine whether to prioritize spatial selection or annotation coverage.](../literature/agenda.md#method-fusion-encoder-depth)

Existing clean images and incomplete drawings support this restricted localization test if corresponding frozen score maps can be recovered, drawn profiles can be scored consistently and recall curves overlap. Lock the recall target before evaluation. Otherwise defer pending those inputs. Independent blinded adjudication of sampled additional predictions and fresh fields are required before claiming anatomical precision or generalization.

## Worklog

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

### Common comparison · fusion

2026-12-17 · 12:57 UTC · Eligibility · [Full entry](../cycles/journal.md#model-investigations-spatial-encoder-depth-repeat-screen)

No five-region training. At least one required paired contrast was nonpositive.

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

### Does following local tangents improve profile localization?

2026-12-17 · 15:55 UTC · Evidence review · [Full entry](../cycles/journal.md#directional-continuity-screen)

Close the gated 6 + 9 investigation. The final deterministic decision is mask_eligible=false, mechanism=false and eligible=false. Across the two draws, Dice improved over middle by +0.01662 and +0.01867, with only 2/4 regional wins each, and over late by +0.05526 and +0.05006, with 4/4 wins each. The original T40 region gained +0.06458 and +0.11103 over middle. Its target T44 gained +0.08132 and +0.12315 over middle, yet only +0.001405 and −0.001345 over uniform. The target benefit therefore does not establish a gating advantage.

### Assess the directional hypothesis

2026-12-17 · 15:55 UTC · Investigator · [Full entry](../cycles/journal.md#directional-continuity-assignment)

Spend the comparison. The registered test isolates directional propagation on frozen block 6 and addresses the signed localization question. Perpendicular, confidence-preserving shuffled, isotropic and contrast-only controls share support, confidence, mixing weight and border handling. Both frozen references remain. Verified sources support the required measurements. Each draw and held region uses only its original training fields for calibration and selection among four settings. All eight selections freeze before validation prediction. The prespecified 50% marked recall diagnostic directly addresses the realized recall mismatch that weakened the fusion evidence. Exact or interpolated endpoint measurements preserve ties and prohibit extrapolation. Frozen-cutoff results remain separate.

### Lock both draws and every control

2026-12-17 · 15:56 UTC · Registration · [Full entry](../cycles/journal.md#directional-continuity-registered)

Match marked recall at 50%. Compare the aligned filter with four matched controls and both original references. Use the frozen training cutoffs for a second reading.

### Does following local tangents improve profile localization?

2026-12-17 · 16:04 UTC · Measured result · [Full entry](../cycles/journal.md#directional-continuity-measured)

Draw 1 had higher or equal profile error against shuffled (+0.3035), higher error than block 6 on T46. Draw 2 had higher or equal profile error against shuffled (+0.1248). The filter stays out of the five-region comparison.

### Reconcile placement and coverage

2026-12-17 · 16:04 UTC · Interpretation · [Full entry](../cycles/journal.md#directional-continuity-interpretation)

Reject promotion. Both draws pass matched Dice and five of six profile comparisons, but fail shuffled. The prediction is unmet, consistency fails and eligibility is false. Nothing is unresolved. Against middle, matched error improves by 0.185 and 0.180 grey levels, below 0.5, with Dice gains of 0.0071 and 0.0052. Frozen-threshold error improves by 0.278 and 0.196, with Dice gains of 0.0043 and 0.0033. Matched error improves in six of eight fields on each draw. Deployed error improves in seven and six respectively.

### Screen the next localization question

2026-12-17 · 16:05 UTC · Valency review · [Full entry](../cycles/journal.md#directional-continuity-research)

Propose a controlled mechanism test. The hypothesis is that slowly varying local intensity offsets explain a measurable component of persistent shared-site error independently of boundary displacement. Profile modeling and localization uncertainty motivate this decomposition (21616152, 23085430, 15458626). An alternative boundary definition provides a competing explanation (25863868). The strongest counterevidence is that shuffled consistently beats aligned on error despite inferior Dice. T39 also worsens at jointly reached sites on both draws by 0.391 and 0.678 grey levels. These observations undermine a coverage-only explanation and leave displacement, profile distortion and annotation error plausible. They do not establish background bias.

### Defer the perturbation proposal

2026-12-17 · 16:08 UTC · Scope decision · [Full entry](../cycles/journal.md#directional-continuity-scope)

The proposed gradient and displacement test requires manufactured perturbations. The project uses acquired images and observed measurements. No perturbed images, masks or scores were created.

## Related questions

- [Second draw · Which transformer block follows the drawing?](encoder-depth-repeat.md)
- [Which transformer block follows the drawing?](encoder-depth.md)
- [Local contrast fusion · offset 0](fusion-encoder-depth.md)
- [Does spatial weighting improve block 6 and 9 fusion? · offset 0](controls-fusion-encoder-depth.md)
- [Does spatial weighting improve block 6 and 9 fusion? · offset 10000](controls-fusion-encoder-depth-repeat.md)
- [Does following local tangents improve profile localization?](directional-continuity.md)
