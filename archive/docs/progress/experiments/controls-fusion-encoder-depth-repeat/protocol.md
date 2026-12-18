# Does spatial weighting improve block 6 + 9 fusion?

[Control policy](../../cycles/model-investigations/fusion-controls.md) · [Screening](../../cycles/model-investigations/fusion-controls/encoder-depth-repeat/review.json) · [Gated 6 + 9](../fusion-encoder-depth-repeat/results.json) · [Single blocks](../encoder-depth-repeat/results.json)

## Why test this pair?

Gated 6 + 9 beat gated 6 + 12 and both single blocks twice. The gains over block 6 persisted at matched training recall. The paired uniform and shuffled controls are missing.

Both draws show positive native gains over gated 6 + 12, block 6 and block 9, with positive matched gains over block 6. The frozen protocol specifies reusable inputs and directly isolates spatial assignment at fixed depths. The new control outcomes remain unknown. Source verification and paired reservation must precede dispatch. Directional continuity supplies no authorization.

The included abstracts provide indirect methodological support. None establishes an aligned-gating advantage in lung TEM. The observed Dice gains justify testing whether complementary representations alone explain the improvement.

At T32, gated 6 + 9 loses 0.0220 and 0.0413 Dice against gated 6 + 12 despite increased recall. T46 reverses direction between draws. The prior gate also retained structural advantages. Training-recall matching leaves validation recall differences. Reused images and uncertain unmarked anatomy limit generalization.

## Matched comparison

Aligned 6 + 9 will strictly outperform both fusion controls on native Dice and uniform averaging at matched training recall on both draws, while preserving membrane profile fidelity.

Keep the frozen original-grid features, native channels, 384 aligned features, linear head, coordinates, four folds and two draws. Exclude T28. Compare equal averaging and registered within-field seeded permutation of the original gate, preserving its weight distribution. Reuse existing fits and predictions. Fit only the sixteen control models. Use training-only cutoffs and the original block 6 recall target. Seal held-out predictions before scoring. Average fields within regions and weight regions equally. Inspect field-level profile error, route preference, review hits, faint reach, seams, interiors and validation precision–recall curves.

Either draw ties or loses native Dice against either single block, uniform fusion or shuffled fusion, failing mask eligibility. A nonpositive matched Dice gain against uniform on either draw independently fails the mechanism check. Worse membrane profiles undermine the fidelity prediction even if Dice passes. Structural measurements have no additional frozen numerical eligibility threshold. Passing both checks permits only five-region consideration.

Exclude T28. Keep offset 10000 and all training coordinates. Reserve 8 fits in this draw for 6 + 9 uniform and shuffled mixing. Reuse the two single blocks and gated 6 + 9 unchanged. Seal both controls in all folds before scoring any held-out field.

Positive equal-region Dice differences against every native control on both draws establish mask eligibility. The mechanism requires positive Dice against uniform mixing at matched training recall on each draw. Both conditions are required for five-region consideration.
