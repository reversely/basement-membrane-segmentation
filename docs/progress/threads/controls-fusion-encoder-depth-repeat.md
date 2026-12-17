# Does spatial weighting improve block 6 and 9 fusion? · offset 10000

[Research map](../research-map.md) · Encoder and learned features · [Open in the dashboard](http://127.0.0.1:8765/research?area=representation&thread=controls-fusion-encoder-depth-repeat)

**Discard** · 40.92% Dice. +1.867 pp over block 6. Native mask comparisons failed. Matched uniform comparison failed.

## What would distinguish the explanations?

Aligned 6 + 9 will strictly outperform both fusion controls on native Dice and uniform averaging at matched training recall on both draws, while preserving membrane profile fidelity.

Keep the frozen original-grid features, native channels, 384 aligned features, linear head, coordinates, four folds and two draws. Exclude T28. Compare equal averaging and registered within-field seeded permutation of the original gate, preserving its weight distribution. Reuse existing fits and predictions. Fit only the sixteen control models. Use training-only cutoffs and the original block 6 recall target. Seal held-out predictions before scoring. Average fields within regions and weight regions equally. Inspect field-level profile error, route preference, review hits, faint reach, seams, interiors and validation precision–recall curves.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| adjacent vs late | T28 excluded · offset 10000 | 35.91% | 40.92% | +5.01 pp | +13.94% | +5.32 pp | +2.59 pp | 4/4 |
| adjacent vs shuffled | T28 excluded · offset 10000 | 40.83% | 40.92% | +0.092 pp | +0.23% | -0.20 pp | +0.27 pp | 2/4 |
| adjacent vs uniform | T28 excluded · offset 10000 | 40.96% | 40.92% | -0.035 pp | -0.086% | +0.052 pp | -0.13 pp | 2/4 |
| adjacent vs middle | T28 excluded · offset 10000 | 39.05% | 40.92% | +1.87 pp | +4.78% | -1.56 pp | +4.05 pp | 2/4 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| adjacent vs late | T28 excluded · offset 10000 | +4.73 pp | +2.92 pp | +2.34 pp | -1.11 pp |
| adjacent vs shuffled | T28 excluded · offset 10000 | -0.013 pp | +0.074 pp | -0.38 pp | +4.17 pp |
| adjacent vs uniform | T28 excluded · offset 10000 | +0.034 pp | +0.022 pp | +0.00 pp | -0.069 pp |
| adjacent vs middle | T28 excluded · offset 10000 | +0.15 pp | +2.86 pp | -1.64 pp | +0.56 pp |

[Trial protocol](../experiments/controls-fusion-encoder-depth-repeat/protocol.md) · [Matched inputs](../experiments/controls-fusion-encoder-depth-repeat/registration.json) · [Measurements](../experiments/controls-fusion-encoder-depth-repeat/results.json)

## Next decision

Five-region promotion closed. None. Close this gating claim under the unchanged registered decision.

[Screened literature and proposals](../literature/representation/README.md) · [Screening decisions](../literature/representation/screening.json)

## Worklog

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

- [Does spatial weighting improve block 6 and 9 fusion? · offset 0](controls-fusion-encoder-depth.md)
- [Local contrast fusion · offset 0](fusion-encoder-depth.md)
- [Local contrast fusion · offset 10000](fusion-encoder-depth-repeat.md)
- [Which transformer block follows the drawing?](encoder-depth.md)
- [Second draw · Which transformer block follows the drawing?](encoder-depth-repeat.md)
- [Does following local tangents improve profile localization?](directional-continuity.md)
