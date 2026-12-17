# Controlled training matrix for T28 excluded

[Control policy](../../cycles/model-investigations/combinations.md) · [Registered queries](../../cycles/model-investigations/matrices/joint-t28-0/queries.json) · [Screening and interpretation](../../cycles/model-investigations/matrices/joint-t28-0/review.json)

The complete design has 16 cells, including the unchanged parent and 4 measured single interventions. Reserve 44 additional fits. The primary comparison is course-depth-examples-head against head.

| Factor | Matched experiment | Gain over parent | Gain over control | Regions gaining over both |
|---|---|---:|---:|---:|
| course | [course-weighting](../course-weighting/results.json) | +0.351 pp | +0.462 pp | 3 |
| examples | [example-selection](../example-selection/results.json) | +0.279 pp | +0.779 pp | 3 |
| head | [nonlinear-head](../nonlinear-head/results.json) | +3.201 pp | +0.488 pp | 3 |
| depth | [encoder-depth](../encoder-depth/results.json) | +2.446 pp | +3.865 pp | 3 |

## Evidence

All four candidates improve aggregate Dice over both parent and matched control. The tanh head is the strongest observed single against the parent (+0.03201), although its advantage over identity is only +0.00488. Intermediate features and tanh both sacrifice recall in region four. Skeleton weighting improves recall there, while hard examples show mixed regional effects.

## Transfer limits

Screening uses only the supplied abstracts and excerpts. No included study establishes this lung TEM interaction. Single-factor results cannot establish joint effects, statistical reliability or recovery of the regional deficit. Literature scores are not transferable.

## Prediction

Predict a negative intermediate-depth × tanh interaction on Dice. Both may preferentially retain high-confidence positives, compounding missed detections in region four. Predict a positive skeleton-weighting × intermediate-depth interaction if skeleton emphasis restores weak true positives while retaining discrimination. Hard-example sampling may attenuate that benefit by concentrating training on ambiguous pixels. Overall, I predict the full combination will fail to reliably beat tanh alone.

## Alternative

The strongest contrary result would be a reproducible full-combination advantage over the best single, with positive depth × tanh interaction, restored region-four recall and sustained precision at matched recall. This would favor complementary discrimination. If differences disappear at matched recall, calibration shifts become the stronger explanation.

## Controls

Train and report all 16 subsets of skeleton weighting, hard examples, tanh and intermediate depth, including the parent and every leave-one-out model. Preserve matched permuted, identity and late-depth controls. Pair splits, seeds, training budgets and evaluation procedures. Select the best single on validation data and lock it before held-out testing. The registered primary contrast is full minus best-single Dice. Estimate secondary pairwise differences-in-differences across remaining factor settings, report regional precision and recall, and compare precision at matched recall. Use paired uncertainty intervals clustered by independent specimen. A positive primary contrast supports combination utility. Attribute synergy only where interaction contrasts support it.

## Rejection rule

Stop advancement if the lower bound of the paired 95% confidence interval for full-minus-best-single Dice is at or below zero. Report all outcomes regardless. Reject the predicted negative depth × tanh interaction if its interval lies entirely above zero. Treat an interval spanning zero as inconclusive.

## Next question

Does the density of skeleton annotations determine whether spatial weighting preserves thin-structure connectivity on independently acquired lung TEM specimens?
