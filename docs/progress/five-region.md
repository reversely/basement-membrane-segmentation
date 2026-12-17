# Five regions, nine marked lung images

**46.78% Dice** for [overlap-penalty](threads/loss-five-nonlinear-head-layout.md), +3.19 pp (+7.32% relative) over archived overlap. Precision changed by +5.94 pp, recall by +1.55 pp. 4 of 5 regions improved.

[Research map](research-map.md) · [Controller journal](cycles/journal.md) · [Original and overlap reference](../../artifacts/reports/overlap01/report.md)

Hold out one acquisition region and rotate through all five. Average fields within each region, then weight the five regions equally. Feature readouts train on the other four regions with training-only cutoffs. CoFi draws three support images outside the held-out region and uses the published decoder threshold. The unit of comparison is an acquisition region. These images already informed model design. There is no external ranking or independent thickness assessment here.

## Registered candidates

The leading candidate must improve on archived overlap and every registered matched control. Rank supported candidates by unrounded Dice, breaking ties by study and arm name. Keep all measured losses. Percentage points (pp) are absolute differences. Relative gains divide the difference by the reference score.

| Candidate | Dice | vs archive | Relative | Precision | Recall | Regions improved | All controls beaten |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [Skeleton recall · overlap-penalty](threads/loss-five-nonlinear-head-layout.md) | 46.78% | +3.19 pp | +7.32% | 50.59% | 52.29% | 4/5 | Yes |
| [overlap-tanh](threads/five-nonlinear-head.md) | 45.79% | +2.21 pp | +5.06% | 50.18% | 50.24% | 4/5 | Yes |
| [overlap-middle](threads/five-encoder-depth.md) | 45.29% | +1.70 pp | +3.90% | 48.80% | 52.49% | 4/5 | Yes |
| [Weakest quarter · overlap-penalty](threads/loss-five-encoder-depth.md) | 44.69% | +1.11 pp | +2.54% | 47.62% | 53.54% | 3/5 | No |
| [overlap-course](threads/five-course-weighting.md) | 44.20% | +0.62 pp | +1.42% | 45.01% | 51.36% | 4/5 | Yes |
| [overlap-hard](threads/five-example-selection.md) | 43.54% | -0.042 pp | -0.096% | 44.99% | 50.37% | 3/5 | No |

## Where gains came from

Changes below use archived overlap on the same fields. Recovery measures coverage along the drawing. Faint reach concerns weak sites, route preference compares marked and competing routes, and ten-slot retrieval counts targets reached within the review budget. None is a Dice score.

| Arm | Recovery | Faint reach | Route preference | Ten-slot retrieval | Placement error (nm) |
| --- | --- | --- | --- | --- | --- |
| Skeleton recall · overlap-penalty | +5.53 pp | +2.66 pp | +2.66 pp | +14.68 pp | -3.47 |
| overlap-tanh | +3.55 pp | +1.46 pp | +1.44 pp | +16.90 pp | -3.54 |
| overlap-middle | +4.59 pp | +3.23 pp | +1.43 pp | +10.71 pp | -0.34 |
| Weakest quarter · overlap-penalty | +6.11 pp | +5.66 pp | +0.65 pp | +4.74 pp | -1.78 |
| overlap-course | +0.13 pp | -0.10 pp | -1.68 pp | +3.49 pp | -0.28 |
| overlap-hard | +0.43 pp | +0.19 pp | +1.21 pp | +14.05 pp | +0.00 |

## overlap-course

2026-12-17 05:43:41 UTC · Primary candidate · [Protocol](experiments/five-course-weighting/protocol.md) · [All scores](experiments/five-course-weighting/results.json)

Overlapping course will exceed archived W+E overlap in mean Dice and beat both fresh W+E and permuted overlap in Dice while shortening mean longest missed runs against both fresh comparators.

| Control | Control Dice | Dice gain | Relative | Precision change | Recall change | Wins |
| --- | --- | --- | --- | --- | --- | --- |
| overlap-archive | 43.59% | +0.62 pp | +1.42% | +0.37 pp | +0.62 pp | 4 |
| overlap-linear | 43.60% | +0.60 pp | +1.37% | +0.30 pp | +0.65 pp | 4 |
| overlap-permuted | 43.23% | +0.97 pp | +2.24% | +0.34 pp | +1.18 pp | 5 |

| Region | Archive | Candidate | Dice change | Precision change | Recall change |
| --- | --- | --- | --- | --- | --- |
| T01 | 31.31% | 31.50% | +0.19 pp | -0.014 pp | +1.29 pp |
| T24 | 57.92% | 59.19% | +1.27 pp | +0.65 pp | +1.82 pp |
| T28 | 49.66% | 50.94% | +1.29 pp | +0.42 pp | +1.48 pp |
| T32 | 33.29% | 33.94% | +0.65 pp | +0.61 pp | -0.67 pp |
| T40 | 45.75% | 45.44% | -0.31 pp | +0.19 pp | -0.84 pp |

| Field | Region | Archive | Candidate | Dice change | Precision | Recall | Longest omission change (nm) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T05 | T01 | 19.10% | 18.89% | -0.21 pp | 12.25% | 41.21% | -125.8 |
| T11 | T01 | 48.27% | 48.82% | +0.54 pp | 38.64% | 66.25% | -2.7 |
| T17 | T01 | 26.55% | 26.78% | +0.23 pp | 26.79% | 26.77% | -47.7 |
| T26 | T24 | 57.92% | 59.19% | +1.27 pp | 60.76% | 57.70% | +2.6 |
| T28 | T28 | 49.66% | 50.94% | +1.29 pp | 68.04% | 40.72% | -14.6 |
| T38 | T32 | 30.65% | 31.31% | +0.66 pp | 19.16% | 85.45% | -4.2 |
| T39 | T32 | 35.93% | 36.58% | +0.64 pp | 27.81% | 53.42% | -3.5 |
| T44 | T40 | 47.49% | 47.16% | -0.33 pp | 47.06% | 47.27% | +16.4 |
| T46 | T40 | 44.01% | 43.72% | -0.29 pp | 46.69% | 41.11% | -7.9 |

Positive omission changes mean longer missed stretches along the drawing. The microscope scale converts lengths to nanometres. These values do not measure membrane thickness.

**Next question** · Does correctly aligned morphology information improve Dice at matched precision while preserving route preference, faint reach and omission length, particularly in T40?

## overlap-tanh

2026-12-17 05:48:30 UTC · Primary candidate · [Protocol](experiments/five-nonlinear-head/protocol.md) · [All scores](experiments/five-nonlinear-head/results.json)

Overlapping tanh will exceed archived W+E overlap in equal-region Dice and also exceed fresh W+E and identity on overlap. Original-grid results will indicate whether the advantage depends on grid choice. A persistent recall deficit would qualify any Dice gain as a trade-off.

| Control | Control Dice | Dice gain | Relative | Precision change | Recall change | Wins |
| --- | --- | --- | --- | --- | --- | --- |
| overlap-archive | 43.59% | +2.21 pp | +5.06% | +5.54 pp | -0.51 pp | 4 |
| overlap-linear | 43.60% | +2.19 pp | +5.01% | +5.48 pp | -0.47 pp | 4 |
| overlap-identity | 45.21% | +0.58 pp | +1.28% | +3.54 pp | -1.27 pp | 3 |

| Region | Archive | Candidate | Dice change | Precision change | Recall change |
| --- | --- | --- | --- | --- | --- |
| T01 | 31.31% | 34.59% | +3.28 pp | +4.75 pp | -0.50 pp |
| T24 | 57.92% | 62.34% | +4.42 pp | +1.09 pp | +7.64 pp |
| T28 | 49.66% | 52.24% | +2.58 pp | +6.56 pp | +1.08 pp |
| T32 | 33.29% | 34.60% | +1.31 pp | +1.92 pp | -3.73 pp |
| T40 | 45.75% | 45.19% | -0.57 pp | +13.40 pp | -7.02 pp |

| Field | Region | Archive | Candidate | Dice change | Precision | Recall | Longest omission change (nm) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T05 | T01 | 19.10% | 23.41% | +4.31 pp | 16.90% | 38.09% | -29.9 |
| T11 | T01 | 48.27% | 49.41% | +1.14 pp | 40.84% | 62.53% | +49.6 |
| T17 | T01 | 26.55% | 30.94% | +4.38 pp | 34.23% | 28.22% | -193.2 |
| T26 | T24 | 57.92% | 62.34% | +4.42 pp | 61.20% | 63.53% | +110.1 |
| T28 | T28 | 49.66% | 52.24% | +2.58 pp | 74.18% | 40.32% | -250.4 |
| T38 | T32 | 30.65% | 31.97% | +1.33 pp | 19.79% | 83.18% | +65.5 |
| T39 | T32 | 35.93% | 37.23% | +1.30 pp | 29.81% | 49.56% | +198.8 |
| T44 | T40 | 47.49% | 48.94% | +1.45 pp | 51.91% | 46.28% | +96.8 |
| T46 | T40 | 44.01% | 41.43% | -2.58 pp | 68.26% | 29.74% | +206.0 |

Positive omission changes mean longer missed stretches along the drawing. The microscope scale converts lengths to nanometres. These values do not measure membrane thickness.

**Next question** · Does tanh retain its Dice and route-preference advantage over identity at matched recall without increasing omission length? Compare paired threshold sweeps with a prespecified recall target and region-level reporting.

## overlap-hard

2026-12-17 06:05:06 UTC · Primary candidate · [Protocol](experiments/five-example-selection/protocol.md) · [All scores](experiments/five-example-selection/results.json)

Overlapping hard will exceed archived W+E, fresh W+E and permuted overlap on equal-region Dice. Precision will exceed both fresh controls. A repeated image 4 loss against permutation accompanied by lower recall and faint reach would qualify even a mean win as a field-dependent tradeoff. A loss there against fresh W+E too would strengthen concern about suppressing useful membrane predictions.

| Control | Control Dice | Dice gain | Relative | Precision change | Recall change | Wins |
| --- | --- | --- | --- | --- | --- | --- |
| overlap-archive | 43.59% | -0.042 pp | -0.096% | +0.34 pp | -0.37 pp | 3 |
| overlap-linear | 43.60% | -0.060 pp | -0.14% | +0.28 pp | -0.34 pp | 3 |
| overlap-permuted | 43.62% | -0.081 pp | -0.19% | +0.71 pp | -0.83 pp | 2 |

| Region | Archive | Candidate | Dice change | Precision change | Recall change |
| --- | --- | --- | --- | --- | --- |
| T01 | 31.31% | 30.87% | -0.44 pp | -0.088 pp | -0.45 pp |
| T24 | 57.92% | 57.94% | +0.016 pp | +1.86 pp | -1.49 pp |
| T28 | 49.66% | 48.93% | -0.72 pp | +0.32 pp | -1.00 pp |
| T32 | 33.29% | 33.58% | +0.29 pp | +0.29 pp | -0.68 pp |
| T40 | 45.75% | 46.40% | +0.65 pp | -0.66 pp | +1.79 pp |

| Field | Region | Archive | Candidate | Dice change | Precision | Recall | Longest omission change (nm) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T05 | T01 | 19.10% | 18.94% | -0.17 pp | 12.35% | 40.59% | +7.6 |
| T11 | T01 | 48.27% | 48.65% | +0.38 pp | 39.14% | 64.27% | +3.2 |
| T17 | T01 | 26.55% | 25.03% | -1.53 pp | 25.98% | 24.14% | +15.8 |
| T26 | T24 | 57.92% | 57.94% | +0.016 pp | 61.97% | 54.39% | +2.3 |
| T28 | T28 | 49.66% | 48.93% | -0.72 pp | 67.94% | 38.23% | -7.5 |
| T38 | T32 | 30.65% | 31.17% | +0.53 pp | 19.03% | 86.10% | +13.5 |
| T39 | T32 | 35.93% | 35.99% | +0.051 pp | 27.31% | 52.74% | -38.2 |
| T44 | T40 | 47.49% | 49.06% | +1.57 pp | 47.78% | 50.42% | -122.2 |
| T46 | T40 | 44.01% | 43.74% | -0.27 pp | 44.26% | 43.22% | -126.4 |

Positive omission changes mean longer missed stretches along the drawing. The microscope scale converts lengths to nanometres. These values do not measure membrane thickness.

**Next question** · Does hard-example selection preserve its route and omission benefits when recall is matched, particularly in T01 and T28? Compare prespecified operating points at matched recall and examine paired regional Dice, precision, P, F and omission lengths.

## overlap-middle

2026-12-17 06:10:43 UTC · Primary candidate · [Protocol](experiments/five-encoder-depth/protocol.md) · [All scores](experiments/five-encoder-depth/results.json)

Overlapping block 6 will improve equal-region Dice over archived W+E overlap, fresh W+E overlap and block 9 overlap. The joint representation explanation additionally predicts improved marked-route preference over both fresh controls. Report original-grid effects, precision, recall, recovery, faint reach, review hits, error and displacement separately. Auxiliary gains cannot rescue a failed primary comparison.

| Control | Control Dice | Dice gain | Relative | Precision change | Recall change | Wins |
| --- | --- | --- | --- | --- | --- | --- |
| overlap-archive | 43.59% | +1.70 pp | +3.90% | +4.16 pp | +1.75 pp | 4 |
| overlap-linear | 43.60% | +1.68 pp | +3.86% | +4.09 pp | +1.79 pp | 4 |
| overlap-late | 43.71% | +1.58 pp | +3.61% | +2.95 pp | -0.23 pp | 4 |

| Region | Archive | Candidate | Dice change | Precision change | Recall change |
| --- | --- | --- | --- | --- | --- |
| T01 | 31.31% | 35.32% | +4.01 pp | -0.83 pp | +16.47 pp |
| T24 | 57.92% | 62.54% | +4.62 pp | -0.23 pp | +9.56 pp |
| T28 | 49.66% | 54.77% | +5.11 pp | +2.29 pp | +5.79 pp |
| T32 | 33.29% | 35.01% | +1.72 pp | +1.81 pp | -6.04 pp |
| T40 | 45.75% | 38.79% | -6.96 pp | +17.75 pp | -17.00 pp |

| Field | Region | Archive | Candidate | Dice change | Precision | Recall | Longest omission change (nm) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T05 | T01 | 19.10% | 27.02% | +7.92 pp | 18.53% | 49.88% | +58.2 |
| T11 | T01 | 48.27% | 40.74% | -7.54 pp | 29.55% | 65.54% | -158.4 |
| T17 | T01 | 26.55% | 38.20% | +11.65 pp | 27.17% | 64.33% | -807.6 |
| T26 | T24 | 57.92% | 62.54% | +4.62 pp | 59.89% | 65.44% | -299.5 |
| T28 | T28 | 49.66% | 54.77% | +5.11 pp | 69.91% | 45.02% | -957.4 |
| T38 | T32 | 30.65% | 32.17% | +1.53 pp | 20.66% | 72.66% | +36.7 |
| T39 | T32 | 35.93% | 37.85% | +1.91 pp | 28.72% | 55.46% | -1027.3 |
| T44 | T40 | 47.49% | 50.50% | +3.00 pp | 75.59% | 37.91% | -103.2 |
| T46 | T40 | 44.01% | 27.09% | -16.92 pp | 53.28% | 18.16% | -171.1 |

Positive omission changes mean longer missed stretches along the drawing. The microscope scale converts lengths to nanometres. These values do not measure membrane thickness.

**Next question** · Does middle representation retain its Dice advantage over late at matched recall without increasing omission length, particularly in T28 and T40?

## Weakest quarter · overlap-penalty

2026-12-17 07:04:59 UTC · Primary candidate · [Protocol](experiments/loss-five-encoder-depth/protocol.md) · [All scores](experiments/loss-five-encoder-depth/results.json)

Targeted positive gradients should shorten omissions and improve faint reach, especially in T28 and T32. Report T40 separately and assess false bridges and precision loss.

| Control | Control Dice | Dice gain | Relative | Precision change | Recall change | Wins |
| --- | --- | --- | --- | --- | --- | --- |
| overlap-archive | 43.59% | +1.11 pp | +2.54% | +2.98 pp | +2.79 pp | 3 |
| overlap-linear | 43.60% | +1.09 pp | +2.50% | +2.92 pp | +2.83 pp | 3 |
| overlap-parent | 45.29% | -0.59 pp | -1.31% | -1.18 pp | +1.04 pp | 1 |
| overlap-unchanged | 45.29% | -0.59 pp | -1.31% | -1.18 pp | +1.04 pp | 1 |

| Region | Archive | Candidate | Dice change | Precision change | Recall change |
| --- | --- | --- | --- | --- | --- |
| T01 | 31.31% | 34.89% | +3.58 pp | -1.48 pp | +18.05 pp |
| T24 | 57.92% | 60.99% | +3.06 pp | +1.92 pp | +4.08 pp |
| T28 | 49.66% | 56.61% | +6.95 pp | +1.18 pp | +8.85 pp |
| T32 | 33.29% | 32.54% | -0.75 pp | -1.34 pp | -0.11 pp |
| T40 | 45.75% | 38.45% | -7.30 pp | +14.64 pp | -16.90 pp |

| Field | Region | Archive | Candidate | Dice change | Precision | Recall | Longest omission change (nm) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T05 | T01 | 19.10% | 26.87% | +7.77 pp | 18.08% | 52.28% | -290.9 |
| T11 | T01 | 48.27% | 40.72% | -7.55 pp | 29.47% | 65.89% | -190.8 |
| T17 | T01 | 26.55% | 37.07% | +10.52 pp | 25.72% | 66.33% | -887.2 |
| T26 | T24 | 57.92% | 60.99% | +3.06 pp | 62.04% | 59.97% | -284.1 |
| T28 | T28 | 49.66% | 56.61% | +6.95 pp | 68.80% | 48.08% | -985.1 |
| T38 | T32 | 30.65% | 28.96% | -1.69 pp | 17.87% | 76.32% | +16.5 |
| T39 | T32 | 35.93% | 36.12% | +0.18 pp | 25.21% | 63.66% | -1132.6 |
| T44 | T40 | 47.49% | 49.97% | +2.48 pp | 74.74% | 37.54% | -135.1 |
| T46 | T40 | 44.01% | 26.93% | -17.08 pp | 47.90% | 18.73% | -169.7 |

Positive omission changes mean longer missed stretches along the drawing. The microscope scale converts lengths to nanometres. These values do not measure membrane thickness.

**Next question** · Compare the weakest-quarter loss with a uniformly random quarter of annotated skeleton pixels at coefficient one. This isolates whether difficulty-based selection adds value beyond increased positive weighting. Retain the zero-weight parent and fresh refit as references.

## Skeleton recall · overlap-penalty

2026-12-17 07:42:20 UTC · Primary candidate · [Protocol](experiments/loss-five-nonlinear-head-layout/protocol.md) · [All scores](experiments/loss-five-nonlinear-head-layout/results.json)

Direct centerline supervision should shorten mean omissions and improve faint reach and route preference.

| Control | Control Dice | Dice gain | Relative | Precision change | Recall change | Wins |
| --- | --- | --- | --- | --- | --- | --- |
| overlap-archive | 43.59% | +3.19 pp | +7.32% | +5.94 pp | +1.55 pp | 4 |
| overlap-linear | 43.60% | +3.17 pp | +7.28% | +5.88 pp | +1.58 pp | 4 |
| overlap-parent | 45.79% | +0.99 pp | +2.15% | +0.40 pp | +2.05 pp | 4 |
| overlap-unchanged | 45.79% | +0.99 pp | +2.15% | +0.40 pp | +2.05 pp | 4 |

| Region | Archive | Candidate | Dice change | Precision change | Recall change |
| --- | --- | --- | --- | --- | --- |
| T01 | 31.31% | 35.19% | +3.88 pp | +6.48 pp | -2.40 pp |
| T24 | 57.92% | 63.35% | +5.42 pp | -0.47 pp | +11.65 pp |
| T28 | 49.66% | 55.25% | +5.59 pp | +6.27 pp | +4.88 pp |
| T32 | 33.29% | 35.64% | +2.35 pp | +1.96 pp | +1.93 pp |
| T40 | 45.75% | 44.47% | -1.28 pp | +15.48 pp | -8.32 pp |

| Field | Region | Archive | Candidate | Dice change | Precision | Recall | Longest omission change (nm) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T05 | T01 | 19.10% | 23.84% | +4.74 pp | 18.13% | 34.83% | -74.7 |
| T11 | T01 | 48.27% | 50.33% | +2.05 pp | 43.11% | 60.44% | +66.9 |
| T17 | T01 | 26.55% | 31.39% | +4.84 pp | 35.94% | 27.87% | -426.6 |
| T26 | T24 | 57.92% | 63.35% | +5.42 pp | 59.64% | 67.54% | +100.2 |
| T28 | T28 | 49.66% | 55.25% | +5.59 pp | 73.89% | 44.12% | -383.0 |
| T38 | T32 | 30.65% | 31.95% | +1.30 pp | 19.54% | 87.52% | +8.5 |
| T39 | T32 | 35.93% | 39.33% | +3.39 pp | 30.15% | 56.55% | -842.6 |
| T44 | T40 | 47.49% | 49.29% | +1.80 pp | 53.13% | 45.96% | +108.4 |
| T46 | T40 | 44.01% | 39.64% | -4.37 pp | 71.20% | 27.47% | +270.1 |

Positive omission changes mean longer missed stretches along the drawing. The microscope scale converts lengths to nanometres. These values do not measure membrane thickness.

**Next question** · Compare the existing unit-weight skeleton penalty with a unit-weight penalty applied to an equal number of uniformly sampled foreground pixels per drawing, using existing training masks. Predefine mean omission change as the primary mechanistic endpoint and retain Dice, F, P and Q10 as secondary outcomes.
