# Does following local tangents improve profile localization?

[Research map](../research-map.md) · Encoder and learned features · [Open in the dashboard](http://127.0.0.1:8765/research?area=representation&thread=directional-continuity)

**Registered** · Spend the comparison. The registered test isolates directional propagation on frozen block 6 and addresses the signed localization question. Perpendicular, confidence-preserving shuffled, isotropic and contrast-only controls share support, confidence, mixing weight and border handling. Both frozen references remain. Verified sources support the required measurements. Each draw and held region uses only its original training fields for calibration and selection among four settings. All eight selections freeze before validation prediction. The prespecified 50% marked recall diagnostic directly addresses the realized recall mismatch that weakened the fusion evidence. Exact or interpolated endpoint measurements preserve ties and prohibit extrapolation. Frozen-cutoff results remain separate.

## What would distinguish the explanations?

Correctly aligned propagation will lower existing profile error on drawn profiles at equal marked-region recall across both draws, without sacrificing Dice against the frozen middle block.

Compare identical processing with perpendicular tangents, spatially shuffled orientations preserving confidence, isotropic averaging and contrast-only weighting. Match neighborhood extent and total weight. Retain frozen middle-block and adjacent-depth references. Compare threshold curves at a common prespecified recall within shared support using interpolation. Report Dice, profile error and paired field differences separately, including T44 and T46.

[Trial protocol](../experiments/directional-continuity/protocol.md) · [Matched inputs](../experiments/directional-continuity/registration.json)

## Next decision

Reject if on either draw the aligned filter fails to achieve strictly lower mean field-level profile error than every control and both references at the common recall, or if its Dice falls below the middle block. Reject a claim of consistent field benefit if either T44 or T46 shows higher profile error than the middle block on either draw.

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

## Related questions

- [Local contrast fusion · offset 0](fusion-encoder-depth.md)
- [Local contrast fusion · offset 10000](fusion-encoder-depth-repeat.md)
- [Does spatial weighting improve block 6 and 9 fusion? · offset 0](controls-fusion-encoder-depth.md)
- [Does spatial weighting improve block 6 and 9 fusion? · offset 10000](controls-fusion-encoder-depth-repeat.md)
