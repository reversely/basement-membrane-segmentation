# Five regions, nine marked lung images

**45.79% Dice** for [overlap-tanh](threads/five-nonlinear-head.md), +2.21 pp (+5.06% relative) over archived overlap. Precision changed by +5.54 pp, recall by -0.51 pp. 4 of 5 regions improved.

[Research map](research-map.md) · [Controller journal](cycles/journal.md) · [Original and overlap reference](../../artifacts/reports/overlap01/report.md)

Train on four acquisition regions and test on the fifth, rotating all five. Average fields within each region, then weight the five regions equally. Thresholds come from training fields. The unit of comparison is an acquisition region. These images already informed model design. There is no external ranking or independent thickness assessment here.

## Registered candidates

The leading candidate must improve on the archived overlap mask and every matched overlap control. Rank supported candidates by unrounded Dice, breaking ties by study and arm name. Keep all measured losses. Percentage points (pp) are absolute differences. Relative gains divide the difference by the reference score.

| Overlap candidate | Dice | vs archive | Relative | Precision | Recall | Regions improved | All controls beaten |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [overlap-tanh](threads/five-nonlinear-head.md) | 45.79% | +2.21 pp | +5.06% | 50.18% | 50.24% | 4/5 | Yes |
| [overlap-course](threads/five-course-weighting.md) | 44.20% | +0.62 pp | +1.42% | 45.01% | 51.36% | 4/5 | Yes |

## Where gains came from

Changes below use archived overlap on the same fields. Recovery measures coverage along the drawing. Faint reach concerns weak sites, route preference compares marked and competing routes, and ten-slot retrieval counts targets reached within the review budget. None is a Dice score.

| Arm | Recovery | Faint reach | Route preference | Ten-slot retrieval | Placement error (nm) |
| --- | --- | --- | --- | --- | --- |
| overlap-tanh | +3.55 pp | +1.46 pp | +1.44 pp | +16.90 pp | -3.54 |
| overlap-course | +0.13 pp | -0.10 pp | -1.68 pp | +3.49 pp | -0.28 |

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
