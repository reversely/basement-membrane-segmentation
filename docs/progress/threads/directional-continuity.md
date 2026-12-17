# Does following local tangents improve profile localization?

[Research map](../research-map.md) · Encoder and learned features · [Open in the dashboard](http://127.0.0.1:8765/research?area=representation&thread=directional-continuity)

**Discard** · Draw 1 had higher or equal profile error against shuffled (+0.3035), higher error than block 6 on T46. Draw 2 had higher or equal profile error against shuffled (+0.1248). The filter stays out of the five-region comparison.

## What would distinguish the explanations?

Correctly aligned propagation will lower existing profile error on drawn profiles at equal marked-region recall across both draws, without sacrificing Dice against the frozen middle block.

Compare identical processing with perpendicular tangents, spatially shuffled orientations preserving confidence, isotropic averaging and contrast-only weighting. Match neighborhood extent and total weight. Retain frozen middle-block and adjacent-depth references. Compare threshold curves at a common prespecified recall within shared support using interpolation. Report Dice, profile error and paired field differences separately, including T44 and T46.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Aligned vs adjacent | Draw 1 · Equal recall | 43.37% | 43.51% | +0.14 pp | +0.32% | +1.11 pp | +0.00 pp | 2/4 |
| Aligned vs perpendicular | Draw 1 · Equal recall | 38.25% | 43.51% | +5.26 pp | +13.75% | +8.60 pp | +0.00 pp | 4/4 |
| Aligned vs shuffled | Draw 1 · Equal recall | 41.60% | 43.51% | +1.91 pp | +4.59% | +3.50 pp | +0.00 pp | 4/4 |
| Aligned vs isotropic | Draw 1 · Equal recall | 40.69% | 43.51% | +2.82 pp | +6.93% | +4.78 pp | +0.00 pp | 4/4 |
| Aligned vs contrast | Draw 1 · Equal recall | 40.73% | 43.51% | +2.79 pp | +6.84% | +4.74 pp | +0.00 pp | 4/4 |
| Aligned vs middle | Draw 1 · Equal recall | 42.80% | 43.51% | +0.71 pp | +1.66% | +1.29 pp | +0.00 pp | 4/4 |
| Aligned vs adjacent | Draw 1 · Frozen cutoff | 41.39% | 40.15% | -1.23 pp | -2.98% | +3.41 pp | -3.45 pp | 2/4 |
| Aligned vs perpendicular | Draw 1 · Frozen cutoff | 34.16% | 40.15% | +5.99 pp | +17.54% | +2.90 pp | +8.31 pp | 4/4 |
| Aligned vs shuffled | Draw 1 · Frozen cutoff | 37.55% | 40.15% | +2.61 pp | +6.94% | +1.34 pp | +3.52 pp | 4/4 |
| Aligned vs isotropic | Draw 1 · Frozen cutoff | 35.84% | 40.15% | +4.32 pp | +12.05% | +2.14 pp | +5.52 pp | 4/4 |
| Aligned vs contrast | Draw 1 · Frozen cutoff | 35.63% | 40.15% | +4.52 pp | +12.69% | +2.02 pp | +6.03 pp | 4/4 |
| Aligned vs middle | Draw 1 · Frozen cutoff | 39.73% | 40.15% | +0.43 pp | +1.07% | +1.52 pp | +0.038 pp | 3/4 |
| Aligned vs adjacent | Draw 2 · Equal recall | 43.64% | 43.75% | +0.11 pp | +0.25% | +1.33 pp | +0.00 pp | 2/4 |
| Aligned vs perpendicular | Draw 2 · Equal recall | 40.30% | 43.75% | +3.46 pp | +8.57% | +5.74 pp | +0.00 pp | 4/4 |
| Aligned vs shuffled | Draw 2 · Equal recall | 42.74% | 43.75% | +1.01 pp | +2.37% | +1.81 pp | +0.00 pp | 4/4 |
| Aligned vs isotropic | Draw 2 · Equal recall | 42.25% | 43.75% | +1.50 pp | +3.56% | +2.54 pp | +0.00 pp | 4/4 |
| Aligned vs contrast | Draw 2 · Equal recall | 41.93% | 43.75% | +1.82 pp | +4.34% | +3.17 pp | +0.00 pp | 4/4 |
| Aligned vs middle | Draw 2 · Equal recall | 43.23% | 43.75% | +0.52 pp | +1.20% | +0.90 pp | +0.00 pp | 4/4 |
| Aligned vs adjacent | Draw 2 · Frozen cutoff | 40.92% | 39.38% | -1.54 pp | -3.76% | +2.58 pp | -3.94 pp | 2/4 |
| Aligned vs perpendicular | Draw 2 · Frozen cutoff | 35.08% | 39.38% | +4.30 pp | +12.25% | +1.98 pp | +6.86 pp | 4/4 |
| Aligned vs shuffled | Draw 2 · Frozen cutoff | 37.92% | 39.38% | +1.46 pp | +3.86% | +0.59 pp | +2.46 pp | 4/4 |
| Aligned vs isotropic | Draw 2 · Frozen cutoff | 37.03% | 39.38% | +2.35 pp | +6.35% | +0.84 pp | +3.97 pp | 4/4 |
| Aligned vs contrast | Draw 2 · Frozen cutoff | 36.68% | 39.38% | +2.71 pp | +7.38% | +0.81 pp | +4.61 pp | 4/4 |
| Aligned vs middle | Draw 2 · Frozen cutoff | 39.05% | 39.38% | +0.33 pp | +0.84% | +1.01 pp | +0.11 pp | 3/4 |

[Trial protocol](../experiments/directional-continuity/protocol.md) · [Matched inputs](../experiments/directional-continuity/registration.json) · [Measurements](../experiments/directional-continuity/results.json)

## Observed outcomes

Aligned minus comparator. Lower contrast error is better. Equal recall uses the drawing. Only the frozen cutoff can be applied to clean fields.

| Draw | Threshold | Comparator | Error Δ | Reach Δ | T44 error Δ | T46 error Δ |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Equal recall | adjacent | -0.8033 | +2.133 pp | -0.5257 | -2.2079 |
| 1 | Equal recall | perpendicular | -1.2114 | -0.003 pp | -4.3578 | -2.5336 |
| 1 | Equal recall | shuffled | +0.3035 | -1.592 pp | -0.0088 | +1.3772 |
| 1 | Equal recall | isotropic | -0.6751 | +2.105 pp | -2.2793 | -1.8602 |
| 1 | Equal recall | contrast | -0.4169 | +1.830 pp | -1.9740 | -0.5572 |
| 1 | Equal recall | middle | -0.1852 | +0.150 pp | -0.1256 | +0.2629 |
| 1 | Frozen cutoff | adjacent | -0.7361 | -1.483 pp | -0.5598 | -2.7428 |
| 1 | Frozen cutoff | perpendicular | -0.5039 | +8.426 pp | -1.1278 | -1.9517 |
| 1 | Frozen cutoff | shuffled | +0.1787 | +1.436 pp | +0.5368 | -0.4117 |
| 1 | Frozen cutoff | isotropic | -0.4776 | +6.965 pp | -0.6223 | -1.9517 |
| 1 | Frozen cutoff | contrast | -0.5065 | +6.988 pp | -1.0037 | -1.9517 |
| 1 | Frozen cutoff | middle | -0.2782 | -0.146 pp | -0.4909 | -0.4169 |
| 2 | Equal recall | adjacent | -0.6032 | +0.463 pp | +0.0981 | -1.3768 |
| 2 | Equal recall | perpendicular | -0.7115 | +0.317 pp | -0.7501 | -1.4540 |
| 2 | Equal recall | shuffled | +0.1248 | -1.096 pp | +0.1056 | +0.5103 |
| 2 | Equal recall | isotropic | -0.0014 | +1.282 pp | +0.5076 | -0.1690 |
| 2 | Equal recall | contrast | -0.0422 | +0.345 pp | +0.2822 | -0.2183 |
| 2 | Equal recall | middle | -0.1802 | -0.477 pp | -0.3983 | -0.1189 |
| 2 | Frozen cutoff | adjacent | -0.2918 | -3.502 pp | -0.4801 | -0.2438 |
| 2 | Frozen cutoff | perpendicular | -0.2644 | +5.792 pp | -0.1923 | -0.1059 |
| 2 | Frozen cutoff | shuffled | +0.0916 | +0.904 pp | +0.4460 | -0.1059 |
| 2 | Frozen cutoff | isotropic | +0.0519 | +4.425 pp | +0.3908 | -0.0639 |
| 2 | Frozen cutoff | contrast | +0.0021 | +4.206 pp | +0.2296 | +0.0219 |
| 2 | Frozen cutoff | middle | -0.1960 | -1.165 pp | -0.4080 | -0.1768 |

[Source records](../../../artifacts/reports/directional-continuity/results.json)

## Next decision

The proposed gradient and displacement test requires manufactured perturbations. The project uses acquired images and observed measurements. No perturbed images, masks or scores were created.

[Screened literature and proposals](../literature/representation/README.md) · [Screening decisions](../literature/representation/screening.json)

## Worklog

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

### Can two flanks predict the native edges between them?

2026-12-17 · 18:18 UTC · Evidence review · [Full entry](../cycles/journal.md#native-flank-boundaries-screening)

fusion-encoder-depth · at matched recall, direction versus shuffle changed Dice by +1.909 pp and contrast error by +0.304 grey levels.

### Assess Can two flanks predict the native edges between them?

2026-12-17 · 18:19 UTC · Investigator · [Full entry](../cycles/journal.md#native-flank-boundaries-assignment)

The controlled protocol asks a distinct question about predicting reserved native profiles with recognition fixed. Both draws gained Dice against shuffling (+1.909 and +1.013 percentage points) while field contrast error rose (+0.304 and +0.125 grey levels). Shared-site errors also rose. Against frozen block 6, both aggregate measures improved, although T39 lost contrast fidelity twice. At T38-1, gradients reduced mismatch from 63.56% to 41.92% while retaining only 39 of 74 marks, down from 74. Guidance retained 50 at 46.03% mismatch. This was the sole unguided change among 36 assessed windows. These losses justify testing placement independently of overlap. The 52 locked windows and reproduced archived decisions on all 104 flanks support the comparison. Flat selection isolates the slope effect, archived gradients provide the existing comparator, and the line-only fit tests whether a band adds predictive value. All band arms share the affine readout.

### Flank-only native profile prediction

2026-12-17 · 18:19 UTC · Registration · [Full entry](../cycles/journal.md#native-flank-boundaries-registration)

The primary sloping-band search will predict lower reserved-row mean absolute intensity error than all three controls and higher joint entry-fall and exit-rise support than both band controls, without fewer supported pairs across all 52 windows.

### Can two flanks predict the native edges between them?

2026-12-17 · 18:21 UTC · Measured result · [Full entry](../cycles/journal.md#native-flank-boundaries-result)

18 of 52 sites support every comparison. No common sites in T17, T25

### Can two flanks predict the native edges between them?

2026-12-17 · 18:23 UTC · Interpretation · [Full entry](../cycles/journal.md#native-flank-boundaries-interpretation)

Unresolved. Only 18 of 52 windows supported a common comparison, and two fields had none. The prespecified region-weighted effects on image error and transition support are therefore unavailable. Across all windows, the sloping band yielded 18 supported pairs (0.346), versus 5 (0.096) for gradients and 16 (0.308) for flat selection. The respective differences were +13 (+0.250) and +2 (+0.038). Availability was 52, 19 and 50, respectively. The line-only control covered all 52 and predicts no transitions. The supported-count condition was met, but efficacy remains unresolved.

### Flank-only native profile prediction · propose

2026-12-17 · 18:24 UTC · Literature review · [Full entry](../cycles/journal.md#native-flank-boundaries-followup)

Test whether a coherent neighbouring dark band captures the apparent edge estimator more often than an equally dark but spatially incoherent distractor. Biological TEM reconstruction uses continuity cues alongside human proofreading and encounters ambiguous locations (18834903). This motivates a controlled susceptibility test. Neither abstract establishes the proposed effect.

## Related questions

- [Local contrast fusion · offset 0](fusion-encoder-depth.md)
- [Local contrast fusion · offset 10000](fusion-encoder-depth-repeat.md)
- [Does spatial weighting improve block 6 and 9 fusion? · offset 0](controls-fusion-encoder-depth.md)
- [Does spatial weighting improve block 6 and 9 fusion? · offset 10000](controls-fusion-encoder-depth-repeat.md)
- [Can two flanks predict the native edges between them?](native-flank-boundaries.md)
