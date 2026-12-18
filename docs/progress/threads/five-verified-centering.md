# Does median centering transfer with verified training projections?

[Research map](../research-map.md) · Contrast and physical scale · [Open in the dashboard](http://127.0.0.1:8765/research?area=robustness&thread=five-verified-centering)

**Discard** · Overlap vs late · Dice 52.9547% · +0.651 pp (+1.244% relative) · Longest miss +73.48 nm. Failed · better_midrank, every_exclusion, recall, omission.

## What would distinguish the explanations?

Median subtraction, the sole primary, will strictly outperform all three controls on region-balanced overlap Dice. Its gain over late will remain positive on the original grid and after each overlap region omission, without reducing overlap mean precision or recall or increasing mean longest omission.

Compare the original response, adding the median and a tied midrank on the whole field.

## Why this comparison was opened

- Reopened after the missing evidence was checked. Verified 36 training field and fold pairs and 144 map hashes before review.
- Repeated excess on both grids. Area ratios on overlap · T05 1.93×, T38 3.29×.
- Repeated shortfall on both grids. Area ratios on overlap · T28 0.59×, T44 0.64×, T46 0.25×.
- T38 and T28 differ in direction at 5.510 nm per pixel.
- Compare every transformation on the same stored native score. Keep each group out of calibration.

[Evidence and literature](../maps/field-calibration.md) · [Study protocol](../cycles/verified-field-calibration/protocol.md)

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Centered vs archive | Five regions · Original | 41.04% | 51.11% | +10.07 pp | +24.54% | +20.00 pp | -0.52 pp | 5/5 |
| Centered vs midrank | Five regions · Original | 51.63% | 51.11% | -0.52 pp | -1.00% | +7.29 pp | -11.78 pp | 3/5 |
| Centered vs opposite | Five regions · Original | 49.12% | 51.11% | +1.99 pp | +4.04% | +1.55 pp | -5.40 pp | 4/5 |
| Centered vs late | Five regions · Original | 50.69% | 51.11% | +0.42 pp | +0.82% | +0.26 pp | -2.52 pp | 2/5 |
| Centered vs archive | Five regions · Overlap | 43.59% | 52.95% | +9.37 pp | +21.50% | +16.56 pp | +1.24 pp | 5/5 |
| Centered vs midrank | Five regions · Overlap | 53.12% | 52.95% | -0.16 pp | -0.31% | +7.02 pp | -11.11 pp | 3/5 |
| Centered vs opposite | Five regions · Overlap | 50.36% | 52.95% | +2.59 pp | +5.15% | +1.73 pp | -4.42 pp | 4/5 |
| Centered vs late | Five regions · Overlap | 52.30% | 52.95% | +0.65 pp | +1.24% | +0.64 pp | -2.19 pp | 2/5 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| Centered vs archive | Five regions · Original | +17.46 pp | +15.93 pp | +3.01 pp | +1.33 pp |
| Centered vs midrank | Five regions · Original | +0.00 pp | +0.00 pp | -2.57 pp | +0.00 pp |
| Centered vs opposite | Five regions · Original | +0.00 pp | +0.00 pp | +0.00 pp | +0.00 pp |
| Centered vs late | Five regions · Original | +0.00 pp | +0.00 pp | +0.00 pp | +0.00 pp |
| Centered vs archive | Five regions · Overlap | +15.08 pp | +11.47 pp | +5.18 pp | +5.71 pp |
| Centered vs midrank | Five regions · Overlap | +0.00 pp | +0.00 pp | -0.76 pp | +0.00 pp |
| Centered vs opposite | Five regions · Overlap | +0.00 pp | +0.00 pp | +0.00 pp | +0.00 pp |
| Centered vs late | Five regions · Overlap | +0.00 pp | +0.00 pp | +0.00 pp | +0.00 pp |

[Trial protocol](../experiments/five-verified-centering/protocol.md) · [Matched inputs](../experiments/five-verified-centering/registration.json) · [Measurements](../experiments/five-verified-centering/results.json)

[Score-triggered screening and next intervention](../cycles/verified-field-calibration/centering/screening.json)

## Observed outcomes

Area is selected divided by painted pixels. Changes compare centering against unchanged scores. Rounded counts binary decisions affected by float32 conversion.

| Grid | Field | Raw area | Centered area | Dice Δ (pp) | Recovered | Lost | New unmarked | Rounded |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| original | T05 | 2.087 | 1.698 | -0.561 | 0 | 3693 | 0 | 0 |
| original | T11 | 1.235 | 1.122 | -0.180 | 0 | 2015 | 0 | 0 |
| original | T17 | 1.047 | 0.724 | -4.563 | 0 | 5272 | 0 | 0 |
| original | T26 | 0.977 | 1.058 | -0.107 | 3581 | 0 | 7529 | 0 |
| original | T28 | 0.559 | 0.580 | +0.806 | 2092 | 0 | 1524 | 0 |
| original | T38 | 3.117 | 2.449 | +2.922 | 0 | 2878 | 0 | 0 |
| original | T39 | 1.379 | 0.729 | -5.923 | 0 | 11586 | 0 | 0 |
| original | T44 | 0.612 | 0.665 | +1.525 | 4795 | 0 | 4319 | 0 |
| original | T46 | 0.222 | 0.321 | +7.773 | 6946 | 0 | 3318 | 0 |
| overlap | T05 | 1.931 | 1.618 | -0.234 | 0 | 2976 | 0 | 0 |
| overlap | T11 | 1.314 | 1.271 | +0.086 | 0 | 680 | 0 | 0 |
| overlap | T17 | 1.011 | 0.747 | -3.075 | 0 | 4172 | 0 | 0 |
| overlap | T26 | 0.954 | 1.018 | -0.023 | 2956 | 0 | 5816 | 0 |
| overlap | T28 | 0.593 | 0.600 | +0.300 | 757 | 0 | 442 | 0 |
| overlap | T38 | 3.289 | 2.610 | +3.313 | 0 | 2665 | 0 | 0 |
| overlap | T39 | 1.416 | 0.777 | -4.382 | 0 | 10755 | 0 | 0 |
| overlap | T44 | 0.639 | 0.682 | +1.065 | 3786 | 0 | 3830 | 0 |
| overlap | T46 | 0.252 | 0.353 | +8.106 | 7525 | 0 | 2993 | 0 |

[Source records](../experiments/five-verified-centering/results.json)

## Next decision

Eligible for a feasibility check · Freeze clean-image detector maps before intervention. Within each field, reserve a fixed drawn target and divide the disjoint remainder into equal-area tiles. Using drawings alone, pair tiles with high versus low traced membrane length per area. Construct two equal-size score pools containing the identical target and common remainder, exchanging only the paired context tiles. Recompute the previously frozen midrank cutoff on each pool and score only the unchanged target. Never rerun inference on mosaics.

[Screened literature and proposals](../literature/robustness/README.md) · [Screening decisions](../literature/robustness/screening.json)

**Future protocol** · [Does detector displacement persist conditional on tissue class? In independent regions, obtain blinded exhaustive annotations and repeat acquisitions of identical tissue under randomized imaging conditions. Compare frozen baseline, median subtraction and midrank at training-only cutoffs. Test whether foreground and background distributions shift together within paired acquisitions while independently varying tissue prevalence across fields. Require improved held-region Dice without recall or omission deterioration.](../literature/agenda.md#after-five-verified-centering)

Require recoverable frozen scores, original cutoff conventions, registered drawings and sufficient disjoint tiles for both exchanges in each region. Defer if these are unavailable. Establishing true prevalence effects or selecting a replacement cutoff requires independent fields with blinded exhaustive labels and measured acquisition conditions. No retuning or anatomical accuracy claim follows from this diagnostic.

## Worklog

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

### Eligible for a feasibility check · Does median centering transfer with verified training projections?

2026-12-17 · 23:36 UTC · Source decision · [Full entry](../cycles/journal.md#five-verified-centering-inputs)

The diagnostic requires recoverable detector scores and enough disjoint tiles selected from registered drawings. Exchanging observed scores creates derived comparison pools without fabricating images or anatomy. Independent fields and exhaustive labels are needed only for subsequent biological claims or cutoff selection, so they are excluded from the diagnostic’s dependencies.

## Related questions

- [Can one head use two depths without losing T40?](five-split-depth.md)
- [Does the complete two-head training comparison fit its allowance?](spatial-head-cost.md)
- [Do adjacent responses at two depths recover drawn membrane beyond pointwise mixing?](five-spatial-head.md)
- [Can a cutoff travel between acquisitions after centering each score field?](five-field-centering.md)
