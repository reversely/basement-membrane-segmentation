# Can centerline supervision improve the joint classifier?

[Research map](../research-map.md) · Classifier and optimization · [Open in the dashboard](http://127.0.0.1:8765/research?area=classifier&thread=centerline-joint-t28-0)

**Supported** · Primary · overlap-centerline-course-depth-examples-head · 48.81% Dice, 54.61% precision, 53.23% recall. +5.221 pp against archive (+11.98% relative). +0.162 pp against overlap-centerline-depth-examples-head. Interaction -0.577 pp. Passed all controls. 2 of 6 passed.

## What would distinguish the explanations?

Predict positive complementarity for the full primary. Dice should exceed the additive reference of 0.49384, mean omission shortening should exceed 158.48 nm relative to its parent, and faint-reach improvement should exceed the objective-alone improvement, with improved route preference. Report signed interactions for every admitted combination.

Use every registered control with matched training and training-only calibration. Compare count-matched uniform foreground supervision across the six combinations under its separately qualified protocol for specificity. Inspect regional precision, recall and morphology, especially T40, where shorter omissions have coincided with substantial recall losses.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| original-centerline-course-depth-head vs original-centerline | Fixed · Five regions · Original | 44.98% | 47.28% | +2.30 pp | +5.11% | +4.65 pp | +1.77 pp | 4/5 |
| original-centerline-course-depth-head vs original-centerline-course-head | Fixed · Five regions · Original | 45.13% | 47.28% | +2.15 pp | +4.76% | +4.75 pp | +1.37 pp | 4/5 |
| original-centerline-course-depth-head vs original-centerline-depth-head | Fixed · Five regions · Original | 47.19% | 47.28% | +0.094 pp | +0.20% | -0.21 pp | +0.35 pp | 4/5 |
| original-centerline-course-depth-head vs original-course-depth-examples-head | Fixed · Five regions · Original | 47.55% | 47.28% | -0.27 pp | -0.57% | -0.51 pp | +0.79 pp | 1/5 |
| original-centerline-course-depth-head vs original-course-depth-head | Fixed · Five regions · Original | 47.46% | 47.28% | -0.18 pp | -0.38% | -0.13 pp | +0.46 pp | 2/5 |
| original-centerline-course-depth-head vs original-head | Fixed · Five regions · Original | 44.10% | 47.28% | +3.18 pp | +7.22% | +5.13 pp | +4.26 pp | 4/5 |
| original-centerline-course-depth-head vs original-linear | Fixed · Five regions · Original | 41.07% | 47.28% | +6.21 pp | +15.11% | +12.06 pp | +3.17 pp | 4/5 |
| original-centerline-course-depth-head vs original-archive | Fixed · Five regions · Original | 41.04% | 47.28% | +6.24 pp | +15.21% | +12.10 pp | +3.20 pp | 4/5 |
| overlap-centerline-course-depth-head vs overlap-centerline | Fixed · Five regions · Overlap | 46.78% | 48.08% | +1.30 pp | +2.78% | +2.54 pp | +1.91 pp | 4/5 |
| overlap-centerline-course-depth-head vs overlap-centerline-course-head | Fixed · Five regions · Overlap | 46.81% | 48.08% | +1.26 pp | +2.70% | +2.76 pp | +1.28 pp | 4/5 |
| overlap-centerline-course-depth-head vs overlap-centerline-depth-head | Fixed · Five regions · Overlap | 48.02% | 48.08% | +0.053 pp | +0.11% | -0.21 pp | +0.29 pp | 1/5 |
| overlap-centerline-course-depth-head vs overlap-course-depth-examples-head | Fixed · Five regions · Overlap | 48.40% | 48.08% | -0.32 pp | -0.67% | -0.70 pp | +1.15 pp | 1/5 |
| overlap-centerline-course-depth-head vs overlap-course-depth-head | Fixed · Five regions · Overlap | 48.09% | 48.08% | -0.010 pp | -0.021% | -0.23 pp | +0.55 pp | 1/5 |
| overlap-centerline-course-depth-head vs overlap-head | Fixed · Five regions · Overlap | 45.79% | 48.08% | +2.28 pp | +4.99% | +2.95 pp | +3.97 pp | 4/5 |
| overlap-centerline-course-depth-head vs overlap-linear | Fixed · Five regions · Overlap | 43.60% | 48.08% | +4.47 pp | +10.25% | +8.42 pp | +3.49 pp | 4/5 |
| overlap-centerline-course-depth-head vs overlap-archive | Fixed · Five regions · Overlap | 43.59% | 48.08% | +4.49 pp | +10.30% | +8.49 pp | +3.46 pp | 4/5 |
| original-centerline-course-examples-head vs original-centerline | Fixed · Five regions · Original | 44.98% | 45.76% | +0.78 pp | +1.73% | +1.52 pp | -1.24 pp | 4/5 |
| original-centerline-course-examples-head vs original-centerline-course-head | Fixed · Five regions · Original | 45.13% | 45.76% | +0.63 pp | +1.39% | +1.62 pp | -1.64 pp | 4/5 |
| original-centerline-course-examples-head vs original-centerline-examples-head | Fixed · Five regions · Original | 45.50% | 45.76% | +0.26 pp | +0.57% | -0.005 pp | +0.097 pp | 4/5 |
| original-centerline-course-examples-head vs original-course-depth-examples-head | Fixed · Five regions · Original | 47.55% | 45.76% | -1.79 pp | -3.77% | -3.64 pp | -2.22 pp | 1/5 |
| original-centerline-course-examples-head vs original-course-examples-head | Fixed · Five regions · Original | 44.45% | 45.76% | +1.31 pp | +2.94% | +1.66 pp | +1.48 pp | 4/5 |
| original-centerline-course-examples-head vs original-head | Fixed · Five regions · Original | 44.10% | 45.76% | +1.66 pp | +3.77% | +2.00 pp | +1.26 pp | 5/5 |
| original-centerline-course-examples-head vs original-linear | Fixed · Five regions · Original | 41.07% | 45.76% | +4.69 pp | +11.41% | +8.93 pp | +0.17 pp | 5/5 |
| original-centerline-course-examples-head vs original-archive | Fixed · Five regions · Original | 41.04% | 45.76% | +4.72 pp | +11.50% | +8.97 pp | +0.20 pp | 5/5 |
| overlap-centerline-course-examples-head vs overlap-centerline | Fixed · Five regions · Overlap | 46.78% | 47.39% | +0.61 pp | +1.31% | +1.17 pp | -0.65 pp | 4/5 |
| overlap-centerline-course-examples-head vs overlap-centerline-course-head | Fixed · Five regions · Overlap | 46.81% | 47.39% | +0.58 pp | +1.23% | +1.39 pp | -1.28 pp | 4/5 |
| overlap-centerline-course-examples-head vs overlap-centerline-examples-head | Fixed · Five regions · Overlap | 46.94% | 47.39% | +0.45 pp | +0.95% | -0.081 pp | +0.62 pp | 4/5 |
| overlap-centerline-course-examples-head vs overlap-course-depth-examples-head | Fixed · Five regions · Overlap | 48.40% | 47.39% | -1.01 pp | -2.08% | -2.07 pp | -1.42 pp | 1/5 |
| overlap-centerline-course-examples-head vs overlap-course-examples-head | Fixed · Five regions · Overlap | 46.34% | 47.39% | +1.05 pp | +2.26% | +1.70 pp | +0.85 pp | 4/5 |
| overlap-centerline-course-examples-head vs overlap-head | Fixed · Five regions · Overlap | 45.79% | 47.39% | +1.60 pp | +3.49% | +1.58 pp | +1.41 pp | 5/5 |
| overlap-centerline-course-examples-head vs overlap-linear | Fixed · Five regions · Overlap | 43.60% | 47.39% | +3.79 pp | +8.68% | +7.05 pp | +0.93 pp | 5/5 |
| overlap-centerline-course-examples-head vs overlap-archive | Fixed · Five regions · Overlap | 43.59% | 47.39% | +3.80 pp | +8.73% | +7.12 pp | +0.90 pp | 5/5 |
| original-centerline-course-head vs original-centerline | Fixed · Five regions · Original | 44.98% | 45.13% | +0.15 pp | +0.33% | -0.100 pp | +0.40 pp | 4/5 |
| original-centerline-course-head vs original-course-depth-examples-head | Fixed · Five regions · Original | 47.55% | 45.13% | -2.42 pp | -5.09% | -5.26 pp | -0.58 pp | 1/5 |
| original-centerline-course-head vs original-course-head | Fixed · Five regions · Original | 44.41% | 45.13% | +0.72 pp | +1.62% | +0.37 pp | +2.12 pp | 3/5 |
| original-centerline-course-head vs original-head | Fixed · Five regions · Original | 44.10% | 45.13% | +1.03 pp | +2.34% | +0.38 pp | +2.90 pp | 3/5 |
| original-centerline-course-head vs original-linear | Fixed · Five regions · Original | 41.07% | 45.13% | +4.06 pp | +9.88% | +7.31 pp | +1.80 pp | 5/5 |
| original-centerline-course-head vs original-archive | Fixed · Five regions · Original | 41.04% | 45.13% | +4.09 pp | +9.97% | +7.35 pp | +1.83 pp | 5/5 |
| overlap-centerline-course-head vs overlap-centerline | Fixed · Five regions · Overlap | 46.78% | 46.81% | +0.037 pp | +0.078% | -0.22 pp | +0.63 pp | 3/5 |
| overlap-centerline-course-head vs overlap-course-depth-examples-head | Fixed · Five regions · Overlap | 48.40% | 46.81% | -1.59 pp | -3.28% | -3.46 pp | -0.14 pp | 1/5 |
| overlap-centerline-course-head vs overlap-course-head | Fixed · Five regions · Overlap | 46.12% | 46.81% | +0.70 pp | +1.51% | +0.41 pp | +1.63 pp | 4/5 |
| overlap-centerline-course-head vs overlap-head | Fixed · Five regions · Overlap | 45.79% | 46.81% | +1.02 pp | +2.23% | +0.18 pp | +2.69 pp | 4/5 |
| overlap-centerline-course-head vs overlap-linear | Fixed · Five regions · Overlap | 43.60% | 46.81% | +3.21 pp | +7.36% | +5.66 pp | +2.21 pp | 4/5 |
| overlap-centerline-course-head vs overlap-archive | Fixed · Five regions · Overlap | 43.59% | 46.81% | +3.23 pp | +7.40% | +5.72 pp | +2.18 pp | 4/5 |
| original-centerline-depth-examples-head vs original-centerline | Fixed · Five regions · Original | 44.98% | 48.02% | +3.04 pp | +6.75% | +5.46 pp | +1.41 pp | 4/5 |
| original-centerline-depth-examples-head vs original-centerline-depth-head | Fixed · Five regions · Original | 47.19% | 48.02% | +0.83 pp | +1.76% | +0.60 pp | -0.012 pp | 4/5 |
| original-centerline-depth-examples-head vs original-centerline-examples-head | Fixed · Five regions · Original | 45.50% | 48.02% | +2.52 pp | +5.54% | +3.93 pp | +2.74 pp | 4/5 |
| original-centerline-depth-examples-head vs original-course-depth-examples-head | Fixed · Five regions · Original | 47.55% | 48.02% | +0.47 pp | +0.98% | +0.30 pp | +0.42 pp | 3/5 |
| original-centerline-depth-examples-head vs original-depth-examples-head | Fixed · Five regions · Original | 47.43% | 48.02% | +0.58 pp | +1.23% | +0.35 pp | +0.28 pp | 3/5 |
| original-centerline-depth-examples-head vs original-head | Fixed · Five regions · Original | 44.10% | 48.02% | +3.92 pp | +8.89% | +5.94 pp | +3.90 pp | 4/5 |
| original-centerline-depth-examples-head vs original-linear | Fixed · Five regions · Original | 41.07% | 48.02% | +6.94 pp | +16.90% | +12.86 pp | +2.81 pp | 5/5 |
| original-centerline-depth-examples-head vs original-archive | Fixed · Five regions · Original | 41.04% | 48.02% | +6.98 pp | +17.00% | +12.91 pp | +2.84 pp | 5/5 |
| overlap-centerline-depth-examples-head vs overlap-centerline | Fixed · Five regions · Overlap | 46.78% | 48.64% | +1.87 pp | +3.99% | +3.89 pp | +0.76 pp | 4/5 |
| overlap-centerline-depth-examples-head vs overlap-centerline-depth-head | Fixed · Five regions · Overlap | 48.02% | 48.64% | +0.62 pp | +1.30% | +1.14 pp | -0.86 pp | 3/5 |
| overlap-centerline-depth-examples-head vs overlap-centerline-examples-head | Fixed · Five regions · Overlap | 46.94% | 48.64% | +1.70 pp | +3.62% | +2.63 pp | +2.03 pp | 4/5 |
| overlap-centerline-depth-examples-head vs overlap-course-depth-examples-head | Fixed · Five regions · Overlap | 48.40% | 48.64% | +0.25 pp | +0.51% | +0.65 pp | -0.009 pp | 2/5 |
| overlap-centerline-depth-examples-head vs overlap-depth-examples-head | Fixed · Five regions · Overlap | 48.24% | 48.64% | +0.40 pp | +0.84% | +0.47 pp | -0.13 pp | 4/5 |
| overlap-centerline-depth-examples-head vs overlap-head | Fixed · Five regions · Overlap | 45.79% | 48.64% | +2.85 pp | +6.23% | +4.29 pp | +2.81 pp | 4/5 |
| overlap-centerline-depth-examples-head vs overlap-linear | Fixed · Five regions · Overlap | 43.60% | 48.64% | +5.04 pp | +11.56% | +9.77 pp | +2.34 pp | 4/5 |
| overlap-centerline-depth-examples-head vs overlap-archive | Fixed · Five regions · Overlap | 43.59% | 48.64% | +5.06 pp | +11.61% | +9.83 pp | +2.31 pp | 4/5 |
| original-centerline-depth-head vs original-centerline | Fixed · Five regions · Original | 44.98% | 47.19% | +2.20 pp | +4.90% | +4.85 pp | +1.42 pp | 4/5 |
| original-centerline-depth-head vs original-course-depth-examples-head | Fixed · Five regions · Original | 47.55% | 47.19% | -0.37 pp | -0.77% | -0.30 pp | +0.43 pp | 1/5 |
| original-centerline-depth-head vs original-depth-head | Fixed · Five regions · Original | 46.96% | 47.19% | +0.23 pp | +0.49% | +0.46 pp | +0.23 pp | 3/5 |
| original-centerline-depth-head vs original-head | Fixed · Five regions · Original | 44.10% | 47.19% | +3.09 pp | +7.00% | +5.34 pp | +3.91 pp | 4/5 |
| original-centerline-depth-head vs original-linear | Fixed · Five regions · Original | 41.07% | 47.19% | +6.11 pp | +14.88% | +12.26 pp | +2.82 pp | 4/5 |
| original-centerline-depth-head vs original-archive | Fixed · Five regions · Original | 41.04% | 47.19% | +6.15 pp | +14.98% | +12.31 pp | +2.85 pp | 4/5 |
| overlap-centerline-depth-head vs overlap-centerline | Fixed · Five regions · Overlap | 46.78% | 48.02% | +1.25 pp | +2.66% | +2.75 pp | +1.62 pp | 4/5 |
| overlap-centerline-depth-head vs overlap-course-depth-examples-head | Fixed · Five regions · Overlap | 48.40% | 48.02% | -0.38 pp | -0.78% | -0.49 pp | +0.85 pp | 1/5 |
| overlap-centerline-depth-head vs overlap-depth-head | Fixed · Five regions · Overlap | 47.66% | 48.02% | +0.37 pp | +0.77% | +0.17 pp | +0.44 pp | 4/5 |
| overlap-centerline-depth-head vs overlap-head | Fixed · Five regions · Overlap | 45.79% | 48.02% | +2.23 pp | +4.87% | +3.15 pp | +3.68 pp | 4/5 |
| overlap-centerline-depth-head vs overlap-linear | Fixed · Five regions · Overlap | 43.60% | 48.02% | +4.42 pp | +10.13% | +8.63 pp | +3.20 pp | 4/5 |
| overlap-centerline-depth-head vs overlap-archive | Fixed · Five regions · Overlap | 43.59% | 48.02% | +4.44 pp | +10.18% | +8.70 pp | +3.17 pp | 4/5 |
| original-centerline-course-depth-examples-head vs original-centerline | Fixed · Five regions · Original | 44.98% | 48.12% | +3.13 pp | +6.97% | +5.73 pp | +1.35 pp | 4/5 |
| original-centerline-course-depth-examples-head vs original-centerline-course-depth-head | Fixed · Five regions · Original | 47.28% | 48.12% | +0.83 pp | +1.77% | +1.08 pp | -0.42 pp | 3/5 |
| original-centerline-course-depth-examples-head vs original-centerline-course-examples-head | Fixed · Five regions · Original | 45.76% | 48.12% | +2.36 pp | +5.15% | +4.21 pp | +2.58 pp | 4/5 |
| original-centerline-course-depth-examples-head vs original-centerline-depth-examples-head | Fixed · Five regions · Original | 48.02% | 48.12% | +0.098 pp | +0.20% | +0.27 pp | -0.058 pp | 3/5 |
| original-centerline-course-depth-examples-head vs original-course-depth-examples-head | Fixed · Five regions · Original | 47.55% | 48.12% | +0.56 pp | +1.18% | +0.57 pp | +0.36 pp | 3/5 |
| original-centerline-course-depth-examples-head vs original-head | Fixed · Five regions · Original | 44.10% | 48.12% | +4.02 pp | +9.11% | +6.21 pp | +3.84 pp | 4/5 |
| original-centerline-course-depth-examples-head vs original-linear | Fixed · Five regions · Original | 41.07% | 48.12% | +7.04 pp | +17.14% | +13.14 pp | +2.75 pp | 5/5 |
| original-centerline-course-depth-examples-head vs original-archive | Fixed · Five regions · Original | 41.04% | 48.12% | +7.08 pp | +17.24% | +13.18 pp | +2.78 pp | 5/5 |
| overlap-centerline-course-depth-examples-head vs overlap-centerline | Fixed · Five regions · Overlap | 46.78% | 48.81% | +2.03 pp | +4.34% | +4.02 pp | +0.94 pp | 4/5 |
| overlap-centerline-course-depth-examples-head vs overlap-centerline-course-depth-head | Fixed · Five regions · Overlap | 48.08% | 48.81% | +0.73 pp | +1.52% | +1.48 pp | -0.98 pp | 4/5 |
| overlap-centerline-course-depth-examples-head vs overlap-centerline-course-examples-head | Fixed · Five regions · Overlap | 47.39% | 48.81% | +1.42 pp | +2.99% | +2.85 pp | +1.59 pp | 3/5 |
| overlap-centerline-course-depth-examples-head vs overlap-centerline-depth-examples-head | Fixed · Five regions · Overlap | 48.64% | 48.81% | +0.16 pp | +0.33% | +0.13 pp | +0.18 pp | 3/5 |
| overlap-centerline-course-depth-examples-head vs overlap-course-depth-examples-head | Fixed · Five regions · Overlap | 48.40% | 48.81% | +0.41 pp | +0.84% | +0.78 pp | +0.17 pp | 2/5 |
| overlap-centerline-course-depth-examples-head vs overlap-head | Fixed · Five regions · Overlap | 45.79% | 48.81% | +3.02 pp | +6.59% | +4.42 pp | +2.99 pp | 4/5 |
| overlap-centerline-course-depth-examples-head vs overlap-linear | Fixed · Five regions · Overlap | 43.60% | 48.81% | +5.20 pp | +11.93% | +9.90 pp | +2.52 pp | 4/5 |
| overlap-centerline-course-depth-examples-head vs overlap-archive | Fixed · Five regions · Overlap | 43.59% | 48.81% | +5.22 pp | +11.98% | +9.97 pp | +2.49 pp | 4/5 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| original-centerline-course-depth-head vs original-centerline | Fixed · Five regions · Original | +5.81 pp | +7.28 pp | -3.79 pp | +2.67 pp |
| original-centerline-course-depth-head vs original-centerline-course-head | Fixed · Five regions · Original | +5.59 pp | +7.31 pp | -1.86 pp | +4.70 pp |
| original-centerline-course-depth-head vs original-centerline-depth-head | Fixed · Five regions · Original | -0.41 pp | -0.18 pp | -0.069 pp | +4.01 pp |
| original-centerline-course-depth-head vs original-course-depth-examples-head | Fixed · Five regions · Original | +0.71 pp | -1.80 pp | +1.07 pp | +11.37 pp |
| original-centerline-course-depth-head vs original-course-depth-head | Fixed · Five regions · Original | +1.02 pp | +0.31 pp | +1.28 pp | +1.84 pp |
| original-centerline-course-depth-head vs original-head | Fixed · Five regions · Original | +8.03 pp | +9.68 pp | -0.69 pp | -8.18 pp |
| original-centerline-course-depth-head vs original-linear | Fixed · Five regions · Original | +12.77 pp | +12.61 pp | +0.065 pp | +1.84 pp |
| original-centerline-course-depth-head vs original-archive | Fixed · Five regions · Original | +12.80 pp | +12.59 pp | +0.13 pp | +4.70 pp |
| overlap-centerline-course-depth-head vs overlap-centerline | Fixed · Five regions · Overlap | +4.99 pp | +4.83 pp | -1.14 pp | -15.12 pp |
| overlap-centerline-course-depth-head vs overlap-centerline-course-head | Fixed · Five regions · Overlap | +4.42 pp | +5.37 pp | +0.002 pp | -8.79 pp |
| overlap-centerline-course-depth-head vs overlap-centerline-depth-head | Fixed · Five regions · Overlap | -0.016 pp | +0.43 pp | -1.13 pp | -15.95 pp |
| overlap-centerline-course-depth-head vs overlap-course-depth-examples-head | Fixed · Five regions · Overlap | +1.06 pp | -0.42 pp | +3.38 pp | +0.18 pp |
| overlap-centerline-course-depth-head vs overlap-course-depth-head | Fixed · Five regions · Overlap | +0.89 pp | +0.41 pp | +2.88 pp | -3.79 pp |
| overlap-centerline-course-depth-head vs overlap-head | Fixed · Five regions · Overlap | +6.98 pp | +6.03 pp | +0.079 pp | -17.34 pp |
| overlap-centerline-course-depth-head vs overlap-linear | Fixed · Five regions · Overlap | +10.40 pp | +7.54 pp | +1.52 pp | -2.94 pp |
| overlap-centerline-course-depth-head vs overlap-archive | Fixed · Five regions · Overlap | +10.52 pp | +7.49 pp | +1.52 pp | -0.44 pp |
| original-centerline-course-examples-head vs original-centerline | Fixed · Five regions · Original | +1.08 pp | +1.29 pp | -0.90 pp | +5.83 pp |
| original-centerline-course-examples-head vs original-centerline-course-head | Fixed · Five regions · Original | +0.87 pp | +1.31 pp | +1.02 pp | +7.86 pp |
| original-centerline-course-examples-head vs original-centerline-examples-head | Fixed · Five regions · Original | +0.79 pp | +0.60 pp | -0.069 pp | +7.98 pp |
| original-centerline-course-examples-head vs original-course-depth-examples-head | Fixed · Five regions · Original | -4.01 pp | -7.79 pp | +3.96 pp | +14.52 pp |
| original-centerline-course-examples-head vs original-course-examples-head | Fixed · Five regions · Original | +2.34 pp | +3.00 pp | +2.30 pp | -2.98 pp |
| original-centerline-course-examples-head vs original-head | Fixed · Five regions · Original | +3.31 pp | +3.68 pp | +2.20 pp | -5.02 pp |
| original-centerline-course-examples-head vs original-linear | Fixed · Five regions · Original | +8.04 pp | +6.62 pp | +2.95 pp | +5.00 pp |
| original-centerline-course-examples-head vs original-archive | Fixed · Five regions · Original | +8.08 pp | +6.60 pp | +3.02 pp | +7.86 pp |
| overlap-centerline-course-examples-head vs overlap-centerline | Fixed · Five regions · Overlap | +1.14 pp | +0.59 pp | +0.57 pp | -10.71 pp |
| overlap-centerline-course-examples-head vs overlap-centerline-course-head | Fixed · Five regions · Overlap | +0.56 pp | +1.13 pp | +1.71 pp | -4.38 pp |
| overlap-centerline-course-examples-head vs overlap-centerline-examples-head | Fixed · Five regions · Overlap | +0.66 pp | +0.12 pp | +1.21 pp | +1.44 pp |
| overlap-centerline-course-examples-head vs overlap-course-depth-examples-head | Fixed · Five regions · Overlap | -2.79 pp | -4.65 pp | +5.09 pp | +4.59 pp |
| overlap-centerline-course-examples-head vs overlap-course-examples-head | Fixed · Five regions · Overlap | +1.71 pp | +0.97 pp | +2.51 pp | -1.41 pp |
| overlap-centerline-course-examples-head vs overlap-head | Fixed · Five regions · Overlap | +3.13 pp | +1.80 pp | +1.79 pp | -12.94 pp |
| overlap-centerline-course-examples-head vs overlap-linear | Fixed · Five regions · Overlap | +6.55 pp | +3.31 pp | +3.23 pp | +1.47 pp |
| overlap-centerline-course-examples-head vs overlap-archive | Fixed · Five regions · Overlap | +6.67 pp | +3.26 pp | +3.23 pp | +3.97 pp |
| original-centerline-course-head vs original-centerline | Fixed · Five regions · Original | +0.21 pp | -0.028 pp | -1.92 pp | -2.02 pp |
| original-centerline-course-head vs original-course-depth-examples-head | Fixed · Five regions · Original | -4.88 pp | -9.11 pp | +2.93 pp | +6.67 pp |
| original-centerline-course-head vs original-course-head | Fixed · Five regions · Original | +1.18 pp | +2.16 pp | -0.043 pp | +0.48 pp |
| original-centerline-course-head vs original-head | Fixed · Five regions · Original | +2.44 pp | +2.37 pp | +1.17 pp | -12.88 pp |
| original-centerline-course-head vs original-linear | Fixed · Five regions · Original | +7.17 pp | +5.30 pp | +1.93 pp | -2.86 pp |
| original-centerline-course-head vs original-archive | Fixed · Five regions · Original | +7.21 pp | +5.28 pp | +2.00 pp | +0.00 pp |
| overlap-centerline-course-head vs overlap-centerline | Fixed · Five regions · Overlap | +0.57 pp | -0.54 pp | -1.14 pp | -6.33 pp |
| overlap-centerline-course-head vs overlap-course-depth-examples-head | Fixed · Five regions · Overlap | -3.35 pp | -5.79 pp | +3.38 pp | +8.97 pp |
| overlap-centerline-course-head vs overlap-course-head | Fixed · Five regions · Overlap | +1.66 pp | +0.68 pp | +0.007 pp | -2.59 pp |
| overlap-centerline-course-head vs overlap-head | Fixed · Five regions · Overlap | +2.56 pp | +0.66 pp | +0.077 pp | -8.56 pp |
| overlap-centerline-course-head vs overlap-linear | Fixed · Five regions · Overlap | +5.98 pp | +2.17 pp | +1.52 pp | +5.85 pp |
| overlap-centerline-course-head vs overlap-archive | Fixed · Five regions · Overlap | +6.11 pp | +2.12 pp | +1.52 pp | +8.35 pp |
| original-centerline-depth-examples-head vs original-centerline | Fixed · Five regions · Original | +6.18 pp | +8.29 pp | -4.77 pp | +4.78 pp |
| original-centerline-depth-examples-head vs original-centerline-depth-head | Fixed · Five regions · Original | -0.039 pp | +0.84 pp | -1.05 pp | +6.11 pp |
| original-centerline-depth-examples-head vs original-centerline-examples-head | Fixed · Five regions · Original | +5.88 pp | +7.60 pp | -3.94 pp | +6.92 pp |
| original-centerline-depth-examples-head vs original-course-depth-examples-head | Fixed · Five regions · Original | +1.09 pp | -0.79 pp | +0.089 pp | +13.47 pp |
| original-centerline-depth-examples-head vs original-depth-examples-head | Fixed · Five regions · Original | +1.21 pp | -0.19 pp | +1.46 pp | -8.48 pp |
| original-centerline-depth-examples-head vs original-head | Fixed · Five regions · Original | +8.41 pp | +10.69 pp | -1.67 pp | -6.08 pp |
| original-centerline-depth-examples-head vs original-linear | Fixed · Five regions · Original | +13.14 pp | +13.62 pp | -0.92 pp | +3.94 pp |
| original-centerline-depth-examples-head vs original-archive | Fixed · Five regions · Original | +13.18 pp | +13.60 pp | -0.85 pp | +6.80 pp |
| overlap-centerline-depth-examples-head vs overlap-centerline | Fixed · Five regions · Overlap | +5.25 pp | +5.11 pp | -2.18 pp | -12.44 pp |
| overlap-centerline-depth-examples-head vs overlap-centerline-depth-head | Fixed · Five regions · Overlap | +0.24 pp | +0.71 pp | -2.17 pp | -13.28 pp |
| overlap-centerline-depth-examples-head vs overlap-centerline-examples-head | Fixed · Five regions · Overlap | +4.77 pp | +4.64 pp | -1.54 pp | -0.29 pp |
| overlap-centerline-depth-examples-head vs overlap-course-depth-examples-head | Fixed · Five regions · Overlap | +1.32 pp | -0.14 pp | +2.34 pp | +2.86 pp |
| overlap-centerline-depth-examples-head vs overlap-depth-examples-head | Fixed · Five regions · Overlap | +1.39 pp | -0.001 pp | +1.77 pp | +5.69 pp |
| overlap-centerline-depth-examples-head vs overlap-head | Fixed · Five regions · Overlap | +7.23 pp | +6.31 pp | -0.96 pp | -14.67 pp |
| overlap-centerline-depth-examples-head vs overlap-linear | Fixed · Five regions · Overlap | +10.66 pp | +7.83 pp | +0.48 pp | -0.26 pp |
| overlap-centerline-depth-examples-head vs overlap-archive | Fixed · Five regions · Overlap | +10.78 pp | +7.78 pp | +0.48 pp | +2.24 pp |
| original-centerline-depth-head vs original-centerline | Fixed · Five regions · Original | +6.22 pp | +7.45 pp | -3.72 pp | -1.33 pp |
| original-centerline-depth-head vs original-course-depth-examples-head | Fixed · Five regions · Original | +1.12 pp | -1.63 pp | +1.14 pp | +7.36 pp |
| original-centerline-depth-head vs original-depth-head | Fixed · Five regions · Original | +1.82 pp | +0.12 pp | +0.089 pp | -1.67 pp |
| original-centerline-depth-head vs original-head | Fixed · Five regions · Original | +8.45 pp | +9.85 pp | -0.62 pp | -12.19 pp |
| original-centerline-depth-head vs original-linear | Fixed · Five regions · Original | +13.18 pp | +12.79 pp | +0.13 pp | -2.17 pp |
| original-centerline-depth-head vs original-archive | Fixed · Five regions · Original | +13.21 pp | +12.77 pp | +0.20 pp | +0.69 pp |
| overlap-centerline-depth-head vs overlap-centerline | Fixed · Five regions · Overlap | +5.01 pp | +4.40 pp | -0.017 pp | +0.83 pp |
| overlap-centerline-depth-head vs overlap-course-depth-examples-head | Fixed · Five regions · Overlap | +1.08 pp | -0.85 pp | +4.51 pp | +16.13 pp |
| overlap-centerline-depth-head vs overlap-depth-head | Fixed · Five regions · Overlap | +1.17 pp | +0.85 pp | +1.98 pp | +3.83 pp |
| overlap-centerline-depth-head vs overlap-head | Fixed · Five regions · Overlap | +6.99 pp | +5.60 pp | +1.20 pp | -1.39 pp |
| overlap-centerline-depth-head vs overlap-linear | Fixed · Five regions · Overlap | +10.41 pp | +7.12 pp | +2.65 pp | +13.02 pp |
| overlap-centerline-depth-head vs overlap-archive | Fixed · Five regions · Overlap | +10.54 pp | +7.07 pp | +2.65 pp | +15.52 pp |
| original-centerline-course-depth-examples-head vs original-centerline | Fixed · Five regions · Original | +6.52 pp | +8.71 pp | -4.50 pp | -6.21 pp |
| original-centerline-course-depth-examples-head vs original-centerline-course-depth-head | Fixed · Five regions · Original | +0.72 pp | +1.43 pp | -0.71 pp | -8.89 pp |
| original-centerline-course-depth-examples-head vs original-centerline-course-examples-head | Fixed · Five regions · Original | +5.44 pp | +7.43 pp | -3.60 pp | -12.05 pp |
| original-centerline-course-depth-examples-head vs original-centerline-depth-examples-head | Fixed · Five regions · Original | +0.34 pp | +0.42 pp | +0.27 pp | -10.99 pp |
| original-centerline-course-depth-examples-head vs original-course-depth-examples-head | Fixed · Five regions · Original | +1.43 pp | -0.37 pp | +0.35 pp | +2.48 pp |
| original-centerline-course-depth-examples-head vs original-head | Fixed · Five regions · Original | +8.75 pp | +11.11 pp | -1.41 pp | -17.07 pp |
| original-centerline-course-depth-examples-head vs original-linear | Fixed · Five regions · Original | +13.49 pp | +14.04 pp | -0.65 pp | -7.05 pp |
| original-centerline-course-depth-examples-head vs original-archive | Fixed · Five regions · Original | +13.52 pp | +14.02 pp | -0.58 pp | -4.19 pp |
| overlap-centerline-course-depth-examples-head vs overlap-centerline | Fixed · Five regions · Overlap | +5.24 pp | +5.59 pp | -2.32 pp | -0.98 pp |
| overlap-centerline-course-depth-examples-head vs overlap-centerline-course-depth-head | Fixed · Five regions · Overlap | +0.25 pp | +0.76 pp | -1.18 pp | +14.14 pp |
| overlap-centerline-course-depth-examples-head vs overlap-centerline-course-examples-head | Fixed · Five regions · Overlap | +4.10 pp | +5.00 pp | -2.89 pp | +9.74 pp |
| overlap-centerline-course-depth-examples-head vs overlap-centerline-depth-examples-head | Fixed · Five regions · Overlap | -0.009 pp | +0.48 pp | -0.14 pp | +11.47 pp |
| overlap-centerline-course-depth-examples-head vs overlap-course-depth-examples-head | Fixed · Five regions · Overlap | +1.31 pp | +0.35 pp | +2.20 pp | +14.33 pp |
| overlap-centerline-course-depth-examples-head vs overlap-head | Fixed · Five regions · Overlap | +7.23 pp | +6.80 pp | -1.10 pp | -3.20 pp |
| overlap-centerline-course-depth-examples-head vs overlap-linear | Fixed · Five regions · Overlap | +10.65 pp | +8.31 pp | +0.34 pp | +11.21 pp |
| overlap-centerline-course-depth-examples-head vs overlap-archive | Fixed · Five regions · Overlap | +10.77 pp | +8.26 pp | +0.34 pp | +13.71 pp |

[Trial protocol](../experiments/centerline-joint-t28-0/protocol.md) · [Matched inputs](../experiments/centerline-joint-t28-0/registration.json) · [Measurements](../experiments/centerline-joint-t28-0/results.json)

## Next decision

Propose · Run one paired, multi-seed objective comparison across all six combinations on independent drawings, preregistering the full primary and regional recall safeguards.

[Screened literature and proposals](../literature/classifier/README.md) · [Screening decisions](../literature/classifier/screening.json)

## Worklog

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

### Can one head use two depths without losing T40?

2026-12-17 · 16:35 UTC · Evidence review · [Full entry](../cycles/journal.md#five-split-depth-screening)

The active model reached 48.81% Dice on nine reused drawings in five regions. Precision was 54.61% and recall 53.23%.

### Review the representation comparison

2026-12-17 · 16:35 UTC · Investigator · [Full entry](../cycles/journal.md#five-split-depth-admit)

Admit the registered 15-fit comparison. Block 6 raises mean Dice by 1.417 points with centerline supervision and 2.054 without it, while recall falls in T24, T32 and T40 under both objectives. T46 particularly motivates preserving separate projections because block 12 improves both precision and recall there. The two frozen depths, matched training evidence and released heads support the exact intervention. Five fits each for split, reversed assignment and early averaging distinguish routing, initialization sensitivity and premature mixing. The frozen late ensemble adds no fits. This is an informative use of the budget on the reused panel.

### Separate depth projections · 15 fits

2026-12-17 · 16:35 UTC · Registration · [Full entry](../cycles/journal.md#five-split-depth-registered)

Locked primary split. Newly scored arms include split, reversed, early, late.

### Do the TEM localization gains transfer to the marked serial face?

2026-12-17 · 17:34 UTC · Evidence review · [Full entry](../cycles/journal.md#serial-frozen-depth-screening)

The frozen TEM primary scored 48.81% on five regions. Reading the middle block changed Dice by +1.42 pp against the final block.

### Admit a transfer test on the serial stack

2026-12-17 · 17:35 UTC · Investigator · [Full entry](../cycles/journal.md#serial-frozen-depth-assignment)

The registered frozen comparison is eligible. Exploratory five-region TEM Dice improved by 5.22 percentage points over the archive and 1.42 points over the matched final block. Compare blocks 6 and 12 at original and half-core spacing, holding the centerline objective, training examples, exclusions, five folds, frozen heads, source cutoffs and native inference conditions paired. Seal all seven planes before evaluation. Use the existing serial mask without refitting or tuning.

### Transfer both readouts without adaptation

2026-12-17 · 17:35 UTC · Registration · [Full entry](../cycles/journal.md#serial-frozen-depth-registered)

Freeze every decision across 7 serial planes before opening the drawing.

### Can one head use two depths without losing T40?

2026-12-17 · 17:45 UTC · Measured result · [Full entry](../cycles/journal.md#five-split-depth-measured)

The primary did not beat overlap-late. Averaging the two single-depth scores reached 52.30% Dice (+3.497 pp vs the parent). It was a registered control. All three trained arms inherited the original weights, so no weight reassignment was required. Recovery passed the field and region checks. Reversing the initialized columns changed Dice by +3.077 pp.

### Review the representation result

2026-12-17 · 17:45 UTC · Interpretation · [Full entry](../cycles/journal.md#five-split-depth-interpret)

Retain the signed mask decision. The split is unsupported on both grids. On nine reused drawings, overlap Dice, precision and recall were 0.51773, 0.57331 and 0.54828. Candidate-minus-incumbent effects were +0.02966, +0.02724 and +0.01600, with relative Dice +0.06077. Against the archive they were +0.08187, +0.12689 and +0.04087, with relative Dice +0.18784. All five regions gained overlap Dice, and the minimum leave-one-region-out gain was +0.02377. However, the frozen late ensemble won. Split-minus-late effects were −0.00531 Dice, −0.03230 precision and +0.00653 recall. Its greater fitted capacity complicates attribution but does not waive the registered comparison. No efficacy claim follows.

### Follow the representation evidence

2026-12-17 · 17:46 UTC · Valency review · [Full entry](../cycles/journal.md#five-split-depth-followup)

Test whether directional agreement across short gaps identifies missing drawn filament extent beyond what local contrast alone predicts. Orientation-based extraction motivates this mechanism (33859868), and topology-sensitive proofreading motivates measuring individual interruptions (1612.08036v2). The strongest counterevidence is that constant late averaging already beat the split by 0.00531 Dice and 0.03230 precision. T28 lost 308.82 nm of extent despite improved precision, while matched-recall evaluation exposed a 0.03168 Dice loss. Reversing the earlier assignment also slightly improved Dice. These observations undermine any presumed advantage from depth specialization.

### Can local ranks recover recall without losing the T40 gain?

2026-12-17 · 17:46 UTC · Evidence review · [Full entry](../cycles/journal.md#five-local-ranking-screening)

The active model reached 48.81% Dice on nine reused drawings in five regions. Precision was 54.61% and recall 53.23%.

### Review the sampling comparison

2026-12-17 · 17:46 UTC · Investigator · [Full entry](../cycles/journal.md#five-local-ranking-admit)

The matched examples contrasts satisfy admission. Hard weighting gains 0.731 pp Dice with centerline supervision and 0.312 pp without it, while recall falls in T01, T28 and T32 under both objectives. The registered spatial and ordered assignments use the available rows, preserve weight distributions and marked supervision, and isolate the assignment change at ten paired fits across five folds. All five training checks show substantially lower real-core concentration under spatial ranking than under either comparator. The ordered control makes this an informative test of whether spatial grouping adds value beyond regrouping alone. The bounded cost is justified for this exploratory question.

### Local teacher ranks · 10 fits

2026-12-17 · 17:46 UTC · Registration · [Full entry](../cycles/journal.md#five-local-ranking-registered)

Locked primary spatial. Newly scored arms include spatial, ordered.

### Can annotated local references recover the correct course?

2026-12-17 · 18:19 UTC · Evidence review · [Full entry](../cycles/journal.md#five-local-references-screening)

Hard-example weighting changed mean Dice by +0.731 pp and recall by -0.977 pp.

### Assess Can annotated local references recover the correct course?

2026-12-17 · 18:19 UTC · Investigator · [Full entry](../cycles/journal.md#five-local-references-assignment)

The matched comparison supports admission. M improved equal-region Dice by 0.731 percentage points and precision by 1.476 points, while recall fell 0.977 points and route preference fell 1.180 points. T01, T28 and T32 meet the joint failure criterion, exceeding the required two regions. T28 also lost 0.307 Dice points. The cutoff-independent route losses motivate testing whether spatially aligned local references recover missed courses. This question is distinct from depth averaging, hidden-interval completion and prompted segmentation. The nine drawings, frozen features, regional exclusions and nine competing controls support a controlled exploratory comparison.

### Local examples from training drawings

2026-12-17 · 18:19 UTC · Registration · [Full entry](../cycles/journal.md#five-local-references-registration)

The registered local primary, the equal average of ranked M and N, will achieve strictly higher unrounded equal-region Dice than every control and improve both recall and route preference over M in at least two of T01, T28 and T32.

### Can local ranks recover recall without losing the T40 gain?

2026-12-17 · 18:21 UTC · Measured result · [Full entry](../cycles/journal.md#five-local-ranking-measured)

The primary did not beat overlap-centerline-course-depth-examples-head, overlap-centerline-depth-examples-head, overlap-ordered. The recall prediction failed. Trade-offs include dice, recall, route.

### Review the sampling result

2026-12-17 · 18:22 UTC · Interpretation · [Full entry](../cycles/journal.md#five-local-ranking-interpret)

Retain the incumbent and the signed mask decision. On nine reused drawings, spatial sampling failed both forecast predictions. Overlap Dice, precision and recall were 0.48551, 0.53976 and 0.52907. Candidate-minus-control differences in that order were −0.00256, −0.00631 and −0.00320 against the incumbent, and +0.04966, +0.09334 and +0.02166 against the archive. The ordered regrouping control also beat spatial sampling on all three measures (−0.00211, −0.00486, −0.00541). Removing course supervision likewise beat spatial sampling on Dice by 0.00094. Only two of five regions gained Dice, and every leave-one-region-out mean remained negative.

### Follow the sampling evidence

2026-12-17 · 18:22 UTC · Valency review · [Full entry](../cycles/journal.md#five-local-ranking-followup)

Retain the incumbent and signed mask decision. Test whether spatial dispersion improves drawn-overlap Dice without sacrificing precision when teacher-estimated negative difficulty is matched. The previous allocation substantially lowered weighted teacher logits, leaving this mechanism unresolved. Error-guided segmentation and pathology mining reports support taking difficulty seriously. None establishes a benefit from dispersion at fixed difficulty.

### Do separate depth projections and local ranks reinforce each other?

2026-12-17 · 18:24 UTC · Evidence review · [Full entry](../cycles/journal.md#five-split-ranking-screening)

Representation changed Dice by +2.966 pp. The required comparisons failed against overlap-late.

### Can annotated local references recover the correct course?

2026-12-17 · 18:46 UTC · Measured result · [Full entry](../cycles/journal.md#five-local-references-result)

Recovered recall and route preference in no target region. Failed Dice comparisons · overlap-archive, overlap-centerline-course-depth-examples-head, overlap-centerline-course-depth-head, overlap-late, overlap-paired, overlap-rank.

### Can annotated local references recover the correct course?

2026-12-17 · 18:47 UTC · Interpretation · [Full entry](../cycles/journal.md#five-local-references-interpretation)

Reject the registered forecast. Local fusion failed six of nine Dice comparisons and recovered joint recall and route preference in zero of three triggered regions, against two required. Candidate-minus-control changes below are percentage points in Dice, precision, recall, P and faint reach, respectively, followed by relative Dice change and regional Dice wins out of five.

Weighted classifier −12.17, −18.08, −8.77, −5.14, −9.07 | −24.94% | 0
Unweighted classifier −11.44, −16.60, −9.75, −6.32, −8.31 | −23.80% | 0
Late depth average −15.67, −24.03, −9.72, −9.97, −12.29 | −29.96% | 0
Archived overlap −6.95, −8.11, −6.28, −4.80, −0.82 | −15.94% | 1
Mean similarity fusion +4.88, +9.33, −1.78, +3.01, −1.43 | +15.38% | 5
Shifted retrieval fusion +20.62, +19.83, +22.58, +7.18, +38.52 | +128.70% | 5
Paired classifiers −12.04, −13.53, −13.22, −6.00, −8.54 | −24.73% | 0
Ranked classifier −12.31, −13.76, −13.37, −5.88, −9.07 | −25.14% | 0
Retrieval alone +16.15, +20.24, +2.00, +10.24, +21.18 | +78.85% | 5

### Local examples from training drawings · propose

2026-12-17 · 18:48 UTC · Literature review · [Full entry](../cycles/journal.md#five-local-references-followup)

Test whether spatially coherent reference matches can resolve ambiguous classifier rankings. Patch querying supports candidate discovery, while non-local correlation suggests that relationships among matches may help distinguish continuous structures. The strongest counterevidence is local. Previous fusion lost 15.67 Dice points and 9.97 route-preference points against late depth averaging. Even where route preference improved against the weighted classifier, omission lengthened. Better retrieval alignment alone therefore provides little justification for another additive fusion test.

### Do the TEM localization gains transfer to the marked serial face?

2026-12-17 · 20:01 UTC · Measured result · [Full entry](../cycles/journal.md#serial-frozen-depth-measured)

Face 0031 · 0.00% primary Dice. The primary missed its joint rule.

### Where did recognition transfer?

2026-12-17 · 20:02 UTC · Interpretation · [Full entry](../cycles/journal.md#serial-frozen-depth-interpret)

The registered prediction is falsified. Middle-block overlap scored zero Dice, precision and recall, predicting 107 pixels, all false positives (coverage 0.00000567). Against the evaluation-exposed prior, Dice fell 0.092634, precision 0.050798 and recall 0.525052, with 71,501 marked pixels lost and none recovered. Against final-block overlap, the respective losses were 0.007281, 0.026408 and 0.004222, with 575 lost and none recovered. Middle-block original spacing tied on all three scores, with zero lost or recovered and 147 false positives.

### Serial recognition · defer

2026-12-17 · 20:03 UTC · Literature review · [Full entry](../cycles/journal.md#serial-frozen-depth-followup)

The next hypothesis is that frozen middle-block scores retain useful target-domain discrimination comparable to final-block scores despite failure at the TEM cutoff. Cross-acquisition visual correspondences make this plausible (31603817). The strongest local counterevidence is that both middle-block grids recovered zero marked pixels, while final-block original spacing retained 2,097 that middle-block original spacing lost. Persistent sparsity across six fields strengthens concern about representation failure. The positive overlap interaction arose from deterioration in the final block and provides no evidence of middle-block recovery.

## Related questions

- [Five regions · Which combinations transfer?](five-joint-t28-0.md)
- [Reward coverage of each complete training centerline](loss-five-nonlinear-head-layout.md)
- [Five regions · Does nonlinear feature mixing help?](five-nonlinear-head.md)
- [Do the TEM localization gains transfer to the marked serial face?](serial-frozen-depth.md)
- [Can one head use two depths without losing T40?](five-split-depth.md)
- [Can local ranks recover recall without losing the T40 gain?](five-local-ranking.md)
- [Do separate depth projections and local ranks reinforce each other?](five-split-ranking.md)
- [Can annotated local references recover the correct course?](five-local-references.md)
