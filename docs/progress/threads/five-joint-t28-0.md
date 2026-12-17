# Five regions · Which combinations transfer?

[Research map](../research-map.md) · Experiment design and execution · [Open in the dashboard](http://127.0.0.1:8765/research?area=harness&thread=five-joint-t28-0)

**Mixed** · Primary result · overlap-examples-head reached 45.58% Dice. +1.995 pp against archive (+4.58% relative). 4 regions improved. -0.210 pp against the strongest required comparison, overlap-head. 6 of 7 combinations supported. Best supported secondary · overlap-course-depth-examples-head at 48.40% Dice, 53.83% precision and 53.06% recall.

## What would distinguish the explanations?

I predict examples-head will retain a positive five-region overlap Dice gain over head and examples and has the best chance of clearing all controls. Its original-grid Dice was 0.410273, with gains of 0.005466 from adding examples last and 0.034682 from adding head last. Its minimum gain is the largest among admitted cells. The examples-head interaction remains positive across all four conditioning contexts (+0.001604 to +0.003204). I expect the incremental gains from course and depth to be less reproducible.

Test all seven admitted cells, including course-head, depth-head, course-depth-head and course-examples-head alongside the primary and both depth-containing examples combinations. Use common rotating groups, training-only calibration and both grids. Compare each cell with archived overlap, local logistic refit, all four singles and every immediate subset listed for that cell. Use overlap as primary and the original grid to assess grid sensitivity.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| original-course-depth-examples-head vs original-course | Fixed · Five regions · Original | 41.74% | 47.55% | +5.81 pp | +13.93% | +12.20 pp | +1.75 pp | 4/5 |
| original-course-depth-examples-head vs original-course-depth-examples | Fixed · Five regions · Original | 45.78% | 47.55% | +1.77 pp | +3.87% | +3.12 pp | +0.50 pp | 4/5 |
| original-course-depth-examples-head vs original-course-depth-head | Fixed · Five regions · Original | 47.46% | 47.55% | +0.091 pp | +0.19% | +0.38 pp | -0.33 pp | 3/5 |
| original-course-depth-examples-head vs original-course-examples-head | Fixed · Five regions · Original | 44.45% | 47.55% | +3.10 pp | +6.98% | +5.30 pp | +3.70 pp | 4/5 |
| original-course-depth-examples-head vs original-depth | Fixed · Five regions · Original | 44.68% | 47.55% | +2.88 pp | +6.44% | +4.59 pp | +0.46 pp | 5/5 |
| original-course-depth-examples-head vs original-depth-examples-head | Fixed · Five regions · Original | 47.43% | 47.55% | +0.12 pp | +0.25% | +0.053 pp | -0.15 pp | 3/5 |
| original-course-depth-examples-head vs original-examples | Fixed · Five regions · Original | 41.16% | 47.55% | +6.39 pp | +15.53% | +11.94 pp | +2.98 pp | 4/5 |
| original-course-depth-examples-head vs original-head | Fixed · Five regions · Original | 44.10% | 47.55% | +3.45 pp | +7.83% | +5.64 pp | +3.48 pp | 4/5 |
| original-course-depth-examples-head vs original-linear | Fixed · Five regions · Original | 41.07% | 47.55% | +6.48 pp | +15.77% | +12.57 pp | +2.39 pp | 5/5 |
| original-course-depth-examples-head vs original-archive | Fixed · Five regions · Original | 41.04% | 47.55% | +6.51 pp | +15.87% | +12.61 pp | +2.41 pp | 5/5 |
| overlap-course-depth-examples-head vs overlap-course | Fixed · Five regions · Overlap | 44.20% | 48.40% | +4.19 pp | +9.49% | +8.82 pp | +1.70 pp | 4/5 |
| overlap-course-depth-examples-head vs overlap-course-depth-examples | Fixed · Five regions · Overlap | 46.32% | 48.40% | +2.08 pp | +4.48% | +3.47 pp | +0.53 pp | 5/5 |
| overlap-course-depth-examples-head vs overlap-course-depth-head | Fixed · Five regions · Overlap | 48.09% | 48.40% | +0.31 pp | +0.65% | +0.47 pp | -0.60 pp | 3/5 |
| overlap-course-depth-examples-head vs overlap-course-examples-head | Fixed · Five regions · Overlap | 46.34% | 48.40% | +2.05 pp | +4.43% | +3.77 pp | +2.26 pp | 4/5 |
| overlap-course-depth-examples-head vs overlap-depth | Fixed · Five regions · Overlap | 45.29% | 48.40% | +3.11 pp | +6.87% | +5.03 pp | +0.56 pp | 5/5 |
| overlap-course-depth-examples-head vs overlap-depth-examples-head | Fixed · Five regions · Overlap | 48.24% | 48.40% | +0.16 pp | +0.33% | -0.17 pp | -0.13 pp | 3/5 |
| overlap-course-depth-examples-head vs overlap-examples | Fixed · Five regions · Overlap | 43.54% | 48.40% | +4.85 pp | +11.15% | +8.84 pp | +2.68 pp | 4/5 |
| overlap-course-depth-examples-head vs overlap-head | Fixed · Five regions · Overlap | 45.79% | 48.40% | +2.61 pp | +5.69% | +3.64 pp | +2.82 pp | 4/5 |
| overlap-course-depth-examples-head vs overlap-linear | Fixed · Five regions · Overlap | 43.60% | 48.40% | +4.79 pp | +10.99% | +9.12 pp | +2.35 pp | 4/5 |
| overlap-course-depth-examples-head vs overlap-archive | Fixed · Five regions · Overlap | 43.59% | 48.40% | +4.81 pp | +11.04% | +9.19 pp | +2.32 pp | 4/5 |
| original-course-depth-head vs original-course | Fixed · Five regions · Original | 41.74% | 47.46% | +5.72 pp | +13.71% | +11.83 pp | +2.08 pp | 4/5 |
| original-course-depth-head vs original-course-depth | Fixed · Five regions · Original | 45.18% | 47.46% | +2.28 pp | +5.05% | +3.81 pp | +0.50 pp | 4/5 |
| original-course-depth-head vs original-course-head | Fixed · Five regions · Original | 44.41% | 47.46% | +3.05 pp | +6.87% | +5.25 pp | +3.03 pp | 4/5 |
| original-course-depth-head vs original-depth | Fixed · Five regions · Original | 44.68% | 47.46% | +2.78 pp | +6.23% | +4.22 pp | +0.79 pp | 5/5 |
| original-course-depth-head vs original-depth-head | Fixed · Five regions · Original | 46.96% | 47.46% | +0.51 pp | +1.08% | +0.39 pp | +0.12 pp | 4/5 |
| original-course-depth-head vs original-examples | Fixed · Five regions · Original | 41.16% | 47.46% | +6.30 pp | +15.31% | +11.56 pp | +3.31 pp | 4/5 |
| original-course-depth-head vs original-head | Fixed · Five regions · Original | 44.10% | 47.46% | +3.36 pp | +7.62% | +5.26 pp | +3.81 pp | 4/5 |
| original-course-depth-head vs original-linear | Fixed · Five regions · Original | 41.07% | 47.46% | +6.39 pp | +15.55% | +12.19 pp | +2.71 pp | 4/5 |
| original-course-depth-head vs original-archive | Fixed · Five regions · Original | 41.04% | 47.46% | +6.42 pp | +15.65% | +12.23 pp | +2.74 pp | 4/5 |
| overlap-course-depth-head vs overlap-course | Fixed · Five regions · Overlap | 44.20% | 48.09% | +3.88 pp | +8.78% | +8.35 pp | +2.30 pp | 4/5 |
| overlap-course-depth-head vs overlap-course-depth | Fixed · Five regions · Overlap | 45.69% | 48.09% | +2.39 pp | +5.24% | +4.04 pp | +1.04 pp | 5/5 |
| overlap-course-depth-head vs overlap-course-head | Fixed · Five regions · Overlap | 46.12% | 48.09% | +1.97 pp | +4.27% | +3.40 pp | +2.37 pp | 4/5 |
| overlap-course-depth-head vs overlap-depth | Fixed · Five regions · Overlap | 45.29% | 48.09% | +2.80 pp | +6.18% | +4.56 pp | +1.16 pp | 5/5 |
| overlap-course-depth-head vs overlap-depth-head | Fixed · Five regions · Overlap | 47.66% | 48.09% | +0.43 pp | +0.90% | +0.20 pp | +0.19 pp | 4/5 |
| overlap-course-depth-head vs overlap-examples | Fixed · Five regions · Overlap | 43.54% | 48.09% | +4.54 pp | +10.43% | +8.38 pp | +3.28 pp | 4/5 |
| overlap-course-depth-head vs overlap-head | Fixed · Five regions · Overlap | 45.79% | 48.09% | +2.30 pp | +5.01% | +3.18 pp | +3.42 pp | 4/5 |
| overlap-course-depth-head vs overlap-linear | Fixed · Five regions · Overlap | 43.60% | 48.09% | +4.48 pp | +10.28% | +8.65 pp | +2.95 pp | 4/5 |
| overlap-course-depth-head vs overlap-archive | Fixed · Five regions · Overlap | 43.59% | 48.09% | +4.50 pp | +10.33% | +8.72 pp | +2.92 pp | 4/5 |
| original-course-examples-head vs original-course | Fixed · Five regions · Original | 41.74% | 44.45% | +2.71 pp | +6.50% | +6.90 pp | -1.95 pp | 5/5 |
| original-course-examples-head vs original-course-examples | Fixed · Five regions · Original | 41.80% | 44.45% | +2.65 pp | +6.35% | +6.27 pp | -1.31 pp | 5/5 |
| original-course-examples-head vs original-course-head | Fixed · Five regions · Original | 44.41% | 44.45% | +0.041 pp | +0.092% | +0.33 pp | -1.00 pp | 3/5 |
| original-course-examples-head vs original-depth | Fixed · Five regions · Original | 44.68% | 44.45% | -0.22 pp | -0.50% | -0.71 pp | -3.24 pp | 2/5 |
| original-course-examples-head vs original-examples | Fixed · Five regions · Original | 41.16% | 44.45% | +3.29 pp | +8.00% | +6.64 pp | -0.72 pp | 5/5 |
| original-course-examples-head vs original-examples-head | Fixed · Five regions · Original | 43.69% | 44.45% | +0.76 pp | +1.74% | -0.11 pp | +1.57 pp | 4/5 |
| original-course-examples-head vs original-head | Fixed · Five regions · Original | 44.10% | 44.45% | +0.35 pp | +0.80% | +0.34 pp | -0.22 pp | 4/5 |
| original-course-examples-head vs original-linear | Fixed · Five regions · Original | 41.07% | 44.45% | +3.38 pp | +8.22% | +7.26 pp | -1.32 pp | 5/5 |
| original-course-examples-head vs original-archive | Fixed · Five regions · Original | 41.04% | 44.45% | +3.41 pp | +8.31% | +7.31 pp | -1.29 pp | 5/5 |
| overlap-course-examples-head vs overlap-course | Fixed · Five regions · Overlap | 44.20% | 46.34% | +2.14 pp | +4.84% | +5.04 pp | -0.56 pp | 4/5 |
| overlap-course-examples-head vs overlap-course-examples | Fixed · Five regions · Overlap | 44.09% | 46.34% | +2.25 pp | +5.10% | +4.56 pp | -0.069 pp | 5/5 |
| overlap-course-examples-head vs overlap-course-head | Fixed · Five regions · Overlap | 46.12% | 46.34% | +0.23 pp | +0.49% | +0.098 pp | -0.50 pp | 4/5 |
| overlap-course-examples-head vs overlap-depth | Fixed · Five regions · Overlap | 45.29% | 46.34% | +1.06 pp | +2.34% | +1.25 pp | -1.70 pp | 3/5 |
| overlap-course-examples-head vs overlap-examples | Fixed · Five regions · Overlap | 43.54% | 46.34% | +2.80 pp | +6.43% | +5.07 pp | +0.42 pp | 5/5 |
| overlap-course-examples-head vs overlap-examples-head | Fixed · Five regions · Overlap | 45.58% | 46.34% | +0.76 pp | +1.68% | -0.10 pp | +1.64 pp | 4/5 |
| overlap-course-examples-head vs overlap-head | Fixed · Five regions · Overlap | 45.79% | 46.34% | +0.55 pp | +1.21% | -0.13 pp | +0.56 pp | 3/5 |
| overlap-course-examples-head vs overlap-linear | Fixed · Five regions · Overlap | 43.60% | 46.34% | +2.74 pp | +6.28% | +5.35 pp | +0.085 pp | 5/5 |
| overlap-course-examples-head vs overlap-archive | Fixed · Five regions · Overlap | 43.59% | 46.34% | +2.76 pp | +6.33% | +5.41 pp | +0.053 pp | 5/5 |
| original-course-head vs original-course | Fixed · Five regions · Original | 41.74% | 44.41% | +2.67 pp | +6.41% | +6.57 pp | -0.95 pp | 5/5 |
| original-course-head vs original-depth | Fixed · Five regions · Original | 44.68% | 44.41% | -0.27 pp | -0.59% | -1.04 pp | -2.24 pp | 1/5 |
| original-course-head vs original-examples | Fixed · Five regions · Original | 41.16% | 44.41% | +3.25 pp | +7.90% | +6.31 pp | +0.28 pp | 5/5 |
| original-course-head vs original-head | Fixed · Five regions · Original | 44.10% | 44.41% | +0.31 pp | +0.71% | +0.010 pp | +0.77 pp | 4/5 |
| original-course-head vs original-linear | Fixed · Five regions · Original | 41.07% | 44.41% | +3.34 pp | +8.12% | +6.94 pp | -0.32 pp | 5/5 |
| original-course-head vs original-archive | Fixed · Five regions · Original | 41.04% | 44.41% | +3.37 pp | +8.21% | +6.98 pp | -0.29 pp | 5/5 |
| overlap-course-head vs overlap-course | Fixed · Five regions · Overlap | 44.20% | 46.12% | +1.91 pp | +4.33% | +4.95 pp | -0.068 pp | 4/5 |
| overlap-course-head vs overlap-depth | Fixed · Five regions · Overlap | 45.29% | 46.12% | +0.83 pp | +1.84% | +1.16 pp | -1.21 pp | 3/5 |
| overlap-course-head vs overlap-examples | Fixed · Five regions · Overlap | 43.54% | 46.12% | +2.57 pp | +5.91% | +4.97 pp | +0.92 pp | 4/5 |
| overlap-course-head vs overlap-head | Fixed · Five regions · Overlap | 45.79% | 46.12% | +0.33 pp | +0.71% | -0.23 pp | +1.05 pp | 3/5 |
| overlap-course-head vs overlap-linear | Fixed · Five regions · Overlap | 43.60% | 46.12% | +2.51 pp | +5.76% | +5.25 pp | +0.58 pp | 4/5 |
| overlap-course-head vs overlap-archive | Fixed · Five regions · Overlap | 43.59% | 46.12% | +2.53 pp | +5.81% | +5.32 pp | +0.55 pp | 4/5 |
| original-depth-examples-head vs original-course | Fixed · Five regions · Original | 41.74% | 47.43% | +5.70 pp | +13.65% | +12.15 pp | +1.90 pp | 4/5 |
| original-depth-examples-head vs original-depth | Fixed · Five regions · Original | 44.68% | 47.43% | +2.76 pp | +6.17% | +4.54 pp | +0.61 pp | 5/5 |
| original-depth-examples-head vs original-depth-examples | Fixed · Five regions · Original | 45.17% | 47.43% | +2.26 pp | +5.01% | +3.22 pp | +1.05 pp | 4/5 |
| original-depth-examples-head vs original-depth-head | Fixed · Five regions · Original | 46.96% | 47.43% | +0.48 pp | +1.02% | +0.71 pp | -0.056 pp | 5/5 |
| original-depth-examples-head vs original-examples | Fixed · Five regions · Original | 41.16% | 47.43% | +6.27 pp | +15.24% | +11.89 pp | +3.13 pp | 4/5 |
| original-depth-examples-head vs original-examples-head | Fixed · Five regions · Original | 43.69% | 47.43% | +3.74 pp | +8.57% | +5.14 pp | +5.42 pp | 4/5 |
| original-depth-examples-head vs original-head | Fixed · Five regions · Original | 44.10% | 47.43% | +3.33 pp | +7.56% | +5.59 pp | +3.63 pp | 4/5 |
| original-depth-examples-head vs original-linear | Fixed · Five regions · Original | 41.07% | 47.43% | +6.36 pp | +15.48% | +12.51 pp | +2.53 pp | 4/5 |
| original-depth-examples-head vs original-archive | Fixed · Five regions · Original | 41.04% | 47.43% | +6.39 pp | +15.58% | +12.56 pp | +2.56 pp | 4/5 |
| overlap-depth-examples-head vs overlap-course | Fixed · Five regions · Overlap | 44.20% | 48.24% | +4.04 pp | +9.13% | +8.99 pp | +1.83 pp | 4/5 |
| overlap-depth-examples-head vs overlap-depth | Fixed · Five regions · Overlap | 45.29% | 48.24% | +2.95 pp | +6.52% | +5.20 pp | +0.69 pp | 5/5 |
| overlap-depth-examples-head vs overlap-depth-examples | Fixed · Five regions · Overlap | 45.88% | 48.24% | +2.36 pp | +5.14% | +3.80 pp | +1.09 pp | 5/5 |
| overlap-depth-examples-head vs overlap-depth-head | Fixed · Five regions · Overlap | 47.66% | 48.24% | +0.59 pp | +1.23% | +0.84 pp | -0.29 pp | 4/5 |
| overlap-depth-examples-head vs overlap-examples | Fixed · Five regions · Overlap | 43.54% | 48.24% | +4.70 pp | +10.79% | +9.02 pp | +2.81 pp | 4/5 |
| overlap-depth-examples-head vs overlap-examples-head | Fixed · Five regions · Overlap | 45.58% | 48.24% | +2.66 pp | +5.84% | +3.85 pp | +4.03 pp | 4/5 |
| overlap-depth-examples-head vs overlap-head | Fixed · Five regions · Overlap | 45.79% | 48.24% | +2.45 pp | +5.35% | +3.82 pp | +2.95 pp | 4/5 |
| overlap-depth-examples-head vs overlap-linear | Fixed · Five regions · Overlap | 43.60% | 48.24% | +4.64 pp | +10.63% | +9.30 pp | +2.47 pp | 4/5 |
| overlap-depth-examples-head vs overlap-archive | Fixed · Five regions · Overlap | 43.59% | 48.24% | +4.66 pp | +10.68% | +9.36 pp | +2.44 pp | 4/5 |
| original-depth-head vs original-course | Fixed · Five regions · Original | 41.74% | 46.96% | +5.22 pp | +12.50% | +11.44 pp | +1.95 pp | 4/5 |
| original-depth-head vs original-depth | Fixed · Five regions · Original | 44.68% | 46.96% | +2.28 pp | +5.10% | +3.83 pp | +0.67 pp | 5/5 |
| original-depth-head vs original-examples | Fixed · Five regions · Original | 41.16% | 46.96% | +5.80 pp | +14.08% | +11.18 pp | +3.18 pp | 4/5 |
| original-depth-head vs original-head | Fixed · Five regions · Original | 44.10% | 46.96% | +2.86 pp | +6.48% | +4.88 pp | +3.68 pp | 4/5 |
| original-depth-head vs original-linear | Fixed · Five regions · Original | 41.07% | 46.96% | +5.88 pp | +14.32% | +11.80 pp | +2.59 pp | 4/5 |
| original-depth-head vs original-archive | Fixed · Five regions · Original | 41.04% | 46.96% | +5.91 pp | +14.41% | +11.85 pp | +2.62 pp | 4/5 |
| overlap-depth-head vs overlap-course | Fixed · Five regions · Overlap | 44.20% | 47.66% | +3.45 pp | +7.81% | +8.15 pp | +2.11 pp | 4/5 |
| overlap-depth-head vs overlap-depth | Fixed · Five regions · Overlap | 45.29% | 47.66% | +2.37 pp | +5.23% | +4.36 pp | +0.98 pp | 5/5 |
| overlap-depth-head vs overlap-examples | Fixed · Five regions · Overlap | 43.54% | 47.66% | +4.11 pp | +9.44% | +8.18 pp | +3.10 pp | 4/5 |
| overlap-depth-head vs overlap-head | Fixed · Five regions · Overlap | 45.79% | 47.66% | +1.86 pp | +4.07% | +2.98 pp | +3.24 pp | 4/5 |
| overlap-depth-head vs overlap-linear | Fixed · Five regions · Overlap | 43.60% | 47.66% | +4.05 pp | +9.29% | +8.46 pp | +2.76 pp | 4/5 |
| overlap-depth-head vs overlap-archive | Fixed · Five regions · Overlap | 43.59% | 47.66% | +4.07 pp | +9.34% | +8.52 pp | +2.73 pp | 4/5 |
| original-examples-head vs original-course | Fixed · Five regions · Original | 41.74% | 43.69% | +1.95 pp | +4.68% | +7.01 pp | -3.52 pp | 4/5 |
| original-examples-head vs original-depth | Fixed · Five regions · Original | 44.68% | 43.69% | -0.99 pp | -2.21% | -0.60 pp | -4.81 pp | 1/5 |
| original-examples-head vs original-examples | Fixed · Five regions · Original | 41.16% | 43.69% | +2.53 pp | +6.15% | +6.75 pp | -2.29 pp | 5/5 |
| original-examples-head vs original-head | Fixed · Five regions · Original | 44.10% | 43.69% | -0.41 pp | -0.93% | +0.45 pp | -1.79 pp | 3/5 |
| original-examples-head vs original-linear | Fixed · Five regions · Original | 41.07% | 43.69% | +2.62 pp | +6.37% | +7.37 pp | -2.89 pp | 4/5 |
| original-examples-head vs original-archive | Fixed · Five regions · Original | 41.04% | 43.69% | +2.65 pp | +6.46% | +7.42 pp | -2.86 pp | 5/5 |
| overlap-examples-head vs overlap-course | Fixed · Five regions · Overlap | 44.20% | 45.58% | +1.38 pp | +3.12% | +5.15 pp | -2.21 pp | 4/5 |
| overlap-examples-head vs overlap-depth | Fixed · Five regions · Overlap | 45.29% | 45.58% | +0.29 pp | +0.65% | +1.36 pp | -3.34 pp | 2/5 |
| overlap-examples-head vs overlap-examples | Fixed · Five regions · Overlap | 43.54% | 45.58% | +2.04 pp | +4.68% | +5.17 pp | -1.22 pp | 4/5 |
| overlap-examples-head vs overlap-head | Fixed · Five regions · Overlap | 45.79% | 45.58% | -0.21 pp | -0.46% | -0.027 pp | -1.08 pp | 2/5 |
| overlap-examples-head vs overlap-linear | Fixed · Five regions · Overlap | 43.60% | 45.58% | +1.98 pp | +4.53% | +5.45 pp | -1.56 pp | 4/5 |
| overlap-examples-head vs overlap-archive | Fixed · Five regions · Overlap | 43.59% | 45.58% | +2.00 pp | +4.58% | +5.52 pp | -1.59 pp | 4/5 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| original-course-depth-examples-head vs original-course | Fixed · Five regions · Original | +11.75 pp | +14.44 pp | -0.082 pp | -7.02 pp |
| original-course-depth-examples-head vs original-course-depth-examples | Fixed · Five regions · Original | +3.33 pp | +3.69 pp | -1.62 pp | -12.02 pp |
| original-course-depth-examples-head vs original-course-depth-head | Fixed · Five regions · Original | +0.31 pp | +2.11 pp | +0.21 pp | -9.52 pp |
| original-course-depth-examples-head vs original-course-examples-head | Fixed · Five regions · Original | +6.36 pp | +10.80 pp | -1.65 pp | -17.50 pp |
| original-course-depth-examples-head vs original-depth | Fixed · Five regions · Original | +4.82 pp | +4.48 pp | -0.25 pp | -9.29 pp |
| original-course-depth-examples-head vs original-depth-examples-head | Fixed · Five regions · Original | +0.12 pp | +0.60 pp | +1.37 pp | -21.94 pp |
| original-course-depth-examples-head vs original-examples | Fixed · Five regions · Original | +11.62 pp | +14.02 pp | +0.15 pp | -16.67 pp |
| original-course-depth-examples-head vs original-head | Fixed · Five regions · Original | +7.32 pp | +11.48 pp | -1.76 pp | -19.55 pp |
| original-course-depth-examples-head vs original-linear | Fixed · Five regions · Original | +12.06 pp | +14.41 pp | -1.00 pp | -9.52 pp |
| original-course-depth-examples-head vs original-archive | Fixed · Five regions · Original | +12.09 pp | +14.39 pp | -0.94 pp | -6.67 pp |
| overlap-course-depth-examples-head vs overlap-course | Fixed · Five regions · Overlap | +9.34 pp | +8.01 pp | -0.18 pp | -4.11 pp |
| overlap-course-depth-examples-head vs overlap-course-depth-examples | Fixed · Five regions · Overlap | +3.09 pp | +2.99 pp | -3.27 pp | -4.19 pp |
| overlap-course-depth-examples-head vs overlap-course-depth-head | Fixed · Five regions · Overlap | -0.17 pp | +0.83 pp | -0.51 pp | -3.97 pp |
| overlap-course-depth-examples-head vs overlap-course-examples-head | Fixed · Five regions · Overlap | +4.50 pp | +5.63 pp | -2.59 pp | -6.00 pp |
| overlap-course-depth-examples-head vs overlap-depth | Fixed · Five regions · Overlap | +4.87 pp | +4.68 pp | -3.29 pp | -11.33 pp |
| overlap-course-depth-examples-head vs overlap-depth-examples-head | Fixed · Five regions · Overlap | +0.067 pp | +0.13 pp | -0.58 pp | +2.83 pp |
| overlap-course-depth-examples-head vs overlap-examples | Fixed · Five regions · Overlap | +9.03 pp | +7.72 pp | -3.08 pp | -14.67 pp |
| overlap-course-depth-examples-head vs overlap-head | Fixed · Five regions · Overlap | +5.92 pp | +6.45 pp | -3.30 pp | -17.52 pp |
| overlap-course-depth-examples-head vs overlap-linear | Fixed · Five regions · Overlap | +9.34 pp | +7.96 pp | -1.86 pp | -3.12 pp |
| overlap-course-depth-examples-head vs overlap-archive | Fixed · Five regions · Overlap | +9.46 pp | +7.91 pp | -1.86 pp | -0.62 pp |
| original-course-depth-head vs original-course | Fixed · Five regions · Original | +11.44 pp | +12.33 pp | -0.30 pp | +2.50 pp |
| original-course-depth-head vs original-course-depth | Fixed · Five regions · Original | +3.87 pp | +2.11 pp | -0.36 pp | -0.98 pp |
| original-course-depth-head vs original-course-head | Fixed · Five regions · Original | +5.75 pp | +9.15 pp | -3.19 pp | +3.33 pp |
| original-course-depth-head vs original-depth | Fixed · Five regions · Original | +4.52 pp | +2.36 pp | -0.47 pp | +0.24 pp |
| original-course-depth-head vs original-depth-head | Fixed · Five regions · Original | +0.39 pp | -0.37 pp | -1.26 pp | +0.50 pp |
| original-course-depth-head vs original-examples | Fixed · Five regions · Original | +11.31 pp | +11.90 pp | -0.067 pp | -7.14 pp |
| original-course-depth-head vs original-head | Fixed · Five regions · Original | +7.01 pp | +9.37 pp | -1.98 pp | -10.02 pp |
| original-course-depth-head vs original-linear | Fixed · Five regions · Original | +11.75 pp | +12.30 pp | -1.22 pp | +0.00 pp |
| original-course-depth-head vs original-archive | Fixed · Five regions · Original | +11.78 pp | +12.28 pp | -1.15 pp | +2.86 pp |
| overlap-course-depth-head vs overlap-course | Fixed · Five regions · Overlap | +9.51 pp | +7.18 pp | +0.32 pp | -0.14 pp |
| overlap-course-depth-head vs overlap-course-depth | Fixed · Five regions · Overlap | +4.09 pp | +2.78 pp | -2.76 pp | -2.03 pp |
| overlap-course-depth-head vs overlap-course-head | Fixed · Five regions · Overlap | +5.19 pp | +5.63 pp | -2.87 pp | -7.59 pp |
| overlap-course-depth-head vs overlap-depth | Fixed · Five regions · Overlap | +5.04 pp | +3.85 pp | -2.79 pp | -7.37 pp |
| overlap-course-depth-head vs overlap-depth-head | Fixed · Five regions · Overlap | +0.26 pp | +0.86 pp | -2.02 pp | -8.33 pp |
| overlap-course-depth-head vs overlap-examples | Fixed · Five regions · Overlap | +9.20 pp | +6.89 pp | -2.57 pp | -10.70 pp |
| overlap-course-depth-head vs overlap-head | Fixed · Five regions · Overlap | +6.09 pp | +5.62 pp | -2.80 pp | -13.56 pp |
| overlap-course-depth-head vs overlap-linear | Fixed · Five regions · Overlap | +9.51 pp | +7.13 pp | -1.36 pp | +0.85 pp |
| overlap-course-depth-head vs overlap-archive | Fixed · Five regions · Overlap | +9.63 pp | +7.08 pp | -1.36 pp | +3.35 pp |
| original-course-examples-head vs original-course | Fixed · Five regions · Original | +5.40 pp | +3.65 pp | +1.57 pp | +10.48 pp |
| original-course-examples-head vs original-course-examples | Fixed · Five regions · Original | +4.71 pp | +3.10 pp | +2.52 pp | +7.98 pp |
| original-course-examples-head vs original-course-head | Fixed · Five regions · Original | -0.30 pp | +0.47 pp | -1.32 pp | +11.31 pp |
| original-course-examples-head vs original-depth | Fixed · Five regions · Original | -1.53 pp | -6.32 pp | +1.40 pp | +8.21 pp |
| original-course-examples-head vs original-examples | Fixed · Five regions · Original | +5.27 pp | +3.22 pp | +1.80 pp | +0.83 pp |
| original-course-examples-head vs original-examples-head | Fixed · Five regions · Original | +1.11 pp | +0.66 pp | -1.11 pp | +14.02 pp |
| original-course-examples-head vs original-head | Fixed · Five regions · Original | +0.96 pp | +0.68 pp | -0.11 pp | -2.05 pp |
| original-course-examples-head vs original-linear | Fixed · Five regions · Original | +5.70 pp | +3.62 pp | +0.65 pp | +7.98 pp |
| original-course-examples-head vs original-archive | Fixed · Five regions · Original | +5.73 pp | +3.60 pp | +0.72 pp | +10.83 pp |
| overlap-course-examples-head vs overlap-course | Fixed · Five regions · Overlap | +4.84 pp | +2.39 pp | +2.41 pp | +1.89 pp |
| overlap-course-examples-head vs overlap-course-examples | Fixed · Five regions · Overlap | +4.25 pp | +1.54 pp | +0.82 pp | +2.52 pp |
| overlap-course-examples-head vs overlap-course-head | Fixed · Five regions · Overlap | +0.52 pp | +0.84 pp | -0.79 pp | -5.56 pp |
| overlap-course-examples-head vs overlap-depth | Fixed · Five regions · Overlap | +0.37 pp | -0.95 pp | -0.71 pp | -5.33 pp |
| overlap-course-examples-head vs overlap-examples | Fixed · Five regions · Overlap | +4.53 pp | +2.09 pp | -0.49 pp | -8.67 pp |
| overlap-course-examples-head vs overlap-examples-head | Fixed · Five regions · Overlap | +1.11 pp | +0.47 pp | -0.50 pp | -0.63 pp |
| overlap-course-examples-head vs overlap-head | Fixed · Five regions · Overlap | +1.41 pp | +0.82 pp | -0.72 pp | -11.52 pp |
| overlap-course-examples-head vs overlap-linear | Fixed · Five regions · Overlap | +4.84 pp | +2.33 pp | +0.72 pp | +2.88 pp |
| overlap-course-examples-head vs overlap-archive | Fixed · Five regions · Overlap | +4.96 pp | +2.28 pp | +0.72 pp | +5.38 pp |
| original-course-head vs original-course | Fixed · Five regions · Original | +5.69 pp | +3.18 pp | +2.89 pp | -0.83 pp |
| original-course-head vs original-depth | Fixed · Five regions · Original | -1.24 pp | -6.79 pp | +2.73 pp | -3.10 pp |
| original-course-head vs original-examples | Fixed · Five regions · Original | +5.56 pp | +2.75 pp | +3.12 pp | -10.48 pp |
| original-course-head vs original-head | Fixed · Five regions · Original | +1.26 pp | +0.21 pp | +1.21 pp | -13.36 pp |
| original-course-head vs original-linear | Fixed · Five regions · Original | +6.00 pp | +3.15 pp | +1.97 pp | -3.33 pp |
| original-course-head vs original-archive | Fixed · Five regions · Original | +6.03 pp | +3.13 pp | +2.04 pp | -0.48 pp |
| overlap-course-head vs overlap-course | Fixed · Five regions · Overlap | +4.32 pp | +1.55 pp | +3.19 pp | +7.44 pp |
| overlap-course-head vs overlap-depth | Fixed · Five regions · Overlap | -0.15 pp | -1.78 pp | +0.080 pp | +0.22 pp |
| overlap-course-head vs overlap-examples | Fixed · Five regions · Overlap | +4.01 pp | +1.25 pp | +0.30 pp | -3.11 pp |
| overlap-course-head vs overlap-head | Fixed · Five regions · Overlap | +0.90 pp | -0.017 pp | +0.069 pp | -5.97 pp |
| overlap-course-head vs overlap-linear | Fixed · Five regions · Overlap | +4.32 pp | +1.50 pp | +1.51 pp | +8.44 pp |
| overlap-course-head vs overlap-archive | Fixed · Five regions · Overlap | +4.44 pp | +1.44 pp | +1.51 pp | +10.94 pp |
| original-depth-examples-head vs original-course | Fixed · Five regions · Original | +11.63 pp | +13.84 pp | -1.46 pp | +14.92 pp |
| original-depth-examples-head vs original-depth | Fixed · Five regions · Original | +4.70 pp | +3.88 pp | -1.62 pp | +12.66 pp |
| original-depth-examples-head vs original-depth-examples | Fixed · Five regions · Original | +4.07 pp | +3.00 pp | -1.65 pp | +6.19 pp |
| original-depth-examples-head vs original-depth-head | Fixed · Five regions · Original | +0.57 pp | +1.14 pp | -2.42 pp | +12.92 pp |
| original-depth-examples-head vs original-examples | Fixed · Five regions · Original | +11.50 pp | +13.42 pp | -1.23 pp | +5.28 pp |
| original-depth-examples-head vs original-examples-head | Fixed · Five regions · Original | +7.34 pp | +10.85 pp | -4.13 pp | +18.47 pp |
| original-depth-examples-head vs original-head | Fixed · Five regions · Original | +7.20 pp | +10.88 pp | -3.14 pp | +2.40 pp |
| original-depth-examples-head vs original-linear | Fixed · Five regions · Original | +11.93 pp | +13.81 pp | -2.38 pp | +12.42 pp |
| original-depth-examples-head vs original-archive | Fixed · Five regions · Original | +11.97 pp | +13.79 pp | -2.31 pp | +15.28 pp |
| overlap-depth-examples-head vs overlap-course | Fixed · Five regions · Overlap | +9.27 pp | +7.88 pp | +0.40 pp | -6.94 pp |
| overlap-depth-examples-head vs overlap-depth | Fixed · Five regions · Overlap | +4.80 pp | +4.55 pp | -2.72 pp | -14.17 pp |
| overlap-depth-examples-head vs overlap-depth-examples | Fixed · Five regions · Overlap | +3.82 pp | +3.25 pp | -2.22 pp | -20.83 pp |
| overlap-depth-examples-head vs overlap-depth-head | Fixed · Five regions · Overlap | +0.020 pp | +1.56 pp | -1.95 pp | -15.13 pp |
| overlap-depth-examples-head vs overlap-examples | Fixed · Five regions · Overlap | +8.96 pp | +7.58 pp | -2.50 pp | -17.50 pp |
| overlap-depth-examples-head vs overlap-examples-head | Fixed · Five regions · Overlap | +5.55 pp | +5.96 pp | -2.51 pp | -9.47 pp |
| overlap-depth-examples-head vs overlap-head | Fixed · Five regions · Overlap | +5.85 pp | +6.31 pp | -2.73 pp | -20.36 pp |
| overlap-depth-examples-head vs overlap-linear | Fixed · Five regions · Overlap | +9.27 pp | +7.83 pp | -1.29 pp | -5.95 pp |
| overlap-depth-examples-head vs overlap-archive | Fixed · Five regions · Overlap | +9.39 pp | +7.78 pp | -1.29 pp | -3.45 pp |
| original-depth-head vs original-course | Fixed · Five regions · Original | +11.06 pp | +12.70 pp | +0.97 pp | +2.00 pp |
| original-depth-head vs original-depth | Fixed · Five regions · Original | +4.13 pp | +2.73 pp | +0.80 pp | -0.26 pp |
| original-depth-head vs original-examples | Fixed · Five regions · Original | +10.93 pp | +12.27 pp | +1.20 pp | -7.64 pp |
| original-depth-head vs original-head | Fixed · Five regions · Original | +6.63 pp | +9.73 pp | -0.71 pp | -10.52 pp |
| original-depth-head vs original-linear | Fixed · Five regions · Original | +11.36 pp | +12.67 pp | +0.045 pp | -0.50 pp |
| original-depth-head vs original-archive | Fixed · Five regions · Original | +11.40 pp | +12.65 pp | +0.11 pp | +2.36 pp |
| overlap-depth-head vs overlap-course | Fixed · Five regions · Overlap | +9.25 pp | +6.32 pp | +2.35 pp | +8.19 pp |
| overlap-depth-head vs overlap-depth | Fixed · Five regions · Overlap | +4.78 pp | +2.99 pp | -0.76 pp | +0.97 pp |
| overlap-depth-head vs overlap-examples | Fixed · Five regions · Overlap | +8.94 pp | +6.02 pp | -0.55 pp | -2.37 pp |
| overlap-depth-head vs overlap-head | Fixed · Five regions · Overlap | +5.83 pp | +4.75 pp | -0.77 pp | -5.22 pp |
| overlap-depth-head vs overlap-linear | Fixed · Five regions · Overlap | +9.25 pp | +6.27 pp | +0.67 pp | +9.18 pp |
| overlap-depth-head vs overlap-archive | Fixed · Five regions · Overlap | +9.37 pp | +6.22 pp | +0.67 pp | +11.68 pp |
| original-examples-head vs original-course | Fixed · Five regions · Original | +4.29 pp | +2.99 pp | +2.68 pp | -3.55 pp |
| original-examples-head vs original-depth | Fixed · Five regions · Original | -2.64 pp | -6.97 pp | +2.51 pp | -5.81 pp |
| original-examples-head vs original-examples | Fixed · Five regions · Original | +4.16 pp | +2.56 pp | +2.91 pp | -13.19 pp |
| original-examples-head vs original-head | Fixed · Five regions · Original | -0.14 pp | +0.027 pp | +1.00 pp | -16.07 pp |
| original-examples-head vs original-linear | Fixed · Five regions · Original | +4.59 pp | +2.96 pp | +1.76 pp | -6.05 pp |
| original-examples-head vs original-archive | Fixed · Five regions · Original | +4.63 pp | +2.94 pp | +1.83 pp | -3.19 pp |
| overlap-examples-head vs overlap-course | Fixed · Five regions · Overlap | +3.72 pp | +1.92 pp | +2.91 pp | +2.52 pp |
| overlap-examples-head vs overlap-depth | Fixed · Five regions · Overlap | -0.74 pp | -1.42 pp | -0.21 pp | -4.70 pp |
| overlap-examples-head vs overlap-examples | Fixed · Five regions · Overlap | +3.41 pp | +1.62 pp | +0.010 pp | -8.03 pp |
| overlap-examples-head vs overlap-head | Fixed · Five regions · Overlap | +0.30 pp | +0.35 pp | -0.22 pp | -10.89 pp |
| overlap-examples-head vs overlap-linear | Fixed · Five regions · Overlap | +3.72 pp | +1.86 pp | +1.22 pp | +3.52 pp |
| overlap-examples-head vs overlap-archive | Fixed · Five regions · Overlap | +3.85 pp | +1.81 pp | +1.22 pp | +6.02 pp |

[Trial protocol](../experiments/five-joint-t28-0/protocol.md) · [Matched inputs](../experiments/five-joint-t28-0/registration.json) · [Measurements](../experiments/five-joint-t28-0/results.json)

## Next decision

Does depth improve faint reach and continuity at matched precision across both grid spacings without sacrificing route choice or T40-like recall?

## Worklog

### Assess combinations on all regions · joint-t28-0

2026-12-17 · 06:16 UTC · Five-region assignment · [Full entry](../cycles/journal.md#transfer-plan-joint-t28-0)

7 candidates. The primary is examples-head. 55 fits are required after all single-factor results are released.

### Results · Five regions · Which combinations transfer?

2026-12-17 · 08:02 UTC · Measured result · [Full entry](../cycles/journal.md#transfer-result-joint-t28-0)

Primary result · overlap-examples-head reached 45.58% Dice. +1.995 pp against archive (+4.58% relative). 4 regions improved. -0.210 pp against the strongest required comparison, overlap-head. 6 of 7 combinations supported. Best supported secondary · overlap-course-depth-examples-head at 48.40% Dice, 53.83% precision and 53.06% recall.

### Interpret · Five regions · Which combinations transfer?

2026-12-17 · 08:03 UTC · Five-region interpretation · [Full entry](../cycles/journal.md#transfer-report-joint-t28-0)

The registered overlap-examples-head primary is unsupported. Dice reaches 0.4558 versus 0.4359 (+0.0200), but loses 0.0021 to head alone despite beating depth by 0.0029 and examples by 0.0204. Precision rises from 0.4464 to 0.5016 while recall falls from 0.5074 to 0.4915. Precision improves everywhere, recall only at T24. Dice improves in four regions, reversing at T28 (−0.0126). Missed stretches lengthen at T24 (+137 nm) and T32 (+134 nm).

### Can centerline supervision improve the joint classifier?

2026-12-17 · 13:10 UTC · Eligibility · [Full entry](../cycles/journal.md#model-investigations-interaction-centerline-joint-t28-0-screen)

The training objective and matched joint parents passed their independent requirements.

### Can centerline supervision improve the joint classifier?

2026-12-17 · 13:11 UTC · Investigator · [Full entry](../cycles/journal.md#model-investigations-interaction-centerline-joint-t28-0-plan)

Does centerline supervision complement depth, course and additional examples by recovering faint structures, or do general foreground supervision and changes in the precision–recall balance explain the gains?

### Can centerline supervision improve the joint classifier? · compare

2026-12-17 · 13:11 UTC · Valency review · [Full entry](../cycles/journal.md#model-investigations-interaction-centerline-joint-t28-0-review)

Skeleton supervision has meaningful external support for connectivity preservation. Alternative route supervision and threshold-dependent recovery demonstrate why shorter omissions alone cannot establish anatomical specificity. Locally, skeleton recall gained 0.00986 Dice and 0.02055 recall while shortening mean omissions by 158.48 nm. Six untreated combinations qualified. The full parent improved faint reach by 0.07911 despite losing 0.01863 route preference. The crossed interaction remains unmeasured.

### Can centerline supervision improve the joint classifier?

2026-12-17 · 13:11 UTC · Controlled comparison · [Full entry](../cycles/journal.md#model-investigations-interaction-centerline-joint-t28-0-registered)

Predict positive complementarity for the full primary. Dice should exceed the additive reference of 0.49384, mean omission shortening should exceed 158.48 nm relative to its parent, and faint-reach improvement should exceed the objective-alone improvement, with improved route preference. Report signed interactions for every admitted combination.

### Can foreground supervision improve the joint classifier?

2026-12-17 · 13:11 UTC · Eligibility · [Full entry](../cycles/journal.md#model-investigations-interaction-foreground-joint-t28-0-screen)

The objective did not pass its original comparisons and review.

### Can centerline supervision improve the joint classifier?

2026-12-17 · 14:58 UTC · Measured result · [Full entry](../cycles/journal.md#model-investigations-interaction-centerline-joint-t28-0-results)

Primary · overlap-centerline-course-depth-examples-head · 48.81% Dice, 54.61% precision, 53.23% recall. +5.221 pp against archive (+11.98% relative). +0.162 pp against overlap-centerline-depth-examples-head. Interaction -0.577 pp. Passed all controls. 2 of 6 passed.

### Can centerline supervision improve the joint classifier? · propose

2026-12-17 · 14:59 UTC · Investigator · [Full entry](../cycles/journal.md#model-investigations-interaction-centerline-joint-t28-0-report)

The registered primary succeeds on Dice but fails the complementarity prediction. Only depth plus examples independently supports a secondary case. All six beat the archive, but only two beat the strongest untreated model.

Scores below are Dice/precision/recall. Each comparison gives absolute changes in that order, followed by relative Dice change in parentheses. A denotes archive (0.43586/0.44642/0.50741), U the strongest untreated model (0.48398/0.53829/0.53057).

PRIMARY — Course+depth+examples: 0.48807/0.54607/0.53227. A +0.05221/+0.09965/+0.02486 (+0.11979). U +0.00408/+0.00778/+0.00170 (+0.00844).

SUPPORTED SECONDARY — Depth+examples: 0.48645/0.54474/0.53048. A +0.05059/+0.09832/+0.02307 (+0.11608). U +0.00246/+0.00645/−0.00009 (+0.00509).

REJECTED — Course+depth: 0.48076/0.53131/0.54204. A +0.04490/+0.08490/+0.03463 (+0.10302). U −0.00323/−0.00697/+0.01147 (−0.00667).
Depth: 0.48023/0.53337/0.53912. A +0.04437/+0.08696/+0.03171 (+0.10180). U −0.00376/−0.00491/+0.00855 (−0.00776).
Course+examples: 0.47390/0.51760/0.51641. A +0.03804/+0.07118/+0.00900 (+0.08729). U −0.01008/−0.02069/−0.01416 (−0.02084).
Course: 0.46813/0.50366/0.52921. A +0.03228/+0.05725/+0.02180 (+0.07405). U −0.01585/−0.03462/−0.00137 (−0.03276).

## Related questions

- [Which changes work together? · T28 excluded](joint-t28-0.md)
- [Controlled combinations](interactions.md)
- [Five regions · Recover long missed stretches](five-course-weighting.md)
- [Five regions · Learning from difficult unmarked tissue](five-example-selection.md)
- [Five regions · Does nonlinear feature mixing help?](five-nonlinear-head.md)
- [Five regions · Which transformer block follows the drawing?](five-encoder-depth.md)
- [Can centerline supervision improve the joint classifier?](centerline-joint-t28-0.md)
- [Can foreground supervision improve the joint classifier?](foreground-joint-t28-0.md)
