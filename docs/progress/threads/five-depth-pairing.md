# Does averaging two depths beat two heads at one depth?

[Research map](../research-map.md) · Encoder and learned features · [Open in the dashboard](http://127.0.0.1:8765/research?area=representation&thread=five-depth-pairing)

**Mixed** · Cross-depth pairing changed overlap Dice by +3.869 pp (+8.04% relative). The paired 95% interval was +3.629 pp to +4.109 pp. Withheld for original/matched_recall_vs_u, original/omission_nm_vs_u, original/T28_omission_nm_vs_u, original/omission_nm_vs_m, original/T28_omission_nm_vs_m, overlap/matched_recall_vs_u, overlap/omission_nm_vs_u, overlap/T28_omission_nm_vs_u, overlap/omission_nm_vs_m, overlap/T28_omission_nm_vs_m.

## What would distinguish the explanations?

Across five fresh schedule pairs, complementary depth information will produce positive mean overlap Dice C − (U + V)/2, with a positive lower 95% Student interval limit and C strictly above both U and V. C averages separately scored crossed maps.

Keep both orientations and both grids. Compare equal numbers of heads with identical training mass and the same two schedules.

## Why this comparison was opened

- Original grid · Late average 50.69% Dice. Change against the middle head +2.578 pp, final head +4.934 pp and split head +0.582 pp.
- Overlap grid · Late average 52.30% Dice. Change against the middle head +3.497 pp, final head +4.914 pp and split head +0.531 pp.
- Regions beating both constituents on both grids · T01, T24, T32.
- The rehearsal verified 6 operating points. The projected 100 fits and 900 held score planes fit within the allowance.

[Evidence and literature](../maps/depth-pairing.md) · [Study protocol](../cycles/depth-pairing/protocol.md)

[Trial protocol](../experiments/five-depth-pairing/protocol.md) · [Matched inputs](../experiments/five-depth-pairing/registration.json) · [Measurements](../experiments/five-depth-pairing/results.json)

## Observed outcomes

The two crossed cells were scored separately. U uses two middle heads. The interval describes five schedule pairs on the same acquisitions. No individual seed enters the leaderboard.

| Grid | Pair or region | Two middle | Two final | Crossed | Balanced Δ | Matched recall Δ vs U |
| --- | --- | --- | --- | --- | --- | --- |
| Original | p1 | 47.98% | 46.07% | 50.44% | +3.419 pp | -5.714 pp |
| Original | p2 | 47.64% | 45.62% | 50.20% | +3.572 pp | -6.002 pp |
| Original | p3 | 47.79% | 45.61% | 50.60% | +3.899 pp | -5.268 pp |
| Original | p4 | 47.94% | 45.95% | 50.38% | +3.435 pp | -5.727 pp |
| Original | p5 | 47.87% | 46.07% | 50.57% | +3.601 pp | -5.255 pp |
| Original | T01 | 38.68% | 34.29% | 41.84% | +5.358 pp | -16.608 pp |
| Original | T24 | 64.13% | 60.86% | 65.72% | +3.229 pp | -0.510 pp |
| Original | T28 | 59.04% | 52.85% | 57.31% | +1.360 pp | -7.422 pp |
| Original | T32 | 36.73% | 35.60% | 43.15% | +6.988 pp | -1.317 pp |
| Original | T40 | 40.64% | 45.71% | 44.17% | +0.993 pp | -2.107 pp |
| Original | Mean | 47.84% | 45.86% | 50.44% | +3.586 pp | -5.593 pp |
| Overlap | p1 | 48.66% | 47.94% | 51.93% | +3.630 pp | -4.133 pp |
| Overlap | p2 | 48.20% | 47.43% | 51.68% | +3.870 pp | -4.573 pp |
| Overlap | p3 | 48.70% | 47.59% | 52.32% | +4.170 pp | -3.988 pp |
| Overlap | p4 | 48.68% | 47.54% | 51.93% | +3.826 pp | -4.496 pp |
| Overlap | p5 | 48.71% | 48.05% | 52.23% | +3.849 pp | -3.967 pp |
| Overlap | T01 | 39.65% | 35.79% | 43.90% | +6.179 pp | -14.564 pp |
| Overlap | T24 | 64.10% | 62.75% | 66.82% | +3.395 pp | +0.401 pp |
| Overlap | T28 | 59.91% | 56.23% | 59.61% | +1.542 pp | -5.708 pp |
| Overlap | T32 | 37.99% | 37.21% | 43.39% | +5.784 pp | -0.270 pp |
| Overlap | T40 | 41.28% | 46.57% | 46.37% | +2.445 pp | -1.015 pp |
| Overlap | Mean | 48.59% | 47.71% | 52.02% | +3.869 pp | -4.231 pp |

[Source records](../experiments/five-depth-pairing/results.json)

## Next decision

Eligible for a feasibility check · Freeze the existing heads. Within each training fold, estimate each head's logit standard deviation over the same valid image pixels. Divide each logit by its positive training standard deviation without centering, then average equally. Compare the normalization-by-depth interaction in a paired factorial experiment. Record whether raw disagreements on omitted drawn segments favor the larger-scale head and whether normalization reverses those decisions.

[Screened literature and proposals](../literature/representation/README.md) · [Screening decisions](../literature/representation/screening.json)

**Future protocol** · [Can training-only normalization of each head’s logit scale preserve complementary edge information while preventing omission? Compare normalized and raw cross-depth averaging against identically normalized same-depth ensembles on independent tissue, holding supervision, schedules and calibration fixed. Require improved recognition and native edge retrieval without longer omissions or lower matched recall on either grid.](../literature/agenda.md#after-five-depth-pairing)

Existing clean images and incomplete drawings support this distinct exploratory fusion intervention if separate frozen head logits or reproducible checkpoints, training-fold pixels, spatial calibration and region assignments are available. Aggregate prior results alone are insufficient. Verify nonzero scales and measurable relative scale differences before testing. Independent tissue with blinded, sufficiently complete contour annotations is required for confirmatory advancement. Reused drawings and schedule replicates cannot supply independent biological validation.

## Worklog

### Does averaging two depths beat two heads at one depth?

2026-12-17 · 19:14 UTC · Cost review · [Full entry](../cycles/journal.md#five-depth-pairing-screen)

Original grid · Late average 50.69% Dice. Change against the middle head +2.578 pp, final head +4.934 pp and split head +0.582 pp.

### Does averaging two depths beat two heads at one depth?

2026-12-17 · 19:14 UTC · Investigator · [Full entry](../cycles/journal.md#five-depth-pairing-review)

The controlled protocol addresses a distinct attribution question. The released late blend beats M, F, split, reversed and early on both grids. Original/overlap Dice gains in percentage points are respectively 2.578/3.497, 4.934/4.914, 0.582/0.531, 0.841/0.420 and 1.138/0.959. T01, T24 and T32 satisfy the common-region trigger. Matched supervision and schedules support the comparison. Both same-depth ensembles, crossed orientations, shared schedules and singles adequately control for ordinary ensembling. The training pilot and margin-inclusive reservation of 32,429 CPU seconds, 32,629 wall seconds and 22,929,155,310 bytes fit the caps for 100 fits.

### Does averaging two depths beat two heads at one depth?

2026-12-17 · 19:14 UTC · Registration · [Full entry](../cycles/journal.md#five-depth-pairing-registered)

100 reserved fits and 69,120 updates. Ten fixed schedules.

### Does averaging two depths beat two heads at one depth?

2026-12-18 · 00:08 UTC · Measured result · [Full entry](../cycles/journal.md#five-depth-pairing-result)

Cross-depth pairing changed overlap Dice by +3.869 pp (+8.04% relative). The paired 95% interval was +3.629 pp to +4.109 pp. Withheld for original/matched_recall_vs_u, original/omission_nm_vs_u, original/T28_omission_nm_vs_u, original/omission_nm_vs_m, original/T28_omission_nm_vs_m, overlap/matched_recall_vs_u, overlap/omission_nm_vs_u, overlap/T28_omission_nm_vs_u, overlap/omission_nm_vs_m, overlap/T28_omission_nm_vs_m.

### Does averaging two depths beat two heads at one depth?

2026-12-18 · 00:09 UTC · Interpretation · [Full entry](../cycles/journal.md#five-depth-pairing-interpretation)

Recognition improved, but advancement is withheld. Original/overlap Dice deltas were +0.03586/+0.03869 against balanced same-depth ensembles, +0.02595/+0.03431 against middle-depth ensembles, +0.04576/+0.04307 against final-depth ensembles, +0.02735/+0.03607 against middle singles and +0.04685/+0.04344 against final singles. Shared schedules yielded −0.00022/−0.00025. Against the two crossed orientations, deltas were +0.00015/+0.00030 and −0.00015/−0.00030. The five overlap paired effects were +0.03630, +0.03870, +0.04170, +0.03826 and +0.03849, with 95% Student interval [0.03629, 0.04109]. All five regions and every leave-one-region-out mean were positive on both grids.

### Does averaging two depths beat two heads at one depth?

2026-12-18 · 00:09 UTC · Literature review · [Full entry](../cycles/journal.md#five-depth-pairing-literature)

Test whether unequal logit scales allow one depth to suppress faint segments supported by the other. Multiscale EM boundary detection motivates complementary information (1703.08493v2). Boundary ambiguity can distort confidence (42959760), while ensemble recovery depends on shared positive evidence (38978709). Calibration does not reliably improve sensitivity (2209.09563v1). These abstract-level claims motivate a hypothesis only.

### Eligible for a feasibility check · Does averaging two depths beat two heads at one depth?

2026-12-18 · 00:10 UTC · Source decision · [Full entry](../cycles/journal.md#five-depth-pairing-inputs)

The exploratory intervention requires separate frozen head logits or reproducible checkpoints derived from the supplied observations. Aggregate results cannot recover the head-specific scales or disagreements. Independent annotated tissue is required only for subsequent confirmatory advancement and is therefore excluded from the exploratory input requirements.

## Related questions

- [Can one head use two depths without losing T40?](five-split-depth.md)
- [How much work does an independent pairing cost?](depth-pair-cost.md)
