# Five regions · Does nonlinear feature mixing help?

[Research map](../research-map.md) · Classifier and optimization · [Open in the dashboard](http://127.0.0.1:8765/research?area=classifier&thread=five-nonlinear-head)

**Supported** · 45.79% Dice across all five studied regions. +2.205 pp against archived overlap (+5.06% relative). Precision +5.543 pp, recall -0.505 pp. Dice increased in 4 of five regions.

## What would distinguish the explanations?

Overlapping tanh will exceed archived W+E overlap in equal-region Dice and also exceed fresh W+E and identity on overlap. Original-grid results will indicate whether the advantage depends on grid choice. A persistent recall deficit would qualify any Dice gain as a trade-off.

Match tanh and identity on all 393 features, width 16, initialization, training pixels, batch order, AdamW updates and calibration procedure. Change only the hidden activation. Fit fresh W+E on the same training groups and matched pixels to assess whether refitting explains the archived comparison.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| overlap-tanh vs original-archive | Fixed · Five regions | 41.04% | 45.79% | +4.75 pp | +11.58% | +10.12 pp | +0.062 pp | 5/5 |
| overlap-tanh vs original-identity | Fixed · Five regions | 43.03% | 45.79% | +2.76 pp | +6.42% | +7.14 pp | -0.68 pp | 5/5 |
| overlap-tanh vs original-linear | Fixed · Five regions | 41.07% | 45.79% | +4.72 pp | +11.48% | +10.07 pp | +0.033 pp | 5/5 |
| overlap-tanh vs original-tanh | Fixed · Five regions | 44.10% | 45.79% | +1.69 pp | +3.84% | +3.15 pp | +1.13 pp | 5/5 |
| overlap-tanh vs overlap-identity | Fixed · Five regions | 45.21% | 45.79% | +0.58 pp | +1.28% | +3.54 pp | -1.27 pp | 3/5 |
| overlap-tanh vs overlap-linear | Fixed · Five regions | 43.60% | 45.79% | +2.19 pp | +5.01% | +5.48 pp | -0.47 pp | 4/5 |
| overlap-tanh vs overlap-archive | Fixed · Five regions | 43.59% | 45.79% | +2.21 pp | +5.06% | +5.54 pp | -0.51 pp | 4/5 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| overlap-tanh vs original-archive | Fixed · Five regions | +7.00 pp | +7.62 pp | +0.92 pp | +16.19 pp |
| overlap-tanh vs original-identity | Fixed · Five regions | +4.69 pp | +4.56 pp | +3.78 pp | +21.75 pp |
| overlap-tanh vs original-linear | Fixed · Five regions | +6.97 pp | +7.64 pp | +0.85 pp | +13.33 pp |
| overlap-tanh vs original-tanh | Fixed · Five regions | +2.23 pp | +4.70 pp | +0.088 pp | +3.31 pp |
| overlap-tanh vs overlap-identity | Fixed · Five regions | +2.05 pp | +0.20 pp | +1.63 pp | +15.56 pp |
| overlap-tanh vs overlap-linear | Fixed · Five regions | +3.42 pp | +1.51 pp | +1.44 pp | +14.40 pp |
| overlap-tanh vs overlap-archive | Fixed · Five regions | +3.55 pp | +1.46 pp | +1.44 pp | +16.90 pp |

[Trial protocol](../experiments/five-nonlinear-head/protocol.md) · [Matched inputs](../experiments/five-nonlinear-head/registration.json) · [Measurements](../experiments/five-nonlinear-head/results.json)

## Next decision

Does tanh retain its Dice and route-preference advantage over identity at matched recall without increasing omission length? Compare paired threshold sweeps with a prespecified recall target and region-level reporting.

[Screened literature and proposals](../literature/classifier/README.md) · [Screening decisions](../literature/classifier/screening.json)

**Future protocol** · [Training proposal · overlap-tanh](../literature/agenda.md#method-five-nonlinear-head)

Retain · Retain the screened proposal unchanged as a prospective hypothesis. Persistent omissions justify testing whether direct centerline supervision helps. Add unit-weight 1 − mean(p over S) to tanh training, using existing training-drawing skeletons only and skipping empty skeletons. Fixed skeletons may penalize valid displaced routes or encourage excess foreground.

## Worklog

### Test all regions · Does nonlinear feature mixing help?

2026-12-17 · 05:20 UTC · Five-region assignment · [Full entry](../cycles/journal.md#model-investigations-assignment-nonlinear-head)

Tanh raised equal-region Dice from 37.28% to 40.48% against W+E (+3.201 percentage points, 8.59% relative), but only from 39.99% against identity (+0.488 points, 1.22% relative). It beat both comparators in three of four regions and six of eight fields. Against identity, precision gained 3.398 points while recall lost 1.032 points. Both region 4 fields reversed the Dice benefit. Image 8 fell from 42.53% to 38.48% against identity, with recall falling from 34.42% to 27.35%. This supports evaluating a precision-led trade-off. Unmarked tissue remains of unknown status.

### Result · Five regions · Does nonlinear feature mixing help?

2026-12-17 · 05:48 UTC · Measured result · [Full entry](../cycles/journal.md#model-investigations-result-five-nonlinear-head)

45.79% Dice across all five studied regions. +2.205 pp against archived overlap (+5.06% relative). Precision +5.543 pp, recall -0.505 pp. Dice increased in 4 of five regions.

### Interpret · Five regions · Does nonlinear feature mixing help?

2026-12-17 · 05:48 UTC · Five-region interpretation · [Full entry](../cycles/journal.md#model-investigations-report-five-nonlinear-head)

Across five equally weighted regions, overlap-tanh improved Dice from 0.43586 to 0.45791 (+0.02205), winning four regions. Precision rose 0.05543 and recall fell 0.00505. Route preference P rose 0.01441 and faint reach F rose 0.01462. Against the linear refit, Dice improved 0.02187. Against matched identity, the gain narrowed to 0.00578, with precision +0.03544, recall −0.01267, P +0.01625 and F +0.00205. Omission length increased in six of nine fields, averaging approximately +17.1 nm with equal region weights.

### Match training recall · overlap-tanh

2026-12-17 · 06:06 UTC · Follow-up question · [Full entry](../cycles/journal.md#question-five-nonlinear-head)

overlap-identity/omission_nm · T24 +140.7 nm, T28 +28.4 nm, T32 +118.0 nm, T40 +120.6 nm

### Research · Match training recall · overlap-tanh

2026-12-17 · 06:07 UTC · Valency review · [Full entry](../cycles/journal.md#screen-five-nonlinear-head)

Tanh gained 0.00578 mean Dice against identity, winning three regions, with precision up 0.03544 and recall down 0.01267. Omissions increased in T24, T28, T32 and T40 by approximately 141, 28, 118 and 121 nm. Increased selectivity remains plausible.

### Result · Match training recall · overlap-tanh

2026-12-17 · 06:34 UTC · Measured result · [Full entry](../cycles/journal.md#matched-result-five-nonlinear-head)

Validation Dice 45.43%, +0.317 pp against the matched control (+0.70% relative). Held-out recall changed by -2.961 pp. This is a threshold diagnostic.

### Interpret · Match training recall · overlap-tanh

2026-12-17 · 06:34 UTC · Investigator · [Full entry](../cycles/journal.md#matched-report-five-nonlinear-head)

The fold-specific training recall targets for T01, T24, T28, T32 and T40 were 0.778177, 0.720838, 0.735219, 0.745587 and 0.754068. Absolute residuals were at most 0.00000109 for identity and 0.00000071 for tanh, and zero for refit. Despite this close matching, validation recall fell by 0.02961 against identity and 0.01940 against refit, while precision rose by 0.04262 and 0.06039. Mean Dice improved by 0.00317 and 0.01825 respectively, with three and four regional wins.

### CoFi · separate recognition, selection and decoding

2026-12-17 · 06:34 UTC · Source review · [Full entry](../cycles/journal.md#model-investigations-reference-cofi)

overlap-tanh reached 45.79% on the five studied regions. It had the highest Dice among individual changes that cleared all controls and still had a repeated loss in course coverage, placement or route choice.

### CoFi · investigate longest missed stretch

2026-12-17 · 06:34 UTC · Follow-up question · [Full entry](../cycles/journal.md#model-investigations-question-cofi)

The nonlinear head increased the longest missed length relative to identity in all four affected groups. A CoFi-style component filter could aggravate this loss by deleting fragmented foreground proposals and making their pixels eligible for negative prompts. On identical coarse predictions, compare the original filter, bypassed filtering and filtering with rejected pixels excluded from negative sampling. Hold the decoder and sampling seeds fixed. Predict shorter omissions when rejected foreground is protected, particularly where negative prompts previously occupied missed intervals.

### Implementation review · match-five-nonlinear-head

2026-12-17 · 06:45 UTC · Eligibility · [Full entry](../cycles/journal.md#model-investigations-implementation-five-nonlinear-head)

Retain the screened proposal unchanged as a prospective hypothesis. Persistent omissions justify testing whether direct centerline supervision helps. Add unit-weight 1 − mean(p over S) to tanh training, using existing training-drawing skeletons only and skipping empty skeletons. Fixed skeletons may penalize valid displaced routes or encourage excess foreground.

### Reward coverage of each complete training centerline

2026-12-17 · 06:45 UTC · Implementation assigned · [Full entry](../cycles/journal.md#model-investigations-assigned-five-nonlinear-head)

The operator exactly implements the prospective tanh penalty at fixed unit weight. Each update averages 1 − mean sigmoid foreground probability over each nonempty drawing skeleton, giving every eligible drawing equal weight across the complete training batch. Binary skeletons are obtained by thinning original training drawings only. Clean training fields and existing drawings suffice. Persistent omissions motivate this experiment, but the continuity benefit remains untested.

### Reward coverage of each complete training centerline · submitted

2026-12-17 · 06:46 UTC · Source submitted · [Full entry](../cycles/journal.md#model-investigations-submitted-five-nonlinear-head)

An implementation agent submitted a candidate and tests.

### Reward coverage of each complete training centerline · ready to fit

2026-12-17 · 06:46 UTC · Independent checks · [Full entry](../cycles/journal.md#model-investigations-validated-five-nonlinear-head)

4 agent tests passed. Independent checks covered 12 value and gradient comparisons using 10,309 real training logits and their subsets.

### Reward coverage of each complete training centerline · five regions

2026-12-17 · 06:50 UTC · Controlled fit · [Full entry](../cycles/journal.md#model-investigations-fit-five-nonlinear-head)

Direct centerline supervision should shorten mean omissions and improve faint reach and route preference.

### CoFi · register three prompt policies and six masks

2026-12-17 · 07:02 UTC · Controlled fit · [Full entry](../cycles/journal.md#model-investigations-transfer-cofi-lung)

Protecting rejected foreground from negative sampling will shorten final longest missed lengths versus source filtering, especially where source negatives occupy missed intervals. Lower intermediate coverage can still produce better final masks.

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

### Can foreground supervision improve the joint classifier?

2026-12-17 · 13:11 UTC · Eligibility · [Full entry](../cycles/journal.md#model-investigations-interaction-foreground-joint-t28-0-screen)

The objective did not pass its original comparisons and review.

### CoFi · separate the coarse, filtering and decoder effects

2026-12-17 · 13:19 UTC · Measured result · [Full entry](../cycles/journal.md#model-investigations-measured-cofi-lung)

7.09% Dice across all five studied regions. -36.498 pp against archived overlap (-83.74% relative). Precision -39.245 pp, recall -34.472 pp. Dice increased in 0 of five regions. Average longest missed stretch changed by -64.6 nm against the published prompts. The registered protection hypothesis failed.

### CoFi · examine recognition

2026-12-17 · 13:20 UTC · Investigator · [Full entry](../cycles/journal.md#model-investigations-interpreted-cofi-lung)

Reject promotion. The registered continuity prediction passed directionally, but both Dice safeguards failed. Protected minus source shortened the mean longest omission by 64.6 nm while reducing Dice by 0.0020. Against unpruned decoding, Dice fell by 0.0801 and omissions lengthened by 1478.6 nm.

All six native stages underperformed the common archive reference (Dice 0.4359). Dice and signed differences from archive were coarse 0.1117 (−0.3242), area 0.1113 (−0.3246), extent 0.0473 (−0.3886), unpruned 0.1510 (−0.2849), source 0.0729 (−0.3630) and protected 0.0709 (−0.3650).

Protected minus coarse, area and extent changed mean longest omissions by +334.9, +304.9 and −659.8 nm respectively. Against the prior tanh model, protected lost 0.3870 Dice and added 2427.6 nm. Against archive, it added 2444.7 nm. Both references outperformed protection on Dice and continuity in every group.

### CoFi · propose the next intervention

2026-12-17 · 13:20 UTC · Literature review · [Full entry](../cycles/journal.md#model-investigations-followup-cofi-lung)

Close the negative-protection intervention. Its 64.6 nm mean omission improvement accompanied a 0.0020 Dice loss and depended on one group. No source negative occupied rejected annotated foreground. Coarse recall of 0.1032 motivates testing recognition before pruning. Multiscale EM representation learning and aligned intermediate features provide a plausible intervention (2308.09917v3, 32863491). Resolution-sensitive membrane transfer supplies indirect motivation (2305.02569v1).

### Does centerline support shorten omissions across training draws?

2026-12-17 · 14:12 UTC · Evidence review · [Full entry](../cycles/journal.md#paired-draws-screening)

The first matched draw changed the equal-region longest missed run by -80.99 nm and Dice by +0.727 pp against equal-count painted support.

### Frame the paired training test

2026-12-17 · 14:12 UTC · Investigator · [Full entry](../cycles/journal.md#paired-draws-proposal)

Does centerline sampling reproducibly shorten the longest segmentation omissions on these exact lung TEM images across independently randomized training draws? The current single draw supports the registered direction. Repeated paired draws can estimate the effect and its uncertainty conditional on these images and the training protocol. They cannot establish generalization to independent tissue, specimens or imaging conditions, or prove the underlying biological mechanism. Reused grids and leave-one-region-out analyses provide sensitivity checks, not independent replications.

### Screen the evidence for replication

2026-12-17 · 14:12 UTC · Valency review · [Full entry](../cycles/journal.md#paired-draws-review)

Connectivity-aware supervision can reduce discontinuities in elongated structures, and training randomness can produce apparently significant segmentation differences. Neither abstract establishes the registered effect directly. The local matched control supplies the strongest justification. Centerline minus foreground averaged −80.986 nm on overlap, favoring seven of nine fields and four of five regions. Every omitted-region mean remained negative. The original-grid mean was −68.140 nm. Separately, overlap Dice increased by 0.007272, or 0.727 percentage points and 1.58% relative to foreground, across all five regions.

### Reserve all matched training draws

2026-12-17 · 14:12 UTC · Registration · [Full entry](../cycles/journal.md#paired-draws-registration)

100 fits across 5 paired draws. All comparisons use the same nine fields.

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

### Centerline versus painted support · Draw 2

2026-12-17 · 15:04 UTC · Measured result · [Full entry](../cycles/journal.md#paired-draws-2-result)

Centerline minus equal-count painted support changed the mean longest omission by -59.93 nm. Dice changed +0.866 pp (+1.91% relative), precision +1.049 pp and recall +0.852 pp.

### Centerline versus painted support · Draw 1

2026-12-17 · 15:04 UTC · Measured result · [Full entry](../cycles/journal.md#paired-draws-1-result)

Centerline minus equal-count painted support changed the mean longest omission by -88.17 nm. Dice changed +0.533 pp (+1.18% relative), precision +1.434 pp and recall +0.316 pp.

### Centerline versus painted support · Draw 4

2026-12-17 · 15:56 UTC · Measured result · [Full entry](../cycles/journal.md#paired-draws-4-result)

Centerline minus equal-count painted support changed the mean longest omission by -54.67 nm. Dice changed +0.789 pp (+1.72% relative), precision +1.373 pp and recall +0.508 pp.

### Centerline versus painted support · Draw 3

2026-12-17 · 15:56 UTC · Measured result · [Full entry](../cycles/journal.md#paired-draws-3-result)

Centerline minus equal-count painted support changed the mean longest omission by -32.86 nm. Dice changed +1.118 pp (+2.49% relative), precision +1.190 pp and recall +1.676 pp.

### Centerline versus painted support · Draw 5

2026-12-17 · 16:33 UTC · Measured result · [Full entry](../cycles/journal.md#paired-draws-5-result)

Centerline minus equal-count painted support changed the mean longest omission by -60.26 nm. Dice changed +1.025 pp (+2.27% relative), precision +1.453 pp and recall +0.886 pp.

### Does centerline support shorten omissions across training draws?

2026-12-17 · 16:33 UTC · Replication · [Full entry](../cycles/journal.md#paired-draws-result)

Across 5 new draws, the equal-region change in longest omission was -59.18 nm (95% interval -83.66 to -34.70). Dice changed +0.866 pp (+1.91% relative).

### Interpret the independent training draws

2026-12-17 · 16:33 UTC · Investigator · [Full entry](../cycles/journal.md#paired-draws-decision)

Close as supported under the registered decision. Equal-region overlap omission averaged −59.18 nm, with a 95% interval of [−83.66, −34.70] nm. The five paired draws were −88.17, −59.93, −32.86, −54.67 and −60.26 nm. All favored centerline placement. All 25 leave-one-region-out estimates remained favorable, including those excluding T32.

## Related questions

- [Does nonlinear feature mixing help?](nonlinear-head.md)
- [Controlled combinations](interactions.md)
- [Five regions · Which combinations transfer?](five-joint-t28-0.md)
- [Match training recall · overlap-tanh](match-five-nonlinear-head.md)
- [What does CoFi remove before prompting?](cofi.md)
- [Can protecting rejected foreground shorten missed stretches?](cofi-lung.md)
- [Reward coverage of each complete training centerline](loss-five-nonlinear-head.md)
- [Reward coverage of each complete training centerline](loss-five-nonlinear-head-layout.md)
- [Compare centerline and uniform foreground supervision](foreground-five-nonlinear-head.md)
- [Compare centerline and uniform foreground supervision · both grids](foreground-five-nonlinear-head-grids.md)
- [Can centerline supervision improve the joint classifier?](centerline-joint-t28-0.md)
- [Can foreground supervision improve the joint classifier?](foreground-joint-t28-0.md)
- [Does centerline support shorten omissions across training draws?](paired-draws.md)
