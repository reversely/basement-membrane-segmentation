# Five regions, nine marked lung images

**48.81% Dice** for [overlap-centerline-course-depth-examples-head](threads/centerline-joint-t28-0.md), +5.22 pp (+11.98% relative) over archived overlap. Precision changed by +9.97 pp, recall by +2.49 pp. 4 of 5 regions improved.

[Research map](research-map.md) · [Controller journal](cycles/journal.md) · [Original and overlap reference](../../artifacts/reports/overlap01/report.md)

Hold out one acquisition region and rotate through all five. Average fields within each region, then weight the five regions equally. Feature readouts train on the other four regions with training-only cutoffs. CoFi draws three support images outside the held-out region and uses the published decoder threshold. The unit of comparison is an acquisition region. These images already informed model design. There is no external ranking or independent thickness assessment here.

## Registered candidates

The leading candidate must improve on archived overlap and every registered matched control. Rank supported candidates by unrounded Dice, breaking ties by study and arm name. Keep all measured losses. Percentage points (pp) are absolute differences. Relative gains divide the difference by the reference score.

| Candidate | Dice | vs archive | Relative | Precision | Recall | Regions improved | All controls beaten |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [overlap-centered](threads/five-verified-centering.md) | 52.95% | +9.37 pp | +21.50% | 61.20% | 51.99% | 5/5 | No |
| [overlap-mean](threads/five-axis-exchange.md) | 52.58% | +8.99 pp | +20.63% | 59.59% | 55.97% | 5/5 | No |
| [overlap-spatial](threads/five-spatial-head.md) | 52.16% | +8.57 pp | +19.67% | 60.39% | 54.30% | 5/5 | No |
| [overlap-split](threads/five-split-depth.md) | 51.77% | +8.19 pp | +18.78% | 57.33% | 54.83% | 5/5 | No |
| [overlap-centerline-course-depth-examples-head](threads/centerline-joint-t28-0.md) | 48.81% | +5.22 pp | +11.98% | 54.61% | 53.23% | 4/5 | Yes |
| [overlap-centerline-depth-examples-head](threads/centerline-joint-t28-0.md) | 48.64% | +5.06 pp | +11.61% | 54.47% | 53.05% | 4/5 | Yes |
| [overlap-spatial](threads/five-local-ranking.md) | 48.55% | +4.97 pp | +11.39% | 53.98% | 52.91% | 4/5 | No |
| [overlap-course-depth-examples-head](threads/five-joint-t28-0.md) | 48.40% | +4.81 pp | +11.04% | 53.83% | 53.06% | 4/5 | Yes |
| [overlap-depth-examples-head](threads/five-joint-t28-0.md) | 48.24% | +4.66 pp | +10.68% | 54.00% | 53.18% | 4/5 | Yes |
| [overlap-course-depth-head](threads/five-joint-t28-0.md) | 48.09% | +4.50 pp | +10.33% | 53.36% | 53.66% | 4/5 | Yes |
| [overlap-centerline-course-depth-head](threads/centerline-joint-t28-0.md) | 48.08% | +4.49 pp | +10.30% | 53.13% | 54.20% | 4/5 | No |
| [overlap-centerline-depth-head](threads/centerline-joint-t28-0.md) | 48.02% | +4.44 pp | +10.18% | 53.34% | 53.91% | 4/5 | No |
| [overlap-depth-head](threads/five-joint-t28-0.md) | 47.66% | +4.07 pp | +9.34% | 53.17% | 53.47% | 4/5 | Yes |
| [overlap-centerline-course-examples-head](threads/centerline-joint-t28-0.md) | 47.39% | +3.80 pp | +8.73% | 51.76% | 51.64% | 5/5 | No |
| [overlap-centerline-course-head](threads/centerline-joint-t28-0.md) | 46.81% | +3.23 pp | +7.40% | 50.37% | 52.92% | 4/5 | No |
| [Skeleton recall · overlap-penalty](threads/loss-five-nonlinear-head-layout.md) | 46.78% | +3.19 pp | +7.32% | 50.59% | 52.29% | 4/5 | Yes |
| [overlap-course-examples-head](threads/five-joint-t28-0.md) | 46.34% | +2.76 pp | +6.33% | 50.06% | 50.79% | 5/5 | Yes |
| [overlap-course-head](threads/five-joint-t28-0.md) | 46.12% | +2.53 pp | +5.81% | 49.96% | 51.29% | 4/5 | Yes |
| [overlap-foreground](threads/foreground-five-nonlinear-head-grids.md) | 46.05% | +2.46 pp | +5.65% | 49.76% | 51.43% | 4/5 | No |
| [overlap-tanh](threads/five-nonlinear-head.md) | 45.79% | +2.21 pp | +5.06% | 50.18% | 50.24% | 4/5 | Yes |
| [overlap-examples-head](threads/five-joint-t28-0.md) | 45.58% | +2.00 pp | +4.58% | 50.16% | 49.15% | 4/5 | No |
| [overlap-middle](threads/five-encoder-depth.md) | 45.29% | +1.70 pp | +3.90% | 48.80% | 52.49% | 4/5 | Yes |
| [Weakest quarter · overlap-penalty](threads/loss-five-encoder-depth.md) | 44.69% | +1.11 pp | +2.54% | 47.62% | 53.54% | 3/5 | No |
| [overlap-course](threads/five-course-weighting.md) | 44.20% | +0.62 pp | +1.42% | 45.01% | 51.36% | 4/5 | Yes |
| [overlap-hard](threads/five-example-selection.md) | 43.54% | -0.042 pp | -0.096% | 44.99% | 50.37% | 3/5 | No |
| [overlap-local](threads/five-local-references.md) | 36.64% | -6.95 pp | -15.94% | 36.53% | 44.46% | 1/5 | No |
| [CoFi · protected](threads/cofi-lung.md) | 7.09% | -36.50 pp | -83.74% | 5.40% | 16.27% | 0/5 | No |

## Readout comparisons

All arms use the same region weights. Each change is measured against the parent of that study. Controls and diagnostics cannot replace the primary after measurement.

| Study | Readout | Role | Dice | Change | Relative | Precision | Recall | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [five-split-depth](threads/five-split-depth.md) | Split projection | Primary | 51.77% | +2.97 pp | +6.08% | 57.33% | 54.83% | 5 |
| [five-split-depth](threads/five-split-depth.md) | Reversed assignment | Diagnostic | 51.88% | +3.08 pp | +6.30% | 56.79% | 55.51% | 5 |
| [five-split-depth](threads/five-split-depth.md) | Mean features | Control | 51.34% | +2.54 pp | +5.20% | 54.98% | 56.11% | 5 |
| [five-split-depth](threads/five-split-depth.md) | Mean scores | Control | 52.30% | +3.50 pp | +7.16% | 60.56% | 54.18% | 4 |
| [five-local-ranking](threads/five-local-ranking.md) | Local ranks | Primary | 48.55% | -0.26 pp | -0.52% | 53.98% | 52.91% | 2 |
| [five-local-ranking](threads/five-local-ranking.md) | Sample-order ranks | Control | 48.76% | -0.045 pp | -0.091% | 54.46% | 53.45% | 3 |

## Where gains came from

Changes below use archived overlap on the same fields. Recovery measures coverage along the drawing. Faint reach concerns weak sites, route preference compares marked and competing routes, and ten-slot retrieval counts targets reached within the review budget. None is a Dice score.

| Arm | Recovery | Faint reach | Route preference | Ten-slot retrieval | Placement error (nm) |
| --- | --- | --- | --- | --- | --- |
| overlap-centered | +15.08 pp | +11.47 pp | +5.18 pp | +5.71 pp | -4.60 |
| overlap-mean | +15.91 pp | +10.01 pp | +6.61 pp | +18.60 pp | -4.98 |
| overlap-spatial | +15.22 pp | +10.51 pp | +2.89 pp | +13.97 pp | -5.82 |
| overlap-split | +13.07 pp | +7.76 pp | +5.59 pp | +4.67 pp | -4.81 |
| overlap-centerline-course-depth-examples-head | +10.77 pp | +8.26 pp | +0.34 pp | +13.71 pp | -3.71 |
| overlap-centerline-depth-examples-head | +10.78 pp | +7.78 pp | +0.48 pp | +2.24 pp | -4.08 |
| overlap-spatial | +10.36 pp | +7.30 pp | -0.27 pp | +4.05 pp | -3.16 |
| overlap-course-depth-examples-head | +9.46 pp | +7.91 pp | -1.86 pp | -0.62 pp | -4.08 |
| overlap-depth-examples-head | +9.39 pp | +7.78 pp | -1.29 pp | -3.45 pp | -4.08 |
| overlap-course-depth-head | +9.63 pp | +7.08 pp | -1.36 pp | +3.35 pp | -3.65 |
| overlap-centerline-course-depth-head | +10.52 pp | +7.49 pp | +1.52 pp | -0.44 pp | -3.71 |
| overlap-centerline-depth-head | +10.54 pp | +7.07 pp | +2.65 pp | +15.52 pp | -3.98 |
| overlap-depth-head | +9.37 pp | +6.22 pp | +0.67 pp | +11.68 pp | -3.74 |
| overlap-centerline-course-examples-head | +6.67 pp | +3.26 pp | +3.23 pp | +3.97 pp | -3.81 |
| overlap-centerline-course-head | +6.11 pp | +2.12 pp | +1.52 pp | +8.35 pp | -3.13 |
| Skeleton recall · overlap-penalty | +5.53 pp | +2.66 pp | +2.66 pp | +14.68 pp | -3.47 |
| overlap-course-examples-head | +4.96 pp | +2.28 pp | +0.72 pp | +5.38 pp | -3.03 |
| overlap-course-head | +4.44 pp | +1.44 pp | +1.51 pp | +10.94 pp | -3.58 |
| overlap-foreground | +4.27 pp | +1.49 pp | +0.26 pp | +18.87 pp | -1.48 |
| overlap-tanh | +3.55 pp | +1.46 pp | +1.44 pp | +16.90 pp | -3.54 |
| overlap-examples-head | +3.85 pp | +1.81 pp | +1.22 pp | +6.02 pp | -3.58 |
| overlap-middle | +4.59 pp | +3.23 pp | +1.43 pp | +10.71 pp | -0.34 |
| Weakest quarter · overlap-penalty | +6.11 pp | +5.66 pp | +0.65 pp | +4.74 pp | -1.78 |
| overlap-course | +0.13 pp | -0.10 pp | -1.68 pp | +3.49 pp | -0.28 |
| overlap-hard | +0.43 pp | +0.19 pp | +1.21 pp | +14.05 pp | +0.00 |
| overlap-local | -7.80 pp | -0.82 pp | -4.80 pp | -4.43 pp | +2.61 |
| CoFi · protected | -43.72 pp | -53.33 pp | -33.69 pp | -28.36 pp | Unavailable |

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

## overlap-course-depth-examples-head

2026-12-17 08:02:43 UTC · Additional registered candidate · [Protocol](experiments/five-joint-t28-0/protocol.md) · [All scores](experiments/five-joint-t28-0/results.json)

I predict examples-head will retain a positive five-region overlap Dice gain over head and examples and has the best chance of clearing all controls. Its original-grid Dice was 0.410273, with gains of 0.005466 from adding examples last and 0.034682 from adding head last. Its minimum gain is the largest among admitted cells. The examples-head interaction remains positive across all four conditioning contexts (+0.001604 to +0.003204). I expect the incremental gains from course and depth to be less reproducible.

| Control | Control Dice | Dice gain | Relative | Precision change | Recall change | Wins |
| --- | --- | --- | --- | --- | --- | --- |
| overlap-archive | 43.59% | +4.81 pp | +11.04% | +9.19 pp | +2.32 pp | 4 |
| overlap-linear | 43.60% | +4.79 pp | +10.99% | +9.12 pp | +2.35 pp | 4 |
| overlap-course | 44.20% | +4.19 pp | +9.49% | +8.82 pp | +1.70 pp | 4 |
| overlap-course-depth-examples | 46.32% | +2.08 pp | +4.48% | +3.47 pp | +0.53 pp | 5 |
| overlap-course-depth-head | 48.09% | +0.31 pp | +0.65% | +0.47 pp | -0.60 pp | 3 |
| overlap-course-examples-head | 46.34% | +2.05 pp | +4.43% | +3.77 pp | +2.26 pp | 4 |
| overlap-depth | 45.29% | +3.11 pp | +6.87% | +5.03 pp | +0.56 pp | 5 |
| overlap-depth-examples-head | 48.24% | +0.16 pp | +0.33% | -0.17 pp | -0.13 pp | 3 |
| overlap-examples | 43.54% | +4.85 pp | +11.15% | +8.84 pp | +2.68 pp | 4 |
| overlap-head | 45.79% | +2.61 pp | +5.69% | +3.64 pp | +2.82 pp | 4 |

| Region | Archive | Candidate | Dice change | Precision change | Recall change |
| --- | --- | --- | --- | --- | --- |
| T01 | 31.31% | 39.64% | +8.33 pp | +4.57 pp | +14.10 pp |
| T24 | 57.92% | 64.96% | +7.04 pp | +4.95 pp | +8.96 pp |
| T28 | 49.66% | 57.19% | +7.54 pp | +6.52 pp | +7.32 pp |
| T32 | 33.29% | 38.57% | +5.28 pp | +4.88 pp | -4.59 pp |
| T40 | 45.75% | 41.63% | -4.12 pp | +25.01 pp | -14.21 pp |

| Field | Region | Archive | Candidate | Dice change | Precision | Recall | Longest omission change (nm) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T05 | T01 | 19.10% | 29.60% | +10.50 pp | 21.31% | 48.50% | +140.3 |
| T11 | T01 | 48.27% | 46.92% | -1.35 pp | 38.39% | 60.33% | -137.2 |
| T17 | T01 | 26.55% | 42.40% | +15.85 pp | 31.74% | 63.83% | -908.4 |
| T26 | T24 | 57.92% | 64.96% | +7.04 pp | 65.07% | 64.85% | -185.4 |
| T28 | T28 | 49.66% | 57.19% | +7.54 pp | 74.14% | 46.55% | -1057.6 |
| T38 | T32 | 30.65% | 36.39% | +5.75 pp | 24.31% | 72.38% | +119.8 |
| T39 | T32 | 35.93% | 40.75% | +4.81 pp | 31.22% | 58.65% | -1040.2 |
| T44 | T40 | 47.49% | 56.94% | +9.45 pp | 76.82% | 45.24% | -180.5 |
| T46 | T40 | 44.01% | 26.32% | -17.69 pp | 66.57% | 16.40% | -7.5 |

Positive omission changes mean longer missed stretches along the drawing. The microscope scale converts lengths to nanometres. These values do not measure membrane thickness.

**Next question** · Does depth improve faint reach and continuity at matched precision across both grid spacings without sacrificing route choice or T40-like recall?

## overlap-course-depth-head

2026-12-17 08:02:43 UTC · Additional registered candidate · [Protocol](experiments/five-joint-t28-0/protocol.md) · [All scores](experiments/five-joint-t28-0/results.json)

I predict examples-head will retain a positive five-region overlap Dice gain over head and examples and has the best chance of clearing all controls. Its original-grid Dice was 0.410273, with gains of 0.005466 from adding examples last and 0.034682 from adding head last. Its minimum gain is the largest among admitted cells. The examples-head interaction remains positive across all four conditioning contexts (+0.001604 to +0.003204). I expect the incremental gains from course and depth to be less reproducible.

| Control | Control Dice | Dice gain | Relative | Precision change | Recall change | Wins |
| --- | --- | --- | --- | --- | --- | --- |
| overlap-archive | 43.59% | +4.50 pp | +10.33% | +8.72 pp | +2.92 pp | 4 |
| overlap-linear | 43.60% | +4.48 pp | +10.28% | +8.65 pp | +2.95 pp | 4 |
| overlap-course | 44.20% | +3.88 pp | +8.78% | +8.35 pp | +2.30 pp | 4 |
| overlap-course-depth | 45.69% | +2.39 pp | +5.24% | +4.04 pp | +1.04 pp | 5 |
| overlap-course-head | 46.12% | +1.97 pp | +4.27% | +3.40 pp | +2.37 pp | 4 |
| overlap-depth | 45.29% | +2.80 pp | +6.18% | +4.56 pp | +1.16 pp | 5 |
| overlap-depth-head | 47.66% | +0.43 pp | +0.90% | +0.20 pp | +0.19 pp | 4 |
| overlap-examples | 43.54% | +4.54 pp | +10.43% | +8.38 pp | +3.28 pp | 4 |
| overlap-head | 45.79% | +2.30 pp | +5.01% | +3.18 pp | +3.42 pp | 4 |

| Region | Archive | Candidate | Dice change | Precision change | Recall change |
| --- | --- | --- | --- | --- | --- |
| T01 | 31.31% | 39.11% | +7.80 pp | +3.52 pp | +15.82 pp |
| T24 | 57.92% | 63.91% | +5.99 pp | +3.19 pp | +8.65 pp |
| T28 | 49.66% | 58.49% | +8.84 pp | +5.36 pp | +9.57 pp |
| T32 | 33.29% | 39.01% | +5.72 pp | +5.25 pp | -3.35 pp |
| T40 | 45.75% | 39.90% | -5.85 pp | +26.28 pp | -16.12 pp |

| Field | Region | Archive | Candidate | Dice change | Precision | Recall | Longest omission change (nm) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T05 | T01 | 19.10% | 28.69% | +9.59 pp | 20.17% | 49.71% | +164.1 |
| T11 | T01 | 48.27% | 46.27% | -2.01 pp | 37.03% | 61.66% | -131.6 |
| T17 | T01 | 26.55% | 42.37% | +15.82 pp | 31.09% | 66.46% | -916.2 |
| T26 | T24 | 57.92% | 63.91% | +5.99 pp | 63.30% | 64.54% | -236.9 |
| T28 | T28 | 49.66% | 58.49% | +8.84 pp | 72.98% | 48.80% | -1085.0 |
| T38 | T32 | 30.65% | 36.39% | +5.74 pp | 24.06% | 74.65% | +44.8 |
| T39 | T32 | 35.93% | 41.63% | +5.70 pp | 32.21% | 58.86% | -972.2 |
| T44 | T40 | 47.49% | 54.85% | +7.36 pp | 77.03% | 42.59% | -139.2 |
| T46 | T40 | 44.01% | 24.96% | -19.06 pp | 68.91% | 15.24% | -6.2 |

Positive omission changes mean longer missed stretches along the drawing. The microscope scale converts lengths to nanometres. These values do not measure membrane thickness.

**Next question** · Does depth improve faint reach and continuity at matched precision across both grid spacings without sacrificing route choice or T40-like recall?

## overlap-course-examples-head

2026-12-17 08:02:43 UTC · Additional registered candidate · [Protocol](experiments/five-joint-t28-0/protocol.md) · [All scores](experiments/five-joint-t28-0/results.json)

I predict examples-head will retain a positive five-region overlap Dice gain over head and examples and has the best chance of clearing all controls. Its original-grid Dice was 0.410273, with gains of 0.005466 from adding examples last and 0.034682 from adding head last. Its minimum gain is the largest among admitted cells. The examples-head interaction remains positive across all four conditioning contexts (+0.001604 to +0.003204). I expect the incremental gains from course and depth to be less reproducible.

| Control | Control Dice | Dice gain | Relative | Precision change | Recall change | Wins |
| --- | --- | --- | --- | --- | --- | --- |
| overlap-archive | 43.59% | +2.76 pp | +6.33% | +5.41 pp | +0.053 pp | 5 |
| overlap-linear | 43.60% | +2.74 pp | +6.28% | +5.35 pp | +0.085 pp | 5 |
| overlap-course | 44.20% | +2.14 pp | +4.84% | +5.04 pp | -0.56 pp | 4 |
| overlap-course-examples | 44.09% | +2.25 pp | +5.10% | +4.56 pp | -0.069 pp | 5 |
| overlap-course-head | 46.12% | +0.23 pp | +0.49% | +0.098 pp | -0.50 pp | 4 |
| overlap-depth | 45.29% | +1.06 pp | +2.34% | +1.25 pp | -1.70 pp | 3 |
| overlap-examples | 43.54% | +2.80 pp | +6.43% | +5.07 pp | +0.42 pp | 5 |
| overlap-examples-head | 45.58% | +0.76 pp | +1.68% | -0.10 pp | +1.64 pp | 4 |
| overlap-head | 45.79% | +0.55 pp | +1.21% | -0.13 pp | +0.56 pp | 3 |

| Region | Archive | Candidate | Dice change | Precision change | Recall change |
| --- | --- | --- | --- | --- | --- |
| T01 | 31.31% | 34.45% | +3.14 pp | +5.03 pp | -2.51 pp |
| T24 | 57.92% | 63.93% | +6.01 pp | +2.08 pp | +9.89 pp |
| T28 | 49.66% | 49.95% | +0.29 pp | +6.75 pp | -1.63 pp |
| T32 | 33.29% | 35.74% | +2.45 pp | +2.53 pp | -2.12 pp |
| T40 | 45.75% | 47.65% | +1.90 pp | +10.68 pp | -3.37 pp |

| Field | Region | Archive | Candidate | Dice change | Precision | Recall | Longest omission change (nm) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T05 | T01 | 19.10% | 23.11% | +4.01 pp | 17.67% | 33.42% | -19.7 |
| T11 | T01 | 48.27% | 50.09% | +1.81 pp | 42.18% | 61.64% | +54.3 |
| T17 | T01 | 26.55% | 30.14% | +3.58 pp | 32.96% | 27.76% | -375.3 |
| T26 | T24 | 57.92% | 63.93% | +6.01 pp | 62.19% | 65.78% | +102.2 |
| T28 | T28 | 49.66% | 49.95% | +0.29 pp | 74.37% | 37.60% | -63.9 |
| T38 | T32 | 30.65% | 33.00% | +2.36 pp | 20.59% | 83.08% | +165.6 |
| T39 | T32 | 35.93% | 38.48% | +2.55 pp | 30.24% | 52.89% | -71.4 |
| T44 | T40 | 47.49% | 51.02% | +3.53 pp | 53.73% | 48.56% | -9.3 |
| T46 | T40 | 44.01% | 44.29% | +0.28 pp | 61.00% | 34.77% | -142.2 |

Positive omission changes mean longer missed stretches along the drawing. The microscope scale converts lengths to nanometres. These values do not measure membrane thickness.

**Next question** · Does depth improve faint reach and continuity at matched precision across both grid spacings without sacrificing route choice or T40-like recall?

## overlap-course-head

2026-12-17 08:02:43 UTC · Additional registered candidate · [Protocol](experiments/five-joint-t28-0/protocol.md) · [All scores](experiments/five-joint-t28-0/results.json)

I predict examples-head will retain a positive five-region overlap Dice gain over head and examples and has the best chance of clearing all controls. Its original-grid Dice was 0.410273, with gains of 0.005466 from adding examples last and 0.034682 from adding head last. Its minimum gain is the largest among admitted cells. The examples-head interaction remains positive across all four conditioning contexts (+0.001604 to +0.003204). I expect the incremental gains from course and depth to be less reproducible.

| Control | Control Dice | Dice gain | Relative | Precision change | Recall change | Wins |
| --- | --- | --- | --- | --- | --- | --- |
| overlap-archive | 43.59% | +2.53 pp | +5.81% | +5.32 pp | +0.55 pp | 4 |
| overlap-linear | 43.60% | +2.51 pp | +5.76% | +5.25 pp | +0.58 pp | 4 |
| overlap-course | 44.20% | +1.91 pp | +4.33% | +4.95 pp | -0.068 pp | 4 |
| overlap-depth | 45.29% | +0.83 pp | +1.84% | +1.16 pp | -1.21 pp | 3 |
| overlap-examples | 43.54% | +2.57 pp | +5.91% | +4.97 pp | +0.92 pp | 4 |
| overlap-head | 45.79% | +0.33 pp | +0.71% | -0.23 pp | +1.05 pp | 3 |

| Region | Archive | Candidate | Dice change | Precision change | Recall change |
| --- | --- | --- | --- | --- | --- |
| T01 | 31.31% | 34.43% | +3.12 pp | +4.56 pp | -0.36 pp |
| T24 | 57.92% | 63.55% | +5.63 pp | -0.58 pp | +12.27 pp |
| T28 | 49.66% | 51.68% | +2.02 pp | +7.52 pp | +0.15 pp |
| T32 | 33.29% | 35.64% | +2.35 pp | +2.70 pp | -2.30 pp |
| T40 | 45.75% | 45.29% | -0.47 pp | +12.38 pp | -7.01 pp |

| Field | Region | Archive | Candidate | Dice change | Precision | Recall | Longest omission change (nm) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T05 | T01 | 19.10% | 23.32% | +4.21 pp | 16.53% | 39.54% | -139.3 |
| T11 | T01 | 48.27% | 49.96% | +1.69 pp | 41.70% | 62.32% | +55.5 |
| T17 | T01 | 26.55% | 30.02% | +3.47 pp | 33.18% | 27.42% | -342.7 |
| T26 | T24 | 57.92% | 63.55% | +5.63 pp | 59.53% | 68.16% | +84.1 |
| T28 | T28 | 49.66% | 51.68% | +2.02 pp | 75.14% | 39.38% | -251.8 |
| T38 | T32 | 30.65% | 33.15% | +2.50 pp | 20.59% | 84.97% | +65.5 |
| T39 | T32 | 35.93% | 38.13% | +2.20 pp | 30.58% | 50.62% | +68.5 |
| T44 | T40 | 47.49% | 48.34% | +0.85 pp | 52.28% | 44.95% | +94.3 |
| T46 | T40 | 44.01% | 42.23% | -1.78 pp | 65.86% | 31.08% | +89.9 |

Positive omission changes mean longer missed stretches along the drawing. The microscope scale converts lengths to nanometres. These values do not measure membrane thickness.

**Next question** · Does depth improve faint reach and continuity at matched precision across both grid spacings without sacrificing route choice or T40-like recall?

## overlap-depth-examples-head

2026-12-17 08:02:43 UTC · Additional registered candidate · [Protocol](experiments/five-joint-t28-0/protocol.md) · [All scores](experiments/five-joint-t28-0/results.json)

I predict examples-head will retain a positive five-region overlap Dice gain over head and examples and has the best chance of clearing all controls. Its original-grid Dice was 0.410273, with gains of 0.005466 from adding examples last and 0.034682 from adding head last. Its minimum gain is the largest among admitted cells. The examples-head interaction remains positive across all four conditioning contexts (+0.001604 to +0.003204). I expect the incremental gains from course and depth to be less reproducible.

| Control | Control Dice | Dice gain | Relative | Precision change | Recall change | Wins |
| --- | --- | --- | --- | --- | --- | --- |
| overlap-archive | 43.59% | +4.66 pp | +10.68% | +9.36 pp | +2.44 pp | 4 |
| overlap-linear | 43.60% | +4.64 pp | +10.63% | +9.30 pp | +2.47 pp | 4 |
| overlap-course | 44.20% | +4.04 pp | +9.13% | +8.99 pp | +1.83 pp | 4 |
| overlap-depth | 45.29% | +2.95 pp | +6.52% | +5.20 pp | +0.69 pp | 5 |
| overlap-depth-examples | 45.88% | +2.36 pp | +5.14% | +3.80 pp | +1.09 pp | 5 |
| overlap-depth-head | 47.66% | +0.59 pp | +1.23% | +0.84 pp | -0.29 pp | 4 |
| overlap-examples | 43.54% | +4.70 pp | +10.79% | +9.02 pp | +2.81 pp | 4 |
| overlap-examples-head | 45.58% | +2.66 pp | +5.84% | +3.85 pp | +4.03 pp | 4 |
| overlap-head | 45.79% | +2.45 pp | +5.35% | +3.82 pp | +2.95 pp | 4 |

| Region | Archive | Candidate | Dice change | Precision change | Recall change |
| --- | --- | --- | --- | --- | --- |
| T01 | 31.31% | 39.21% | +7.90 pp | +4.01 pp | +14.12 pp |
| T24 | 57.92% | 65.58% | +7.66 pp | +4.34 pp | +10.86 pp |
| T28 | 49.66% | 58.23% | +8.57 pp | +6.64 pp | +8.66 pp |
| T32 | 33.29% | 37.97% | +4.68 pp | +4.55 pp | -5.78 pp |
| T40 | 45.75% | 40.21% | -5.54 pp | +27.28 pp | -15.65 pp |

| Field | Region | Archive | Candidate | Dice change | Precision | Recall | Longest omission change (nm) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T05 | T01 | 19.10% | 29.56% | +10.45 pp | 21.41% | 47.71% | +160.0 |
| T11 | T01 | 48.27% | 46.46% | -1.81 pp | 37.48% | 61.12% | -121.0 |
| T17 | T01 | 26.55% | 41.62% | +15.07 pp | 30.87% | 63.89% | -902.9 |
| T26 | T24 | 57.92% | 65.58% | +7.66 pp | 64.45% | 66.74% | -261.1 |
| T28 | T28 | 49.66% | 58.23% | +8.57 pp | 74.26% | 47.89% | -1100.9 |
| T38 | T32 | 30.65% | 35.86% | +5.21 pp | 23.89% | 71.84% | +57.6 |
| T39 | T32 | 35.93% | 40.08% | +4.15 pp | 30.97% | 56.81% | -884.2 |
| T44 | T40 | 47.49% | 56.59% | +9.10 pp | 78.05% | 44.38% | -164.5 |
| T46 | T40 | 44.01% | 23.84% | -20.17 pp | 69.88% | 14.37% | -6.0 |

Positive omission changes mean longer missed stretches along the drawing. The microscope scale converts lengths to nanometres. These values do not measure membrane thickness.

**Next question** · Does depth improve faint reach and continuity at matched precision across both grid spacings without sacrificing route choice or T40-like recall?

## overlap-depth-head

2026-12-17 08:02:43 UTC · Additional registered candidate · [Protocol](experiments/five-joint-t28-0/protocol.md) · [All scores](experiments/five-joint-t28-0/results.json)

I predict examples-head will retain a positive five-region overlap Dice gain over head and examples and has the best chance of clearing all controls. Its original-grid Dice was 0.410273, with gains of 0.005466 from adding examples last and 0.034682 from adding head last. Its minimum gain is the largest among admitted cells. The examples-head interaction remains positive across all four conditioning contexts (+0.001604 to +0.003204). I expect the incremental gains from course and depth to be less reproducible.

| Control | Control Dice | Dice gain | Relative | Precision change | Recall change | Wins |
| --- | --- | --- | --- | --- | --- | --- |
| overlap-archive | 43.59% | +4.07 pp | +9.34% | +8.52 pp | +2.73 pp | 4 |
| overlap-linear | 43.60% | +4.05 pp | +9.29% | +8.46 pp | +2.76 pp | 4 |
| overlap-course | 44.20% | +3.45 pp | +7.81% | +8.15 pp | +2.11 pp | 4 |
| overlap-depth | 45.29% | +2.37 pp | +5.23% | +4.36 pp | +0.98 pp | 5 |
| overlap-examples | 43.54% | +4.11 pp | +9.44% | +8.18 pp | +3.10 pp | 4 |
| overlap-head | 45.79% | +1.86 pp | +4.07% | +2.98 pp | +3.24 pp | 4 |

| Region | Archive | Candidate | Dice change | Precision change | Recall change |
| --- | --- | --- | --- | --- | --- |
| T01 | 31.31% | 38.86% | +7.55 pp | +3.31 pp | +15.29 pp |
| T24 | 57.92% | 64.29% | +6.37 pp | +2.03 pp | +10.70 pp |
| T28 | 49.66% | 58.17% | +8.51 pp | +5.91 pp | +8.88 pp |
| T32 | 33.29% | 38.17% | +4.88 pp | +4.55 pp | -4.08 pp |
| T40 | 45.75% | 38.79% | -6.96 pp | +26.83 pp | -17.13 pp |

| Field | Region | Archive | Candidate | Dice change | Precision | Recall | Longest omission change (nm) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T05 | T01 | 19.10% | 28.92% | +9.81 pp | 20.59% | 48.53% | +232.6 |
| T11 | T01 | 48.27% | 46.21% | -2.07 pp | 36.71% | 62.33% | -131.3 |
| T17 | T01 | 26.55% | 41.45% | +14.90 pp | 30.35% | 65.34% | -907.3 |
| T26 | T24 | 57.92% | 64.29% | +6.37 pp | 62.14% | 66.59% | -263.8 |
| T28 | T28 | 49.66% | 58.17% | +8.51 pp | 73.53% | 48.12% | -1030.8 |
| T38 | T32 | 30.65% | 35.73% | +5.08 pp | 23.51% | 74.37% | +45.9 |
| T39 | T32 | 35.93% | 40.61% | +4.68 pp | 31.34% | 57.67% | -961.5 |
| T44 | T40 | 47.49% | 54.33% | +6.84 pp | 77.44% | 41.84% | -122.5 |
| T46 | T40 | 44.01% | 23.26% | -20.75 pp | 69.58% | 13.97% | +50.0 |

Positive omission changes mean longer missed stretches along the drawing. The microscope scale converts lengths to nanometres. These values do not measure membrane thickness.

**Next question** · Does depth improve faint reach and continuity at matched precision across both grid spacings without sacrificing route choice or T40-like recall?

## overlap-examples-head

2026-12-17 08:02:43 UTC · Primary candidate · [Protocol](experiments/five-joint-t28-0/protocol.md) · [All scores](experiments/five-joint-t28-0/results.json)

I predict examples-head will retain a positive five-region overlap Dice gain over head and examples and has the best chance of clearing all controls. Its original-grid Dice was 0.410273, with gains of 0.005466 from adding examples last and 0.034682 from adding head last. Its minimum gain is the largest among admitted cells. The examples-head interaction remains positive across all four conditioning contexts (+0.001604 to +0.003204). I expect the incremental gains from course and depth to be less reproducible.

| Control | Control Dice | Dice gain | Relative | Precision change | Recall change | Wins |
| --- | --- | --- | --- | --- | --- | --- |
| overlap-archive | 43.59% | +2.00 pp | +4.58% | +5.52 pp | -1.59 pp | 4 |
| overlap-linear | 43.60% | +1.98 pp | +4.53% | +5.45 pp | -1.56 pp | 4 |
| overlap-course | 44.20% | +1.38 pp | +3.12% | +5.15 pp | -2.21 pp | 4 |
| overlap-depth | 45.29% | +0.29 pp | +0.65% | +1.36 pp | -3.34 pp | 2 |
| overlap-examples | 43.54% | +2.04 pp | +4.68% | +5.17 pp | -1.22 pp | 4 |
| overlap-head | 45.79% | -0.21 pp | -0.46% | -0.027 pp | -1.08 pp | 2 |

| Region | Archive | Candidate | Dice change | Precision change | Recall change |
| --- | --- | --- | --- | --- | --- |
| T01 | 31.31% | 34.49% | +3.18 pp | +5.52 pp | -2.81 pp |
| T24 | 57.92% | 63.62% | +5.70 pp | +3.35 pp | +7.89 pp |
| T28 | 49.66% | 48.40% | -1.26 pp | +6.98 pp | -3.42 pp |
| T32 | 33.29% | 34.22% | +0.93 pp | +1.84 pp | -6.31 pp |
| T40 | 45.75% | 47.19% | +1.44 pp | +9.89 pp | -3.29 pp |

| Field | Region | Archive | Candidate | Dice change | Precision | Recall | Longest omission change (nm) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T05 | T01 | 19.10% | 23.30% | +4.19 pp | 17.81% | 33.68% | +35.3 |
| T11 | T01 | 48.27% | 49.96% | +1.69 pp | 42.19% | 61.24% | +70.6 |
| T17 | T01 | 26.55% | 30.20% | +3.65 pp | 34.29% | 26.98% | -373.5 |
| T26 | T24 | 57.92% | 63.62% | +5.70 pp | 63.46% | 63.78% | +137.4 |
| T28 | T28 | 49.66% | 48.40% | -1.26 pp | 74.60% | 35.81% | -49.5 |
| T38 | T32 | 30.65% | 32.27% | +1.63 pp | 20.20% | 80.24% | +115.2 |
| T39 | T32 | 35.93% | 36.16% | +0.23 pp | 29.25% | 47.35% | +153.0 |
| T44 | T40 | 47.49% | 51.08% | +3.59 pp | 52.38% | 49.85% | -53.9 |
| T46 | T40 | 44.01% | 43.29% | -0.72 pp | 60.77% | 33.62% | -29.4 |

Positive omission changes mean longer missed stretches along the drawing. The microscope scale converts lengths to nanometres. These values do not measure membrane thickness.

**Next question** · Does depth improve faint reach and continuity at matched precision across both grid spacings without sacrificing route choice or T40-like recall?

## overlap-foreground

2026-12-17 13:06:39 UTC · Primary candidate · [Protocol](experiments/foreground-five-nonlinear-head-grids/protocol.md) · [All scores](experiments/foreground-five-nonlinear-head-grids/results.json)

Centerline minus matched-foreground mean longest omission will be strictly negative on the overlap grid, averaging paired field differences within regions and then weighting all five regions equally. General positive supervision could instead produce equivalent or better foreground recovery.

| Control | Control Dice | Dice gain | Relative | Precision change | Recall change | Wins |
| --- | --- | --- | --- | --- | --- | --- |
| overlap-archive | 43.59% | +2.46 pp | +5.65% | +5.12 pp | +0.69 pp | 4 |
| overlap-linear | 43.60% | +2.45 pp | +5.61% | +5.05 pp | +0.72 pp | 4 |
| overlap-unchanged | 45.79% | +0.26 pp | +0.56% | -0.43 pp | +1.19 pp | 3 |
| overlap-centerline | 46.78% | -0.73 pp | -1.55% | -0.83 pp | -0.86 pp | 0 |

| Region | Archive | Candidate | Dice change | Precision change | Recall change |
| --- | --- | --- | --- | --- | --- |
| T01 | 31.31% | 33.75% | +2.44 pp | +5.73 pp | -4.18 pp |
| T24 | 57.92% | 63.06% | +5.14 pp | -1.28 pp | +12.05 pp |
| T28 | 49.66% | 53.98% | +4.32 pp | +5.07 pp | +3.69 pp |
| T32 | 33.29% | 35.20% | +1.91 pp | +1.59 pp | +0.42 pp |
| T40 | 45.75% | 44.26% | -1.49 pp | +14.48 pp | -8.55 pp |

| Field | Region | Archive | Candidate | Dice change | Precision | Recall | Longest omission change (nm) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T05 | T01 | 19.10% | 23.17% | +4.07 pp | 17.54% | 34.10% | +120.5 |
| T11 | T01 | 48.27% | 49.93% | +1.66 pp | 42.76% | 60.00% | +86.2 |
| T17 | T01 | 26.55% | 28.16% | +1.60 pp | 34.62% | 23.73% | -163.7 |
| T26 | T24 | 57.92% | 63.06% | +5.14 pp | 58.83% | 67.94% | +123.2 |
| T28 | T28 | 49.66% | 53.98% | +4.32 pp | 72.69% | 42.93% | -255.1 |
| T38 | T32 | 30.65% | 32.24% | +1.60 pp | 19.86% | 85.55% | +33.0 |
| T39 | T32 | 35.93% | 38.16% | +2.22 pp | 29.07% | 55.50% | -649.4 |
| T44 | T40 | 47.49% | 48.27% | +0.78 pp | 52.49% | 44.68% | +88.1 |
| T46 | T40 | 44.01% | 40.25% | -3.76 pp | 69.85% | 28.27% | +262.6 |

Positive omission changes mean longer missed stretches along the drawing. The microscope scale converts lengths to nanometres. These values do not measure membrane thickness.

**Next question** · Propose · Repeat the paired centerline versus foreground comparison across independently randomized training draws and matched initialization seeds. Prespecify equal-region overlap longest omission as primary, with five-region Dice, original-grid interaction, T40 and all registered secondary metrics retained.

## CoFi · protected

2026-12-17 13:19:55 UTC · Primary candidate · [Protocol](experiments/cofi-lung/protocol.md) · [All scores](experiments/cofi-lung/results.json)

Protecting rejected foreground from negative sampling will shorten final longest missed lengths versus source filtering, especially where source negatives occupy missed intervals. Lower intermediate coverage can still produce better final masks.

| Control | Control Dice | Dice gain | Relative | Precision change | Recall change | Wins |
| --- | --- | --- | --- | --- | --- | --- |
| overlap-archive | 43.59% | -36.50 pp | -83.74% | -39.24 pp | -34.47 pp | 0 |
| overlap-tanh | 45.79% | -38.70 pp | -84.52% | -44.79 pp | -33.97 pp | 0 |
| coarse | 11.17% | -4.08 pp | -36.55% | -14.70 pp | +5.94 pp | 1 |
| source | 7.29% | -0.20 pp | -2.76% | +0.41 pp | -0.13 pp | 2 |
| unpruned | 15.10% | -8.01 pp | -53.06% | -4.66 pp | -26.44 pp | 1 |

| Region | Archive | Candidate | Dice change | Precision change | Recall change |
| --- | --- | --- | --- | --- | --- |
| T01 | 31.31% | 4.72% | -26.59 pp | -22.76 pp | -21.48 pp |
| T24 | 57.92% | 24.81% | -33.12 pp | -43.17 pp | -9.55 pp |
| T28 | 49.66% | 0.18% | -49.47 pp | -64.46 pp | -39.14 pp |
| T32 | 33.29% | 3.47% | -29.82 pp | -20.73 pp | -61.16 pp |
| T40 | 45.75% | 2.26% | -43.49 pp | -45.11 pp | -41.04 pp |

| Field | Region | Archive | Candidate | Dice change | Precision | Recall | Longest omission change (nm) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T05 | T01 | 19.10% | 0.00% | -19.10 pp | 0.00% | 0.00% | +2554.7 |
| T11 | T01 | 48.27% | 8.45% | -39.82 pp | 4.55% | 59.12% | +216.4 |
| T17 | T01 | 26.55% | 5.70% | -20.85 pp | 4.91% | 6.81% | +162.4 |
| T26 | T24 | 57.92% | 24.81% | -33.12 pp | 16.94% | 46.33% | +1552.4 |
| T28 | T28 | 49.66% | 0.18% | -49.47 pp | 3.16% | 0.09% | +4700.4 |
| T38 | T32 | 30.65% | 6.94% | -23.71 pp | 4.30% | 17.89% | +3102.4 |
| T39 | T32 | 35.93% | 0.00% | -35.93 pp | 0.00% | 0.00% | +3270.5 |
| T44 | T40 | 47.49% | 4.53% | -42.96 pp | 3.16% | 7.99% | +2088.4 |
| T46 | T40 | 44.01% | 0.00% | -44.01 pp | 0.00% | 0.00% | +1524.8 |

Positive omission changes mean longer missed stretches along the drawing. The microscope scale converts lengths to nanometres. These values do not measure membrane thickness.

**Next question** · Propose · Train the coarse recognizer with a feature-fusion head that bilinearly aligns shallow, intermediate and deep encoder maps to the prediction grid, projects each to equal width and concatenates them before classification. Prespecify repeated group-disjoint support draws and paired initialization seeds. Change only the feature inputs to the head.

## overlap-centerline-course-depth-examples-head

2026-12-17 14:58:48 UTC · Primary candidate · [Protocol](experiments/centerline-joint-t28-0/protocol.md) · [All scores](experiments/centerline-joint-t28-0/results.json)

Predict positive complementarity for the full primary. Dice should exceed the additive reference of 0.49384, mean omission shortening should exceed 158.48 nm relative to its parent, and faint-reach improvement should exceed the objective-alone improvement, with improved route preference. Report signed interactions for every admitted combination.

| Control | Control Dice | Dice gain | Relative | Precision change | Recall change | Wins |
| --- | --- | --- | --- | --- | --- | --- |
| overlap-archive | 43.59% | +5.22 pp | +11.98% | +9.97 pp | +2.49 pp | 4 |
| overlap-linear | 43.60% | +5.20 pp | +11.93% | +9.90 pp | +2.52 pp | 4 |
| overlap-head | 45.79% | +3.02 pp | +6.59% | +4.42 pp | +2.99 pp | 4 |
| overlap-centerline | 46.78% | +2.03 pp | +4.34% | +4.02 pp | +0.94 pp | 4 |
| overlap-course-depth-examples-head | 48.40% | +0.41 pp | +0.84% | +0.78 pp | +0.17 pp | 2 |
| overlap-centerline-depth-examples-head | 48.64% | +0.16 pp | +0.33% | +0.13 pp | +0.18 pp | 3 |
| overlap-centerline-course-examples-head | 47.39% | +1.42 pp | +2.99% | +2.85 pp | +1.59 pp | 3 |
| overlap-centerline-course-depth-head | 48.08% | +0.73 pp | +1.52% | +1.48 pp | -0.98 pp | 4 |

| Region | Archive | Candidate | Dice change | Precision change | Recall change |
| --- | --- | --- | --- | --- | --- |
| T01 | 31.31% | 39.47% | +8.16 pp | +4.65 pp | +13.41 pp |
| T24 | 57.92% | 64.07% | +6.15 pp | +7.28 pp | +5.18 pp |
| T28 | 49.66% | 59.03% | +9.37 pp | +6.53 pp | +9.80 pp |
| T32 | 33.29% | 38.47% | +5.18 pp | +4.44 pp | -2.74 pp |
| T40 | 45.75% | 42.99% | -2.76 pp | +26.93 pp | -13.22 pp |

| Field | Region | Archive | Candidate | Dice change | Precision | Recall | Longest omission change (nm) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T05 | T01 | 19.10% | 29.35% | +10.25 pp | 20.81% | 49.82% | +47.1 |
| T11 | T01 | 48.27% | 46.01% | -2.26 pp | 38.09% | 58.09% | -77.2 |
| T17 | T01 | 26.55% | 43.05% | +16.50 pp | 32.79% | 62.68% | -902.3 |
| T26 | T24 | 57.92% | 64.07% | +6.15 pp | 67.39% | 61.06% | -198.8 |
| T28 | T28 | 49.66% | 59.03% | +9.37 pp | 74.15% | 49.03% | -1097.7 |
| T38 | T32 | 30.65% | 35.62% | +4.98 pp | 23.54% | 73.17% | +101.0 |
| T39 | T32 | 35.93% | 41.32% | +5.39 pp | 31.10% | 61.56% | -983.8 |
| T44 | T40 | 47.49% | 58.50% | +11.00 pp | 79.06% | 46.42% | -157.6 |
| T46 | T40 | 44.01% | 27.48% | -16.53 pp | 68.16% | 17.21% | -52.9 |

Positive omission changes mean longer missed stretches along the drawing. The microscope scale converts lengths to nanometres. These values do not measure membrane thickness.

**Next question** · Propose · Run one paired, multi-seed objective comparison across all six combinations on independent drawings, preregistering the full primary and regional recall safeguards.

## overlap-centerline-course-depth-head

2026-12-17 14:58:48 UTC · Additional registered candidate · [Protocol](experiments/centerline-joint-t28-0/protocol.md) · [All scores](experiments/centerline-joint-t28-0/results.json)

Predict positive complementarity for the full primary. Dice should exceed the additive reference of 0.49384, mean omission shortening should exceed 158.48 nm relative to its parent, and faint-reach improvement should exceed the objective-alone improvement, with improved route preference. Report signed interactions for every admitted combination.

| Control | Control Dice | Dice gain | Relative | Precision change | Recall change | Wins |
| --- | --- | --- | --- | --- | --- | --- |
| overlap-archive | 43.59% | +4.49 pp | +10.30% | +8.49 pp | +3.46 pp | 4 |
| overlap-linear | 43.60% | +4.47 pp | +10.25% | +8.42 pp | +3.49 pp | 4 |
| overlap-head | 45.79% | +2.28 pp | +4.99% | +2.95 pp | +3.97 pp | 4 |
| overlap-centerline | 46.78% | +1.30 pp | +2.78% | +2.54 pp | +1.91 pp | 4 |
| overlap-course-depth-head | 48.09% | -0.010 pp | -0.021% | -0.23 pp | +0.55 pp | 1 |
| overlap-course-depth-examples-head | 48.40% | -0.32 pp | -0.67% | -0.70 pp | +1.15 pp | 1 |
| overlap-centerline-depth-head | 48.02% | +0.053 pp | +0.11% | -0.21 pp | +0.29 pp | 1 |
| overlap-centerline-course-head | 46.81% | +1.26 pp | +2.70% | +2.76 pp | +1.28 pp | 4 |

| Region | Archive | Candidate | Dice change | Precision change | Recall change |
| --- | --- | --- | --- | --- | --- |
| T01 | 31.31% | 39.02% | +7.71 pp | +3.46 pp | +16.15 pp |
| T24 | 57.92% | 63.86% | +5.93 pp | +4.81 pp | +6.94 pp |
| T28 | 49.66% | 59.33% | +9.68 pp | +4.17 pp | +11.33 pp |
| T32 | 33.29% | 38.41% | +5.12 pp | +4.19 pp | -1.03 pp |
| T40 | 45.75% | 39.76% | -5.99 pp | +25.82 pp | -16.07 pp |

| Field | Region | Archive | Candidate | Dice change | Precision | Recall | Longest omission change (nm) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T05 | T01 | 19.10% | 28.79% | +9.69 pp | 19.89% | 52.12% | -18.7 |
| T11 | T01 | 48.27% | 46.23% | -2.05 pp | 37.43% | 60.42% | -134.1 |
| T17 | T01 | 26.55% | 42.04% | +15.49 pp | 30.79% | 66.27% | -923.6 |
| T26 | T24 | 57.92% | 63.86% | +5.93 pp | 64.92% | 62.83% | -230.8 |
| T28 | T28 | 49.66% | 59.33% | +9.68 pp | 71.79% | 50.56% | -1062.3 |
| T38 | T32 | 30.65% | 35.07% | +4.42 pp | 22.84% | 75.42% | +24.9 |
| T39 | T32 | 35.93% | 41.75% | +5.82 pp | 31.29% | 62.72% | -995.8 |
| T44 | T40 | 47.49% | 55.43% | +7.94 pp | 77.05% | 43.29% | -147.8 |
| T46 | T40 | 44.01% | 24.08% | -19.93 pp | 67.96% | 14.63% | -39.5 |

Positive omission changes mean longer missed stretches along the drawing. The microscope scale converts lengths to nanometres. These values do not measure membrane thickness.

**Next question** · Propose · Run one paired, multi-seed objective comparison across all six combinations on independent drawings, preregistering the full primary and regional recall safeguards.

## overlap-centerline-course-examples-head

2026-12-17 14:58:48 UTC · Additional registered candidate · [Protocol](experiments/centerline-joint-t28-0/protocol.md) · [All scores](experiments/centerline-joint-t28-0/results.json)

Predict positive complementarity for the full primary. Dice should exceed the additive reference of 0.49384, mean omission shortening should exceed 158.48 nm relative to its parent, and faint-reach improvement should exceed the objective-alone improvement, with improved route preference. Report signed interactions for every admitted combination.

| Control | Control Dice | Dice gain | Relative | Precision change | Recall change | Wins |
| --- | --- | --- | --- | --- | --- | --- |
| overlap-archive | 43.59% | +3.80 pp | +8.73% | +7.12 pp | +0.90 pp | 5 |
| overlap-linear | 43.60% | +3.79 pp | +8.68% | +7.05 pp | +0.93 pp | 5 |
| overlap-head | 45.79% | +1.60 pp | +3.49% | +1.58 pp | +1.41 pp | 5 |
| overlap-centerline | 46.78% | +0.61 pp | +1.31% | +1.17 pp | -0.65 pp | 4 |
| overlap-course-examples-head | 46.34% | +1.05 pp | +2.26% | +1.70 pp | +0.85 pp | 4 |
| overlap-course-depth-examples-head | 48.40% | -1.01 pp | -2.08% | -2.07 pp | -1.42 pp | 1 |
| overlap-centerline-examples-head | 46.94% | +0.45 pp | +0.95% | -0.081 pp | +0.62 pp | 4 |
| overlap-centerline-course-head | 46.81% | +0.58 pp | +1.23% | +1.39 pp | -1.28 pp | 4 |

| Region | Archive | Candidate | Dice change | Precision change | Recall change |
| --- | --- | --- | --- | --- | --- |
| T01 | 31.31% | 35.82% | +4.51 pp | +6.76 pp | -1.73 pp |
| T24 | 57.92% | 64.12% | +6.20 pp | +2.11 pp | +10.25 pp |
| T28 | 49.66% | 54.56% | +4.91 pp | +7.73 pp | +3.53 pp |
| T32 | 33.29% | 36.48% | +3.19 pp | +3.05 pp | +0.066 pp |
| T40 | 45.75% | 45.97% | +0.22 pp | +15.94 pp | -7.61 pp |

| Field | Region | Archive | Candidate | Dice change | Precision | Recall | Longest omission change (nm) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T05 | T01 | 19.10% | 23.83% | +4.72 pp | 18.28% | 34.20% | -7.0 |
| T11 | T01 | 48.27% | 51.06% | +2.78 pp | 43.84% | 61.12% | +67.0 |
| T17 | T01 | 26.55% | 32.58% | +6.03 pp | 35.90% | 29.83% | -477.3 |
| T26 | T24 | 57.92% | 64.12% | +6.20 pp | 62.22% | 66.14% | -74.0 |
| T28 | T28 | 49.66% | 54.56% | +4.91 pp | 75.35% | 42.76% | -827.5 |
| T38 | T32 | 30.65% | 33.36% | +2.72 pp | 20.69% | 86.06% | +23.4 |
| T39 | T32 | 35.93% | 39.60% | +3.66 pp | 31.17% | 54.28% | -440.0 |
| T44 | T40 | 47.49% | 49.41% | +1.92 pp | 56.12% | 44.13% | +125.0 |
| T46 | T40 | 44.01% | 42.53% | -1.48 pp | 69.13% | 30.71% | +83.1 |

Positive omission changes mean longer missed stretches along the drawing. The microscope scale converts lengths to nanometres. These values do not measure membrane thickness.

**Next question** · Propose · Run one paired, multi-seed objective comparison across all six combinations on independent drawings, preregistering the full primary and regional recall safeguards.

## overlap-centerline-course-head

2026-12-17 14:58:48 UTC · Additional registered candidate · [Protocol](experiments/centerline-joint-t28-0/protocol.md) · [All scores](experiments/centerline-joint-t28-0/results.json)

Predict positive complementarity for the full primary. Dice should exceed the additive reference of 0.49384, mean omission shortening should exceed 158.48 nm relative to its parent, and faint-reach improvement should exceed the objective-alone improvement, with improved route preference. Report signed interactions for every admitted combination.

| Control | Control Dice | Dice gain | Relative | Precision change | Recall change | Wins |
| --- | --- | --- | --- | --- | --- | --- |
| overlap-archive | 43.59% | +3.23 pp | +7.40% | +5.72 pp | +2.18 pp | 4 |
| overlap-linear | 43.60% | +3.21 pp | +7.36% | +5.66 pp | +2.21 pp | 4 |
| overlap-head | 45.79% | +1.02 pp | +2.23% | +0.18 pp | +2.69 pp | 4 |
| overlap-centerline | 46.78% | +0.037 pp | +0.078% | -0.22 pp | +0.63 pp | 3 |
| overlap-course-head | 46.12% | +0.70 pp | +1.51% | +0.41 pp | +1.63 pp | 4 |
| overlap-course-depth-examples-head | 48.40% | -1.59 pp | -3.28% | -3.46 pp | -0.14 pp | 1 |

| Region | Archive | Candidate | Dice change | Precision change | Recall change |
| --- | --- | --- | --- | --- | --- |
| T01 | 31.31% | 35.56% | +4.25 pp | +5.99 pp | -0.69 pp |
| T24 | 57.92% | 63.61% | +5.69 pp | -0.76 pp | +12.64 pp |
| T28 | 49.66% | 55.03% | +5.38 pp | +6.19 pp | +4.64 pp |
| T32 | 33.29% | 35.78% | +2.49 pp | +1.83 pp | +3.41 pp |
| T40 | 45.75% | 44.08% | -1.67 pp | +15.37 pp | -9.09 pp |

| Field | Region | Archive | Candidate | Dice change | Precision | Recall | Longest omission change (nm) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T05 | T01 | 19.10% | 23.83% | +4.73 pp | 17.61% | 36.84% | -96.8 |
| T11 | T01 | 48.27% | 50.54% | +2.26 pp | 42.82% | 61.64% | +65.3 |
| T17 | T01 | 26.55% | 32.30% | +5.75 pp | 35.25% | 29.81% | -479.5 |
| T26 | T24 | 57.92% | 63.61% | +5.69 pp | 59.35% | 68.52% | +109.0 |
| T28 | T28 | 49.66% | 55.03% | +5.38 pp | 73.81% | 43.87% | -394.3 |
| T38 | T32 | 30.65% | 32.25% | +1.60 pp | 19.69% | 89.02% | -48.8 |
| T39 | T32 | 35.93% | 39.32% | +3.38 pp | 29.74% | 58.01% | -846.1 |
| T44 | T40 | 47.49% | 48.59% | +1.10 pp | 53.74% | 44.35% | +111.6 |
| T46 | T40 | 44.01% | 39.57% | -4.44 pp | 70.37% | 27.53% | +271.7 |

Positive omission changes mean longer missed stretches along the drawing. The microscope scale converts lengths to nanometres. These values do not measure membrane thickness.

**Next question** · Propose · Run one paired, multi-seed objective comparison across all six combinations on independent drawings, preregistering the full primary and regional recall safeguards.

## overlap-centerline-depth-examples-head

2026-12-17 14:58:48 UTC · Additional registered candidate · [Protocol](experiments/centerline-joint-t28-0/protocol.md) · [All scores](experiments/centerline-joint-t28-0/results.json)

Predict positive complementarity for the full primary. Dice should exceed the additive reference of 0.49384, mean omission shortening should exceed 158.48 nm relative to its parent, and faint-reach improvement should exceed the objective-alone improvement, with improved route preference. Report signed interactions for every admitted combination.

| Control | Control Dice | Dice gain | Relative | Precision change | Recall change | Wins |
| --- | --- | --- | --- | --- | --- | --- |
| overlap-archive | 43.59% | +5.06 pp | +11.61% | +9.83 pp | +2.31 pp | 4 |
| overlap-linear | 43.60% | +5.04 pp | +11.56% | +9.77 pp | +2.34 pp | 4 |
| overlap-head | 45.79% | +2.85 pp | +6.23% | +4.29 pp | +2.81 pp | 4 |
| overlap-centerline | 46.78% | +1.87 pp | +3.99% | +3.89 pp | +0.76 pp | 4 |
| overlap-depth-examples-head | 48.24% | +0.40 pp | +0.84% | +0.47 pp | -0.13 pp | 4 |
| overlap-course-depth-examples-head | 48.40% | +0.25 pp | +0.51% | +0.65 pp | -0.009 pp | 2 |
| overlap-centerline-examples-head | 46.94% | +1.70 pp | +3.62% | +2.63 pp | +2.03 pp | 4 |
| overlap-centerline-depth-head | 48.02% | +0.62 pp | +1.30% | +1.14 pp | -0.86 pp | 3 |

| Region | Archive | Candidate | Dice change | Precision change | Recall change |
| --- | --- | --- | --- | --- | --- |
| T01 | 31.31% | 39.39% | +8.08 pp | +4.50 pp | +13.46 pp |
| T24 | 57.92% | 64.54% | +6.62 pp | +6.81 pp | +6.43 pp |
| T28 | 49.66% | 59.27% | +9.61 pp | +5.76 pp | +10.47 pp |
| T32 | 33.29% | 38.24% | +4.95 pp | +4.53 pp | -4.49 pp |
| T40 | 45.75% | 41.79% | -3.96 pp | +27.57 pp | -14.34 pp |

| Field | Region | Archive | Candidate | Dice change | Precision | Recall | Longest omission change (nm) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T05 | T01 | 19.10% | 29.45% | +10.35 pp | 21.02% | 49.19% | +5.3 |
| T11 | T01 | 48.27% | 45.93% | -2.34 pp | 37.87% | 58.36% | -127.1 |
| T17 | T01 | 26.55% | 42.78% | +16.23 pp | 32.34% | 63.19% | -906.7 |
| T26 | T24 | 57.92% | 64.54% | +6.62 pp | 66.92% | 62.32% | -197.9 |
| T28 | T28 | 49.66% | 59.27% | +9.61 pp | 73.38% | 49.71% | -1101.6 |
| T38 | T32 | 30.65% | 35.69% | +5.04 pp | 23.73% | 71.93% | +46.6 |
| T39 | T32 | 35.93% | 40.80% | +4.87 pp | 31.10% | 59.29% | -987.1 |
| T44 | T40 | 47.49% | 57.90% | +10.41 pp | 79.23% | 45.62% | -180.1 |
| T46 | T40 | 44.01% | 25.68% | -18.33 pp | 69.28% | 15.76% | -47.0 |

Positive omission changes mean longer missed stretches along the drawing. The microscope scale converts lengths to nanometres. These values do not measure membrane thickness.

**Next question** · Propose · Run one paired, multi-seed objective comparison across all six combinations on independent drawings, preregistering the full primary and regional recall safeguards.

## overlap-centerline-depth-head

2026-12-17 14:58:48 UTC · Additional registered candidate · [Protocol](experiments/centerline-joint-t28-0/protocol.md) · [All scores](experiments/centerline-joint-t28-0/results.json)

Predict positive complementarity for the full primary. Dice should exceed the additive reference of 0.49384, mean omission shortening should exceed 158.48 nm relative to its parent, and faint-reach improvement should exceed the objective-alone improvement, with improved route preference. Report signed interactions for every admitted combination.

| Control | Control Dice | Dice gain | Relative | Precision change | Recall change | Wins |
| --- | --- | --- | --- | --- | --- | --- |
| overlap-archive | 43.59% | +4.44 pp | +10.18% | +8.70 pp | +3.17 pp | 4 |
| overlap-linear | 43.60% | +4.42 pp | +10.13% | +8.63 pp | +3.20 pp | 4 |
| overlap-head | 45.79% | +2.23 pp | +4.87% | +3.15 pp | +3.68 pp | 4 |
| overlap-centerline | 46.78% | +1.25 pp | +2.66% | +2.75 pp | +1.62 pp | 4 |
| overlap-depth-head | 47.66% | +0.37 pp | +0.77% | +0.17 pp | +0.44 pp | 4 |
| overlap-course-depth-examples-head | 48.40% | -0.38 pp | -0.78% | -0.49 pp | +0.85 pp | 1 |

| Region | Archive | Candidate | Dice change | Precision change | Recall change |
| --- | --- | --- | --- | --- | --- |
| T01 | 31.31% | 39.05% | +7.74 pp | +3.68 pp | +15.35 pp |
| T24 | 57.92% | 63.89% | +5.97 pp | +4.90 pp | +6.93 pp |
| T28 | 49.66% | 59.84% | +10.19 pp | +4.05 pp | +12.13 pp |
| T32 | 33.29% | 38.46% | +5.17 pp | +4.31 pp | -1.59 pp |
| T40 | 45.75% | 38.86% | -6.89 pp | +26.53 pp | -16.96 pp |

| Field | Region | Archive | Candidate | Dice change | Precision | Recall | Longest omission change (nm) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T05 | T01 | 19.10% | 29.22% | +10.12 pp | 20.39% | 51.52% | +38.3 |
| T11 | T01 | 48.27% | 46.06% | -2.22 pp | 37.59% | 59.45% | -134.3 |
| T17 | T01 | 26.55% | 41.88% | +15.33 pp | 30.80% | 65.44% | -912.8 |
| T26 | T24 | 57.92% | 63.89% | +5.97 pp | 65.01% | 62.81% | +1.9 |
| T28 | T28 | 49.66% | 59.84% | +10.19 pp | 71.67% | 51.36% | -1258.5 |
| T38 | T32 | 30.65% | 35.28% | +4.63 pp | 23.08% | 74.85% | +28.6 |
| T39 | T32 | 35.93% | 41.64% | +5.71 pp | 31.31% | 62.17% | -984.7 |
| T44 | T40 | 47.49% | 54.77% | +7.28 pp | 77.45% | 42.37% | -147.3 |
| T46 | T40 | 44.01% | 22.95% | -21.06 pp | 68.99% | 13.77% | -4.6 |

Positive omission changes mean longer missed stretches along the drawing. The microscope scale converts lengths to nanometres. These values do not measure membrane thickness.

**Next question** · Propose · Run one paired, multi-seed objective comparison across all six combinations on independent drawings, preregistering the full primary and regional recall safeguards.

## overlap-split

2026-12-17 17:45:20 UTC · Primary candidate · [Protocol](experiments/five-split-depth/protocol.md) · [All scores](experiments/five-split-depth/results.json)

The fixed 8+8 split will beat the parent and every required comparator on unrounded equal-region overlap Dice. Against the parent, T38 and T46 recall will increase under both calibration rules, T46 Dice will improve, and neither T32 nor T40 will lose regional Dice. Reversed assignment will retain a positive gain over the parent.

| Control | Control Dice | Dice gain | Relative | Precision change | Recall change | Wins |
| --- | --- | --- | --- | --- | --- | --- |
| overlap-centerline-course-depth-examples-head | 48.81% | +2.97 pp | +6.08% | +2.72 pp | +1.60 pp | 5 |
| overlap-archive | 43.59% | +8.19 pp | +18.78% | +12.69 pp | +4.09 pp | 5 |
| overlap-linear | 43.60% | +8.17 pp | +18.73% | +12.62 pp | +4.12 pp | 5 |
| overlap-head | 45.79% | +5.98 pp | +13.06% | +7.15 pp | +4.59 pp | 5 |
| overlap-centerline | 46.78% | +5.00 pp | +10.68% | +6.74 pp | +2.54 pp | 5 |
| overlap-course-depth-examples-head | 48.40% | +3.37 pp | +6.97% | +3.50 pp | +1.77 pp | 5 |
| overlap-centerline-depth-examples-head | 48.64% | +3.13 pp | +6.43% | +2.86 pp | +1.78 pp | 4 |
| overlap-centerline-course-examples-head | 47.39% | +4.38 pp | +9.25% | +5.57 pp | +3.19 pp | 5 |
| overlap-centerline-course-depth-head | 48.08% | +3.70 pp | +7.69% | +4.20 pp | +0.62 pp | 4 |
| overlap-early | 51.34% | +0.43 pp | +0.83% | +2.35 pp | -1.28 pp | 3 |
| overlap-late | 52.30% | -0.53 pp | -1.02% | -3.23 pp | +0.65 pp | 2 |

| Region | Archive | Candidate | Dice change | Precision change | Recall change |
| --- | --- | --- | --- | --- | --- |
| T01 | 31.31% | 42.68% | +11.37 pp | +12.81 pp | +7.09 pp |
| T24 | 57.92% | 66.94% | +9.02 pp | +4.05 pp | +14.08 pp |
| T28 | 49.66% | 59.17% | +9.51 pp | +7.83 pp | +9.44 pp |
| T32 | 33.29% | 41.76% | +8.47 pp | +9.17 pp | -2.02 pp |
| T40 | 45.75% | 48.31% | +2.56 pp | +29.59 pp | -8.15 pp |

| Field | Region | Archive | Candidate | Dice change | Precision | Recall | Longest omission change (nm) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T05 | T01 | 19.10% | 27.57% | +8.46 pp | 19.71% | 45.84% | -70.7 |
| T11 | T01 | 48.27% | 53.02% | +4.74 pp | 47.91% | 59.35% | -19.3 |
| T17 | T01 | 26.55% | 47.47% | +20.91 pp | 48.53% | 46.45% | -726.7 |
| T26 | T24 | 57.92% | 66.94% | +9.02 pp | 64.16% | 69.97% | -206.1 |
| T28 | T28 | 49.66% | 59.17% | +9.51 pp | 75.45% | 48.67% | -788.8 |
| T38 | T32 | 30.65% | 37.67% | +7.03 pp | 24.48% | 81.77% | +80.8 |
| T39 | T32 | 35.93% | 45.85% | +9.91 pp | 39.62% | 54.39% | -504.9 |
| T44 | T40 | 47.49% | 58.62% | +11.13 pp | 73.51% | 48.75% | -82.6 |
| T46 | T40 | 44.01% | 38.00% | -6.01 pp | 79.04% | 25.01% | +47.4 |

Positive omission changes mean longer missed stretches along the drawing. The microscope scale converts lengths to nanometres. These values do not measure membrane thickness.

**Next question** · Internal omissions were verified in both partitions on both grids. Investigate · Register a separate controlled protocol for the exact proposed correction. The completed audit authorizes no fit. Preserve frozen inputs, training-only parameter selection and calibration, unchanged late averaging and the equal-budget intensity-only control. Match training recall within 0.000001. Against either control on either grid, close for nonnegative mean regional, T28 or any leave-one-region-out omission difference, negative overlap Dice difference or negative matched-training-recall evaluation recall difference. Preserve every failure without threshold rescue.

## overlap-spatial

2026-12-17 18:21:24 UTC · Primary candidate · [Protocol](experiments/five-local-ranking/protocol.md) · [All scores](experiments/five-local-ranking/results.json)

Spatial ranking will improve equal-region overlap Dice over every registered control, including the active parent, ordered ranking and removal of hard weighting. Mean recall will exceed both active and ordered controls, with recovery against the parent in at least two of T01, T28 and T32.

| Control | Control Dice | Dice gain | Relative | Precision change | Recall change | Wins |
| --- | --- | --- | --- | --- | --- | --- |
| overlap-centerline-course-depth-examples-head | 48.81% | -0.26 pp | -0.52% | -0.63 pp | -0.32 pp | 2 |
| overlap-archive | 43.59% | +4.97 pp | +11.39% | +9.33 pp | +2.17 pp | 4 |
| overlap-linear | 43.60% | +4.95 pp | +11.34% | +9.27 pp | +2.20 pp | 4 |
| overlap-head | 45.79% | +2.76 pp | +6.03% | +3.79 pp | +2.67 pp | 4 |
| overlap-centerline | 46.78% | +1.77 pp | +3.79% | +3.39 pp | +0.62 pp | 4 |
| overlap-course-depth-examples-head | 48.40% | +0.15 pp | +0.32% | +0.15 pp | -0.15 pp | 2 |
| overlap-centerline-depth-examples-head | 48.64% | -0.094 pp | -0.19% | -0.50 pp | -0.14 pp | 2 |
| overlap-centerline-course-examples-head | 47.39% | +1.16 pp | +2.45% | +2.22 pp | +1.27 pp | 3 |
| overlap-centerline-course-depth-head | 48.08% | +0.48 pp | +0.99% | +0.84 pp | -1.30 pp | 3 |
| overlap-ordered | 48.76% | -0.21 pp | -0.43% | -0.49 pp | -0.54 pp | 2 |

| Region | Archive | Candidate | Dice change | Precision change | Recall change |
| --- | --- | --- | --- | --- | --- |
| T01 | 31.31% | 39.62% | +8.31 pp | +4.97 pp | +13.07 pp |
| T24 | 57.92% | 63.68% | +5.76 pp | +6.75 pp | +4.91 pp |
| T28 | 49.66% | 59.58% | +9.92 pp | +4.88 pp | +11.33 pp |
| T32 | 33.29% | 38.12% | +4.83 pp | +4.36 pp | -4.35 pp |
| T40 | 45.75% | 41.75% | -4.00 pp | +25.71 pp | -14.12 pp |

| Field | Region | Archive | Candidate | Dice change | Precision | Recall | Longest omission change (nm) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T05 | T01 | 19.10% | 29.68% | +10.57 pp | 21.12% | 49.91% | +44.4 |
| T11 | T01 | 48.27% | 45.84% | -2.43 pp | 38.42% | 56.83% | -123.0 |
| T17 | T01 | 26.55% | 43.35% | +16.80 pp | 33.10% | 62.81% | -906.2 |
| T26 | T24 | 57.92% | 63.68% | +5.76 pp | 66.86% | 60.79% | -196.8 |
| T28 | T28 | 49.66% | 59.58% | +9.92 pp | 72.50% | 50.56% | -1266.8 |
| T38 | T32 | 30.65% | 35.41% | +4.77 pp | 23.53% | 71.50% | +55.8 |
| T39 | T32 | 35.93% | 40.83% | +4.90 pp | 30.95% | 60.01% | -976.9 |
| T44 | T40 | 47.49% | 57.97% | +10.48 pp | 78.31% | 46.02% | -176.7 |
| T46 | T40 | 44.01% | 25.52% | -18.49 pp | 66.49% | 15.79% | -45.5 |

Positive omission changes mean longer missed stretches along the drawing. The microscope scale converts lengths to nanometres. These values do not measure membrane thickness.

**Next question** · The required reduction is impossible in T01, T24, T28, T32, T40. Close · Record the five-fold infeasibility result in the sampling thread, retain the incumbent and signed mask decision, and withhold all 105 proposed fits. Stop under the original design and thresholds.

## overlap-local

2026-12-17 18:46:09 UTC · Primary candidate · [Protocol](experiments/five-local-references/protocol.md) · [All scores](experiments/five-local-references/results.json)

The registered local primary, the equal average of ranked M and N, will achieve strictly higher unrounded equal-region Dice than every control and improve both recall and route preference over M in at least two of T01, T28 and T32.

| Control | Control Dice | Dice gain | Relative | Precision change | Recall change | Wins |
| --- | --- | --- | --- | --- | --- | --- |
| overlap-centerline-course-depth-examples-head | 48.81% | -12.17 pp | -24.94% | -18.08 pp | -8.77 pp | 0 |
| overlap-centerline-course-depth-head | 48.08% | -11.44 pp | -23.80% | -16.60 pp | -9.75 pp | 0 |
| overlap-late | 52.30% | -15.67 pp | -29.96% | -24.03 pp | -9.72 pp | 0 |
| overlap-archive | 43.59% | -6.95 pp | -15.94% | -8.11 pp | -6.28 pp | 1 |
| overlap-mean | 31.75% | +4.88 pp | +15.38% | +9.33 pp | -1.78 pp | 5 |
| overlap-shift | 16.02% | +20.62 pp | +128.70% | +19.83 pp | +22.58 pp | 5 |
| overlap-paired | 48.67% | -12.04 pp | -24.73% | -13.53 pp | -13.22 pp | 0 |
| overlap-rank | 48.94% | -12.31 pp | -25.14% | -13.76 pp | -13.37 pp | 0 |
| overlap-nearest | 20.48% | +16.15 pp | +78.85% | +20.24 pp | +2.00 pp | 5 |

| Region | Archive | Candidate | Dice change | Precision change | Recall change |
| --- | --- | --- | --- | --- | --- |
| T01 | 31.31% | 29.91% | -1.40 pp | -4.60 pp | +6.84 pp |
| T24 | 57.92% | 44.84% | -13.08 pp | -14.50 pp | -11.78 pp |
| T28 | 49.66% | 42.25% | -7.40 pp | -14.20 pp | -4.28 pp |
| T32 | 33.29% | 33.49% | +0.20 pp | +0.34 pp | -6.45 pp |
| T40 | 45.75% | 32.69% | -13.07 pp | -7.59 pp | -15.74 pp |

| Field | Region | Archive | Candidate | Dice change | Precision | Recall | Longest omission change (nm) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T05 | T01 | 19.10% | 23.68% | +4.57 pp | 17.28% | 37.60% | +271.7 |
| T11 | T01 | 48.27% | 36.50% | -11.78 pp | 25.98% | 61.33% | -112.5 |
| T17 | T01 | 26.55% | 29.56% | +3.01 pp | 20.66% | 51.95% | -796.2 |
| T26 | T24 | 57.92% | 44.84% | -13.08 pp | 45.61% | 44.10% | +150.8 |
| T28 | T28 | 49.66% | 42.25% | -7.40 pp | 53.42% | 34.95% | -1046.1 |
| T38 | T32 | 30.65% | 32.46% | +1.82 pp | 20.73% | 74.83% | +26.7 |
| T39 | T32 | 35.93% | 34.51% | -1.42 pp | 25.71% | 52.48% | -751.6 |
| T44 | T40 | 47.49% | 31.37% | -16.12 pp | 44.54% | 24.21% | +332.6 |
| T46 | T40 | 44.01% | 34.00% | -10.01 pp | 33.65% | 34.36% | -119.9 |

Positive omission changes mean longer missed stretches along the drawing. The microscope scale converts lengths to nanometres. These values do not measure membrane thickness.

**Next question** · Close · Close this exact proposal as infeasible before permutation. Zero of 100 permutations ran. Neither the predicted benefit nor its empirical rejection criterion was evaluated. No conclusion about native-edge accuracy follows.

## overlap-mean

2026-12-17 22:13:20 UTC · Primary candidate · [Protocol](experiments/five-axis-exchange/protocol.md) · [All scores](experiments/five-axis-exchange/results.json)

The completed-logit mean will strictly outperform both individual orientations in equal-region overlap Dice, with distributed gains against acquired that survive the shared cutoff and original-grid comparison, without lower overlap recall or longer mean chain omissions.

| Control | Control Dice | Dice gain | Relative | Precision change | Recall change | Wins |
| --- | --- | --- | --- | --- | --- | --- |
| overlap-acquired | 52.30% | +0.27 pp | +0.52% | -0.97 pp | +1.79 pp | 2 |
| overlap-transpose | 51.01% | +1.57 pp | +3.07% | +5.70 pp | -1.69 pp | 3 |
| overlap-archive | 43.59% | +8.99 pp | +20.63% | +14.95 pp | +5.23 pp | 5 |

| Region | Archive | Candidate | Dice change | Precision change | Recall change |
| --- | --- | --- | --- | --- | --- |
| T01 | 31.31% | 45.87% | +14.56 pp | +14.35 pp | +11.38 pp |
| T24 | 57.92% | 67.83% | +9.91 pp | +3.63 pp | +16.60 pp |
| T28 | 49.66% | 60.03% | +10.38 pp | +11.97 pp | +8.96 pp |
| T32 | 33.29% | 42.93% | +9.64 pp | +10.65 pp | -0.75 pp |
| T40 | 45.75% | 46.22% | +0.47 pp | +34.15 pp | -10.07 pp |

| Field | Region | Archive | Candidate | Dice change | Precision | Recall | Longest omission change (nm) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T05 | T01 | 19.10% | 27.75% | +8.64 pp | 20.54% | 42.74% | -138.9 |
| T11 | T01 | 48.27% | 54.02% | +5.74 pp | 48.09% | 61.62% | -75.5 |
| T17 | T01 | 26.55% | 55.86% | +29.31 pp | 52.15% | 60.14% | -885.6 |
| T26 | T24 | 57.92% | 67.83% | +9.91 pp | 63.74% | 72.49% | -215.2 |
| T28 | T28 | 49.66% | 60.03% | +10.38 pp | 79.59% | 48.19% | -963.6 |
| T38 | T32 | 30.65% | 39.50% | +8.86 pp | 25.63% | 86.07% | -118.2 |
| T39 | T32 | 35.93% | 46.37% | +10.43 pp | 41.43% | 52.63% | -740.6 |
| T44 | T40 | 47.49% | 59.71% | +12.22 pp | 74.59% | 49.79% | -160.6 |
| T46 | T40 | 44.01% | 32.72% | -11.29 pp | 87.08% | 20.15% | +214.5 |

Positive omission changes mean longer missed stretches along the drawing. The microscope scale converts lengths to nanometres. These values do not measure membrane thickness.

**Next question** · Eligible for a feasibility check · Replace threshold comparisons with within-field top-k selection from acquired scores, inverse-mapped transpose scores and their previously defined mean. Set k to the rounded acquired prediction count at the locked archival cutoff multiplied by 0.8, 1.0 and 1.2, capped at valid field size. Use identical counts for all three maps at each budget. Record gained and lost marked pixels and longest contiguous missed drawn-chain length in nm.

## overlap-spatial

2026-12-17 22:55:03 UTC · Primary candidate · [Protocol](experiments/five-spatial-head/protocol.md) · [All scores](experiments/five-spatial-head/results.json)

The sole learned spatial primary will exceed every control in equal-region overlap Dice, beat the frozen mean in at least three regions and after every single-region deletion, improve original and matched-recall overlap Dice, and shorten overlap mean longest omission without reducing aggregate overlap precision or recall.

| Control | Control Dice | Dice gain | Relative | Precision change | Recall change | Wins |
| --- | --- | --- | --- | --- | --- | --- |
| overlap-late | 52.30% | -0.15 pp | -0.28% | -0.17 pp | +0.13 pp | 1 |
| overlap-uniform | 49.52% | +2.63 pp | +5.32% | +2.43 pp | +0.76 pp | 4 |
| overlap-gaussian50 | 46.96% | +5.19 pp | +11.06% | +6.02 pp | +0.99 pp | 4 |
| overlap-gaussian100 | 40.79% | +11.37 pp | +27.88% | +19.59 pp | -0.092 pp | 5 |
| overlap-pointwise | 52.27% | -0.11 pp | -0.21% | -0.082 pp | +0.096 pp | 2 |
| overlap-archive | 43.59% | +8.57 pp | +19.67% | +15.75 pp | +3.56 pp | 5 |

| Region | Archive | Candidate | Dice change | Precision change | Recall change |
| --- | --- | --- | --- | --- | --- |
| T01 | 31.31% | 43.91% | +12.60 pp | +13.62 pp | +8.71 pp |
| T24 | 57.92% | 67.72% | +9.80 pp | +9.71 pp | +9.85 pp |
| T28 | 49.66% | 58.78% | +9.13 pp | +11.44 pp | +7.55 pp |
| T32 | 33.29% | 43.45% | +10.16 pp | +10.01 pp | +1.65 pp |
| T40 | 45.75% | 46.93% | +1.18 pp | +33.96 pp | -9.96 pp |

| Field | Region | Archive | Candidate | Dice change | Precision | Recall | Longest omission change (nm) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T05 | T01 | 19.10% | 28.80% | +9.70 pp | 21.09% | 45.43% | -47.9 |
| T11 | T01 | 48.27% | 54.20% | +5.93 pp | 47.03% | 63.94% | -77.0 |
| T17 | T01 | 26.55% | 48.72% | +22.17 pp | 50.46% | 47.10% | -826.0 |
| T26 | T24 | 57.92% | 67.72% | +9.80 pp | 69.83% | 65.74% | +49.5 |
| T28 | T28 | 49.66% | 58.78% | +9.13 pp | 79.07% | 46.78% | -920.0 |
| T38 | T32 | 30.65% | 38.80% | +8.15 pp | 25.18% | 84.50% | +0.7 |
| T39 | T32 | 35.93% | 48.10% | +12.16 pp | 40.59% | 59.01% | -439.3 |
| T44 | T40 | 47.49% | 58.52% | +11.03 pp | 75.15% | 47.92% | -46.1 |
| T46 | T40 | 44.01% | 35.33% | -8.68 pp | 86.13% | 22.22% | -88.6 |

Positive omission changes mean longer missed stretches along the drawing. The microscope scale converts lengths to nanometres. These values do not measure membrane thickness.

**Next question** · Defer · Freeze the contextual predictions. Test a learned gate that accepts proposed gap continuations according to alignment between the proposed tangent and native membrane ridge orientation. Restrict changes to a predetermined common set of candidate gaps. This isolates directional verification from unrestricted spatial expansion.

## overlap-centered

2026-12-17 23:33:24 UTC · Primary candidate · [Protocol](experiments/five-verified-centering/protocol.md) · [All scores](experiments/five-verified-centering/results.json)

Median subtraction, the sole primary, will strictly outperform all three controls on region-balanced overlap Dice. Its gain over late will remain positive on the original grid and after each overlap region omission, without reducing overlap mean precision or recall or increasing mean longest omission.

| Control | Control Dice | Dice gain | Relative | Precision change | Recall change | Wins |
| --- | --- | --- | --- | --- | --- | --- |
| overlap-late | 52.30% | +0.65 pp | +1.24% | +0.64 pp | -2.19 pp | 2 |
| overlap-opposite | 50.36% | +2.59 pp | +5.15% | +1.73 pp | -4.42 pp | 4 |
| overlap-midrank | 53.12% | -0.16 pp | -0.31% | +7.02 pp | -11.11 pp | 3 |
| overlap-archive | 43.59% | +9.37 pp | +21.50% | +16.56 pp | +1.24 pp | 5 |

| Region | Archive | Candidate | Dice change | Precision change | Recall change |
| --- | --- | --- | --- | --- | --- |
| T01 | 31.31% | 43.21% | +11.90 pp | +16.16 pp | +3.22 pp |
| T24 | 57.92% | 68.09% | +10.17 pp | +7.37 pp | +12.82 pp |
| T28 | 49.66% | 59.15% | +9.50 pp | +11.25 pp | +8.09 pp |
| T32 | 33.29% | 42.98% | +9.69 pp | +16.69 pp | -12.51 pp |
| T40 | 45.75% | 51.34% | +5.59 pp | +31.34 pp | -5.40 pp |

| Field | Region | Archive | Candidate | Dice change | Precision | Recall | Longest omission change (nm) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T05 | T01 | 19.10% | 28.67% | +9.57 pp | 23.20% | 37.54% | +190.4 |
| T11 | T01 | 48.27% | 54.51% | +6.24 pp | 48.70% | 61.90% | -75.7 |
| T17 | T01 | 26.55% | 46.45% | +19.90 pp | 54.31% | 40.58% | -777.5 |
| T26 | T24 | 57.92% | 68.09% | +10.17 pp | 67.48% | 68.71% | -171.1 |
| T28 | T28 | 49.66% | 59.15% | +9.50 pp | 78.87% | 47.32% | -924.2 |
| T38 | T32 | 30.65% | 42.34% | +11.69 pp | 29.28% | 76.42% | +36.9 |
| T39 | T32 | 35.93% | 43.62% | +7.68 pp | 49.87% | 38.76% | +69.2 |
| T44 | T40 | 47.49% | 59.50% | +12.01 pp | 73.35% | 50.05% | -65.1 |
| T46 | T40 | 44.01% | 43.19% | -0.82 pp | 82.70% | 29.23% | -268.2 |

Positive omission changes mean longer missed stretches along the drawing. The microscope scale converts lengths to nanometres. These values do not measure membrane thickness.

**Next question** · Eligible for a feasibility check · Freeze clean-image detector maps before intervention. Within each field, reserve a fixed drawn target and divide the disjoint remainder into equal-area tiles. Using drawings alone, pair tiles with high versus low traced membrane length per area. Construct two equal-size score pools containing the identical target and common remainder, exchanging only the paired context tiles. Recompute the previously frozen midrank cutoff on each pool and score only the unchanged target. Never rerun inference on mosaics.
