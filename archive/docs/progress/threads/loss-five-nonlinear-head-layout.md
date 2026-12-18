# Reward coverage of each complete training centerline

[Research map](../research-map.md) · Classifier and optimization · [Open in the dashboard](http://127.0.0.1:8765/research?area=classifier&thread=loss-five-nonlinear-head-layout)

**Supported** · 46.78% Dice across all five studied regions. +3.191 pp against archived overlap (+7.32% relative). Precision +5.945 pp, recall +1.550 pp. Dice increased in 4 of five regions. +0.986 pp against zero weight (+2.15% relative). Longest omission against zero weight · -148.17 nm with equal region weights. The simple mean across nine fields is -158.48 nm. Negative changes mean shorter omissions.

## What would distinguish the explanations?

Direct centerline supervision should shorten mean omissions and improve faint reach and route preference.

Pair unit-weight tanh with zero-weight tanh using identical clean inputs, folds, seeds, initialization, features, sampling, AdamW updates, grids, calibration and decision rules. Retain the fresh logistic refit with full-batch logistic loss and require L-BFGS convergence. Preserve both architectures.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| overlap-penalty vs original-archive | Fixed · Five regions | 41.04% | 46.78% | +5.74 pp | +13.98% | +10.52 pp | +2.12 pp | 5/5 |
| overlap-penalty vs original-linear | Fixed · Five regions | 41.07% | 46.78% | +5.70 pp | +13.88% | +10.47 pp | +2.09 pp | 5/5 |
| overlap-penalty vs original-parent | Fixed · Five regions | 44.10% | 46.78% | +2.68 pp | +6.07% | +3.55 pp | +3.18 pp | 5/5 |
| overlap-penalty vs original-penalty | Fixed · Five regions | 44.98% | 46.78% | +1.79 pp | +3.99% | +3.07 pp | +0.69 pp | 5/5 |
| overlap-penalty vs original-unchanged | Fixed · Five regions | 44.10% | 46.78% | +2.68 pp | +6.07% | +3.55 pp | +3.18 pp | 5/5 |
| overlap-penalty vs overlap-linear | Fixed · Five regions | 43.60% | 46.78% | +3.17 pp | +7.28% | +5.88 pp | +1.58 pp | 4/5 |
| overlap-penalty vs overlap-parent | Fixed · Five regions | 45.79% | 46.78% | +0.99 pp | +2.15% | +0.40 pp | +2.05 pp | 4/5 |
| overlap-penalty vs overlap-unchanged | Fixed · Five regions | 45.79% | 46.78% | +0.99 pp | +2.15% | +0.40 pp | +2.05 pp | 4/5 |
| overlap-penalty vs overlap-archive | Fixed · Five regions | 43.59% | 46.78% | +3.19 pp | +7.32% | +5.94 pp | +1.55 pp | 4/5 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| overlap-penalty vs original-archive | Fixed · Five regions | +8.99 pp | +8.82 pp | +2.14 pp | +13.97 pp |
| overlap-penalty vs original-linear | Fixed · Five regions | +8.96 pp | +8.84 pp | +2.07 pp | +11.11 pp |
| overlap-penalty vs original-parent | Fixed · Five regions | +4.22 pp | +5.90 pp | +1.31 pp | +1.09 pp |
| overlap-penalty vs original-penalty | Fixed · Five regions | +1.99 pp | +3.51 pp | -1.78 pp | +11.94 pp |
| overlap-penalty vs original-unchanged | Fixed · Five regions | +4.22 pp | +5.90 pp | +1.31 pp | +1.09 pp |
| overlap-penalty vs overlap-linear | Fixed · Five regions | +5.41 pp | +2.71 pp | +2.66 pp | +12.18 pp |
| overlap-penalty vs overlap-parent | Fixed · Five regions | +1.99 pp | +1.20 pp | +1.22 pp | -2.22 pp |
| overlap-penalty vs overlap-unchanged | Fixed · Five regions | +1.99 pp | +1.20 pp | +1.22 pp | -2.22 pp |
| overlap-penalty vs overlap-archive | Fixed · Five regions | +5.53 pp | +2.66 pp | +2.66 pp | +14.68 pp |

[Trial protocol](../experiments/loss-five-nonlinear-head-layout/protocol.md) · [Matched inputs](../experiments/loss-five-nonlinear-head-layout/registration.json) · [Measurements](../experiments/loss-five-nonlinear-head-layout/results.json)

## Observed outcomes

Changes against the zero-weight training control. Longest omission against zero weight · -148.17 nm with equal region weights. The simple mean across nine fields is -158.48 nm. Negative changes mean shorter omissions.

| Region | Dice vs zero weight | Precision | Recall | Longest miss |
| --- | --- | --- | --- | --- |
| T01 | +0.600 pp | +1.736 pp | -1.903 pp | -87.04 nm |
| T24 | +1.005 pp | -1.557 pp | +4.013 pp | -9.95 nm |
| T28 | +3.008 pp | -0.292 pp | +3.802 pp | -132.53 nm |
| T32 | +1.035 pp | +0.042 pp | +5.660 pp | -549.18 nm |
| T40 | -0.719 pp | +2.081 pp | -1.297 pp | +37.85 nm |

[Source records](../experiments/loss-five-nonlinear-head-layout/results.json)

## Next decision

Compare the existing unit-weight skeleton penalty with a unit-weight penalty applied to an equal number of uniformly sampled foreground pixels per drawing, using existing training masks. Predefine mean omission change as the primary mechanistic endpoint and retain Dice, F, P and Q10 as secondary outcomes.

[Screened literature and proposals](../literature/classifier/README.md) · [Screening decisions](../literature/classifier/screening.json)

## Worklog

### Reward coverage of each complete training centerline · control mismatch

2026-12-17 · 07:14 UTC · Blocked · [Full entry](../cycles/journal.md#model-investigations-layout-failure-five-nonlinear-head)

Raw parent logits did not reproduce on T11.

### Reward coverage of each complete training centerline · reproduce parent layout

2026-12-17 · 07:19 UTC · Controlled inference · [Full entry](../cycles/journal.md#model-investigations-layout-five-nonlinear-head)

Decode all ten committed heads with their original parameter layout.

### Result · Reward coverage of each complete training centerline

2026-12-17 · 07:42 UTC · Measured result · [Full entry](../cycles/journal.md#model-investigations-outcome-five-nonlinear-head)

46.78% Dice across all five studied regions. +3.191 pp against archived overlap (+7.32% relative). Precision +5.945 pp, recall +1.550 pp. Dice increased in 4 of five regions. +0.986 pp against zero weight (+2.15% relative). Longest omission against zero weight · -148.17 nm with equal region weights. The simple mean across nine fields is -158.48 nm. Negative changes mean shorter omissions.

### Reward coverage of each complete training centerline · supported

2026-12-17 · 07:42 UTC · Investigator · [Full entry](../cycles/journal.md#model-investigations-review-five-nonlinear-head)

Longest omission against zero weight · -148.17 nm with equal region weights. The simple mean across nine fields is -158.48 nm. Negative changes mean shorter omissions.

### Which training sites mattered? · loss-five-nonlinear-head-layout

2026-12-17 · 07:59 UTC · Eligibility · [Full entry](../cycles/journal.md#model-investigations-sites-five-nonlinear-head-eligibility)

Compare the existing unit-weight skeleton penalty with a unit-weight penalty applied to an equal number of uniformly sampled foreground pixels per drawing, using existing training masks. Predefine mean omission change as the primary mechanistic endpoint and retain Dice, F, P and Q10 as secondary outcomes.

### Compare centerline and uniform foreground supervision

2026-12-17 · 07:59 UTC · Investigator · [Full entry](../cycles/journal.md#model-investigations-sites-five-nonlinear-head-plan)

Does centerline supervision shorten the equal-region mean longest omission more than an equally weighted penalty on the same number of uniformly sampled foreground pixels per drawing, with all other training and evaluation conditions fixed?

### Compare centerline and uniform foreground supervision · compare

2026-12-17 · 07:59 UTC · Valency review · [Full entry](../cycles/journal.md#model-investigations-sites-five-nonlinear-head-review)

The included abstracts directly inform skeleton recall performance but provide only indirect support for the proposed causal comparison. Neither establishes centerline specificity. The original investigator supported the mechanism and requested this control. Mean Dice reached 0.46777, exceeding archive by 0.03191, fresh logistic refit by 0.03172 and both parent and zero-weight tanh by 0.00986. Against zero weight, equal-region mean longest omission fell 148.17 nm, faint reach rose 0.01202 and route preference rose 0.01221. All commissioning criteria are met.

### Compare centerline and uniform foreground supervision

2026-12-17 · 07:59 UTC · Controlled comparison · [Full entry](../cycles/journal.md#model-investigations-sites-five-nonlinear-head-registered)

Commission the registered five fits. Per training drawing, uniformly sample distinct painted positions without replacement equal to its thinned count, allowing chance centerline overlap. Use registered PCG64 seeds, row-major sorting, caching and digest checks. Hold inputs, features, folds, coordinates, eligible drawings, unit weight, normalization, binary cross-entropy, scaler, initialization, permutations, batches, optimizer, updates, calibration and decision rules fixed. Preserve zero-weight tanh and all reference maps and cutoffs. Seal predictions before scoring. Report nine paired changes, field mean, leave-one-region-out effects, secondary grid and all registered secondary metrics separately.

### Compare centerline and uniform foreground supervision

2026-12-17 · 12:55 UTC · Stopped · [Full entry](../cycles/journal.md#model-investigations-sites-five-nonlinear-head-stopped)

All fields were sealed. Aggregation lacked paired diagnostics for the original grid.

### Compare centerline and uniform foreground supervision · both grids

2026-12-17 · 13:02 UTC · Measurement revision · [Full entry](../cycles/journal.md#model-investigations-sites-five-nonlinear-head-revised)

Retain 64 committed jobs from foreground-five-nonlinear-head. No additional fits.

### Compare centerline and uniform foreground supervision · both grids

2026-12-17 · 13:06 UTC · Measured result · [Full entry](../cycles/journal.md#model-investigations-sites-five-nonlinear-head-outcome)

46.05% Dice across all five studied regions. +2.464 pp against archived overlap (+5.65% relative). Precision +5.117 pp, recall +0.688 pp. Dice increased in 4 of five regions. Centerline omissions were shorter against matched foreground supervision (-80.99 nm, equal regions).

### Compare centerline and uniform foreground supervision · both grids · propose

2026-12-17 · 13:07 UTC · Investigator · [Full entry](../cycles/journal.md#model-investigations-sites-five-nonlinear-head-interpretation)

The primary mechanism passes its registered directional criterion. The equal-region overlap mean for longest omission is −80.986 nm (centerline minus foreground), favoring centerline. Separately, foreground Dice is 0.46049, precision 0.49759 and recall 0.51428. Foreground loses Dice to centerline in all five regions, averaging −0.007272 (−1.55% relative). The foreground claim is unsupported.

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

## Related questions

- [Reward coverage of each complete training centerline](loss-five-nonlinear-head.md)
- [Five regions · Does nonlinear feature mixing help?](five-nonlinear-head.md)
- [Match training recall · overlap-tanh](match-five-nonlinear-head.md)
- [Compare centerline and uniform foreground supervision](foreground-five-nonlinear-head.md)
- [Compare centerline and uniform foreground supervision · both grids](foreground-five-nonlinear-head-grids.md)
- [Can centerline supervision improve the joint classifier?](centerline-joint-t28-0.md)
