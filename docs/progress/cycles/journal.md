# Controller journal

[Earlier entries](../research-journal.md) · [Threads](../research-map.md) · [Research areas](../maps/README.md)

Entries follow the completion time in UTC. Each decision links to the recorded output, the matched measurements and the corresponding research thread. Field aliases in an investigator packet are scoped to its development search. The evidence pointers in the linked decision identify the original measurements.

<a id="model-investigations-result-example-selection"></a>

## 2026-12-17 · 05:06 UTC | Result · Learning from difficult unmarked tissue

Measured result · [example-selection](../threads/example-selection.md) · [Source](../experiments/example-selection/results.json)

Hard changed Dice by +0.279 pp against the parent (+0.75% relative) and +0.779 pp against permuted. Precision changed by +0.208 pp against the parent and +0.653 pp against permuted.

Regional Dice changes against the reference were T01 +0.461 pp, T24 +0.199 pp, T32 +0.350 pp, T40 +0.106 pp.

4.8 minutes of recorded work across 40 job attempts. All controls completed before publication.

<a id="model-investigations-decision-course-weighting"></a>

## 2026-12-17 · 05:07 UTC | Replicate · Recover long missed stretches

Investigator · [course-weighting](../threads/course-weighting.md) · [course-weighting-repeat](../threads/course-weighting-repeat.md) · [Source](../cycles/model-investigations/decisions/course-weighting.json)

Equal centreline weighting merits one independent pixel draw. Equal-region Dice rose from 39.35% to 39.78%, gaining 0.43 percentage points over W+E and 0.64 over permuted weights. Mean longest missed runs shortened by 15.38 and 23.06 nm respectively. Both comparisons support the geometry prediction. The modest effect and substantial field reversals make replication worthwhile before combining interventions.

Random redistribution of positive weights could alter classifier calibration and increase recall. The matched permutation performed worse on both primary endpoints, weakening that explanation. Against W+E, recall rose 0.88 percentage points while precision fell 0.04 points. Against permutation, both improved, although profile error increased by 0.0413. Sampling sensitivity remains plausible after one draw.

Repeat all three arms with an independent training-pixel draw from the same development images. Preserve the original evaluation and equal-region aggregation. Report Dice, precision, recall, longest missed runs and shared-site endpoints. Inspect actual bends and changed predictions outside drawings, treating unmarked tissue as unknown. Examine image 8 specifically, where missed length increased 151.74 nm and precision fell 2.55 percentage points despite higher recall. Check whether region 2 again dominates missed-length improvement. In region 3, image 5 shortened misses despite slightly lower Dice, while image 6 improved Dice without shortening misses. Region 1 also lost a little Dice.

Use qualifying W+E with uniform weights and a seeded within-field permutation of inverse-occupancy positive weights. Share training rows, classifier, scaling, features, tile geometry and total class weights across arms. Recompute occupancy for the new draw.

Course weighting will again increase equal-region Dice and shorten mean longest missed runs against both comparators. Recovery and route preference should improve directionally. These data cannot establish that apparent gaps require anatomical reconnection.

Reject replication if either comparator matches or exceeds course Dice or if course fails to shorten missed runs against either comparator. Recall alone is insufficient. If both endpoints replicate but the image 8 deterioration persists, withhold combination pending review of that localized cost and profile error.

<a id="model-investigations-result-nonlinear-head"></a>

## 2026-12-17 · 05:10 UTC | Result · Does nonlinear feature mixing help?

Measured result · [nonlinear-head](../threads/nonlinear-head.md) · [Source](../experiments/nonlinear-head/results.json)

Tanh changed Dice by +3.201 pp against the parent (+8.59% relative) and +0.488 pp against identity. Dice increased in 3 of 4 regions versus the original classifier. Recall changed by +0.505 pp.

Regional Dice changes against the reference were T01 +6.054 pp, T24 +2.578 pp, T32 +4.820 pp, T40 -0.649 pp.

8.8 minutes of recorded work across 40 job attempts. All controls completed before publication.

<a id="model-investigations-decision-example-selection"></a>

## 2026-12-17 · 05:12 UTC | Replicate · Learning from difficult unmarked tissue

Investigator · [example-selection](../threads/example-selection.md) · [example-selection-repeat](../threads/example-selection-repeat.md) · [Source](../cycles/model-investigations/decisions/example-selection.json)

Score-based weighting merits one independent training-pixel draw. Equal-region Dice increased by 0.279 percentage points over uniform W+E and 0.779 over permuted weights. Precision improved by 0.208 and 0.653 points respectively, meeting both predictions. Dice improved over W+E in all four regions and six of eight fields. The gain is modest, but its regional breadth and superiority to both controls justify replication before combining interventions. Costs include a 0.362-point reduction in faint reach and 0.104 fewer Q10 hits against W+E. Recall was nearly unchanged overall despite substantial regional reversals.

Permutation itself reduced Dice by 0.500 percentage points relative to W+E, explaining much of the apparent advantage over permutation. The smaller uniform-controlled gain remains. Region 2 lost 1.229 Dice points against permutation, while region 4 gained 2.667 points and accounted for most of the aggregate advantage. Images 1 and 8 lost Dice against W+E. A competing explanation is suppression of plausible unpainted membrane or displaced predictions. Improved measured precision cannot establish that high-scoring unmarked tissue is background. The faint-reach and review-hit costs make that uncertainty consequential.

Repeat all three arms using an independent training-pixel draw from the same images. Refit the scoring model for that draw and apply the original expected two-row selection weights. Preserve the original representation, fitting procedure, evaluation grid and equal-region aggregation. Report paired field and region results, separately auditing changed unmarked predictions, missed paint, faint reach and review hits. Assess replication before combining with centreline weighting. This measures sensitivity to pixel sampling within the development images.

Use the draw-specific uniform W+E parent and a within-field permutation of the hard weights. Hold training coordinates and class mass fixed across arms within the draw.

On the independent draw, hard weighting will exceed both uniform and permuted weighting in equal-region Dice and precision.

Stop advancement if replicated Dice fails to exceed either control. A precision loss against either control leaves the precision prediction unsupported, and a tie fails to confirm it. If both predictions replicate, assess recurrent faint-reach and review-hit costs before deciding whether combination is warranted.

<a id="model-investigations-decision-nonlinear-head"></a>

## 2026-12-17 · 05:12 UTC | Replicate · Does nonlinear feature mixing help?

Investigator · [nonlinear-head](../threads/nonlinear-head.md) · [nonlinear-head-repeat](../threads/nonlinear-head-repeat.md) · [Source](../cycles/model-investigations/decisions/nonlinear-head.json)

Tanh improved equal-region Dice from 37.28% to 40.48% against W+E, a gain of 3.201 percentage points (8.59% relative). Against matched identity, the gain narrowed to 0.488 points (1.22% relative). Tanh beat both controls in three of four regions and six of eight fields. The activation-specific gain merits one independent pixel draw before combining interventions. Its mechanism is distinct from the previously tested weighting changes. Against identity, precision rose 3.398 points, route preference rose 2.126 points, recovery rose 3.700 points and profile error fell 0.0544. Costs included 1.032 points of recall, 0.329 points of faint reach and 0.296 nm greater displacement. Q10 improved only 0.00625 hits, while Q5 fell 0.03125. Region 4 reversed the Dice advantage in both fields, losing 3.865 points overall against identity despite a 6.760-point precision gain and a 7.150-point recall loss. This is a precision-led trade-off. Unmarked tissue remains of unknown status.

The matched identity head gained 2.713 Dice points over W+E, accounting for approximately 85% of the apparent improvement. Shared parameterization and fitting changes are therefore the strongest rival explanation. The remaining nonlinear advantage could reflect training-pixel sampling variability. The reviewed studies support a controlled readout comparison but do not establish an isolated nonlinear benefit here.

Repeat W+E, identity and tanh on one independent training-pixel draw from the same eight images. Keep evaluation and equal-region aggregation fixed. Report paired Dice, precision, recall, anatomical endpoints and retrieval, with field-level reversals explicitly retained. Assess the replication separately before combining draws or interventions.

Share the new training pixels across all arms. Match identity and tanh on all 393 features, width 16, initialization, batch order, AdamW updates and calibration recipe. Change only the hidden activation. Retain original W+E as the second comparator.

Tanh will again exceed both controls in equal-region Dice. The incremental advantage over identity will be predominantly precision-driven.

Reject a reproducible nonlinear advantage if tanh ties or loses equal-region Dice against either control on the independent draw. If Dice improves with lower recall or poorer anatomy, retain the trade-off designation and withhold an unconditional recommendation to combine interventions.

<a id="model-investigations-assignment-nonlinear-head"></a>

## 2026-12-17 · 05:20 UTC | Test all regions · Does nonlinear feature mixing help?

Five-region assignment · [nonlinear-head](../threads/nonlinear-head.md) · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [Source](../cycles/model-investigations/assignments/nonlinear-head.json)

Tanh raised equal-region Dice from 37.28% to 40.48% against W+E (+3.201 percentage points, 8.59% relative), but only from 39.99% against identity (+0.488 points, 1.22% relative). It beat both comparators in three of four regions and six of eight fields. Against identity, precision gained 3.398 points while recall lost 1.032 points. Both region 4 fields reversed the Dice benefit. Image 8 fell from 42.53% to 38.48% against identity, with recall falling from 34.42% to 27.35%. This supports evaluating a precision-led trade-off. Unmarked tissue remains of unknown status.

The matched linear head accounts for most of the apparent improvement over W+E. Shared fitting choices could explain that improvement without a nonlinear advantage. Against identity, route preference gained 2.126 points, recovery gained 3.700 points and profile error fell 0.0544, but faint reach lost 0.329 points and displacement increased 0.296 nm. Q10 gained only 0.00625 hits and Q5 lost 0.03125. These auxiliary outcomes do not establish broader membrane recovery.

Run the fixed exploratory five-region comparison. In each rotation fit tanh, identity and fresh W+E on four groups and validate on the remaining group, holding out each group once. Evaluate original and overlapping grids for every fitted method, calibrating each method and grid separately using training groups only. Freeze the comparison before measurement. Average fields within regions and weight all five regions equally. Report paired Dice differences in percentage points and relative terms, every field reversal, precision, recall, faint reach, route preference, recovery, missed length, displacement, profile error and retrieval. Keep the development pixel-draw repeat separate.

Match tanh and identity on all 393 features, width 16, initialization, training pixels, batch order, AdamW updates and calibration procedure. Change only the hidden activation. Fit fresh W+E on the same training groups and matched pixels to assess whether refitting explains the archived comparison.

Overlapping tanh will exceed archived W+E overlap in equal-region Dice and also exceed fresh W+E and identity on overlap. Original-grid results will indicate whether the advantage depends on grid choice. A persistent recall deficit would qualify any Dice gain as a trade-off.

Reject the primary improvement if overlapping tanh ties or loses to archived W+E overlap. Withhold the specific nonlinear advantage if it ties or loses to either fresh W+E or identity on overlap, even if the primary comparison passes. Original-grid or auxiliary gains cannot rescue a failed overlap comparison. A repeated image 8 Dice loss against both controls accompanied by lower recall would rule out interpreting a positive mean as broadly improved recovery. Retain image 7 and any new reversals in the assessment.

<a id="model-investigations-assignment-course-weighting"></a>

## 2026-12-17 · 05:21 UTC | Test all regions · Recover long missed stretches

Five-region assignment · [course-weighting](../threads/course-weighting.md) · [five-course-weighting](../threads/five-course-weighting.md) · [Source](../cycles/model-investigations/assignments/course-weighting.json)

Equal centreline weighting raised equal-region Dice by 0.425 percentage points over W+E and 0.635 over permuted weights. Mean longest missed runs shortened by 15.38 and 23.06 nm respectively. The joint improvement supports testing geometry-specific weighting. Gains concentrate in regions 2 and 3, with small Dice losses in regions 1 and 4 against both comparators. Against W+E, recall rose 0.879 percentage points while precision fell 0.038. Region 4 image 8 is the critical counterexample. Dice fell 0.949 percentage points, precision fell 2.554 points and missed length increased 151.74 nm despite higher recall.

Redistributing positive weights could change the operating point independently of centreline geometry. The shuffled control weakens that explanation on this draw, but fresh fitting and calibration could explain an advantage over archived W+E. Region 3 image 6 gained Dice without shortening its missed run against W+E, while image 5 shortened its run despite losing Dice. Profile error improved against W+E but worsened against permutation. These reversals limit the mechanism claim.

Run the authorized fixed exploratory five-region comparison. Fit course, permuted and fresh W+E on four groups and validate on the fifth, rotating through all five. Evaluate original and overlapping grids, calibrating each method and grid exclusively on training groups. Freeze the archived W+E overlap benchmark. Average fields within regions and weight regions equally. Preserve every paired field result, including reversals. Report original-grid results and grid interactions separately. Treat precision, recall, recovery, faint reach, route preference, review hits, displacement and shared-site profile error as auxiliary. Inspect bends and predictions outside drawings without assuming unmarked tissue is negative or forcing continuity. Keep the development repeat separate.

Use identical training pixels, classifier, scaling, features, tile geometry and class-weight totals across matched fits. Compare inverse occupancy per represented skeleton location with uniform W+E and seeded within-field permutation of the same positive weights.

Overlapping course will exceed archived W+E overlap in mean Dice and beat both fresh W+E and permuted overlap in Dice while shortening mean longest missed runs against both fresh comparators.

A nonpositive overlap Dice delta against archived W+E fails the primary comparison. A tie or loss against either fresh overlap comparator defeats the specific weighting claim. Without shorter missed runs against both fresh comparators, withhold the proposed mechanism even if Dice improves. Recurrence of the image 8 pattern of lower Dice and precision with longer omissions would restrict interpretation to a heterogeneous average benefit. If removing region 2 image 4 eliminates the missed-length advantage, regard continuity evidence as field-dependent. Auxiliary gains cannot rescue failed Dice comparisons.

<a id="model-investigations-assignment-example-selection"></a>

## 2026-12-17 · 05:21 UTC | Test all regions · Learning from difficult unmarked tissue

Five-region assignment · [example-selection](../threads/example-selection.md) · [five-example-selection](../threads/five-example-selection.md) · [Source](../cycles/model-investigations/assignments/example-selection.json)

Score-based weighting improved equal-region Dice by 0.279 percentage points over W+E and 0.779 points over permuted weights. Precision improved by 0.208 and 0.653 points respectively. Dice exceeded W+E in all four regions and six of eight fields. The strongest evidence supports a modest improvement in agreement with existing paint. Against W+E, recall barely changed, faint reach fell 0.362 points and Q10 fell 0.104 hits. Lower Err and displacement are encouraging auxiliary results. The fixed five-region comparison is warranted, with the development repeat kept separate.

Permutation may damage an otherwise effective uniform fit, exaggerating the apparent value of score-based selection. Region 4 gained 2.667 Dice points against permutation but only 0.106 against W+E. In region 2, image 4 lost 1.229 Dice points and 2.293 recall points against permutation despite beating W+E on Dice. Images 1 and 8 lost Dice against W+E, and image 3 lost against permutation. High-scoring unmarked pixels may include omitted or displaced membrane paint. Suppressing these predictions could improve measured precision while reducing faint reach.

Freeze the existing hard weighting rule and within-field permutation. Rotate through all five region groups, fitting hard, permuted and fresh uniform W+E on four groups and validating on the fifth. Derive weighting scores using training data only. Evaluate original and overlapping grids, calibrating each fitted arm separately for each grid on the four training groups. Preserve all paired field results and average fields within regions before weighting regions equally. Compare overlapping hard Dice first with archived W+E overlap. Report original-grid results, precision, recall, F, P, R, Q10, missed_nm, Err, displacement and unmarked predictions separately.

Use identical folds, training coordinates, class mass, representation, fitting procedure and calibration protocol across fresh arms. Permute the same weights within each field to isolate score assignment. Fresh uniform W+E tests whether refitting explains an advantage over the archive. Keep archived overlap unchanged.

Overlapping hard will exceed archived W+E, fresh W+E and permuted overlap on equal-region Dice. Precision will exceed both fresh controls. A repeated image 4 loss against permutation accompanied by lower recall and faint reach would qualify even a mean win as a field-dependent tradeoff. A loss there against fresh W+E too would strengthen concern about suppressing useful membrane predictions.

A nonpositive overlap Dice delta against archived W+E fails the primary comparison. A tie or loss against either fresh overlap control precludes attributing improvement to score-based weighting. A precision tie or loss against either fresh control leaves the precision prediction unsupported. Auxiliary or original-grid gains cannot rescue a failed overlap comparison. Retain all field reversals in the interpretation.

<a id="model-investigations-result-course-weighting-repeat"></a>

## 2026-12-17 · 05:21 UTC | Result · Second draw · Recover long missed stretches

Measured result · [course-weighting-repeat](../threads/course-weighting-repeat.md) · [course-weighting](../threads/course-weighting.md) · [Source](../experiments/course-weighting-repeat/results.json)

Course changed Dice by +0.161 pp against the parent (+0.41% relative) and +0.224 pp against permuted. Mean longest missed length changed by -23.0 nm against the parent and -6.9 nm against permutation.

Regional Dice changes against the reference were T01 +0.530 pp, T24 +0.679 pp, T32 -0.625 pp, T40 +0.059 pp.

9.8 minutes of recorded work across 40 job attempts. All controls completed before publication.

<a id="model-investigations-decision-course-weighting-repeat"></a>

## 2026-12-17 · 05:22 UTC | Close · Second draw · Recover long missed stretches

Investigator · [course-weighting-repeat](../threads/course-weighting-repeat.md) · [Source](../cycles/model-investigations/decisions/course-weighting-repeat.json)

Close centreline weighting as a standalone direction because of diminishing returns. The repeat supports the original prediction. Equal-region Dice rose by 0.161 percentage points over W+E and 0.224 points over permuted weights. Mean longest missed runs shortened by 23.02 and 6.93 nm respectively. Both endpoints improved against both comparators in three of four regions. However, both Dice advantages shrank from the first draw, and only four of eight fields improved on both endpoints against both comparators. These draws reuse the same images. The evidence supports a modest geometry-specific effect, with insufficient evidence for broader continuity improvement.

Random redistribution of positive weights explains much of the apparent missed-length benefit. In region 1, the 76.21 nm improvement over W+E narrowed to 7.52 nm against permutation. The control does not fully explain the aggregate gain, particularly in region 2. Precision rose by 0.228 points over W+E and 0.289 over permutation, while recall fell by 0.027 and 0.114 points. Profile error improved against both, but route preference fell by 1.471 and 2.397 points, faint reach fell by 0.240 and 0.397 points, and recovery declined slightly. Q10 fell by 0.048 hits against W+E and rose by 0.073 against permutation. Both region 3 fields lost Dice and missed longer stretches against both controls. Image 1 lost Dice despite higher recall, and image 8 reversed direction between comparators. Unmarked tissue remains of unknown status.

Reopen only if independent review of the existing development fields identifies a reproducible class of annotated bends or faint stretches where weighting consistently rescues missed runs without worsening route selection. Review changed predictions outside drawings separately as unresolved unless adjudicated. Avoid forced reconnection because genuine basal-lamina gaps are possible.

Retain uniform W+E and seeded within-field permutation with identical training rows, total class weights, classifier, scaling, features and tile geometry. Evaluate all arms on the same adjudicated sites.

On prespecified adjudicated sites, equal centreline weighting should shorten missed runs and improve route preference against both comparators while retaining a positive equal-region Dice difference.

Keep the thread closed if permutation matches the benefit, either comparator defeats the joint endpoint prediction, or the apparent rescue depends on bridging adjudicated gaps.

<a id="model-investigations-result-encoder-depth"></a>

## 2026-12-17 · 05:24 UTC | Result · Which transformer block follows the drawing?

Measured result · [encoder-depth](../threads/encoder-depth.md) · [Source](../experiments/encoder-depth/results.json)

Middle changed Dice by +2.446 pp against the parent (+6.56% relative) and +3.865 pp against late. Route preference changed by +0.257 pp against the parent and +1.925 pp against late.

Regional Dice changes against the reference were T01 +6.044 pp, T24 +6.307 pp, T32 +6.184 pp, T40 -8.750 pp.

12.5 minutes of recorded work across 48 job attempts. All controls completed before publication.

<a id="model-investigations-decision-encoder-depth"></a>

## 2026-12-17 · 05:24 UTC | Replicate · Which transformer block follows the drawing?

Investigator · [encoder-depth](../threads/encoder-depth.md) · [encoder-depth-repeat](../threads/encoder-depth-repeat.md) · [Source](../cycles/model-investigations/decisions/encoder-depth.json)

Block 6 merits one independent training-pixel draw before combining interventions. Equal-region Dice reached 39.73%, gaining 2.446 percentage points over block 12 and 3.865 over block 9. Route preference improved by 0.257 and 1.925 points respectively, meeting the joint prediction. Dice improved against both comparators in three of four regions and four of eight fields. Recovery improved by 7.737 and 4.265 points, faint reach by 4.500 and 1.427 points, and Q10 by 0.158 and 0.206 hits. These gains justify replication despite the fragile route advantage over block 12. Frozen encoder depth is distinct from the previously tested weighting and head changes.

A shift toward precision could explain much of the mask gain without consistently improving route selection. Precision rose by 9.691 points against block 12 and 6.689 against block 9, while recall changed by only +0.190 and −0.316 points. Block 9 rules out a general advantage from simply leaving the final block earlier. Region 2 gained Dice but lost 5.882 points of route preference against block 12 and tied block 9 on that endpoint. Region 4 lost 8.750 Dice points and 17.222 recall points against block 12 despite gaining 21.280 precision points. Both region 4 fields lost Dice against block 12, with image 7 also losing against block 9. Image 2 lost against block 12 and image 6 against block 9. Q5 fell by 0.017 hits against block 12. Unmarked tissue remains of unknown status, limiting interpretation of precision gains.

Repeat all three frozen-block arms with one independent training-pixel draw from the same images, sharing the draw across arms. Preserve field evaluation and equal-region aggregation. Report every regional and field reversal alongside precision, recall, recovery, faint reach, displacement, profile error and review hits. Assess the repeat separately before considering combinations.

Retain original W+E block 12 and equally wide block 9. Apply identical final normalization, native channels, linear head and estimator recipe across all arms.

Block 6 again exceeds both block 9 and block 12 on equal-region Dice and marked-route preference. The small route advantage over block 12 is the most vulnerable prediction.

Withhold the joint depth explanation and stop progression to combinations if either Dice or route preference fails to improve against either comparator on the repeat. Preserve any mask-only gain and regional effects. A successful repeat establishes sensitivity to training-pixel sampling only within these development images.

<a id="model-investigations-assignment-encoder-depth"></a>

## 2026-12-17 · 05:25 UTC | Test all regions · Which transformer block follows the drawing?

Five-region assignment · [encoder-depth](../threads/encoder-depth.md) · [five-encoder-depth](../threads/five-encoder-depth.md) · [Source](../cycles/model-investigations/assignments/encoder-depth.json)

Block 6 reached 39.73% equal-region Dice, gaining 2.446 percentage points over block 12 and 3.865 over block 9. The broadest gain is measured precision, up 9.691 and 6.689 points respectively, with little aggregate recall change. Dice beat both comparators in three of four regions and four of eight fields. Route preference improved by only 0.257 points over block 12 and 1.925 over block 9. The mask result warrants the authorized exploratory evaluation. The route explanation remains fragile.

A more selective calibrated mask could explain the Dice gain without consistently improving marked-route recognition. Region 2 gained 6.307 Dice points over block 12 while losing 5.882 route-preference points. Region 4 gained 21.280 precision points but lost 17.222 recall points and 8.750 Dice points. Image 7 lost Dice to both controls. Image 8 beat block 9 but lost 13.013 Dice points to block 12. Image 2 lost to block 12 and image 6 lost to block 9. Unmarked tissue cannot automatically be classified as negative.

Run the fixed five-region exploratory comparison. Rotate each region into validation once, fitting frozen block 6, frozen block 9 and fresh block 12 W+E on the other four groups. Evaluate original and overlapping grids for every arm, calibrating each arm and grid exclusively on its training groups. Average fields within regions and weight all five regions equally. Preserve paired field and regional results, including reversals. Keep the development repeat separate.

Keep native channels, final normalization, linear-head capacity, estimator recipe, training-pixel selection and calibration procedure matched across fresh arms. Archived W+E overlap anchors the primary comparison. Fresh W+E tests whether refitting explains the gain. Block 9 tests depth specificity. Within-arm grid comparisons assess sensitivity to overlap.

Overlapping block 6 will improve equal-region Dice over archived W+E overlap, fresh W+E overlap and block 9 overlap. The joint representation explanation additionally predicts improved marked-route preference over both fresh controls. Report original-grid effects, precision, recall, recovery, faint reach, review hits, error and displacement separately. Auxiliary gains cannot rescue a failed primary comparison.

A nonpositive overlapping Dice delta against archived W+E fails the primary prediction. A tie or loss against either fresh overlap control withholds the block-specific claim even if the archive is beaten. Failure to improve route preference against either fresh control limits any surviving claim to mask performance. If image 8 again loses at least 13 Dice points against fresh W+E with lower recall, interpret an aggregate win as a selective tradeoff with a substantial field-level failure. Retain image 7's dual-control reversal and all other counterexamples regardless of the mean.

<a id="model-investigations-result-encoder-alignment"></a>

## 2026-12-17 · 05:34 UTC | Result · Align intensity before encoding

Measured result · [encoder-alignment](../threads/encoder-alignment.md) · [Source](../experiments/encoder-alignment/results.json)

Histogram changed Dice by -6.157 pp against the parent (-16.55% relative) and -5.945 pp against affine. Faint reach changed by -0.908 pp against the parent and -2.562 pp against affine.

Regional Dice changes against the reference were T01 -0.090 pp, T24 -12.343 pp, T28 -6.082 pp, T32 -6.113 pp.

49.7 minutes of recorded work across 92 job attempts. All controls completed before publication.

<a id="model-investigations-decision-encoder-alignment"></a>

## 2026-12-17 · 05:34 UTC | Close · Align intensity before encoding

Investigator · [encoder-alignment](../threads/encoder-alignment.md) · [Source](../cycles/model-investigations/decisions/encoder-alignment.json)

Close global histogram alignment for this frozen encoder. The prespecified distribution-shape prediction failed against both comparators. Equal-region Dice fell 6.16 percentage points against W+E and 5.94 against affine scaling. Faint reach also fell 0.91 and 2.56 points, respectively. Recall declined more than precision, with recall losses in every region against W+E. Route preference and recovery worsened against both comparators, and profile error increased by 1.31 and 1.57 units. These development results falsify the tested prediction. They provide insufficient evidence to identify the physical cause of the losses or establish stability across training-pixel draws. Closure is justified by the failed prediction, rather than diminishing returns.

Simple brightness and contrast differences are the closest rival explanation. Affine scaling retained nearly all parent Dice and exceeded histogram matching on faint reach. Region 2 illustrates why the control matters. Histogram matching gained 3.63 points of faint reach against W+E but lost 0.33 against affine, while losing 12.34 Dice points against W+E. Region 1 concealed a field reversal. Image 3 gained 7.04 Dice points against W+E while image 2 lost 7.40. The overall Q10 gain of 4.55 points against W+E was driven by region 4 and reversed to a 2.74-point loss against affine. Neither isolated benefit supports adopting the mapping. Clipping, merged gray levels and adjacent-tissue competition remain unmeasured explanations. Unmarked tissue cannot be assumed negative.

Reopen only if an audit of the existing development images shows reproducible loss of local membrane contrast from clipping or merged gray levels at independently marked faint sites, concentrated in fields harmed by histogram matching. The reviewed EM feature-mismatch study does not establish brightness as the cause, and the histology normalization studies offer mixed evidence for transfer.

Retain W+E, affine and the tested histogram mapping. Keep the training-only reference, encoder, sampling draws, head recipe and scoring matched. Evaluate competition only where tissue has been explicitly reviewed.

If that evidence emerges, a mapping constrained to preserve local contrast should improve both equal-region Dice and faint reach over both original and affine inputs across fresh training-pixel draws.

Keep the thread closed if the audit finds no association. If reopened, reject the constrained mapping if either primary endpoint fails to beat either original or affine input on the prespecified draw average. Report any route or profile deterioration as a cost.

<a id="plan-joint-t28-0"></a>

## 2026-12-17 · 05:38 UTC | Identify interactions · joint-t28-0

Interaction design · [joint-t28-0](../threads/joint-t28-0.md) · [interactions](../threads/interactions.md) · [course-weighting](../threads/course-weighting.md) · [example-selection](../threads/example-selection.md) · [nonlinear-head](../threads/nonlinear-head.md) · [encoder-depth](../threads/encoder-depth.md) · [Source](../cycles/model-investigations/matrices/joint-t28-0/proposal.json)

Skeleton-location weighting and intermediate features are promising complements. Weighting primarily improves recall (+0.00719), while intermediate features primarily improve precision (+0.09691). In the region where intermediate features lose the most recall (−0.17222), weighting independently recovers recall (+0.01218). Their combination could preserve spatial coverage while improving discrimination.

Intermediate features and the nonlinear classifier may reinforce excessive selectivity. Both predominantly improve precision, yet in the same region they increase precision (+0.21280 and +0.17057) while reducing recall (−0.17222 and −0.08165) and Dice. Combining them could compound missed detections or yield diminishing returns.

The apparent complementarity could reflect opposing calibration shifts, while the apparent interference could reflect shared regional difficulty. Nonlinear classification also gains only +0.00488 Dice over its matched identity control, weakening attribution to nonlinearity. These marginal effects generate hypotheses only. The factorial analysis should examine interaction contrasts and regional precision–recall behavior, including matched-recall comparisons.

<a id="evidence-joint-t28-0"></a>

## 2026-12-17 · 05:38 UTC | Screen the interaction evidence · joint-t28-0

Valency review · [joint-t28-0](../threads/joint-t28-0.md) · [interactions](../threads/interactions.md) · [Source](../cycles/model-investigations/matrices/joint-t28-0/review.json)

All four candidates improve aggregate Dice over both parent and matched control. The tanh head is the strongest observed single against the parent (+0.03201), although its advantage over identity is only +0.00488. Intermediate features and tanh both sacrifice recall in region four. Skeleton weighting improves recall there, while hard examples show mixed regional effects.

Screening uses only the supplied abstracts and excerpts. No included study establishes this lung TEM interaction. Single-factor results cannot establish joint effects, statistical reliability or recovery of the regional deficit. Literature scores are not transferable.

Predict a negative intermediate-depth × tanh interaction on Dice. Both may preferentially retain high-confidence positives, compounding missed detections in region four. Predict a positive skeleton-weighting × intermediate-depth interaction if skeleton emphasis restores weak true positives while retaining discrimination. Hard-example sampling may attenuate that benefit by concentrating training on ambiguous pixels. Overall, I predict the full combination will fail to reliably beat tanh alone.

The strongest contrary result would be a reproducible full-combination advantage over the best single, with positive depth × tanh interaction, restored region-four recall and sustained precision at matched recall. This would favor complementary discrimination. If differences disappear at matched recall, calibration shifts become the stronger explanation.

The measured eligibility criteria come from the registered combination policy. The investigator supplies a forecast, alternatives and paper readings only.

The export groups overlapping acquisitions. Independent specimens are not established. Specimen-clustered intervals are unavailable and cannot be decision criteria.

Precision and recall use the registered training threshold. No matching or recalibration on validation labels is authorized.

The singles retain their matched controls. The complete factorial crosses the candidate changes and their absence, without additional control factors.

<a id="model-investigations-result-five-course-weighting"></a>

## 2026-12-17 · 05:43 UTC | Result · Five regions · Recover long missed stretches

Measured result · [five-course-weighting](../threads/five-course-weighting.md) · [course-weighting](../threads/course-weighting.md) · [Source](../experiments/five-course-weighting/results.json)

44.20% Dice across all five studied regions. +0.618 pp against archived overlap (+1.42% relative). Precision +0.370 pp, recall +0.617 pp. Dice increased in 4 of five regions.

Regional Dice changes against the reference were T01 +0.186 pp, T24 +1.269 pp, T28 +1.289 pp, T32 +0.653 pp, T40 -0.307 pp.

18.4 minutes of recorded work across 75 job attempts. All controls completed before publication.

<a id="model-investigations-report-five-course-weighting"></a>

## 2026-12-17 · 05:43 UTC | Interpret · Five regions · Recover long missed stretches

Five-region interpretation · [five-course-weighting](../threads/five-course-weighting.md) · [course-weighting](../threads/course-weighting.md) · [Source](../cycles/model-investigations/reports/course-weighting.json)

With equal region weights, overlap-course improved Dice from 0.435856 to 0.442036 versus archived overlap (+0.006180), with precision +0.003698 and recall +0.006165. Four of five regions improved, led by T28 (+0.012887) and T24 (+0.012695). Dice also improved against matched permuted (+0.009698) and linear refit (+0.005992). Against archive, route preference P fell 0.016825 and faint reach F fell 0.001030. Both also declined against permuted and refit. Omission length decreased in seven of nine fields.

T40 reversed against archive (Dice −0.003070, precision +0.001923, recall −0.008428), although its mean Dice improved against permuted (+0.001356). T44 omissions lengthened by 16.36 nm. T26 omissions also lengthened by 2.60 nm despite its Dice gain. T32 gained Dice while losing recall (−0.006684).

The morphology candidate shows a modest overlap benefit that survives both active comparisons. The measurements do not establish better route selection or faint-structure recovery. Regional and omission reversals suggest that improved aggregate overlap can coexist with local coverage losses. This is exploratory evidence from a previously studied collection.

Does correctly aligned morphology information improve Dice at matched precision while preserving route preference, faint reach and omission length, particularly in T40?

Within this comparison only, pair course with repeated matched morphology permutations and the linear refit. Hold fields, fitting budget and evaluation rules fixed. Retain archived overlap as the primary reference and equal region weights. Report regional recall and field-level omissions alongside Dice, P and F.

Reject a morphology-specific recovery explanation if the Dice advantage disappears against matched permutations or refit, or if recall gains fail to translate into preserved P and F and shorter omissions in the vulnerable fields.

<a id="model-investigations-result-five-nonlinear-head"></a>

## 2026-12-17 · 05:48 UTC | Result · Five regions · Does nonlinear feature mixing help?

Measured result · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [nonlinear-head](../threads/nonlinear-head.md) · [Source](../experiments/five-nonlinear-head/results.json)

45.79% Dice across all five studied regions. +2.205 pp against archived overlap (+5.06% relative). Precision +5.543 pp, recall -0.505 pp. Dice increased in 4 of five regions.

Regional Dice changes against the reference were T01 +3.277 pp, T24 +4.419 pp, T28 +2.583 pp, T32 +1.313 pp, T40 -0.566 pp.

26.1 minutes of recorded work across 75 job attempts. All controls completed before publication.

<a id="model-investigations-report-five-nonlinear-head"></a>

## 2026-12-17 · 05:48 UTC | Interpret · Five regions · Does nonlinear feature mixing help?

Five-region interpretation · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [nonlinear-head](../threads/nonlinear-head.md) · [Source](../cycles/model-investigations/reports/nonlinear-head.json)

Across five equally weighted regions, overlap-tanh improved Dice from 0.43586 to 0.45791 (+0.02205), winning four regions. Precision rose 0.05543 and recall fell 0.00505. Route preference P rose 0.01441 and faint reach F rose 0.01462. Against the linear refit, Dice improved 0.02187. Against matched identity, the gain narrowed to 0.00578, with precision +0.03544, recall −0.01267, P +0.01625 and F +0.00205. Omission length increased in six of nine fields, averaging approximately +17.1 nm with equal region weights.

T40 lost 0.00566 Dice despite precision improving 0.13402. Recall fell 0.07019 and T46 omission length increased 206.0 nm. T28 reversed from a Dice gain of 0.02583 against archive to a loss of 0.00833 against identity. T40 also lost against identity. Conversely, T24 gained 0.04419 Dice and 0.07640 recall against archive, yet T26 omissions lengthened 110.1 nm.

The apparent benefit is predominantly higher precision. The matched control suggests much of the archive improvement is shared with identity. The remaining tanh advantage may reflect a more selective operating point, with limited evidence of additional faint reach and potential continuity costs. These are exploratory observations on a previously studied collection.

Does tanh retain its Dice and route-preference advantage over identity at matched recall without increasing omission length? Compare paired threshold sweeps with a prespecified recall target and region-level reporting.

Hold overlap inputs, training data, fitting procedure, evaluation fields and region weights fixed. Use identity as the active control and retain linear refit and archive as references. Select thresholds using training data only.

Reject the proposed tanh-specific benefit if matched-recall Dice or P gains disappear, faint reach deteriorates, or mean omission length increases. Inspect T28 and T40 separately for persistent reversals.

<a id="model-investigations-result-five-example-selection"></a>

## 2026-12-17 · 06:05 UTC | Result · Five regions · Learning from difficult unmarked tissue

Measured result · [five-example-selection](../threads/five-example-selection.md) · [example-selection](../threads/example-selection.md) · [Source](../experiments/five-example-selection/results.json)

43.54% Dice across all five studied regions. -0.042 pp against archived overlap (-0.10% relative). Precision +0.345 pp, recall -0.367 pp. Dice increased in 3 of five regions.

Regional Dice changes against the reference were T01 -0.439 pp, T24 +0.016 pp, T28 -0.724 pp, T32 +0.289 pp, T40 +0.649 pp.

16.2 minutes of recorded work across 75 job attempts. All controls completed before publication.

<a id="model-investigations-report-five-example-selection"></a>

## 2026-12-17 · 06:05 UTC | Interpret · Five regions · Learning from difficult unmarked tissue

Five-region interpretation · [five-example-selection](../threads/five-example-selection.md) · [example-selection](../threads/example-selection.md) · [Source](../cycles/model-investigations/reports/example-selection.json)

Across five equally weighted regions, overlap-hard slightly reduced Dice versus archived overlap (0.435439 versus 0.435856, Δ−0.000418). Precision rose 0.003445 and recall fell 0.003667. Route preference P rose 0.012143 and faint reach F rose 0.001933. Dice improved in T24 (+0.000157), T32 (+0.002892) and T40 (+0.006494), and declined in T01 (−0.004389) and T28 (−0.007242). Against matched permuted control and linear refit, Dice fell 0.000810 and 0.000605 respectively. Both comparisons also showed higher precision, lower recall and positive P and F differences.

T40 gained recall (+0.017892) despite lower precision (−0.006632). Its two fields shortened omissions by 122.17 and 126.41 nm. Conversely, T28 lost recall (−0.009998) and Dice despite higher precision and 7.49 nm shorter omissions. Five of nine fields had harmful omission increases, including T17 (+15.78 nm).

The clearest localized benefit was T40. Improved route preference and modest faint reach did not translate into an aggregate Dice advantage. The pattern suggests a precision–recall tradeoff with region-dependent recovery. These are exploratory observations from a previously studied collection.

Does hard-example selection preserve its route and omission benefits when recall is matched, particularly in T01 and T28? Compare prespecified operating points at matched recall and examine paired regional Dice, precision, P, F and omission lengths.

Keep the overlap pipeline, example count, fitting budget, region weights and evaluation fields fixed. Compare hard selection with matched permutation, linear refit and archive. Report results with and without T40 to assess concentration.

Reject the proposed selection benefit if recall-matched Dice fails to improve over the active control and refit, or if omission improvements depend entirely on T40 while other regions deteriorate.

<a id="question-five-course-weighting"></a>

## 2026-12-17 · 06:05 UTC | Match training precision · overlap-course

Follow-up question · [five-course-weighting](../threads/five-course-weighting.md) · [match-five-course-weighting](../threads/match-five-course-weighting.md) · [Source](../cycles/model-investigations/continuations/five-course-weighting/proposal.json)

overlap-archive/P · T01 -2.210 pp, T32 -3.571 pp, T40 -2.632 pp

Route preference declined in three regions despite the aggregate Dice gain. The same three losses recurred against the linear refit. The prior investigation explicitly identified matched precision as the next test of morphology-specific recovery.

The overlap gain may reflect a changed operating point or preferential recovery of easier structures while ambiguous routes remain poorly resolved.

Match each arm to the fresh unweighted logistic arm's precision using training regions only. Freeze thresholds before validation and report achieved validation precision, which may differ. Compare aligned morphology with repeated matched permutations and the linear refit, retaining the archive reference and equal regional weights. A sustained Dice and recall advantage accompanied by preserved route preference and faint reach and shorter omissions supports morphology-specific recovery. Persistent route losses weaken that explanation even if Dice improves. Validation precision divergence limits attribution to morphology.

Electron microscopy segmentation matched precision operating point comparison training threshold calibration regional distribution shift recall topology preservation limitations

Trainable connectivity aware segmentation with differentiable path consistency loss and hard negative mining for ambiguous faint membrane trajectories in electron microscopy

<a id="screen-five-course-weighting"></a>

## 2026-12-17 · 06:06 UTC | Research · Match training precision · overlap-course

Valency review · [five-course-weighting](../threads/five-course-weighting.md) · [match-five-course-weighting](../threads/match-five-course-weighting.md) · [Source](../cycles/model-investigations/continuations/five-course-weighting/review.json)

Aligned morphology gained mean Dice against archive, refit and permutations, but equal-area route preference declined in T01, T32 and T40 against both archive and refit. Retained evidence supports examining this discrepancy. No supplied abstract establishes precision matching as a calibration test.

Training precision matching tests sensitivity to operating point. It cannot cleanly separate calibration from ranking because validation precision may drift and a single precision target does not characterize the ranking. Thresholds alone cannot alter equal-area R, F or P. These five reused regions provide no independent validation.

If morphology improves discrimination beyond an operating-point shift, mean Dice and recall advantages should persist at comparable achieved precision. Existing equal-area route losses already weaken a broad structural recovery claim.

Investigator suggestion · Within each fold use the existing fresh unweighted logistic refit's training precision as the common target. Select each frozen arm's nearest attainable training precision, breaking ties by higher recall then higher threshold. Freeze before validation. Compare aligned morphology with repeated matched permutations and refit, retaining archive. Report achieved precision, recall, Dice, omissions and unchanged equal-area structural diagnostics per region with equal regional weights. Average permutation repeats within region. No refitting or validation tuning.

Registered comparison · Match the precision of the fresh logistic refit on each fold's training fields. Compare overlap-course with its original overlap-permuted control and the refit. Use the nearest attainable training rate, then higher training Dice and the higher cutoff. Reuse the original maps and single draw. No new permutations or fits.

Reject the overlap success criterion if mean validation Dice gain is nonpositive against either permutations or refit. Persistent route losses falsify uniform route recovery even with positive Dice. Divergent validation precision leaves operating-point attribution unresolved.

Propose · Add one differentiable route-ranking loss to the existing aligned model. Sample endpoint pairs along training drawing skeletons. Within a bounded corridor compare the drawn path with the highest-scoring length-matched alternative crossing confirmed background. Penalize failure of the drawn path's soft-minimum foreground logit to exceed the alternative's by a fixed margin using softplus. Skip ambiguous crossings. This adapts connectivity and repulsion principles without changing inference.

Train the same model with identical initialization, batches, endpoints, candidate counts, loss weight, margin and update budget, replacing hardest alternative selection with uniform sampling among eligible alternatives. Retain the logistic refit reference.

Hard alternatives should improve equal-area P in the three recurrent regions, preserve faint reach and shorten omissions without sacrificing mean Dice.

Reject if mean P gain across T01, T32 and T40 is nonpositive against the active control, faint reach declines on average, or five-region mean Dice gain is nonpositive against either active control or refit.

Clean images and existing training drawings only. Derive skeletons and eligible background from training masks. Exclude unlabeled pixels and validation drawings from mining.

Additional training-time skeleton extraction, bounded candidate search and path scoring. No new annotations, inference parameters or postprocessing. Fix search budget and loss settings before evaluation.

<a id="question-five-nonlinear-head"></a>

## 2026-12-17 · 06:06 UTC | Match training recall · overlap-tanh

Follow-up question · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [match-five-nonlinear-head](../threads/match-five-nonlinear-head.md) · [Source](../cycles/model-investigations/continuations/five-nonlinear-head/proposal.json)

overlap-identity/omission_nm · T24 +140.7 nm, T28 +28.4 nm, T32 +118.0 nm, T40 +120.6 nm

Omission length increased in four of five regions against identity. The small residual Dice gain accompanied higher precision and lower recall, leaving increased selectivity as a live explanation.

The nonlinear classifier may improve discrimination while independently worsening spatial continuity. Matching precision would leave the suspected sensitivity difference uncontrolled.

Use the fresh unweighted logistic arm’s training recall as the target. Select separate thresholds for tanh and identity using training regions only, then freeze them. Report achieved validation recall and paired regional Dice, route preference, faint reach and omission length with equal region weights. Retained Dice and route gains without poorer faint reach or longer mean omissions support a nonlinear benefit. Disappearing gains favor selectivity. Persistent omissions suggest a continuity cost, although validation recall mismatch limits attribution. Inspect both regional Dice reversals separately.

Electron microscopy segmentation nonlinear versus linear classifiers matched sensitivity training threshold calibration precision recall tradeoffs spatial continuity validation distribution shift

Trainable topology aware connectivity loss skeleton supervision for thin membrane segmentation in transmission electron microscopy reducing gaps and recovering faint boundaries

<a id="screen-five-nonlinear-head"></a>

## 2026-12-17 · 06:07 UTC | Research · Match training recall · overlap-tanh

Valency review · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [match-five-nonlinear-head](../threads/match-five-nonlinear-head.md) · [Source](../cycles/model-investigations/continuations/five-nonlinear-head/review.json)

Tanh gained 0.00578 mean Dice against identity, winning three regions, with precision up 0.03544 and recall down 0.01267. Omissions increased in T24, T28, T32 and T40 by approximately 141, 28, 118 and 121 nm. Increased selectivity remains plausible.

Training recall matching tests whether an operating-point difference explains the advantage. It cannot uniquely separate calibration from ranking because validation recall can drift and one matched point cannot establish global ranking or probability calibration. Equal-area R, F and P are invariant to threshold changes alone. All twelve supplied records describe distinct studies with substantive abstracts. No duplicate was apparent. None establishes the result in these five reused regions.

A nonlinear discrimination benefit predicts positive mean Dice gains against both comparators and better route preference at comparable achieved recall, without worse faint reach or longer mean omissions. Disappearing gains favor selectivity. Persistent gaps suggest a separate continuity cost.

Investigator suggestion · Use each fold’s existing fresh unweighted logistic refit training recall as the common target. Select thresholds separately on frozen tanh and identity training scores by nearest attainable recall with a predetermined tie rule. Freeze thresholds. Report achieved validation recall and paired Dice, route preference, faint reach and omission length with equal regional weights. Inspect both Dice reversals individually. Preserve equal-area diagnostics. No refitting or validation tuning.

Registered comparison · Match the recall of the fresh logistic refit on each fold's training fields. Compare overlap-tanh with its original overlap-identity control and the refit. Use the nearest attainable training rate, then higher training Dice and the higher cutoff. Reuse the original maps and single draw. No new permutations or fits.

Reject the Dice benefit if either mean validation Dice difference against identity or refit is zero or negative. Reject the broader continuity-preserving interpretation if route preference fails to improve, faint reach declines or mean omissions increase. Recall mismatch weakens attribution.

Propose · In a separate prospective training experiment, add one skeleton recall penalty to the existing tanh objective. For each training drawing skeleton S and predicted foreground probabilities p, add 1 − mean(p over S), with unit weight fixed beforehand. Skip empty skeletons.

Train paired tanh models with identical clean inputs, folds, initialization, sampling, optimizer, updates and decision protocol. Set the penalty weight to zero for the active control. Retain the fresh logistic comparator.

Direct supervision of drawn centerlines should shorten mean omissions and improve faint reach and route preference. Fixed skeletons may penalize valid displaced routes or encourage excess foreground.

Reject if mean omission length fails to decrease against the active control, faint reach or route preference worsens, or mean validation Dice gain is not strictly positive against both active control and refit.

Derive binary skeletons exclusively from existing training drawings. Use no validation-derived targets, additional annotations or corrupted images.

One paired training comparison, cached training-mask skeletonization and a masked probability reduction per update. No additional inference head or inference computation.

<a id="model-investigations-result-example-selection-repeat"></a>

## 2026-12-17 · 06:09 UTC | Result · Second draw · Learning from difficult unmarked tissue

Measured result · [example-selection-repeat](../threads/example-selection-repeat.md) · [example-selection](../threads/example-selection.md) · [Source](../experiments/example-selection-repeat/results.json)

Hard changed Dice by +0.365 pp against the parent (+0.99% relative) and +1.083 pp against permuted. Precision changed by +0.306 pp against the parent and +1.054 pp against permuted.

Regional Dice changes against the reference were T01 +0.505 pp, T24 +0.378 pp, T32 +0.262 pp, T40 +0.316 pp.

4.1 minutes of recorded work across 40 job attempts. All controls completed before publication.

<a id="model-investigations-decision-example-selection-repeat"></a>

## 2026-12-17 · 06:10 UTC | Research · Second draw · Learning from difficult unmarked tissue

Investigator · [example-selection-repeat](../threads/example-selection-repeat.md) · [Source](../cycles/model-investigations/decisions/example-selection-repeat.json)

Score-based weighting replicated its modest, geographically broad mask benefit. Equal-region Dice improved by 0.365 percentage points over W+E and 1.083 over permuted weights. Precision improved by 0.306 and 1.054 points respectively. Both predictions held on both pixel draws. Dice improved in all four regions and six of eight fields against both controls. However, field 6 lost Dice against W+E, and field 8 lost against both controls despite improved recall. Against W+E, recall fell 0.619 points, faint reach fell 0.124 points, route preference fell 1.265 points and recovery fell 0.352 points. Profile error improved by 0.154, while Q10 was essentially unchanged. Commission a focused review of incomplete-annotation learning to investigate whether uncertainty-aware supervision can preserve the mask benefit while reducing missed membrane. The two draws reuse the same images.

Permutation reduced Dice by 0.718 points relative to W+E, explaining much of the apparent advantage over shuffled weights. The smaller advantage over uniform weighting survives this explanation. A competing mechanism is suppression of plausible unmarked membrane rather than improved discrimination of genuine background. Region 2 lost 5.882 points of route preference against both controls, while region 4 gained recall but lost precision. The data cannot establish the annotation status of those disagreements.

After reviewing positive-unlabeled segmentation methods, test a nonnegative positive-unlabeled risk estimator using painted pixels as positives and unmarked pixels as unlabeled. Prespecify a class-prior sensitivity range using training annotations and a blinded audit of sampled unmarked training locations. Freeze the representation, pixel coordinates, fitting budget and evaluation procedure. Evaluate both existing draws separately.

Compare against the existing hard and uniform fits and a conventional weighted loss matched to the proposed estimator's aggregate class contributions. This isolates the risk correction from a simple change in class balance.

Accounting for incomplete annotation will improve recall and faint reach over hard weighting while retaining a Dice advantage over W+E and improving route preference over hard weighting.

Stop if either draw fails to improve recall, faint reach and route preference over hard weighting, fails to exceed W+E Dice, or loses the joint benefit against the class-matched control. Treat strong dependence on an unsupported class prior as insufficient evidence.

<a id="model-investigations-review-example-selection-repeat"></a>

## 2026-12-17 · 06:10 UTC | Research · Second draw · Learning from difficult unmarked tissue

Valency review · [example-selection-repeat](../threads/example-selection-repeat.md) · [Source](../cycles/model-investigations/reviews/example-selection-repeat.json)

Three distinct relevant studies support treating unmarked pixels as potentially positive. They offer complementary approaches to class-prior estimation, background discrimination and uncertainty over plausible masks. The local precision and Dice gains alongside reduced recall, faint reach and route preference justify testing whether hard supervision suppresses plausible membrane.

None establishes that the observed disagreements are genuine missing membrane or validates nonnegative PU risk in lung TEM. Preferential painting of visible membrane may violate representative-positive assumptions. The two pixel draws share images and cannot establish independent generalization.

Test nonnegative PU risk in the frozen segmentation classifier. Estimate positive loss from painted pixels and subtract the prior-scaled positive contribution from negative loss estimated over the full training pixel population, clipping the corrected negative risk at zero. Account for pixel sampling probabilities. Prespecify an audit-supported prior range and evaluate its endpoints and central estimate separately. Freeze representation, coordinates, fitting budget, threshold and evaluation procedure.

Retain hard weighting and uniform W+E. Add conventional weighted binary loss matched to aggregate class contributions at each prior, without PU subtraction or clipping. Use identical splits, draws, initialization and optimization budgets.

On each draw, PU correction improves equal-region recall, faint reach and route preference over hard weighting while retaining higher Dice than W+E. The joint benefit survives class matching. Examine region 2 route preference and field 8 Dice separately for persistent failures.

Reject if either draw fails any predicted improvement against hard weighting, fails to exceed W+E Dice, or fails to improve recall, faint reach and route preference while preserving Dice against the class-matched control. Treat gains confined to unsupported priors or substantial evidence of selective positive labeling that invalidates the estimator as insufficient evidence.

<a id="model-investigations-result-five-encoder-depth"></a>

## 2026-12-17 · 06:10 UTC | Result · Five regions · Which transformer block follows the drawing?

Measured result · [five-encoder-depth](../threads/five-encoder-depth.md) · [encoder-depth](../threads/encoder-depth.md) · [Source](../experiments/five-encoder-depth/results.json)

45.29% Dice across all five studied regions. +1.701 pp against archived overlap (+3.90% relative). Precision +4.159 pp, recall +1.754 pp. Dice increased in 4 of five regions.

Regional Dice changes against the reference were T01 +4.009 pp, T24 +4.619 pp, T28 +5.115 pp, T32 +1.719 pp, T40 -6.959 pp.

35.6 minutes of recorded work across 84 job attempts. All controls completed before publication.

<a id="model-investigations-report-five-encoder-depth"></a>

## 2026-12-17 · 06:11 UTC | Interpret · Five regions · Which transformer block follows the drawing?

Five-region interpretation · [five-encoder-depth](../threads/five-encoder-depth.md) · [encoder-depth](../threads/encoder-depth.md) · [Source](../cycles/model-investigations/reports/encoder-depth.json)

Across five equally weighted regions, overlap-middle improved Dice from 0.43586 to 0.45286 (+0.01701, 4/5 wins). Precision rose 0.04159 and recall 0.01754. Route preference P rose 0.01431 and faint reach F rose 0.03229. Against the linear refit, Dice improved 0.01682. Against matched overlap-late, Dice improved 0.01578 and precision 0.02945, while recall fell 0.00227. P rose only 0.00189 and F fell 0.00483. Omission length decreased in seven of nine fields, but increased in T05 (+58 nm) and T38 (+37 nm).

T40 lost 0.06959 Dice against archive despite gaining 0.17751 precision, with recall falling 0.16997. It gained 0.04993 Dice against late. T28 reversed in the opposite direction, gaining 0.05115 against archive but losing 0.08253 against late. T32 gained Dice despite lower recall.

The matched comparison suggests that middle representation helped precision more consistently than faint recovery at the aggregate level. The archived gains in F and P largely disappear against late. Regional reversals limit any general preference. These are exploratory observations from a previously studied collection.

Does middle representation retain its Dice advantage over late at matched recall without increasing omission length, particularly in T28 and T40?

Vary representation placement alone. Hold overlap processing, training data, refit procedure and evaluation fixed. Compare paired regions at a prespecified matched-recall operating point, retaining equal region weights and reporting P, F and omission length separately.

Reject the proposed precision advantage at matched recall if mean Dice or precision fails to improve. Reject an omission-safe interpretation if mean omission length increases, and report regional harms even when the mean improves.

<a id="question-five-encoder-depth"></a>

## 2026-12-17 · 06:11 UTC | Match training recall · overlap-middle

Follow-up question · [five-encoder-depth](../threads/five-encoder-depth.md) · [match-five-encoder-depth](../threads/match-five-encoder-depth.md) · [Source](../cycles/model-investigations/continuations/five-encoder-depth/proposal.json)

overlap-late/recall · T28 -11.830 pp, T32 -10.993 pp, T40 -0.953 pp

Middle representation improved mean Dice by 0.01578 and precision by 0.02945 against late, yet recall declined in three regions. The small mean recall loss conceals substantial regional losses. The prior investigation explicitly identified matched recall as the unresolved comparison.

A more conservative operating point could explain the apparent precision advantage through reduced positive coverage.

Within each fold, set the recall target using the fresh unweighted logistic arm on training regions only. Calibrate both representations to that target on training regions and freeze thresholds before validation. Hold all other procedures fixed. Compare equally weighted paired validation Dice and precision, reporting achieved recall, route preference, faint reach and omission length separately. Reject the proposed advantage if mean Dice or precision fails to improve. Increased mean omission length defeats the omission-safe interpretation. Validation recall may differ, limiting causal attribution. Report regional harms even when averages improve.

Electron microscopy segmentation encoder feature depth comparison at matched recall using training calibrated thresholds precision Dice regional generalization and operating point limitations

Trainable topology aware segmentation with adaptive hard positive mining and multiscale feature fusion for recovering faint discontinuous membranes in transmission electron microscopy

<a id="screen-five-encoder-depth"></a>

## 2026-12-17 · 06:11 UTC | Research · Match training recall · overlap-middle

Valency review · [five-encoder-depth](../threads/five-encoder-depth.md) · [match-five-encoder-depth](../threads/match-five-encoder-depth.md) · [Source](../cycles/model-investigations/continuations/five-encoder-depth/review.json)

Middle gained 0.01578 mean Dice and 0.02945 precision over late, with recall down 0.00227 on average and declining in three regions. A conservative operating point remains plausible. Retained comparisons motivate testing but do not establish matched-recall superiority.

Matching training recall tests whether the advantage survives a common training operating point. It cannot fully separate calibration from ranking because validation recall may drift and one operating point cannot establish ranking dominance. Equal-area R, F and P remain invariant under threshold changes alone. These five regions provide no independent validation.

Middle retains positive mean paired validation Dice gains against late and the fresh logistic refit, with higher precision than late and no increase in mean omission length.

Investigator suggestion · Within each fold use the existing fresh unweighted logistic refit's training recall as the common target. Select middle and late thresholds on training drawings alone using nearest attainable recall with a fixed tie rule. Freeze all scores and thresholds without further fitting. Keep the refit at its reference operating point. Weight five validation regions equally and report paired Dice, precision, achieved recall, route preference, faint reach and omission length, including regional harms.

Registered comparison · Match the recall of the fresh logistic refit on each fold's training fields. Compare overlap-middle with its original overlap-late control and the refit. Use the nearest attainable training rate, then higher training Dice and the higher cutoff. Reuse the original maps and single draw. No new permutations or fits.

Reject superiority if mean Dice gain is nonpositive against either comparator or precision gain against late is nonpositive. Increased mean omission length defeats omission safety. Material achieved-recall differences leave the ranking explanation unresolved.

Propose · Train the middle model with one additional skeleton-weighted positive loss. Skeletonize training drawings, select the lowest-scoring quarter of annotated skeleton pixels per batch using detached current probabilities, and add their mean negative log probability with fixed coefficient one. Skip empty batches for this term.

Train the identical middle model with its original loss alone using identical initialization, clean inputs, folds, batches, optimizer, update budget and threshold protocol. Retain the fresh logistic reference.

Targeted positive gradients shorten omissions and improve faint reach, especially in T28 and T32. Report T40 separately and check for false bridges and precision loss.

Reject if equally weighted mean validation Dice gain is nonpositive against either active control or refit, or mean omission length fails to decrease. Reject the recurrent-loss explanation if neither T28 nor T32 improves in recall.

Existing training drawings only. Derive skeletons within each training fold. No additional annotations or validation-derived training targets.

One additional training arm, cached skeleton masks and per-batch pixel selection. No extra inference parameters or passes.

<a id="result-joint-t28-0"></a>

## 2026-12-17 · 06:15 UTC | Result · Which changes work together? · T28 excluded

Measured result · [joint-t28-0](../threads/joint-t28-0.md) · [interactions](../threads/interactions.md) · [Source](../experiments/joint-t28-0/results.json)

The full combination changed Dice by +0.947 pp against head. 7 combinations beat the strongest single and every immediate subset.

<a id="transfer-screen-joint-t28-0"></a>

## 2026-12-17 · 06:15 UTC | Combination eligibility · joint-t28-0

Eligibility · [joint-t28-0](../threads/joint-t28-0.md) · [interactions](../threads/interactions.md) · [Source](../cycles/model-investigations/transfers/joint-t28-0/screening.json)

examples-head gained at least +0.547 pp against the best single and each one-factor removal.

depth-examples-head gained at least +0.246 pp against the best single and each one-factor removal.

course-depth-examples-head gained at least +0.154 pp against the best single and each one-factor removal.

depth-head gained at least +0.151 pp against the best single and each one-factor removal.

course-depth-head gained at least +0.133 pp against the best single and each one-factor removal.

course-head gained at least +0.112 pp against the best single and each one-factor removal.

course-examples-head gained at least +0.044 pp against the best single and each one-factor removal.

<a id="report-joint-t28-0"></a>

## 2026-12-17 · 06:15 UTC | Interpret the interactions · joint-t28-0

Investigator · [joint-t28-0](../threads/joint-t28-0.md) · [interactions](../threads/interactions.md) · [Source](../cycles/model-investigations/matrices/joint-t28-0/report.json)

The primary course-depth-examples-head achieved the highest Dice (0.414277), beating head, the best single (0.404807), by 0.009470. Precision increased by 0.058893 and recall decreased by 0.001501. All four additions were positive, with head contributing most (+0.012734), followed by examples (+0.006635), depth (+0.003559) and course (+0.001543). These are descriptive results without uncertainty estimates.

Examples-head (+0.002676) and depth-examples (+0.002024) showed positive interactions across every conditioning context. Depth-head showed the strongest negative interaction (−0.022955), consistently negative across contexts, suggesting overlapping benefits. Course-depth and course-head were initially negative but became positive in some contexts. The positive four-way interaction (+0.002346) indicates additional complementarity in the full combination.

Adding course to depth-examples reduced Dice by 0.000536. This demonstrates that a factor with a positive standalone effect can become detrimental in combination. Conversely, depth-head beats both singles despite its strongly negative interaction.

Test whether morphological diversity among examples drives their positive interaction with head. Compare diverse versus morphologically redundant example sets with head enabled and disabled, using repeated paired training seeds and held-out specimens. Estimate the difference in Dice gains from diversity between the two head conditions.

Match example count, annotation quality, class prevalence, training budget, specimen splits, augmentation and seeds. Keep course and depth disabled in every arm.

Reject the proposed diversity-dependent synergy if the upper bound of the paired 95% confidence interval for the diversity-by-head Dice interaction is zero or below. An interval spanning zero is inconclusive.

<a id="model-investigations-result-encoder-depth-repeat"></a>

## 2026-12-17 · 06:16 UTC | Result · Second draw · Which transformer block follows the drawing?

Measured result · [encoder-depth-repeat](../threads/encoder-depth-repeat.md) · [encoder-depth](../threads/encoder-depth.md) · [Source](../experiments/encoder-depth-repeat/results.json)

Middle changed Dice by +2.008 pp against the parent (+5.42% relative) and +3.139 pp against late. Route preference changed by +3.222 pp against the parent and +3.985 pp against late.

Regional Dice changes against the reference were T01 +5.560 pp, T24 +7.041 pp, T32 +8.055 pp, T40 -12.625 pp.

4.2 minutes of recorded work across 40 job attempts. All controls completed before publication.

<a id="transfer-plan-joint-t28-0"></a>

## 2026-12-17 · 06:16 UTC | Assess combinations on all regions · joint-t28-0

Five-region assignment · [five-joint-t28-0](../threads/five-joint-t28-0.md) · [joint-t28-0](../threads/joint-t28-0.md) · [Source](../cycles/model-investigations/transfers/joint-t28-0/assignment.json)

7 candidates. The primary is examples-head. 55 fits are required after all single-factor results are released.

I predict examples-head will retain a positive five-region overlap Dice gain over head and examples and has the best chance of clearing all controls. Its original-grid Dice was 0.410273, with gains of 0.005466 from adding examples last and 0.034682 from adding head last. Its minimum gain is the largest among admitted cells. The examples-head interaction remains positive across all four conditioning contexts (+0.001604 to +0.003204). I expect the incremental gains from course and depth to be less reproducible.

The primary gain could reflect a favorable regional mix or calibration on the original grid. T40 contributes +0.024487 against head, while T01 and T32 decline and T24 gains only +0.002133. The mean across the other three development regions is approximately −0.000874. Rotating refits and overlap could erase the aggregate advantage even with consistently positive development interactions.

Depth-examples-head gains 0.007927 over head and improves three development regions, yet loses 0.112332 in T40. Course-depth-examples-head achieves the highest Dice (0.414277) but loses 0.102806 there and gains only 0.001543 from adding course last. All four depth-containing cells lose substantially in T40. The field risk is that an aggregate improvement conceals a large segmentation loss in an individual field, or that the primary depends on encountering fields resembling T40. Regional results do not establish independent specimen replication.

Test all seven admitted cells, including course-head, depth-head, course-depth-head and course-examples-head alongside the primary and both depth-containing examples combinations. Use common rotating groups, training-only calibration and both grids. Compare each cell with archived overlap, local logistic refit, all four singles and every immediate subset listed for that cell. Use overlap as primary and the original grid to assess grid sensitivity.

Reject a combination’s survival claim if its five-region overlap Dice ties or falls below any required comparator. Reject the primary forecast of retained gains over its components if either component matches or exceeds it. Report regional reversals and grid dependence even when the aggregate comparison passes.

<a id="model-investigations-decision-encoder-depth-repeat"></a>

## 2026-12-17 · 06:16 UTC | Research · Second draw · Which transformer block follows the drawing?

Investigator · [encoder-depth-repeat](../threads/encoder-depth-repeat.md) · [Source](../cycles/model-investigations/decisions/encoder-depth-repeat.json)

Block 6 replicated the joint prediction on a new training-pixel draw from the same images. Equal-region Dice reached 39.054%, gaining 2.008 percentage points over block 12 and 3.139 over block 9. Route preference rose 3.222 and 3.985 points respectively. Recovery improved by 8.719 and 4.575 points. Dice beat both controls in three of four regions and five of eight fields. The strongest remaining question is whether complementary information across depths can recover lost membrane while retaining these gains. Commission a focused Valency review of capacity-matched multilevel feature fusion.

A more conservative operating point could explain much of the mask improvement. Precision rose 10.726 and 6.890 points against blocks 12 and 9, while recall fell 3.097 and 1.462 points. Region 4 lost 12.625 Dice points and 21.002 recall points against block 12 despite gaining 19.591 precision points. Field 7 lost Dice against both controls. Fields 2 and 8 lost against block 12 but beat block 9. Conversely, region 1 gained recall against both controls, weakening a uniform conservatism explanation. Block 9 also explains away most of the apparent faint-reach benefit and reverses the Q10 advantage, with block 6 gaining only 0.058 faint-reach points and losing 0.0167 Q10 hits. Unmarked tissue remains of unknown status.

Test a fixed equal-weight average of separately normalized, spatially aligned frozen block 6 and block 12 features before the unchanged linear head. Preserve native feature width, estimator recipe, training pixels and evaluation fields. Compare equal-region Dice, route preference and recall, retaining regional and field results. Evaluate a prespecified threshold sweep to distinguish complementary features from operating-point changes.

Use single-block 6 and 12 arms and an otherwise identical block 6 plus block 9 average. Include threshold-adjusted block 6 at the fusion recall to isolate the contribution of complementary depth information. Use only available marked-reference evidence for comparisons.

Fusion improves equal-region Dice and region 4 recall over block 6, retains its route preference, and improves Dice over block 12. The Dice advantage persists at matched recall.

Withhold the complementary-depth explanation if fusion fails either single-block Dice comparison, fails to improve region 4 recall, reduces route preference versus block 6, or loses its Dice advantage at matched recall. If the block 6 plus 9 control matches the gains, reject specificity to block 12.

<a id="model-investigations-review-encoder-depth-repeat"></a>

## 2026-12-17 · 06:17 UTC | Research · Second draw · Which transformer block follows the drawing?

Valency review · [encoder-depth-repeat](../threads/encoder-depth-repeat.md) · [Source](../cycles/model-investigations/reviews/encoder-depth-repeat.json)

SAFViT reports that spatially selective fusion improves nucleus segmentation, with gains concentrated in a minority class. The EM study supports frozen-backbone segmentation within individual domains while exposing substantial domain mismatch. Together these motivate testing whether selective fusion can recover locally missed membrane without sacrificing block 6's broader advantage.

Neither abstract establishes complementary information between frozen blocks 6 and 12 in lung TEM. SAFViT uses learned encoder-decoder gates and its reported benefit is class-specific. The EM study concerns mitochondria. The existing replication changes training pixels within the same images, leaving image-level generalization unresolved.

Test a parameter-free spatial gate distinct from uniform averaging. Separately normalize and align frozen blocks 6 and 12. Compute each block's local feature contrast as the Euclidean distance between its feature vector and the mean of its eight neighboring vectors. Convert contrasts to percentiles using training-pixel distributions. Weight block 12 by its percentile divided by the sum of both percentiles, using equal weights when both vanish. Fuse at native width and train the unchanged linear head. Freeze the rule before evaluation.

Compare single blocks 6 and 12, uniform 6+12 averaging, identically gated 6+9, and 6+12 with spatially shuffled gate weights within each field. Match training pixels, normalization, estimator, feature width and evaluation fields. Prespecify a threshold sweep and compare Dice at common recall, including threshold-adjusted block 6. Report equal-region results and individual regions and fields, especially region 4 and field 7.

Spatial gating improves equal-region Dice over both single blocks and uniform averaging, recovers region 4 recall and field 7 Dice versus block 6, and preserves block 6 route preference. Its Dice advantage persists at matched recall and exceeds shuffled gating.

Reject the proposed spatial-selection mechanism if any primary Dice comparison fails, region 4 recall or field 7 Dice fails to improve, route preference declines, or matched-recall or shuffled-gate comparisons erase the advantage. Reject block 12 specificity if gated 6+9 matches the gains.

<a id="model-investigations-result-nonlinear-head-repeat"></a>

## 2026-12-17 · 06:17 UTC | Result · Second draw · Does nonlinear feature mixing help?

Measured result · [nonlinear-head-repeat](../threads/nonlinear-head-repeat.md) · [nonlinear-head](../threads/nonlinear-head.md) · [Source](../experiments/nonlinear-head-repeat/results.json)

Tanh changed Dice by +2.320 pp against the parent (+6.26% relative) and +0.979 pp against identity. Dice increased in 3 of 4 regions versus the original classifier. Recall changed by -1.600 pp.

Regional Dice changes against the reference were T01 +3.339 pp, T24 +3.605 pp, T32 +5.727 pp, T40 -3.390 pp.

8.0 minutes of recorded work across 40 job attempts. All controls completed before publication.

<a id="model-investigations-decision-nonlinear-head-repeat"></a>

## 2026-12-17 · 06:17 UTC | Research · Second draw · Does nonlinear feature mixing help?

Investigator · [nonlinear-head-repeat](../threads/nonlinear-head-repeat.md) · [Source](../cycles/model-investigations/decisions/nonlinear-head-repeat.json)

The nonlinear Dice advantage replicated on a new training-pixel draw from the same images. Equal-region Dice reached 39.366%, gaining 2.320 percentage points over W+E (6.26% relative) and 0.979 points over matched identity (2.55% relative). Tanh beat both controls in three of four regions and five of eight fields. Against identity, precision rose 3.101 points, recovery rose 3.596 points and faint reach rose 0.539 points. However, recall fell 1.030 points, route preference fell 1.113 points, profile error increased 0.307 and Q10 fell 0.0625 hits. Both region 4 fields reversed again, with regional Dice down 2.851 points despite precision rising 4.651 points. Field 5 also reversed, while field 6 gained 6.457 Dice points against identity. The replicated precision-led trade-off warrants a focused Valency review of decision-threshold calibration for heterogeneous membrane confidence. Unmarked tissue remains of unknown status.

The matched identity head accounts for 1.341 points of the 2.320-point improvement over W+E. Shared fitting changes therefore explain most of the apparent gain. The remaining advantage replicated, but a different operating point could explain the precision gain and recall loss without better membrane discrimination. The repeated region 4 reversal makes this explanation particularly important to test.

Freeze both fitted heads and compare their existing calibration with a cross-fitted, recall-targeted threshold rule. Select thresholds using calibration annotations excluding the evaluated region, targeting the identity head's original calibration recall. Evaluate equal-region Dice, precision, recall, route preference, profile error and Q10 on held-out regions. Report both region 4 fields separately. Preserve the existing annotation-aware scoring domain and leave unknown tissue unlabeled.

Apply exactly the same calibration splits, recall target, threshold search and scoring procedure to identity and tanh. Retain both original operating points as paired baselines. Keep features, fitted weights and training pixels fixed.

Recall-targeted tanh will retain a positive equal-region Dice advantage over equally calibrated identity while reducing the original tanh recall deficit and improving region 4 Dice over original tanh.

Stop this calibration direction if tanh ties or loses equal-region Dice against recalibrated identity, fails to narrow its recall deficit, or fails to improve region 4 Dice over original tanh. Treat worsening route preference or profile error as an unresolved cost.

<a id="model-investigations-review-nonlinear-head-repeat"></a>

## 2026-12-17 · 06:18 UTC | Research · Second draw · Does nonlinear feature mixing help?

Valency review · [nonlinear-head-repeat](../threads/nonlinear-head-repeat.md) · [Source](../cycles/model-investigations/reviews/nonlinear-head-repeat.json)

The replicated tanh advantage is precision-led, with reduced recall and recurrent region 4 losses. The relevant literature motivates spatially selective calibration and cross-validation. A single recall-targeted threshold could conceal differences between ambiguous membrane neighborhoods and confident predictions.

No included abstract establishes that spatial threshold adaptation improves sparsely annotated lung TEM membranes. Boundary-weighted training, ensemble calibration and learned microscopy refinement differ from frozen classifier probes. Repeated draws from the same images establish limited replication. The existing results cannot distinguish threshold effects from discrimination changes.

Test a two-threshold decision rule using frozen score maps. Define candidate boundary neighborhoods from a fixed-width dilation of each head's original predicted contour, without annotations. Allow a lower threshold inside that neighborhood and a separate threshold elsewhere. With each region held out, select the threshold pair on the remaining annotated regions to maximize equal-region Dice subject to reaching the identity head's original calibration recall. Prespecify neighborhood width, threshold grid and tie-breaking. Apply the selected pair unchanged to the held-out region. Report both region 4 fields separately.

Compare both heads under original thresholds, the proposed global recall-targeted calibration and the two-threshold rule. Use identical folds, recall targets, search grids, scoring masks and selection criteria. Include a spatially shuffled neighborhood mask matched in area to test whether boundary localization matters. Freeze features, weights and training pixels.

Boundary-localized calibration will recover missed membrane pixels more selectively than global calibration, improving tanh region 4 Dice and narrowing its recall deficit while retaining a positive equal-region Dice advantage over equally calibrated identity.

Reject spatial calibration if tanh fails to improve equal-region and region 4 Dice over globally calibrated tanh, fails to narrow the original recall deficit, ties or loses against spatially calibrated identity, or fails to outperform the shuffled-mask control on equal-region Dice. Report precision, route preference, profile error and Q10 alongside recall. Treat deterioration in structural metrics as an unresolved cost.

<a id="matched-result-five-course-weighting"></a>

## 2026-12-17 · 06:28 UTC | Result · Match training precision · overlap-course

Measured result · [five-course-weighting](../threads/five-course-weighting.md) · [match-five-course-weighting](../threads/match-five-course-weighting.md) · [Source](../experiments/match-five-course-weighting/results.json)

Validation Dice 44.13%, +0.820 pp against the matched control (+1.89% relative). Held-out precision changed by +0.459 pp. This is a threshold diagnostic.

Regional Dice against the matched control · T01 +0.390 pp, T24 +1.432 pp, T28 +1.015 pp, T32 +0.998 pp, T40 +0.266 pp

<a id="matched-report-five-course-weighting"></a>

## 2026-12-17 · 06:28 UTC | Interpret · Match training precision · overlap-course

Investigator · [five-course-weighting](../threads/five-course-weighting.md) · [match-five-course-weighting](../threads/match-five-course-weighting.md) · [Source](../cycles/model-investigations/continuations/five-course-weighting/report.json)

Training precision was matched to the fresh logistic refit separately in each fold. Targets were T01 0.607960, T24 0.536167, T28 0.529009, T32 0.594273 and T40 0.524254. Ref it residuals were zero, and absolute residuals for aligned and permuted arms were below 0.000000316. Validation precision nevertheless increased by 0.004594 against permutations and 0.004106 against refit, with recall gains of 0.009494 and 0.004340. Mean Dice gained 0.008203 and 0.005214 respectively, satisfying the fixed overlap support criterion against both controls. Dice also gained 0.005401 against archive but declined 0.000779 against the original aligned operating point. This sensitivity analysis cannot select a new benchmark winner.

In T32 against refit, Dice rose 0.007311 and precision rose 0.007491 while recall fell 0.012337 and omissions worsened by 1.377 nm. In T40, Dice fell 0.000385 against refit despite omissions shortening by 18.549 nm.

The overlap advantage survives training precision matching. Validation precision drift greatly exceeds training residuals, leaving operating-point attribution unresolved. A single target cannot establish improved ranking or isolate calibration. The original uniform route-recovery mechanism remains contradicted. Equal-area P declined 0.006562 against permutations and 0.016825 against both refit and archive. F declined against all three. Threshold changes left all equal-area diagnostics unchanged against the original aligned arm, preserving the previous regional route failures. These five reused regions provide no independent confirmation.

None. Defer the screened hard-alternative route-ranking loss. Persistent route failures justify the concern, but the completed comparison supplies no evidence that hard alternative selection addresses their cause or preserves faint reach. The screened connectivity precedents remain indirect.

The proposed uniform-alternative active control remains appropriate for isolating hard selection. Neither loss variant was evaluated here.

The registered overlap rejection condition was not met. Uniform route recovery fails independently. The proposed loss's rejection criteria remain unevaluated.

<a id="matched-result-five-nonlinear-head"></a>

## 2026-12-17 · 06:34 UTC | Result · Match training recall · overlap-tanh

Measured result · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [match-five-nonlinear-head](../threads/match-five-nonlinear-head.md) · [Source](../experiments/match-five-nonlinear-head/results.json)

Validation Dice 45.43%, +0.317 pp against the matched control (+0.70% relative). Held-out recall changed by -2.961 pp. This is a threshold diagnostic.

Regional Dice against the matched control · T01 +1.065 pp, T24 +3.041 pp, T28 -2.341 pp, T32 +1.305 pp, T40 -1.487 pp

<a id="matched-report-five-nonlinear-head"></a>

## 2026-12-17 · 06:34 UTC | Interpret · Match training recall · overlap-tanh

Investigator · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [match-five-nonlinear-head](../threads/match-five-nonlinear-head.md) · [Source](../cycles/model-investigations/continuations/five-nonlinear-head/report.json)

The fold-specific training recall targets for T01, T24, T28, T32 and T40 were 0.778177, 0.720838, 0.735219, 0.745587 and 0.754068. Absolute residuals were at most 0.00000109 for identity and 0.00000071 for tanh, and zero for refit. Despite this close matching, validation recall fell by 0.02961 against identity and 0.01940 against refit, while precision rose by 0.04262 and 0.06039. Mean Dice improved by 0.00317 and 0.01825 respectively, with three and four regional wins.

T24 gained 0.03041 Dice and 0.03442 recall against identity, yet omissions increased by 139.1 nm. Higher recall alone cannot explain continuity. T28 and T40 lost 0.02341 and 0.01487 Dice against identity, with omissions increasing by 212.5 and 127.1 nm.

The fixed support decision remains positive because both registered mean Dice gains exceeded zero. This diagnostic cannot select a new benchmark winner. The original nonlinear discrimination mechanism remains unresolved because training recall matching failed to transfer. Selectivity remains plausible. Equal-area route preference improved by 0.01625 and 0.01441, and faint reach by 0.00205 and 0.01512 against identity and refit respectively. These threshold-invariant improvements suggest some ranking benefit. However, mean omissions increased by 145.3 and 67.9 nm respectively, rejecting the continuity-preserving interpretation.

Retain the screened proposal unchanged as a prospective hypothesis. Persistent omissions justify testing whether direct centerline supervision helps. Add unit-weight 1 − mean(p over S) to tanh training, using existing training-drawing skeletons only and skipping empty skeletons. Fixed skeletons may penalize valid displaced routes or encourage excess foreground.

Pair against zero-weight tanh with identical clean inputs, folds, initialization, sampling, optimizer, updates and decision protocol. Retain the fresh logistic refit comparator.

Reject if mean omissions fail to decrease against zero-weight tanh, faint reach or route preference worsens, or mean validation Dice fails to improve strictly against both zero-weight tanh and refit.

<a id="model-investigations-reference-cofi"></a>

## 2026-12-17 · 06:34 UTC | CoFi · separate recognition, selection and decoding

Source review · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [cofi](../threads/cofi.md) · [cofi-coarse](../threads/cofi-coarse.md) · [cofi-prompts](../threads/cofi-prompts.md) · [cofi-decoder](../threads/cofi-decoder.md) · [Source](../cycles/model-investigations/references/cofi/registration.json)

overlap-tanh reached 45.79% on the five studied regions. It had the highest Dice among individual changes that cleared all controls and still had a repeated loss in course coverage, placement or route choice.

Phase 2 already covered CoFi and GBMSeg. The earlier three-field check concerned annotations only. The source restores probabilities to native dimensions before requiring at least 1,000 pixels, then either width or height of at least 275 pixels.

The published code loads original SAM ViT-H. The README describes SAM 2. A 74.54% renal result is a different population and cannot supply an estimate for lung tissue.

<a id="model-investigations-gate-cofi"></a>

## 2026-12-17 · 06:34 UTC | CoFi · eligibility of marked tissue before point selection

Diagnostic · [cofi](../threads/cofi.md) · [cofi-prompts](../threads/cofi-prompts.md) · [Source](../cycles/model-investigations/references/cofi/audit.json)

The two gates removed marked pixels in 3 of 9 fields. Affected regions include T01. T05 lost 17.82%, T11 lost 17.56%, T17 lost 37.71%.

Native drawing components. Area and extent losses count pixels at each step. No prediction was made and no drawing supplied model prompts.

T05 · 21 components → 7 → 4. 7,001 marked pixels lost at area, 3,987 at extent. Combined removal 17.82%.

T11 · 11 components → 6 → 3. 3,713 marked pixels lost at area, 7,451 at extent. Combined removal 17.56%.

T17 · 6 components → 6 → 2. 0 marked pixels lost at area, 17,088 at extent. Combined removal 37.71%.

T26 · 1 components → 1 → 1. 0 marked pixels lost at area, 0 at extent. Combined removal 0.00%.

T28 · 3 components → 3 → 3. 0 marked pixels lost at area, 0 at extent. Combined removal 0.00%.

T38 · 3 components → 3 → 3. 0 marked pixels lost at area, 0 at extent. Combined removal 0.00%.

T39 · 3 components → 3 → 3. 0 marked pixels lost at area, 0 at extent. Combined removal 0.00%.

T44 · 2 components → 2 → 2. 0 marked pixels lost at area, 0 at extent. Combined removal 0.00%.

T46 · 3 components → 3 → 3. 0 marked pixels lost at area, 0 at extent. Combined removal 0.00%.

<a id="model-investigations-question-cofi"></a>

## 2026-12-17 · 06:34 UTC | CoFi · investigate longest missed stretch

Follow-up question · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [cofi](../threads/cofi.md) · [cofi-coarse](../threads/cofi-coarse.md) · [cofi-prompts](../threads/cofi-prompts.md) · [cofi-decoder](../threads/cofi-decoder.md) · [Source](../cycles/model-investigations/references/cofi/proposal.json)

The nonlinear head increased the longest missed length relative to identity in all four affected groups. A CoFi-style component filter could aggravate this loss by deleting fragmented foreground proposals and making their pixels eligible for negative prompts. On identical coarse predictions, compare the original filter, bypassed filtering and filtering with rejected pixels excluded from negative sampling. Hold the decoder and sampling seeds fixed. Predict shorter omissions when rejected foreground is protected, particularly where negative prompts previously occupied missed intervals.

Weak foreground evidence may already be absent before filtering, or the decoder may fail despite retained positive prompts. Apply GBMSeg’s stagewise tracing to matched intervals, recording initial proposals, retained points and final coverage. If omissions persist with correctly placed positives and protected rejected pixels, the filtering hypothesis loses support.

The annotation-only audit establishes geometric susceptibility, not model accuracy or causation. It removed no annotated components in the affected groups, so the hypothesis depends on fragmentation in actual predictions. CoFi’s implementation uses native-resolution filtering and original SAM ViT-H. Missing trained weights and support selections prevent exact replication. Neither reference establishes that filtering caused the observed head comparison.

Automatic point prompting for electron microscopy membrane segmentation with Segment Anything, adverse effects of connected component size filtering, loss of thin foreground fragments and erroneous background prompts

Transfer of reference-guided segmentation from renal basement membrane to lung transmission electron microscopy, physical scale variation, feature correspondence failures versus prompt-conditioned decoder failure and membrane continuity

<a id="model-investigations-rejected-cofi"></a>

## 2026-12-17 · 06:35 UTC | CoFi · evidence types mixed in the source list

Review returned · [cofi](../threads/cofi.md) · [cofi-coarse](../threads/cofi-coarse.md) · [cofi-prompts](../threads/cofi-prompts.md) · [cofi-decoder](../threads/cofi-decoder.md) · [Source](../cycles/model-investigations/references/cofi/review.json)

The investigator included local observations and the repository URL in a list reserved for screened paper IDs. This response had no authority to start training.

Incomplete or ungrounded source screening

<a id="model-investigations-screen-cofi"></a>

## 2026-12-17 · 06:36 UTC | CoFi · compare three prompt policies

Literature review · [cofi](../threads/cofi.md) · [cofi-coarse](../threads/cofi-coarse.md) · [cofi-prompts](../threads/cofi-prompts.md) · [cofi-decoder](../threads/cofi-decoder.md) · [Source](../cycles/model-investigations/references/cofi/review.json)

Authorize a controlled transfer experiment. Phase 2 already established CoFi’s renal Dice increase from 56.30% to 74.54%, GBMSeg’s sensitivity to prompt selection and the physical-scale concern. New implementation evidence identifies original SAM ViT-H despite the SAM 2 description, native-resolution filtering, width OR height eligibility and rejected pixels becoming negative candidates. The drawing audit removed 17.6–37.7% in T01 images and nothing in the other four groups. Against identity, tanh gained 0.00578 Dice while longest omissions increased by 28–141 nm in those four groups. This motivates a continuity test without establishing filter causation.

Actual proposal fragmentation remains unknown. The drawing audit cannot establish model behavior. Missing renal weights and support selections preclude reproduction. Reusing five studied groups provides exploratory transfer evidence only, with no independent confirmation.

Protecting rejected foreground from negative sampling will shorten final longest missed lengths versus source filtering, especially where source negatives occupy missed intervals. Lower intermediate coverage can still produce better final masks.

For each held-out overlap group, preselect three training images outside it. Train one shared 512-square, single-channel DeepLabV3 with pretrained ResNet-50, frozen batch normalization, Adam 0.0001, batch one, 60 epochs and 70% BCE plus 30% soft Dice. Bilinearly resize probabilities to native resolution. Score coarse, area-only and area-plus-extent masks using source thresholds 0.5, 1000 pixels, 0.8 and 275 pixels on either axis. Run frozen original SAM ViT-H on unpruned, source-filtered and protected-filtered proposals. In the protected arm exclude rejected pixels only from negative eligibility. Match support, weights, seeds, sampling randomness, decoder settings and budgets. Use automatic positives ≥0.9 and negatives ≤0.1, random pools up to 200 and farthest-first up to 20 per class. Log shortfalls. No validation labels or clinician prompts.

Require protected final mean group Dice to equal or exceed both source-filtered and unpruned decoder Dice.

Reject protection if the equally weighted five-group mean paired change in final longest omission versus source is nonnegative or the Dice guard fails. Persistent gaps despite retained positives weaken the proposed mechanism.

Freeze splits, seeds, checkpoint and scoring rules before training. Trace matched intervals through coarse evidence, component rejection, signed prompts and actual decoded masks. Score held-out annotations only after inference. Report paired group results and distinguish absent proposals from filtering losses and decoder failures.

<a id="matched-result-five-encoder-depth"></a>

## 2026-12-17 · 06:39 UTC | Result · Match training recall · overlap-middle

Measured result · [five-encoder-depth](../threads/five-encoder-depth.md) · [match-five-encoder-depth](../threads/match-five-encoder-depth.md) · [Source](../experiments/match-five-encoder-depth/results.json)

Validation Dice 45.71%, +1.609 pp against the matched control (+3.65% relative). Held-out recall changed by +2.917 pp. This is a threshold diagnostic.

Regional Dice against the matched control · T01 +1.425 pp, T24 +5.412 pp, T28 -7.015 pp, T32 +0.969 pp, T40 +7.253 pp

<a id="matched-report-five-encoder-depth"></a>

## 2026-12-17 · 06:40 UTC | Interpret · Match training recall · overlap-middle

Investigator · [five-encoder-depth](../threads/five-encoder-depth.md) · [match-five-encoder-depth](../threads/match-five-encoder-depth.md) · [Source](../cycles/model-investigations/continuations/five-encoder-depth/report.json)

The registered support decision passes. Fold-specific training recall targets from the fresh logistic refit ranged from 0.720838 to 0.778177. Absolute residuals were below 0.000000681 for both models and zero for the refit. Yet validation recall increased by 0.02917 versus matched late and 0.06110 versus the refit. Equally weighted mean Dice increased by 0.01609 and 0.02104 respectively, precision by 0.00869 and 0.01318, and omission length decreased by 185.94 and 488.22 nm. Both Dice requirements, the late precision requirement and mean omission safety pass.

Against matched late, T28 lost 0.07015 Dice, 0.01204 precision and 0.10562 recall, with omissions 272.38 nm longer. T32 gained 0.00969 Dice despite losing 0.05673 recall. Against the refit, T40 lost 0.03665 Dice and 0.12463 recall.

The original conservative-operating-point explanation remains plausible but incomplete. Relative to original middle, threshold adjustment raised recall 0.04325, reduced precision 0.02775 and improved Dice only 0.00422. Equal-area R, F and P remained unchanged because threshold adjustment preserves score ordering. Against matched late, R rose 0.02215 while faint reach F fell 0.00483. Material validation recall drift prevents attributing the surviving advantage to better ranking at equal recall. These same five regions provide no independent confirmation or new benchmark winner.

Retain the screened proposal as an untested hypothesis. T28 omission harm, recurring T28/T32 recall deficits against late and weaker mean faint reach still justify targeting difficult skeleton positives. Keep the lowest-scoring quarter per batch using detached probabilities, mean negative log probability with coefficient one, and skip empty batches. Use training drawings only.

Keep original-loss middle with identical initialization, clean inputs, folds, batches, optimizer, update budget and threshold protocol. Retain the fresh logistic reference. Report T40 separately, faint reach, false bridges and precision loss.

Reject if mean validation Dice gain is nonpositive against either control or mean omission length fails to decrease. Reject the recurrent-loss explanation if neither T28 nor T32 improves in recall.

<a id="model-investigations-implementation-five-encoder-depth"></a>

## 2026-12-17 · 06:43 UTC | Implementation review · match-five-encoder-depth

Eligibility · [five-encoder-depth](../threads/five-encoder-depth.md) · [match-five-encoder-depth](../threads/match-five-encoder-depth.md) · [Source](../cycles/model-investigations/implementations/five-encoder-depth/screening.json)

Retain the screened proposal as an untested hypothesis. T28 omission harm, recurring T28/T32 recall deficits against late and weaker mean faint reach still justify targeting difficult skeleton positives. Keep the lowest-scoring quarter per batch using detached probabilities, mean negative log probability with coefficient one, and skip empty batches. Use training drawings only.

Eligible for a scoped feasibility assessment.

<a id="model-investigations-assigned-five-encoder-depth"></a>

## 2026-12-17 · 06:43 UTC | Train on the lowest-scoring quarter of the centerline

Implementation assigned · [loss-five-encoder-depth](../threads/loss-five-encoder-depth.md) · [match-five-encoder-depth](../threads/match-five-encoder-depth.md) · [five-encoder-depth](../threads/five-encoder-depth.md) · [Source](../cycles/model-investigations/implementations/five-encoder-depth/assignment.json)

Thin the original training drawings within each fold. At each update, select the lowest-scoring quarter of annotated skeleton pixels using detached current sigmoid probabilities. Add their mean negative log probability to the middle logistic loss with coefficient one, skipping empty skeleton batches. Each update covers the complete training skeleton batch, so the available operator matches exactly. Preserve the architecture and require L-BFGS convergence. The recurring recall deficits and weaker faint reach motivate this untested hypothesis. Validation recall drift limits the prior ranking interpretation.

Train the middle model with one additional skeleton-weighted positive loss. Skeletonize training drawings, select the lowest-scoring quarter of annotated skeleton pixels per batch using detached current probabilities, and add their mean negative log probability with fixed coefficient one. Skip empty batches for this term.

Pair the weight-one middle model with the identical original-loss middle model at weight zero. Match initialization, seeds, clean inputs, folds, features, grids, batches, optimizer, ordinary updates, update budget, calibration and threshold protocol. Retain the fresh logistic refit as the second control.

Targeted positive gradients should shorten omissions and improve faint reach, especially in T28 and T32. Report T40 separately and assess false bridges and precision loss.

Changes in membership at the quarter cutoff make the objective nonsmooth and may prevent L-BFGS convergence. Emphasizing difficult positives may also introduce false bridges and reduce precision.

Reject if equally weighted mean validation Dice gain is nonpositive against either the active control or the fresh logistic refit, or if mean omission length fails to decrease. Reject the recurrent-loss explanation if neither T28 nor T32 improves in recall.

10 fits reserved. Source IDs · 2404.18539v2, 2101.02877v1, 2109.12363v1

<a id="model-investigations-submitted-five-encoder-depth"></a>

## 2026-12-17 · 06:44 UTC | Train on the lowest-scoring quarter of the centerline · submitted

Source submitted · [loss-five-encoder-depth](../threads/loss-five-encoder-depth.md) · [match-five-encoder-depth](../threads/match-five-encoder-depth.md) · [five-encoder-depth](../threads/five-encoder-depth.md) · [Source](../cycles/model-investigations/implementations/five-encoder-depth/submission.json)

An implementation agent submitted a candidate and tests.

Revision ef60bb7fd8960404005afe7ed02433cd9b01fd913adf41e470e750b3c0b32e2f covers the change, tests and complete authorization.

Check values and gradients on real training observations in isolated processes.

<a id="model-investigations-validated-five-encoder-depth"></a>

## 2026-12-17 · 06:45 UTC | Train on the lowest-scoring quarter of the centerline · ready to fit

Independent checks · [loss-five-encoder-depth](../threads/loss-five-encoder-depth.md) · [match-five-encoder-depth](../threads/match-five-encoder-depth.md) · [five-encoder-depth](../threads/five-encoder-depth.md) · [Source](../cycles/model-investigations/implementations/five-encoder-depth/validation.json)

4 agent tests passed. Independent checks covered 12 value and gradient comparisons using 10,309 real training logits and their subsets.

Maximum absolute gradient error 1.73e-18. The unchanged function and candidate ran separately from the submitted tests.

No test score is an efficacy measurement. Fit both arms in all five regions and seal predictions.

<a id="model-investigations-implementation-five-nonlinear-head"></a>

## 2026-12-17 · 06:45 UTC | Implementation review · match-five-nonlinear-head

Eligibility · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [match-five-nonlinear-head](../threads/match-five-nonlinear-head.md) · [Source](../cycles/model-investigations/implementations/five-nonlinear-head/screening.json)

Retain the screened proposal unchanged as a prospective hypothesis. Persistent omissions justify testing whether direct centerline supervision helps. Add unit-weight 1 − mean(p over S) to tanh training, using existing training-drawing skeletons only and skipping empty skeletons. Fixed skeletons may penalize valid displaced routes or encourage excess foreground.

Eligible for a scoped feasibility assessment.

<a id="model-investigations-assigned-five-nonlinear-head"></a>

## 2026-12-17 · 06:45 UTC | Reward coverage of each complete training centerline

Implementation assigned · [loss-five-nonlinear-head](../threads/loss-five-nonlinear-head.md) · [match-five-nonlinear-head](../threads/match-five-nonlinear-head.md) · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [Source](../cycles/model-investigations/implementations/five-nonlinear-head/assignment.json)

The operator exactly implements the prospective tanh penalty at fixed unit weight. Each update averages 1 − mean sigmoid foreground probability over each nonempty drawing skeleton, giving every eligible drawing equal weight across the complete training batch. Binary skeletons are obtained by thinning original training drawings only. Clean training fields and existing drawings suffice. Persistent omissions motivate this experiment, but the continuity benefit remains untested.

In a separate prospective training experiment, add one skeleton recall penalty to the existing tanh objective. For each training drawing skeleton S and predicted foreground probabilities p, add 1 − mean(p over S), with unit weight fixed beforehand. Skip empty skeletons.

Pair unit-weight tanh with zero-weight tanh using identical clean inputs, folds, seeds, initialization, features, sampling, AdamW updates, grids, calibration and decision rules. Retain the fresh logistic refit with full-batch logistic loss and require L-BFGS convergence. Preserve both architectures.

Direct centerline supervision should shorten mean omissions and improve faint reach and route preference.

Fixed centerlines may penalize valid displaced routes and encourage excess foreground, reducing precision even if skeleton recall improves.

Reject if mean omission length fails to decrease against zero-weight tanh, faint reach or route preference worsens against that control, or mean validation Dice gain is not strictly positive against each of zero-weight tanh and the fresh logistic refit.

10 fits reserved. Source IDs · 2404.03010v2, 2404.18539v2, 2610.22210v1, 2509.03154v1

<a id="model-investigations-submitted-five-nonlinear-head"></a>

## 2026-12-17 · 06:46 UTC | Reward coverage of each complete training centerline · submitted

Source submitted · [loss-five-nonlinear-head](../threads/loss-five-nonlinear-head.md) · [match-five-nonlinear-head](../threads/match-five-nonlinear-head.md) · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [Source](../cycles/model-investigations/implementations/five-nonlinear-head/submission.json)

An implementation agent submitted a candidate and tests.

Revision e92bd0b376a2f0d775ed00f9efc4daab63c7d31e880dd3203c45dea1605cf0a2 covers the change, tests and complete authorization.

Check values and gradients on real training observations in isolated processes.

<a id="model-investigations-validated-five-nonlinear-head"></a>

## 2026-12-17 · 06:46 UTC | Reward coverage of each complete training centerline · ready to fit

Independent checks · [loss-five-nonlinear-head](../threads/loss-five-nonlinear-head.md) · [match-five-nonlinear-head](../threads/match-five-nonlinear-head.md) · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [Source](../cycles/model-investigations/implementations/five-nonlinear-head/validation.json)

4 agent tests passed. Independent checks covered 12 value and gradient comparisons using 10,309 real training logits and their subsets.

Maximum absolute gradient error 8.67e-19. The unchanged function and candidate ran separately from the submitted tests.

No test score is an efficacy measurement. Fit both arms in all five regions and seal predictions.

<a id="model-investigations-implementation-five-course-weighting"></a>

## 2026-12-17 · 06:46 UTC | Implementation review · match-five-course-weighting

Eligibility · [five-course-weighting](../threads/five-course-weighting.md) · [match-five-course-weighting](../threads/match-five-course-weighting.md) · [Source](../cycles/model-investigations/implementations/five-course-weighting/screening.json)

None. Defer the screened hard-alternative route-ranking loss. Persistent route failures justify the concern, but the completed comparison supplies no evidence that hard alternative selection addresses their cause or preserves faint reach. The screened connectivity precedents remain indirect.

The interpreting investigator did not retain this proposal.

<a id="model-investigations-fit-five-encoder-depth"></a>

## 2026-12-17 · 06:50 UTC | Train on the lowest-scoring quarter of the centerline · five regions

Controlled fit · [loss-five-encoder-depth](../threads/loss-five-encoder-depth.md) · [match-five-encoder-depth](../threads/match-five-encoder-depth.md) · [five-encoder-depth](../threads/five-encoder-depth.md) · [Source](../cycles/model-investigations/implementations/five-encoder-depth/job.json)

Targeted positive gradients should shorten omissions and improve faint reach, especially in T28 and T32. Report T40 separately and assess false bridges and precision loss.

Pair the weight-one middle model with the identical original-loss middle model at weight zero. Match initialization, seeds, clean inputs, folds, features, grids, batches, optimizer, ordinary updates, update budget, calibration and threshold protocol. Retain the fresh logistic refit as the second control.

Reject if equally weighted mean validation Dice gain is nonpositive against either the active control or the fresh logistic refit, or if mean omission length fails to decrease. Reject the recurrent-loss explanation if neither T28 nor T32 improves in recall.

The zero-weight fit must reproduce the parent before the supplied objective can be compared.

<a id="model-investigations-fit-five-nonlinear-head"></a>

## 2026-12-17 · 06:50 UTC | Reward coverage of each complete training centerline · five regions

Controlled fit · [loss-five-nonlinear-head](../threads/loss-five-nonlinear-head.md) · [match-five-nonlinear-head](../threads/match-five-nonlinear-head.md) · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [Source](../cycles/model-investigations/implementations/five-nonlinear-head/job.json)

Direct centerline supervision should shorten mean omissions and improve faint reach and route preference.

Pair unit-weight tanh with zero-weight tanh using identical clean inputs, folds, seeds, initialization, features, sampling, AdamW updates, grids, calibration and decision rules. Retain the fresh logistic refit with full-batch logistic loss and require L-BFGS convergence. Preserve both architectures.

Reject if mean omission length fails to decrease against zero-weight tanh, faint reach or route preference worsens against that control, or mean validation Dice gain is not strictly positive against each of zero-weight tanh and the fresh logistic refit.

The zero-weight fit must reproduce the parent before the supplied objective can be compared.

<a id="model-investigations-transfer-cofi-lung"></a>

## 2026-12-17 · 07:02 UTC | CoFi · register three prompt policies and six masks

Controlled fit · [cofi-lung](../threads/cofi-lung.md) · [cofi](../threads/cofi.md) · [cofi-coarse](../threads/cofi-coarse.md) · [cofi-prompts](../threads/cofi-prompts.md) · [cofi-decoder](../threads/cofi-decoder.md) · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [Source](../cycles/model-investigations/references/cofi/transfer.json)

Protecting rejected foreground from negative sampling will shorten final longest missed lengths versus source filtering, especially where source negatives occupy missed intervals. Lower intermediate coverage can still produce better final masks.

For each held-out overlap group, preselect three training images outside it. Train one shared 512-square, single-channel DeepLabV3 with pretrained ResNet-50, frozen batch normalization, Adam 0.0001, batch one, 60 epochs and 70% BCE plus 30% soft Dice. Bilinearly resize probabilities to native resolution. Score coarse, area-only and area-plus-extent masks using source thresholds 0.5, 1000 pixels, 0.8 and 275 pixels on either axis. Run frozen original SAM ViT-H on unpruned, source-filtered and protected-filtered proposals. In the protected arm exclude rejected pixels only from negative eligibility. Match support, weights, seeds, sampling randomness, decoder settings and budgets. Use automatic positives ≥0.9 and negatives ≤0.1, random pools up to 200 and farthest-first up to 20 per class. Log shortfalls. No validation labels or clinician prompts.

T01 · fit on T28, T38, T46, test on T05, T11, T17.

T24 · fit on T39, T11, T46, test on T26.

T28 · fit on T46, T17, T39, test on T28.

T32 · fit on T28, T26, T11, test on T38, T39.

T40 · fit on T11, T38, T26, test on T44, T46.

Require protected final mean group Dice to equal or exceed both source-filtered and unpruned decoder Dice.

Reject protection if the equally weighted five-group mean paired change in final longest omission versus source is nonnegative or the Dice guard fails. Persistent gaps despite retained positives weaken the proposed mechanism.

A single support draw cannot establish stability across training sets.

<a id="model-investigations-outcome-five-encoder-depth"></a>

## 2026-12-17 · 07:04 UTC | Result · Train on the lowest-scoring quarter of the centerline

Measured result · [loss-five-encoder-depth](../threads/loss-five-encoder-depth.md) · [match-five-encoder-depth](../threads/match-five-encoder-depth.md) · [five-encoder-depth](../threads/five-encoder-depth.md) · [Source](../experiments/loss-five-encoder-depth/results.json)

44.69% Dice across all five studied regions. +1.108 pp against archived overlap (+2.54% relative). Precision +2.983 pp, recall +2.795 pp. Dice increased in 3 of five regions. -0.592 pp against zero weight (-1.31% relative). Longest omission against zero weight · -48.81 nm with equal region weights. The simple mean across nine fields is -69.94 nm. Negative changes mean shorter omissions.

Regional changes against zero weight · T01 -0.431 pp, T24 -1.555 pp, T28 +1.836 pp, T32 -2.470 pp, T40 -0.340 pp

Longest missed stretch change against zero weight · T05 -349.1 nm, T11 -32.4 nm, T17 -79.6 nm, T26 +15.4 nm, T28 -27.7 nm, T38 -20.2 nm, T39 -105.3 nm, T44 -32.0 nm, T46 +1.5 nm

<a id="model-investigations-review-five-encoder-depth"></a>

## 2026-12-17 · 07:05 UTC | Train on the lowest-scoring quarter of the centerline · rejected

Investigator · [loss-five-encoder-depth](../threads/loss-five-encoder-depth.md) · [match-five-encoder-depth](../threads/match-five-encoder-depth.md) · [five-encoder-depth](../threads/five-encoder-depth.md) · [Source](../cycles/model-investigations/implementations/five-encoder-depth/report.json)

Longest omission against zero weight · -48.81 nm with equal region weights. The simple mean across nine fields is -69.94 nm. Negative changes mean shorter omissions.

The weakest-quarter loss achieved mean five-region Dice 0.44694, precision 0.47625 and recall 0.53535. Against the archive (Dice 0.43586), Dice gained 0.01108 (+2.54% relative), precision gained 0.02983 and recall gained 0.02795. Against the fresh logistic refit (0.43604), Dice gained 0.01090 (+2.50%), precision gained 0.02917 and recall gained 0.02826. Against both the parent and zero-weight control (0.45286), Dice fell 0.00592 (−1.31%), precision fell 0.01176 and recall gained 0.01040. Parent and zero-weight results agree exactly. The candidate won three of five regions against archive and refit, but only one against the matched control.

Against the matched control, T28 gained 0.01836 Dice and 0.03062 recall. T32 gained 0.05931 recall but lost 0.02470 Dice and 0.03151 precision. T40 lost 0.00340 Dice and 0.03114 precision against the parent. Against archive, T40 lost 0.07299 Dice and 0.16900 recall despite gaining 0.14636 precision. False bridges remain unconfirmed.

The preregistered overall rejection rule fired because mean Dice declined against the active control, despite improvement against the refit and a mean omission reduction of 69.94 nm against the active control. The narrower recurrent-loss explanation survived its recall rejection criterion because both T28 and T32 improved. Equal-area course recovery R gained 0.01523 and faint reach F gained 0.02426, while route preference P fell 0.00784 and Q10 retrieval fell 0.05976 against the parent. These results suggest improved reach with impaired selectivity. They do not establish a net benefit from weakest-quarter selection.

Compare the weakest-quarter loss with a uniformly random quarter of annotated skeleton pixels at coefficient one. This isolates whether difficulty-based selection adds value beyond increased positive weighting. Retain the zero-weight parent and fresh refit as references.

Match skeleton masks, selected pixel count, initialization, folds, features, batches, optimizer, convergence requirements, update budget, calibration and threshold protocol. Use existing drawings only.

Reject the difficulty-selection explanation if weakest-quarter selection fails to improve equally weighted mean Dice over the random-quarter control while reducing mean omission length.

<a id="model-investigations-layout-failure-five-nonlinear-head"></a>

## 2026-12-17 · 07:14 UTC | Reward coverage of each complete training centerline · control mismatch

Blocked · [loss-five-nonlinear-head-layout](../threads/loss-five-nonlinear-head-layout.md) · [loss-five-nonlinear-head](../threads/loss-five-nonlinear-head.md) · [match-five-nonlinear-head](../threads/match-five-nonlinear-head.md) · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [Source](../experiments/loss-five-nonlinear-head-layout/transport.json)

Raw parent logits did not reproduce on T11.

original · 1 differing logits. Maximum absolute change 5.68434e-14.

overlap · 0 differing logits. Maximum absolute change 0.

Evaluation never opened. The isolated worker returned the same learned parameters in C order. The original first matrix was transposed.

<a id="model-investigations-layout-five-nonlinear-head"></a>

## 2026-12-17 · 07:19 UTC | Reward coverage of each complete training centerline · reproduce parent layout

Controlled inference · [loss-five-nonlinear-head-layout](../threads/loss-five-nonlinear-head-layout.md) · [loss-five-nonlinear-head](../threads/loss-five-nonlinear-head.md) · [match-five-nonlinear-head](../threads/match-five-nonlinear-head.md) · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [Source](../cycles/model-investigations/implementations/five-nonlinear-head/transport.json)

Decode all ten committed heads with their original parameter layout.

Both arms retain their own learned weights. Require byte-identical control checkpoints, exact thresholds and raw logits. Repeat all calibration and prediction.

Pair unit-weight tanh with zero-weight tanh using identical clean inputs, folds, seeds, initialization, features, sampling, AdamW updates, grids, calibration and decision rules. Retain the fresh logistic refit with full-batch logistic loss and require L-BFGS convergence. Preserve both architectures.

Reject if mean omission length fails to decrease against zero-weight tanh, faint reach or route preference worsens against that control, or mean validation Dice gain is not strictly positive against each of zero-weight tanh and the fresh logistic refit.

<a id="model-investigations-paired-example-selection-repeat-screen"></a>

## 2026-12-17 · 07:31 UTC | Two training draws · example-selection-repeat

Deferred · [example-selection-repeat](../threads/example-selection-repeat.md) · [example-selection](../threads/example-selection.md) · [Source](../cycles/model-investigations/refinements/example-selection-repeat/screening.json)

The screened prior requires a blinded, independent audit of unmarked training locations with positive, negative and unresolved judgments. No such adjudications are available.

<a id="model-investigations-paired-encoder-depth-repeat-screen"></a>

## 2026-12-17 · 07:31 UTC | Two training draws · encoder-depth-repeat

Eligibility · [encoder-depth-repeat](../threads/encoder-depth-repeat.md) · [encoder-depth](../threads/encoder-depth.md) · [Source](../cycles/model-investigations/refinements/encoder-depth-repeat/screening.json)

Both draws improved mean Dice and reproduced the same regional loss.

Offset 0 · T40 against parent. Dice -8.750 pp, recall -17.222 pp.

Offset 10000 · T40 against parent. Dice -12.625 pp, recall -21.002 pp.

Recurring field losses · T44.

<a id="model-investigations-paired-encoder-depth-repeat-assigned"></a>

## 2026-12-17 · 07:31 UTC | Proposal fit · execute · encoder-depth-repeat

Investigator · [encoder-depth-repeat](../threads/encoder-depth-repeat.md) · [encoder-depth](../threads/encoder-depth.md) · [Source](../cycles/model-investigations/refinements/encoder-depth-repeat/assignment.json)

Both unrounded releases satisfy admission. Block 6 improves equal-region Dice over block 12 by 2.4464 and 2.0080 percentage points and over block 9 by 3.8648 and 3.1390 points. T40 alone loses both Dice and recall against block 12 twice, with recall deficits of 17.2223 and 21.0021 points. T44 loses Dice against block 9 by 1.9279 and 7.4176 points. T40 and T44 correspond to blinded region 4 and image 7. Report T46 alongside T44. The frozen contrast-percentile gate, separate normalization, native-width fusion, unchanged linear estimator, matched pixels and six arms implement the proposal. Existing drawings and frozen representations suffice for 32 new fits across four folds and two draws, excluding T28. The screened studies motivate this experiment without establishing lung TEM complementarity.

The within-field shuffled gate preserves the weight distribution while disrupting spatial assignment. Retain both single blocks, uniform fusion and gated 6+9. Apply both the original cutoff policy and the prespecified training-recall sweep to all six arms. Report residuals and realized validation recall. Preserve field means followed by equal-region weighting and every structural endpoint.

Local contrast may favor texture unrelated to painted membrane. Whole-field Dice charges all predicted area, although unmarked anatomy remains unknown. Training-recall matching cannot guarantee equal validation recall. The two draws reuse images and cannot establish new-image generalization.

Advance only if gated 6+12 strictly beats all five original-policy Dice controls on both draws. Reject spatial selection if the required matched-recall advantages disappear, shuffled gating erases the advantage, T40 recall or T44 Dice fails to improve over block 6, or route preference declines. Reject block 12 specificity separately if gated 6+9 matches or exceeds gated 6+12 under either cutoff policy. Report structural costs even if Dice advances.

<a id="model-investigations-paired-encoder-depth-repeat-registered"></a>

## 2026-12-17 · 07:31 UTC | Local contrast fusion · both draws

Controlled comparison · [encoder-depth-repeat](../threads/encoder-depth-repeat.md) · [encoder-depth](../threads/encoder-depth.md) · [fusion-encoder-depth](../threads/fusion-encoder-depth.md) · [fusion-encoder-depth-repeat](../threads/fusion-encoder-depth-repeat.md) · [Source](../cycles/model-investigations/refinements/encoder-depth-repeat/jobs.json)

Test a parameter-free spatial gate distinct from uniform averaging. Separately normalize and align frozen blocks 6 and 12. Compute each block's local feature contrast as the Euclidean distance between its feature vector and the mean of its eight neighboring vectors. Convert contrasts to percentiles using training-pixel distributions. Weight block 12 by its percentile divided by the sum of both percentiles, using equal weights when both vanish. Fuse at native width and train the unchanged linear head. Freeze the rule before evaluation.

Compare single blocks 6 and 12, uniform 6+12 averaging, identically gated 6+9, and 6+12 with spatially shuffled gate weights within each field. Match training pixels, normalization, estimator, feature width and evaluation fields. Prespecify a threshold sweep and compare Dice at common recall, including threshold-adjusted block 6. Report equal-region results and individual regions and fields, especially region 4 and field 7.

Spatial gating improves equal-region Dice over both single blocks and uniform averaging, recovers region 4 recall and field 7 Dice versus block 6, and preserves block 6 route preference. Its Dice advantage persists at matched recall and exceeds shuffled gating.

Reject the proposed spatial-selection mechanism if any primary Dice comparison fails, region 4 recall or field 7 Dice fails to improve, route preference declines, or matched-recall or shuffled-gate comparisons erase the advantage. Reject block 12 specificity if gated 6+9 matches the gains.

32 new fits. Both draws must beat every required Dice control for transfer.

<a id="model-investigations-paired-nonlinear-head-repeat-screen"></a>

## 2026-12-17 · 07:31 UTC | Two training draws · nonlinear-head-repeat

Eligibility · [nonlinear-head-repeat](../threads/nonlinear-head-repeat.md) · [nonlinear-head](../threads/nonlinear-head.md) · [Source](../cycles/model-investigations/refinements/nonlinear-head-repeat/screening.json)

Both draws improved mean Dice and reproduced the same regional loss.

Offset 0 · T40 against identity. Dice -3.865 pp, recall -7.150 pp.

Offset 10000 · T40 against identity. Dice -2.851 pp, recall -4.544 pp.

Recurring field losses · T46, T44.

<a id="model-investigations-paired-nonlinear-head-repeat-assigned"></a>

## 2026-12-17 · 07:32 UTC | Proposal fit · execute · nonlinear-head-repeat

Investigator · [nonlinear-head-repeat](../threads/nonlinear-head-repeat.md) · [nonlinear-head](../threads/nonlinear-head.md) · [Source](../cycles/model-investigations/refinements/nonlinear-head-repeat/assignment.json)

Both unrounded releases qualify. Mean Dice gains against parent and identity respectively were +3.200504 and +0.487904 percentage points on draw 0, and +2.320383 and +0.979217 on draw 10000. Against identity, precision increased and recall decreased on both draws. Region 4 maps to T40, the sole recurring joint Dice and recall loss. Its Dice deficits were 3.865335 and 2.850854 points, with recall deficits of 7.149723 and 4.543666 points. Both T44 (image 7) and T46 (image 8) repeatedly lost Dice, with T46 having the larger mean deficit. Report both separately. The frozen heads, existing drawings and coordinate draws support the proposed experiment without new fits. The 14-pixel predicted-contour dilation, prespecified grid, tie-breaking, identity recall target and training-only threshold selection implement the screened question exactly. The included literature motivates the test without establishing efficacy in lung TEM.

Preserve all eight arms across the same four folds, excluding T28. The area-matched within-field shuffled contour is critical for isolating localization from threshold flexibility. Global tanh controls for recall targeting, and contour identity controls for head-specific benefit. Retain whole-field scoring and equal-region weighting.

Sparse positive drawings leave anatomy outside them unknown while every predicted pixel consumes Dice area. A gain could reflect annotation coverage or operating-point changes without better anatomical recovery. Both draws reuse the same images and establish only training sensitivity. Report precision, recall, route preference, faint reach, profile error and Q10, retaining structural deterioration as unresolved.

Reject localization if contour tanh fails to improve both mean and T40 Dice over global tanh, fails to narrow the original T40 recall deficit against correspondingly calibrated identity, or ties or loses to contour identity or shuffled tanh on mean Dice. Advancement separately requires strictly higher mean Dice than original tanh and all three other required controls on both draws.

<a id="model-investigations-paired-nonlinear-head-repeat-registered"></a>

## 2026-12-17 · 07:32 UTC | Boundary calibration · both draws

Controlled comparison · [nonlinear-head-repeat](../threads/nonlinear-head-repeat.md) · [nonlinear-head](../threads/nonlinear-head.md) · [contour-nonlinear-head](../threads/contour-nonlinear-head.md) · [contour-nonlinear-head-repeat](../threads/contour-nonlinear-head-repeat.md) · [Source](../cycles/model-investigations/refinements/nonlinear-head-repeat/jobs.json)

Test a two-threshold decision rule using frozen score maps. Define candidate boundary neighborhoods from a fixed-width dilation of each head's original predicted contour, without annotations. Allow a lower threshold inside that neighborhood and a separate threshold elsewhere. With each region held out, select the threshold pair on the remaining annotated regions to maximize equal-region Dice subject to reaching the identity head's original calibration recall. Prespecify neighborhood width, threshold grid and tie-breaking. Apply the selected pair unchanged to the held-out region. Report both region 4 fields separately.

Compare both heads under original thresholds, the proposed global recall-targeted calibration and the two-threshold rule. Use identical folds, recall targets, search grids, scoring masks and selection criteria. Include a spatially shuffled neighborhood mask matched in area to test whether boundary localization matters. Freeze features, weights and training pixels.

Boundary-localized calibration will recover missed membrane pixels more selectively than global calibration, improving tanh region 4 Dice and narrowing its recall deficit while retaining a positive equal-region Dice advantage over equally calibrated identity.

Reject spatial calibration if tanh fails to improve equal-region and region 4 Dice over globally calibrated tanh, fails to narrow the original recall deficit, ties or loses against spatially calibrated identity, or fails to outperform the shuffled-mask control on equal-region Dice. Report precision, route preference, profile error and Q10 alongside recall. Treat deterioration in structural metrics as an unresolved cost.

0 new fits. Both draws must beat every required Dice control for transfer.

<a id="model-investigations-outcome-five-nonlinear-head"></a>

## 2026-12-17 · 07:42 UTC | Result · Reward coverage of each complete training centerline

Measured result · [loss-five-nonlinear-head-layout](../threads/loss-five-nonlinear-head-layout.md) · [loss-five-nonlinear-head](../threads/loss-five-nonlinear-head.md) · [match-five-nonlinear-head](../threads/match-five-nonlinear-head.md) · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [Source](../experiments/loss-five-nonlinear-head-layout/results.json)

46.78% Dice across all five studied regions. +3.191 pp against archived overlap (+7.32% relative). Precision +5.945 pp, recall +1.550 pp. Dice increased in 4 of five regions. +0.986 pp against zero weight (+2.15% relative). Longest omission against zero weight · -148.17 nm with equal region weights. The simple mean across nine fields is -158.48 nm. Negative changes mean shorter omissions.

Regional changes against zero weight · T01 +0.600 pp, T24 +1.005 pp, T28 +3.008 pp, T32 +1.035 pp, T40 -0.719 pp

Longest missed stretch change against zero weight · T05 -44.9 nm, T11 +17.2 nm, T17 -233.5 nm, T26 -10.0 nm, T28 -132.5 nm, T38 -57.0 nm, T39 -1041.4 nm, T44 +11.6 nm, T46 +64.1 nm

<a id="model-investigations-review-five-nonlinear-head"></a>

## 2026-12-17 · 07:42 UTC | Reward coverage of each complete training centerline · supported

Investigator · [loss-five-nonlinear-head-layout](../threads/loss-five-nonlinear-head-layout.md) · [loss-five-nonlinear-head](../threads/loss-five-nonlinear-head.md) · [match-five-nonlinear-head](../threads/match-five-nonlinear-head.md) · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [Source](../cycles/model-investigations/implementations/five-nonlinear-head/report.json)

Longest omission against zero weight · -148.17 nm with equal region weights. The simple mean across nine fields is -158.48 nm. Negative changes mean shorter omissions.

Unit-weight skeleton recall achieved mean Dice 0.46777, precision 0.50586 and recall 0.52290. Dice improved in 4/5 regions against every comparator. Against archive (0.43586), Dice gained 0.03191 (+7.32% relative), precision 0.05945 and recall 0.01550. Against fresh logistic refit (0.43604), Dice gained 0.03172 (+7.28%), precision 0.05879 and recall 0.01581. Against both parent and zero-weight tanh (0.45791 each), Dice gained 0.00986 (+2.15%), precision 0.00402 and recall 0.02055. Parent and zero-weight results agree exactly.

T40 lost 0.00719 Dice and 0.01297 recall against zero-weight tanh despite gaining 0.02081 precision. T28 gained 0.03008 Dice. Mean omission improvement was concentrated in T39 (−1041.39 nm), while omissions lengthened in three of nine fields, including T46 (+64.11 nm).

The method-specific mechanism survived every preregistered rejection criterion. Against zero-weight tanh, mean omission length decreased 158.48 nm, equal-area faint reach F increased 0.01202 and route preference P increased 0.01221. Mean Dice improved strictly against both required controls. Course recovery R also increased 0.01988, although Q10 retrieval declined 0.02222. Excluding T39 descriptively still leaves a mean omission decrease of 48.11 nm. These results support the predicted continuity benefit within this scored implementation. They do not establish independent replication or isolate centerline specificity from general foreground supervision.

Compare the existing unit-weight skeleton penalty with a unit-weight penalty applied to an equal number of uniformly sampled foreground pixels per drawing, using existing training masks. Predefine mean omission change as the primary mechanistic endpoint and retain Dice, F, P and Q10 as secondary outcomes.

Cache matched foreground samples per drawing. Keep penalty normalization, eligible drawings, clean inputs, folds, initialization, sampling, optimizer, updates, calibration and decision rules identical. Retain zero-weight tanh as the baseline.

Reject the centerline-specific explanation if skeleton supervision fails to shorten mean omissions relative to the count-matched foreground control, even if both improve Dice over zero-weight tanh.

<a id="model-investigations-sites-five-encoder-depth-eligibility"></a>

## 2026-12-17 · 07:59 UTC | Which training sites mattered? · loss-five-encoder-depth

Eligibility · [loss-five-encoder-depth](../threads/loss-five-encoder-depth.md) · [five-encoder-depth](../threads/five-encoder-depth.md) · [Source](../cycles/model-investigations/specificity/five-encoder-depth/screening.json)

Compare the weakest-quarter loss with a uniformly random quarter of annotated skeleton pixels at coefficient one. This isolates whether difficulty-based selection adds value beyond increased positive weighting. Retain the zero-weight parent and fresh refit as references.

Failed original checks · dice, mechanism, preference.

Dice changes · overlap-archive +1.108 pp, overlap-linear +1.090 pp, overlap-parent -0.592 pp, overlap-unchanged -0.592 pp

<a id="model-investigations-sites-five-nonlinear-head-eligibility"></a>

## 2026-12-17 · 07:59 UTC | Which training sites mattered? · loss-five-nonlinear-head-layout

Eligibility · [loss-five-nonlinear-head-layout](../threads/loss-five-nonlinear-head-layout.md) · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [foreground-five-nonlinear-head-grids](../threads/foreground-five-nonlinear-head-grids.md) · [Source](../cycles/model-investigations/specificity/five-nonlinear-head/screening.json)

Compare the existing unit-weight skeleton penalty with a unit-weight penalty applied to an equal number of uniformly sampled foreground pixels per drawing, using existing training masks. Predefine mean omission change as the primary mechanistic endpoint and retain Dice, F, P and Q10 as secondary outcomes.

Every Dice and structural condition passed. Test whether the choice of training sites mattered.

Dice changes · overlap-archive +3.191 pp, overlap-linear +3.172 pp, overlap-parent +0.986 pp, overlap-unchanged +0.986 pp

<a id="model-investigations-sites-five-nonlinear-head-plan"></a>

## 2026-12-17 · 07:59 UTC | Compare centerline and uniform foreground supervision

Investigator · [foreground-five-nonlinear-head](../threads/foreground-five-nonlinear-head.md) · [loss-five-nonlinear-head-layout](../threads/loss-five-nonlinear-head-layout.md) · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [Source](../cycles/model-investigations/specificity/five-nonlinear-head/proposal.json)

Does centerline supervision shorten the equal-region mean longest omission more than an equally weighted penalty on the same number of uniformly sampled foreground pixels per drawing, with all other training and evaluation conditions fixed?

Centerline supervision may preferentially recover thin, faint connections. Dice increased by 0.03191 against archive, 0.03172 against linear refit and 0.00986 against both parent and zero-weight controls. Against zero weight, longest omission changed by −148.17 nm with equal region weighting and −158.48 nm with equal field weighting. The previous narrative reported the latter. Improved faint reach and route preference support continuity recovery.

Additional positive supervision anywhere in the foreground may explain the gain. Compare cached, count-matched foreground samples drawn uniformly without replacement per drawing, preserving penalty normalization and the zero-weight baseline. Reject centerline specificity if centerline supervision fails to shorten equal-region mean omissions relative to this control, even if both improve Dice.

One field contributed disproportionately to omission shortening, while three fields worsened. One region lost 0.00719 Dice and its omissions lengthened by 37.85 nm. A matched foreground penalty could outperform centerline supervision if broader coverage improves recovery in these weaker regions.

Biomedical image segmentation centerline skeleton recall loss versus equal count uniformly sampled foreground pixels continuity longest gap ablation matched supervision

Thin structure segmentation auxiliary foreground recall loss uniform positive pixel sampling without replacement matched sample count and loss weight versus skeleton supervision

<a id="model-investigations-sites-five-nonlinear-head-review"></a>

## 2026-12-17 · 07:59 UTC | Compare centerline and uniform foreground supervision · compare

Valency review · [foreground-five-nonlinear-head](../threads/foreground-five-nonlinear-head.md) · [loss-five-nonlinear-head-layout](../threads/loss-five-nonlinear-head-layout.md) · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [Source](../cycles/model-investigations/specificity/five-nonlinear-head/review.json)

The included abstracts directly inform skeleton recall performance but provide only indirect support for the proposed causal comparison. Neither establishes centerline specificity. The original investigator supported the mechanism and requested this control. Mean Dice reached 0.46777, exceeding archive by 0.03191, fresh logistic refit by 0.03172 and both parent and zero-weight tanh by 0.00986. Against zero weight, equal-region mean longest omission fell 148.17 nm, faint reach rose 0.01202 and route preference rose 0.01221. All commissioning criteria are met.

The prior 158.48 nm reduction used equal field weighting. T39 contributed disproportionately, while T11, T44 and T46 worsened. T40 lost 0.00719 Dice and omissions lengthened 37.85 nm. Q10 fell 0.02222 overall. Several abstracts are truncated. The reused fields provide exploratory evidence only, without independent validation. A positive result would establish an advantage over this particular cached foreground sample within this implementation.

The existing binary training drawings supply both thinned counts and painted populations. The registered recipe implements the investigator's proposed location-only intervention exactly. The registered equal-region endpoint resolves the original unspecified averaging convention. The investigator's proposal and observed effects warrant the comparison independently of literature precedent.

Centerline minus matched-foreground mean longest omission will be strictly negative on the overlap grid, averaging paired field differences within regions and then weighting all five regions equally. General positive supervision could instead produce equivalent or better foreground recovery.

Commission the registered five fits. Per training drawing, uniformly sample distinct painted positions without replacement equal to its thinned count, allowing chance centerline overlap. Use registered PCG64 seeds, row-major sorting, caching and digest checks. Hold inputs, features, folds, coordinates, eligible drawings, unit weight, normalization, binary cross-entropy, scaler, initialization, permutations, batches, optimizer, updates, calibration and decision rules fixed. Preserve zero-weight tanh and all reference maps and cutoffs. Seal predictions before scoring. Report nine paired changes, field mean, leave-one-region-out effects, secondary grid and all registered secondary metrics separately.

Reject centerline specificity if the primary equal-region omission difference is zero or positive, even if both penalties improve Dice over zero weight. Secondary outcomes, favorable subsets and the separate Dice ranking cannot override this refutation.

9 works screened. Included IDs · 2404.03010v2, 2508.11374v2.

<a id="model-investigations-sites-five-nonlinear-head-registered"></a>

## 2026-12-17 · 07:59 UTC | Compare centerline and uniform foreground supervision

Controlled comparison · [foreground-five-nonlinear-head](../threads/foreground-five-nonlinear-head.md) · [loss-five-nonlinear-head-layout](../threads/loss-five-nonlinear-head-layout.md) · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [Source](../cycles/model-investigations/specificity/five-nonlinear-head/job.json)

Commission the registered five fits. Per training drawing, uniformly sample distinct painted positions without replacement equal to its thinned count, allowing chance centerline overlap. Use registered PCG64 seeds, row-major sorting, caching and digest checks. Hold inputs, features, folds, coordinates, eligible drawings, unit weight, normalization, binary cross-entropy, scaler, initialization, permutations, batches, optimizer, updates, calibration and decision rules fixed. Preserve zero-weight tanh and all reference maps and cutoffs. Seal predictions before scoring. Report nine paired changes, field mean, leave-one-region-out effects, secondary grid and all registered secondary metrics separately.

Reserve 5 new fits. Use the same trained objective revision (e92bd0b376a2f0d775ed00f9efc4daab63c7d31e880dd3203c45dea1605cf0a2) on distinct, uniformly sampled painted sites. Cache one index set per drawing.

Report centerline minus foreground longest omission in nm. Require a negative equal-region mean on the overlap grid. Report all leave-one-region-out means and the secondary original grid.

<a id="model-investigations-paired-encoder-depth-repeat-result-fusion-encoder-depth"></a>

## 2026-12-17 · 08:00 UTC | Local contrast fusion · offset 0

Measured result · [fusion-encoder-depth](../threads/fusion-encoder-depth.md) · [encoder-depth](../threads/encoder-depth.md) · [Source](../experiments/fusion-encoder-depth/results.json)

40.35% Dice, +0.627 pp versus middle (+1.58% relative). Precision -4.600 pp, recall +3.599 pp. 2 of 4 regions improved. Failed the registered mechanism test. Worse on F, P, Q10, Err.

Required Dice changes · middle +0.627 pp, final +3.073 pp, uniform -0.054 pp, shuffled -0.262 pp, adjacent -1.034 pp

Mechanism checks · native_dice failed, recall_matched failed, regional_recall passed, field_dice passed, route failed

Regional Dice against middle · T01 -1.879 pp, T24 -3.153 pp, T32 +1.932 pp, T40 +5.608 pp

Adjusted to the training recall target · middle +0.271 pp, final +3.249 pp, uniform +0.014 pp, shuffled -0.136 pp, adjacent -1.331 pp

Block 12 specificity failed.

<a id="transfer-result-joint-t28-0"></a>

## 2026-12-17 · 08:02 UTC | Results · Five regions · Which combinations transfer?

Measured result · [five-joint-t28-0](../threads/five-joint-t28-0.md) · [joint-t28-0](../threads/joint-t28-0.md) · [Source](../experiments/five-joint-t28-0/results.json)

Primary result · overlap-examples-head reached 45.58% Dice. +1.995 pp against archive (+4.58% relative). 4 regions improved. -0.210 pp against the strongest required comparison, overlap-head. 6 of 7 combinations supported. Best supported secondary · overlap-course-depth-examples-head at 48.40% Dice, 53.83% precision and 53.06% recall.

overlap-course-depth-examples-head reached 48.40% Dice. +4.813 pp against archive (+11.04% relative). 4 regions improved. +0.157 pp against the strongest required comparison, overlap-depth-examples-head.

overlap-course-depth-head reached 48.09% Dice. +4.500 pp against archive (+10.33% relative). 4 regions improved. +0.430 pp against the strongest required comparison, overlap-depth-head.

overlap-course-examples-head reached 46.34% Dice. +2.759 pp against archive (+6.33% relative). 5 regions improved. +0.228 pp against the strongest required comparison, overlap-course-head.

overlap-course-head reached 46.12% Dice. +2.532 pp against archive (+5.81% relative). 4 regions improved. +0.326 pp against the strongest required comparison, overlap-head.

overlap-depth-examples-head reached 48.24% Dice. +4.655 pp against archive (+10.68% relative). 4 regions improved. +0.585 pp against the strongest required comparison, overlap-depth-head.

overlap-depth-head reached 47.66% Dice. +4.070 pp against archive (+9.34% relative). 4 regions improved. +1.865 pp against the strongest required comparison, overlap-head.

overlap-course-depth-examples-head against archived overlap · T01 Dice +8.332 pp, recall +14.099 pp, longest omission -301.8 nm, T24 Dice +7.036 pp, recall +8.964 pp, longest omission -185.4 nm, T28 Dice +7.535 pp, recall +7.317 pp, longest omission -1057.6 nm, T32 Dice +5.281 pp, recall -4.586 pp, longest omission -460.2 nm, T40 Dice -4.121 pp, recall -14.212 pp, longest omission -94.0 nm.

overlap-course-depth-examples-head · R +9.461 pp, F +7.911 pp, P -1.863 pp, Q10 -0.619 pp. Original-grid gain +6.512 pp. Change in gain after overlap -1.699 pp.

<a id="transfer-report-joint-t28-0"></a>

## 2026-12-17 · 08:03 UTC | Interpret · Five regions · Which combinations transfer?

Five-region interpretation · [five-joint-t28-0](../threads/five-joint-t28-0.md) · [joint-t28-0](../threads/joint-t28-0.md) · [Source](../cycles/model-investigations/transfers/joint-t28-0/report.json)

The registered overlap-examples-head primary is unsupported. Dice reaches 0.4558 versus 0.4359 (+0.0200), but loses 0.0021 to head alone despite beating depth by 0.0029 and examples by 0.0204. Precision rises from 0.4464 to 0.5016 while recall falls from 0.5074 to 0.4915. Precision improves everywhere, recall only at T24. Dice improves in four regions, reversing at T28 (−0.0126). Missed stretches lengthen at T24 (+137 nm) and T32 (+134 nm).

All six secondary combinations are supported. Dice is 0.4612 for course-head, 0.4634 for course-examples-head, 0.4766 for depth-head, 0.4809 for course-depth-head, 0.4824 for depth-examples-head and 0.4840 for the full combination. Examples lose against head alone but add 0.0023 with course, 0.0059 with depth and 0.0031 with both. Course adds only 0.0016 to depth-examples-head. The full model gains 0.0481 over reference, with precision 0.5383 and recall 0.5306. Depth-examples-head has higher precision (0.5400), course-depth-head higher recall (0.5366).

All depth combinations shorten omissions everywhere and reverse the primary’s T28 loss, yet lose Dice at T40 (−0.0696 to −0.0412), where large precision gains accompany recall losses of 0.1421–0.1713. T32 also loses recall despite better Dice. Course-examples-head gains Dice everywhere, although omissions lengthen at T24 and T32. Course-head also lengthens omissions at T40 and loses Dice there.

Faint reach F consistently improves, especially with depth (+0.0622 to +0.0791 versus +0.0144 to +0.0228 without). Route choice P is weakly positive without depth and for depth-head, then reverses in richer depth combinations (−0.0129 to −0.0186). Q10 also reverses with depth plus examples. Every grid interaction is negative. Original gains shrink by 0.0065–0.0084 without depth and 0.0170–0.0192 with depth, remaining positive. Reused fields make these exploratory comparisons.

Does depth improve faint reach and continuity at matched precision across both grid spacings without sacrificing route choice or T40-like recall?

Preregister paired head versus depth-head comparisons on previously unstudied fields, holding training, examples, course and evaluation fixed. Calibrate thresholds separately on development fields.

Reject a spacing-robust depth benefit if F or omission improvements disappear at either spacing, or prespecified route-choice or recall safeguards fail.

<a id="model-investigations-sites-five-nonlinear-head-stopped"></a>

## 2026-12-17 · 12:55 UTC | Compare centerline and uniform foreground supervision

Stopped · [foreground-five-nonlinear-head-grids](../threads/foreground-five-nonlinear-head-grids.md) · [foreground-five-nonlinear-head](../threads/foreground-five-nonlinear-head.md) · [loss-five-nonlinear-head-layout](../threads/loss-five-nonlinear-head-layout.md) · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [Source](../experiments/foreground-five-nonlinear-head-grids/provenance.json)

All fields were sealed. Aggregation lacked paired diagnostics for the original grid.

Missing contrast · original-foreground vs original-archive. No grade or ranking from this attempt.

<a id="model-investigations-paired-encoder-depth-repeat-result-fusion-encoder-depth-repeat"></a>

## 2026-12-17 · 12:56 UTC | Local contrast fusion · offset 10000

Measured result · [fusion-encoder-depth-repeat](../threads/fusion-encoder-depth-repeat.md) · [encoder-depth-repeat](../threads/encoder-depth-repeat.md) · [Source](../experiments/fusion-encoder-depth-repeat/results.json)

39.52% Dice, +0.470 pp versus middle (+1.20% relative). Precision -3.634 pp, recall +3.813 pp. 2 of 4 regions improved. Failed the registered mechanism test. Worse on Err.

Required Dice changes · middle +0.470 pp, final +2.478 pp, uniform +0.017 pp, shuffled -0.156 pp, adjacent -1.396 pp

Mechanism checks · native_dice failed, recall_matched failed, regional_recall passed, field_dice passed, route passed

Regional Dice against middle · T01 -2.759 pp, T24 -4.629 pp, T32 +1.635 pp, T40 +7.634 pp

Adjusted to the training recall target · middle -0.117 pp, final +2.298 pp, uniform +0.106 pp, shuffled -0.048 pp, adjacent -1.591 pp

Block 12 specificity failed.

<a id="model-investigations-paired-encoder-depth-repeat-decision"></a>

## 2026-12-17 · 12:56 UTC | Local contrast fusion · common comparison

Decision · [encoder-depth-repeat](../threads/encoder-depth-repeat.md) · [encoder-depth](../threads/encoder-depth.md) · [fusion-encoder-depth](../threads/fusion-encoder-depth.md) · [fusion-encoder-depth-repeat](../threads/fusion-encoder-depth-repeat.md) · [Source](../cycles/model-investigations/refinements/encoder-depth-repeat/decision.json)

Stop promotion. At least one draw failed to beat every required Dice control.

40.35% Dice, +0.627 pp versus middle (+1.58% relative). Precision -4.600 pp, recall +3.599 pp. 2 of 4 regions improved. Failed the registered mechanism test. Worse on F, P, Q10, Err.

39.52% Dice, +0.470 pp versus middle (+1.20% relative). Precision -3.634 pp, recall +3.813 pp. 2 of 4 regions improved. Failed the registered mechanism test. Worse on Err.

<a id="model-investigations-paired-encoder-depth-repeat-interpretation"></a>

## 2026-12-17 · 12:57 UTC | Local contrast fusion · interpret both draws

Investigator · [encoder-depth-repeat](../threads/encoder-depth-repeat.md) · [encoder-depth](../threads/encoder-depth.md) · [fusion-encoder-depth](../threads/fusion-encoder-depth.md) · [fusion-encoder-depth-repeat](../threads/fusion-encoder-depth-repeat.md) · [Source](../cycles/model-investigations/refinements/encoder-depth-repeat/interpretation.json)

Do not advance. Gated fusion improved Dice over the middle block by 0.63 and 0.47 percentage points and over the final block by 3.07 and 2.48 points. Neither draw established the required mask gain across all controls. Target-region recall and T44 Dice improved over the middle block twice, but route preference declined on the first draw.

Against adjacent-depth fusion, gated fusion lost T44 Dice by 5.10 and 5.76 points. T46 reversed direction across draws, gaining 3.40 points and then losing 1.17 points. Both fields nevertheless improved over the middle block twice. Aggregate rankings conceal these differences.

Spatial contrast selection lacks support. Shuffled gating beat the candidate in Dice on both draws under both cutoff policies. Uniform fusion was nearly tied. Adjacent-depth fusion exceeded candidate Dice by 1.03 and 1.40 points under the original policy and 1.33 and 1.59 points after training-recall matching. The proposed depth specificity also failed. Matching left residual validation-recall differences.

The most consequential measured limitation is the loss of profile fidelity accompanying increased recall. Against the middle block, recall rose 3.60 and 3.81 points while precision fell 4.60 and 3.63 points and profile error increased by 0.439 and 0.536. Faint reach, route preference and review hits changed direction across draws. Conversely, the candidate consistently improved profile error, route preference and review hits over adjacent-depth fusion despite inferior Dice. The evidence supports a structural trade-off. It cannot establish whether additional predictions represent unrelated texture or unmarked anatomy. Reused fields limit generalization.

Would membrane orientation and continuity cues improve profile fidelity at comparable recall? The next experiment should compare geometry-guided weighting with contrast, uniform and shuffled controls, retain adjacent-depth fusion, and measure profile error and field-level reversals alongside Dice. Independent adjudication of additional predictions would distinguish misplaced boundaries from incomplete annotation and determine whether to prioritize spatial selection or annotation coverage.

Transmission electron microscopy membrane segmentation local contrast texture confounding boundary localization error orientation continuity multiscale feature fusion

Electron microscopy membrane segmentation incomplete annotations apparent false positives unlabeled anatomical structures expert adjudication precision recall bias

<a id="model-investigations-paired-encoder-depth-repeat-followup"></a>

## 2026-12-17 · 12:57 UTC | Local contrast fusion · propose

Literature review · [encoder-depth-repeat](../threads/encoder-depth-repeat.md) · [encoder-depth](../threads/encoder-depth.md) · [fusion-encoder-depth](../threads/fusion-encoder-depth.md) · [fusion-encoder-depth-repeat](../threads/fusion-encoder-depth-repeat.md) · [Source](../cycles/model-investigations/refinements/encoder-depth-repeat/followup/review.json)

Test whether directional continuity improves localization along drawn membrane profiles at fixed marked-region recall. TEM continuity enhancement and directional context motivate this mechanism (19169423, 22003676). Perceptual and connectivity studies motivate separate structural evaluation (37505461, 30483069). None establishes efficacy in lung TEM.

The strongest counterevidence is that shuffled gating consistently beat contrast gating, uniform fusion nearly tied it, and adjacent-depth fusion won Dice while losing profile fidelity. T44 consistently favored adjacent depth on Dice and T46 reversed. Increased recall also accompanied worse profile error against the middle block. Geometry could reinforce coherent unrelated texture or bridge genuine gaps. Neural EM results cannot establish lung-specific scales, acceptable displacement or effect sizes. Incomplete drawings cannot distinguish unmarked anatomy from false positives.

Freeze the middle-block predictor and apply a directional continuity filter to its score map. Estimate local tangent orientation from the clean image using a structure tensor. Average neighboring scores along the tangent, weighted by orientation agreement, with no smoothing where orientation is unreliable. Fix scale and strength using training fields only. This tests directional propagation independently of depth fusion.

Existing clean images and incomplete drawings support this restricted localization test if corresponding frozen score maps can be recovered, drawn profiles can be scored consistently and recall curves overlap. Lock the recall target before evaluation. Otherwise defer pending those inputs. Independent blinded adjudication of sampled additional predictions and fresh fields are required before claiming anatomical precision or generalization.

Compare identical processing with perpendicular tangents, spatially shuffled orientations preserving confidence, isotropic averaging and contrast-only weighting. Match neighborhood extent and total weight. Retain frozen middle-block and adjacent-depth references. Compare threshold curves at a common prespecified recall within shared support using interpolation. Report Dice, profile error and paired field differences separately, including T44 and T46.

Correctly aligned propagation will lower existing profile error on drawn profiles at equal marked-region recall across both draws, without sacrificing Dice against the frozen middle block.

Reject if on either draw the aligned filter fails to achieve strictly lower mean field-level profile error than every control and both references at the common recall, or if its Dice falls below the middle block. Reject a claim of consistent field benefit if either T44 or T46 shows higher profile error than the middle block on either draw.

<a id="model-investigations-spatial-encoder-depth-repeat-screen"></a>

## 2026-12-17 · 12:57 UTC | Common comparison · fusion

Eligibility · [fusion-encoder-depth](../threads/fusion-encoder-depth.md) · [fusion-encoder-depth-repeat](../threads/fusion-encoder-depth-repeat.md) · [Source](../cycles/model-investigations/spatial/encoder-depth-repeat/screening.json)

No five-region training. At least one required paired contrast was nonpositive.

fusion-encoder-depth · middle +0.627 pp, final +3.073 pp, uniform -0.054 pp, shuffled -0.262 pp, adjacent -1.034 pp

fusion-encoder-depth-repeat · middle +0.470 pp, final +2.478 pp, uniform +0.017 pp, shuffled -0.156 pp, adjacent -1.396 pp

<a id="model-investigations-sites-five-nonlinear-head-revised"></a>

## 2026-12-17 · 13:02 UTC | Compare centerline and uniform foreground supervision · both grids

Measurement revision · [foreground-five-nonlinear-head-grids](../threads/foreground-five-nonlinear-head-grids.md) · [foreground-five-nonlinear-head](../threads/foreground-five-nonlinear-head.md) · [loss-five-nonlinear-head-layout](../threads/loss-five-nonlinear-head-layout.md) · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [Source](../cycles/model-investigations/specificity/five-nonlinear-head/measurement.json)

Retain 64 committed jobs from foreground-five-nonlinear-head. No additional fits.

Compare each grid with its own controls and keep overlap primary.

<a id="model-investigations-paired-nonlinear-head-repeat-result-contour-nonlinear-head"></a>

## 2026-12-17 · 13:03 UTC | Boundary calibration · offset 0

Measured result · [contour-nonlinear-head](../threads/contour-nonlinear-head.md) · [nonlinear-head](../threads/nonlinear-head.md) · [Source](../experiments/contour-nonlinear-head/results.json)

40.48% Dice, -0.001 pp versus original-tanh (-0.00% relative). Precision +0.012 pp, recall -0.006 pp. 0 of 4 regions improved. Failed the registered mechanism test. Worse on F, P, Q10, Err.

Required Dice changes · original-tanh -0.001 pp, global-tanh -0.001 pp, shuffled-tanh -0.001 pp, contour-identity +0.475 pp

Mechanism checks · global_dice failed, regional_dice failed, recall_deficit failed, activation passed, localization failed

Regional Dice against original-tanh · T01 +0.000 pp, T24 -0.002 pp, T32 +0.000 pp, T40 -0.002 pp

Recall shortfall in T40 against the corresponding identity head · +7.150 pp before and +7.169 pp after local calibration.

<a id="model-investigations-paired-nonlinear-head-repeat-result-contour-nonlinear-head-repeat"></a>

## 2026-12-17 · 13:05 UTC | Boundary calibration · offset 10000

Measured result · [contour-nonlinear-head-repeat](../threads/contour-nonlinear-head-repeat.md) · [nonlinear-head-repeat](../threads/nonlinear-head-repeat.md) · [Source](../experiments/contour-nonlinear-head-repeat/results.json)

39.36% Dice, -0.005 pp versus original-tanh (-0.01% relative). Precision +0.011 pp, recall -0.010 pp. 0 of 4 regions improved. Failed the registered mechanism test. Worse on F, P, Q10, Err.

Required Dice changes · original-tanh -0.005 pp, global-tanh -0.005 pp, shuffled-tanh -0.008 pp, contour-identity +0.974 pp

Mechanism checks · global_dice failed, regional_dice failed, recall_deficit failed, activation passed, localization failed

Regional Dice against original-tanh · T01 +0.000 pp, T24 -0.008 pp, T32 +0.000 pp, T40 -0.011 pp

Recall shortfall in T40 against the corresponding identity head · +4.544 pp before and +4.568 pp after local calibration.

<a id="model-investigations-paired-nonlinear-head-repeat-decision"></a>

## 2026-12-17 · 13:05 UTC | Boundary calibration · common comparison

Decision · [nonlinear-head-repeat](../threads/nonlinear-head-repeat.md) · [nonlinear-head](../threads/nonlinear-head.md) · [contour-nonlinear-head](../threads/contour-nonlinear-head.md) · [contour-nonlinear-head-repeat](../threads/contour-nonlinear-head-repeat.md) · [Source](../cycles/model-investigations/refinements/nonlinear-head-repeat/decision.json)

Stop promotion. At least one draw failed to beat every required Dice control.

40.48% Dice, -0.001 pp versus original-tanh (-0.00% relative). Precision +0.012 pp, recall -0.006 pp. 0 of 4 regions improved. Failed the registered mechanism test. Worse on F, P, Q10, Err.

39.36% Dice, -0.005 pp versus original-tanh (-0.01% relative). Precision +0.011 pp, recall -0.010 pp. 0 of 4 regions improved. Failed the registered mechanism test. Worse on F, P, Q10, Err.

<a id="model-investigations-paired-nonlinear-head-repeat-interpretation"></a>

## 2026-12-17 · 13:06 UTC | Boundary calibration · interpret both draws

Investigator · [nonlinear-head-repeat](../threads/nonlinear-head-repeat.md) · [nonlinear-head](../threads/nonlinear-head.md) · [contour-nonlinear-head](../threads/contour-nonlinear-head.md) · [contour-nonlinear-head-repeat](../threads/contour-nonlinear-head-repeat.md) · [Source](../cycles/model-investigations/refinements/nonlinear-head-repeat/interpretation.json)

Neither experiment advances. Against original identity, contour tanh improved mean Dice by +0.004871 and +0.009743, with higher precision and lower recall on both draws. Neither experiment achieved the required mask gain across controls. The two draws reuse the same fields and establish training sensitivity only.

T46 reversed the aggregate Dice gain on both draws (−0.040599 and −0.038183 versus original identity), despite higher precision. T44 also reversed it (−0.036742 and −0.019063). T46 had the larger recurring Dice loss. On the repeat, faint reach improved against original identity (+0.003862) while profile error increased (+0.634452) and review hits declined (−0.125), showing that better faint reach alone need not improve structural recovery.

The nonlinear head retained a mean Dice advantage over contour identity on both draws. Contour localization failed its tests. Against global tanh, mean Dice changed by −0.000008 and −0.000049, and T40 Dice by −0.000017 and −0.000114. The T40 recall deficits widened from 0.071497 to 0.071691 and from 0.045437 to 0.045680. Shuffled tanh also beat contour tanh on mean Dice twice. The observed gain is consistent with a precision–recall tradeoff. Anatomical localization remains unsupported.

The most consequential measured limitation is structural deterioration despite nearly unchanged mask overlap. Against global tanh, profile error increased by +0.173852 and +0.242210, while review hits fell by −0.093750 and −0.062500. Faint reach and route preference also declined on both draws. Sparse drawings leave the anatomical cause unresolved.

Would explicitly preserving weak structural continuity improve profile fidelity and review yield at matched recall? The next experiment should compare continuity-aware recovery with global calibration and shuffled spatial controls, using independently adjudicated faint structures and prespecified structural outcomes. Recovery under matched conditions would support a continuity mechanism. Disappearance of the deficit under fuller annotation would favor coverage bias.

Transmission electron microscopy segmentation of low-contrast membranes structural continuity preservation boundary profile accuracy and faint structure recovery

Sparse positive annotation bias in electron microscopy segmentation precision recall calibration and evaluation against exhaustive expert annotations

<a id="model-investigations-sites-five-nonlinear-head-outcome"></a>

## 2026-12-17 · 13:06 UTC | Compare centerline and uniform foreground supervision · both grids

Measured result · [foreground-five-nonlinear-head-grids](../threads/foreground-five-nonlinear-head-grids.md) · [foreground-five-nonlinear-head](../threads/foreground-five-nonlinear-head.md) · [loss-five-nonlinear-head-layout](../threads/loss-five-nonlinear-head-layout.md) · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [Source](../experiments/foreground-five-nonlinear-head-grids/results.json)

46.05% Dice across all five studied regions. +2.464 pp against archived overlap (+5.65% relative). Precision +5.117 pp, recall +0.688 pp. Dice increased in 4 of five regions. Centerline omissions were shorter against matched foreground supervision (-80.99 nm, equal regions).

Foreground Dice changes · overlap-archive +2.464 pp, overlap-linear +2.445 pp, overlap-unchanged +0.258 pp, overlap-centerline -0.727 pp

Centerline minus foreground longest omission · equal fields -90.91 nm, equal regions -80.99 nm, original grid -68.14 nm.

Individual fields · T05 -195.29 nm, T11 -19.32 nm, T17 -262.97 nm, T26 -22.98 nm, T28 -127.85 nm, T38 -24.48 nm, T39 -193.17 nm, T44 +20.30 nm, T46 +7.54 nm

Leave each region out · without T01 -61.43 nm, without T24 -95.49 nm, without T28 -69.27 nm, without T32 -74.03 nm, without T40 -104.71 nm

<a id="model-investigations-paired-nonlinear-head-repeat-followup"></a>

## 2026-12-17 · 13:06 UTC | Boundary calibration · defer

Literature review · [nonlinear-head-repeat](../threads/nonlinear-head-repeat.md) · [nonlinear-head](../threads/nonlinear-head.md) · [contour-nonlinear-head](../threads/contour-nonlinear-head.md) · [contour-nonlinear-head-repeat](../threads/contour-nonlinear-head-repeat.md) · [Source](../cycles/model-investigations/refinements/nonlinear-head-repeat/followup/review.json)

The next hypothesis is that local directional agreement across weak membrane gaps improves structural recovery at matched recall. Orientation correlation offers a distinct mechanism. The strongest local counterevidence is T46, where Dice fell by 0.040599 and 0.038183 despite higher precision. On repeat, faint reach improved while profile error rose 0.634452 and review hits fell 0.125. Recovering more faint pixels can therefore coincide with worse structure. Shuffled tanh also repeatedly beat contour tanh, undermining the previous localization claim.

The abstracts establish plausible methods and evaluation concerns without demonstrating benefit in lung TEM. Neural membranes, fixation differences, tomographic context and correction costs limit transfer. No external effect size is adopted. Incomplete drawings cannot distinguish genuine missed continuations from correct gaps or unmarked structures. Repeated training on the same fields supplies no independent replication.

Freeze the existing global model. Rescore short candidate gaps using agreement between endpoint tangents and intervening image orientations. Penalize incompatible directions. This changes connectivity evidence without retraining the nonlinear head.

Clean images support computing directional evidence and a technical pilot. Defer the efficacy test until blinded independent experts exhaustively adjudicate presampled regions containing faint continuations, genuine separations and unmarked profiles. Reserve independent calibration and test fields, lock gap lengths and scoring rules before evaluation, and retain T46 and T44 as exploratory stress cases. Rescore the frozen baseline against both drawing sets to assess coverage bias.

Compare frozen global calibration, orientation-blind gap rescoring and within-field shuffled orientations preserving candidate locations and orientation distributions. Use identical candidate generation, review budgets and held-out fields. Select thresholds on separate adjudicated calibration fields.

At matched recall, directional rescoring will reduce mean profile error and increase review-hit rate against every control without increasing false joins.

Require absolute recall differences of at most 0.005 against each control on the adjudicated test set. At matched recall, reject if any comparison gives mean profile-error difference ≥0, review-hit-rate difference ≤0, or false-join-rate difference >0. If recall matching fails, declare the test inconclusive. Define false-join rate as erroneous bridges divided by all adjudicated true gaps between distinct structures.

<a id="model-investigations-spatial-nonlinear-head-repeat-screen"></a>

## 2026-12-17 · 13:06 UTC | Common comparison · contour

Eligibility · [contour-nonlinear-head](../threads/contour-nonlinear-head.md) · [contour-nonlinear-head-repeat](../threads/contour-nonlinear-head-repeat.md) · [Source](../cycles/model-investigations/spatial/nonlinear-head-repeat/screening.json)

No five-region training. At least one required paired contrast was nonpositive.

contour-nonlinear-head · original-tanh -0.001 pp, global-tanh -0.001 pp, shuffled-tanh -0.001 pp, contour-identity +0.475 pp

contour-nonlinear-head-repeat · original-tanh -0.005 pp, global-tanh -0.005 pp, shuffled-tanh -0.008 pp, contour-identity +0.974 pp

<a id="model-investigations-sites-five-nonlinear-head-interpretation"></a>

## 2026-12-17 · 13:07 UTC | Compare centerline and uniform foreground supervision · both grids · propose

Investigator · [foreground-five-nonlinear-head-grids](../threads/foreground-five-nonlinear-head-grids.md) · [foreground-five-nonlinear-head](../threads/foreground-five-nonlinear-head.md) · [loss-five-nonlinear-head-layout](../threads/loss-five-nonlinear-head-layout.md) · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [Source](../cycles/model-investigations/specificity/five-nonlinear-head/report.json)

The primary mechanism passes its registered directional criterion. The equal-region overlap mean for longest omission is −80.986 nm (centerline minus foreground), favoring centerline. Separately, foreground Dice is 0.46049, precision 0.49759 and recall 0.51428. Foreground loses Dice to centerline in all five regions, averaging −0.007272 (−1.55% relative). The foreground claim is unsupported.

Centerline sampling is consistent with reducing long omissions. On the overlap grid, seven of nine fields and four of five regions favor centerline. Equal-field weighting gives −90.913 nm, exaggerating the benefit relative to equal-region weighting because regions contribute unequal field counts and T01 contributes three strongly favorable fields on average. Every leave-one-region-out mean remains negative, ranging from −104.713 to −61.435 nm. The original grid also favors centerline, with equal-region −68.140 nm, equal-field −66.084 nm and leave-one-region-out means from −78.232 to −60.751 nm.

Overlap fields T44 (+20.302 nm) and T46 (+7.535 nm) are adverse, making T40 adverse (+13.919 nm). On the original grid only T44 is adverse (+2.368 nm), and T40 favors centerline (−27.774 nm). Overlap strengthens the overall omission advantage by 12.846 nm but reverses T40 and substantially redistributes field effects. The Dice disadvantage also increases from −0.005559 on the original grid to −0.007272 on overlap.

Against centerline, foreground overlap precision and recall change by −0.008274 and −0.008619. F and P decline by 0.011701 and 0.023979, Err worsens by 0.799884, while Q10 improves by 0.041905. Foreground gains Dice against archive, linear and unchanged by 0.024638, 0.024450 and 0.002584 respectively, but Err worsens against all three. One training draw with partially shared samples cannot establish repeatability, isolate sampling effects from training randomness, or establish generalization. The grids and leave-one-out analyses reuse observations.

Repeat the paired centerline versus foreground comparison across independently randomized training draws and matched initialization seeds. Prespecify equal-region overlap longest omission as primary, with five-region Dice, original-grid interaction, T40 and all registered secondary metrics retained.

Match per-field sample budgets, eligible populations, model, optimization, evaluation fields and grid settings. Record shared samples and analyze paired differences by draw and region.

Reject the directional mechanism if the replicated equal-region overlap mean is nonnegative. Require a draw-level uncertainty interval entirely below zero before claiming reproducibility. Assess the Dice advantage separately and flag persistent T40 harm.

<a id="model-investigations-interaction-centerline-joint-t28-0-screen"></a>

## 2026-12-17 · 13:10 UTC | Can centerline supervision improve the joint classifier?

Eligibility · [centerline-joint-t28-0](../threads/centerline-joint-t28-0.md) · [five-joint-t28-0](../threads/five-joint-t28-0.md) · [loss-five-nonlinear-head-layout](../threads/loss-five-nonlinear-head-layout.md) · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [Source](../cycles/model-investigations/objective-matrix/centerline-joint-t28-0/screening.json)

The training objective and matched joint parents passed their independent requirements.

Objective alone · overlap-archive +3.191 pp, overlap-linear +3.172 pp, overlap-parent +0.986 pp, overlap-unchanged +0.986 pp

Compare the existing unit-weight skeleton penalty with a unit-weight penalty applied to an equal number of uniformly sampled foreground pixels per drawing, using existing training masks. Predefine mean omission change as the primary mechanistic endpoint and retain Dice, F, P and Q10 as secondary outcomes.

Does depth improve faint reach and continuity at matched precision across both grid spacings without sacrificing route choice or T40-like recall?

<a id="model-investigations-interaction-centerline-joint-t28-0-plan"></a>

## 2026-12-17 · 13:11 UTC | Can centerline supervision improve the joint classifier?

Investigator · [centerline-joint-t28-0](../threads/centerline-joint-t28-0.md) · [five-joint-t28-0](../threads/five-joint-t28-0.md) · [loss-five-nonlinear-head-layout](../threads/loss-five-nonlinear-head-layout.md) · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [Source](../cycles/model-investigations/objective-matrix/centerline-joint-t28-0/proposal.json)

Does centerline supervision complement depth, course and additional examples by recovering faint structures, or do general foreground supervision and changes in the precision–recall balance explain the gains?

The objective investigator found that skeleton recall added 0.00986 Dice and 0.02055 recall over the matched zero-weight head, shortened mean omissions by 158.48 nm and improved faint reach and route preference. The interaction investigator found six supported combinations. Dice for course, course plus examples, depth, course plus depth, depth plus examples and all three was respectively 0.46117, 0.46345, 0.47656, 0.48086, 0.48241 and 0.48398. Examples alone scored 0.45581 and failed against the head by 0.00210.

The registered centerline primary is the full combination. Its matched parent scores 0.48398, so an additive objective effect predicts 0.49384 Dice. For every supported combination, subtract its matched parent Dice and then subtract 0.00986. Positive differences indicate complementarity, negative differences indicate attenuation. Repeat for omissions and faint reach. The supplied results lack the combined objective scores, so the interaction remains unmeasured. Both studies reuse nine drawings.

General foreground weighting could recover faint pixels without improving anatomical route selection. The strongest contrary result is that the full parent improves faint reach by 0.07911 while route preference falls 0.01863. Compare skeleton supervision with count-matched uniform foreground supervision across all six combinations, holding training and calibration fixed. Similar omission gains would weaken centerline specificity.

T40 is highest risk. Every depth combination shortens omissions there but loses 0.04121–0.06957 Dice and 0.14212–0.17130 recall despite substantial precision gains. Skeleton supervision alone also loses 0.00719 Dice and 0.01297 recall there. Shorter gaps can coexist with substantial undersegmentation.

Does skeleton recall supervision interact with network depth to improve continuity and faint structure recovery in electron microscopy segmentation?

Can foreground reweighting and precision recall tradeoffs explain apparent continuity improvements in thin structure segmentation without improving anatomical path selection?

<a id="model-investigations-interaction-centerline-joint-t28-0-review"></a>

## 2026-12-17 · 13:11 UTC | Can centerline supervision improve the joint classifier? · compare

Valency review · [centerline-joint-t28-0](../threads/centerline-joint-t28-0.md) · [five-joint-t28-0](../threads/five-joint-t28-0.md) · [loss-five-nonlinear-head-layout](../threads/loss-five-nonlinear-head-layout.md) · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [Source](../cycles/model-investigations/objective-matrix/centerline-joint-t28-0/review.json)

Skeleton supervision has meaningful external support for connectivity preservation. Alternative route supervision and threshold-dependent recovery demonstrate why shorter omissions alone cannot establish anatomical specificity. Locally, skeleton recall gained 0.00986 Dice and 0.02055 recall while shortening mean omissions by 158.48 nm. Six untreated combinations qualified. The full parent improved faint reach by 0.07911 despite losing 0.01863 route preference. The crossed interaction remains unmeasured.

No included abstract establishes this factorial interaction in lung EM. Optical neurons, coronary vessels and other tubular benchmarks differ in anatomy, imaging, topology and annotation. Their effect sizes cannot be transferred directly. Reusing nine drawings permits exploratory within-study comparison only. Independent precision-matched transfer requires new tissue.

The registered crossing directly measures the incremental centerline effect against each matched parent and the objective-alone effect on the same nine fields. Missing crossed scores are experimental outputs to generate, not missing input observations. Retain all 35 fits, six admitted combinations, the examples-only crossing as control-only, and the registered full primary. Preserve all signed implementation and eligibility requirements.

Predict positive complementarity for the full primary. Dice should exceed the additive reference of 0.49384, mean omission shortening should exceed 158.48 nm relative to its parent, and faint-reach improvement should exceed the objective-alone improvement, with improved route preference. Report signed interactions for every admitted combination.

Use every registered control with matched training and training-only calibration. Compare count-matched uniform foreground supervision across the six combinations under its separately qualified protocol for specificity. Inspect regional precision, recall and morphology, especially T40, where shorter omissions have coincided with substantial recall losses.

Reject positive Dice interaction if the full primary's matched-parent increment is at most 0.00986 using unrounded values. Reject the predicted structural complementarity if omission shortening and faint-reach gains fail to exceed their objective-alone effects. Comparable uniform-foreground recovery without a centerline route advantage undermines specificity. Keep Dice promotion separate, requiring strictly positive equal-region overlap Dice differences against every registered control. Preserve a failed primary regardless of secondary results.

11 works screened. Included IDs · 2101.08910v1, 2404.03010v2, 2610.22210v1, 2611.38115v1, 2609.31740v1.

<a id="model-investigations-interaction-centerline-joint-t28-0-registered"></a>

## 2026-12-17 · 13:11 UTC | Can centerline supervision improve the joint classifier?

Controlled comparison · [centerline-joint-t28-0](../threads/centerline-joint-t28-0.md) · [five-joint-t28-0](../threads/five-joint-t28-0.md) · [loss-five-nonlinear-head-layout](../threads/loss-five-nonlinear-head-layout.md) · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [Source](../cycles/model-investigations/objective-matrix/centerline-joint-t28-0/job.json)

Predict positive complementarity for the full primary. Dice should exceed the additive reference of 0.49384, mean omission shortening should exceed 158.48 nm relative to its parent, and faint-reach improvement should exceed the objective-alone improvement, with improved route preference. Report signed interactions for every admitted combination.

Use every registered control with matched training and training-only calibration. Compare count-matched uniform foreground supervision across the six combinations under its separately qualified protocol for specificity. Inspect regional precision, recall and morphology, especially T40, where shorter omissions have coincided with substantial recall losses.

Objective alone · longest omission -158.48 nm across fields, -148.17 nm across regions. Each support type must qualify separately.

Primary · centerline-course-depth-examples-head. 6 comparisons, 7 distinct new models, 35 fits across five regions. Use the original grid as a secondary measurement.

<a id="model-investigations-interaction-foreground-joint-t28-0-screen"></a>

## 2026-12-17 · 13:11 UTC | Can foreground supervision improve the joint classifier?

Eligibility · [foreground-joint-t28-0](../threads/foreground-joint-t28-0.md) · [five-joint-t28-0](../threads/five-joint-t28-0.md) · [foreground-five-nonlinear-head-grids](../threads/foreground-five-nonlinear-head-grids.md) · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [Source](../cycles/model-investigations/objective-matrix/foreground-joint-t28-0/screening.json)

The objective did not pass its original comparisons and review.

Objective alone · overlap-archive +2.464 pp, overlap-linear +2.445 pp, overlap-unchanged +0.258 pp, overlap-centerline -0.727 pp

Repeat the paired centerline versus foreground comparison across independently randomized training draws and matched initialization seeds. Prespecify equal-region overlap longest omission as primary, with five-region Dice, original-grid interaction, T40 and all registered secondary metrics retained.

Does depth improve faint reach and continuity at matched precision across both grid spacings without sacrificing route choice or T40-like recall?

<a id="model-investigations-adjacent-encoder-depth-repeat-screen"></a>

## 2026-12-17 · 13:16 UTC | Does spatial weighting improve block 6 and 9 fusion?

Eligibility · [controls-fusion-encoder-depth](../threads/controls-fusion-encoder-depth.md) · [controls-fusion-encoder-depth-repeat](../threads/controls-fusion-encoder-depth-repeat.md) · [fusion-encoder-depth](../threads/fusion-encoder-depth.md) · [fusion-encoder-depth-repeat](../threads/fusion-encoder-depth-repeat.md) · [encoder-depth](../threads/encoder-depth.md) · [encoder-depth-repeat](../threads/encoder-depth-repeat.md) · [Source](../cycles/model-investigations/fusion-controls/encoder-depth-repeat/screening.json)

Gated 6 + 9 beat gated 6 + 12 and both single blocks twice. The gains over block 6 persisted at matched training recall. The paired uniform and shuffled controls are missing.

Offset 0 · against block 6, Dice +1.662 pp (+4.18% relative). Matched training recall +1.602 pp. T01 +2.027 pp, T24 -1.568 pp, T32 -0.270 pp, T40 +6.458 pp.

Offset 10000 · against block 6, Dice +1.867 pp (+4.78% relative). Matched training recall +1.475 pp. T01 +2.813 pp, T24 -3.954 pp, T32 -2.495 pp, T40 +11.103 pp.

<a id="model-investigations-adjacent-encoder-depth-repeat-plan"></a>

## 2026-12-17 · 13:16 UTC | Does spatial weighting improve block 6 and 9 fusion?

Investigator · [controls-fusion-encoder-depth](../threads/controls-fusion-encoder-depth.md) · [controls-fusion-encoder-depth-repeat](../threads/controls-fusion-encoder-depth-repeat.md) · [fusion-encoder-depth](../threads/fusion-encoder-depth.md) · [fusion-encoder-depth-repeat](../threads/fusion-encoder-depth-repeat.md) · [encoder-depth](../threads/encoder-depth.md) · [encoder-depth-repeat](../threads/encoder-depth-repeat.md) · [Source](../cycles/model-investigations/fusion-controls/encoder-depth-repeat/proposal.json)

With blocks 6 and 9 fixed, does spatially aligned gating outperform uniform averaging and spatially shuffled gating on both draws while preserving membrane profile fidelity?

Gated 6 + 9 improved Dice over gated 6 + 12 by 0.0103 and 0.0140, and over block 6 by 0.0166 and 0.0187. Training-recall matching preserved both advantages, although validation recall remained higher. These comparisons support the adjacent representation pair but cannot isolate spatial selection.

Simple averaging could combine complementary intermediate features without requiring spatial alignment. The prior gate lost to shuffled weighting and nearly tied uniform fusion. Those controls used a different depth pair, so repeat them with 6 + 9 under identical training and cutoff policies. A reproducible advantage over both controls would support spatial selection.

T44 gained 0.0510 and 0.0576 Dice over the prior gate, but T46 reversed from −0.0340 to +0.0117. T39 also reversed against block 6. T32 consistently lost Dice against the prior gate despite higher recall. The prior gate retained better profile error, route preference and review hits. Require field-level structural assessment alongside Dice and inspect validation precision–recall curves. Reused fields limit generalization.

Electron microscopy membrane segmentation spatially adaptive weighting of intermediate encoder representations feature fusion spatial attention ablation shuffled weights

Biomedical image segmentation uniform averaging of intermediate encoder features complementary representations multilevel fusion equal weight baseline

<a id="model-investigations-adjacent-encoder-depth-repeat-review"></a>

## 2026-12-17 · 13:17 UTC | Does spatial weighting improve block 6 and 9 fusion? · compare

Valency review · [controls-fusion-encoder-depth](../threads/controls-fusion-encoder-depth.md) · [controls-fusion-encoder-depth-repeat](../threads/controls-fusion-encoder-depth-repeat.md) · [fusion-encoder-depth](../threads/fusion-encoder-depth.md) · [fusion-encoder-depth-repeat](../threads/fusion-encoder-depth-repeat.md) · [encoder-depth](../threads/encoder-depth.md) · [encoder-depth-repeat](../threads/encoder-depth-repeat.md) · [Source](../cycles/model-investigations/fusion-controls/encoder-depth-repeat/review.json)

The included abstracts provide indirect methodological support. None establishes an aligned-gating advantage in lung TEM. The observed Dice gains justify testing whether complementary representations alone explain the improvement.

At T32, gated 6 + 9 loses 0.0220 and 0.0413 Dice against gated 6 + 12 despite increased recall. T46 reverses direction between draws. The prior gate also retained structural advantages. Training-recall matching leaves validation recall differences. Reused images and uncertain unmarked anatomy limit generalization.

Both draws show positive native gains over gated 6 + 12, block 6 and block 9, with positive matched gains over block 6. The frozen protocol specifies reusable inputs and directly isolates spatial assignment at fixed depths. The new control outcomes remain unknown. Source verification and paired reservation must precede dispatch. Directional continuity supplies no authorization.

Aligned 6 + 9 will strictly outperform both fusion controls on native Dice and uniform averaging at matched training recall on both draws, while preserving membrane profile fidelity.

Keep the frozen original-grid features, native channels, 384 aligned features, linear head, coordinates, four folds and two draws. Exclude T28. Compare equal averaging and registered within-field seeded permutation of the original gate, preserving its weight distribution. Reuse existing fits and predictions. Fit only the sixteen control models. Use training-only cutoffs and the original block 6 recall target. Seal held-out predictions before scoring. Average fields within regions and weight regions equally. Inspect field-level profile error, route preference, review hits, faint reach, seams, interiors and validation precision–recall curves.

Either draw ties or loses native Dice against either single block, uniform fusion or shuffled fusion, failing mask eligibility. A nonpositive matched Dice gain against uniform on either draw independently fails the mechanism check. Worse membrane profiles undermine the fidelity prediction even if Dice passes. Structural measurements have no additional frozen numerical eligibility threshold. Passing both checks permits only five-region consideration.

12 works screened. Included IDs · 39365717, 2305.02569v1, 2509.20280v2, 41880259.

<a id="model-investigations-adjacent-encoder-depth-repeat-registered"></a>

## 2026-12-17 · 13:17 UTC | Does spatial weighting improve block 6 and 9 fusion?

Controlled comparison · [controls-fusion-encoder-depth](../threads/controls-fusion-encoder-depth.md) · [controls-fusion-encoder-depth-repeat](../threads/controls-fusion-encoder-depth-repeat.md) · [fusion-encoder-depth](../threads/fusion-encoder-depth.md) · [fusion-encoder-depth-repeat](../threads/fusion-encoder-depth-repeat.md) · [encoder-depth](../threads/encoder-depth.md) · [encoder-depth-repeat](../threads/encoder-depth-repeat.md) · [Source](../cycles/model-investigations/fusion-controls/encoder-depth-repeat/jobs.json)

Aligned 6 + 9 will strictly outperform both fusion controls on native Dice and uniform averaging at matched training recall on both draws, while preserving membrane profile fidelity.

Keep the frozen original-grid features, native channels, 384 aligned features, linear head, coordinates, four folds and two draws. Exclude T28. Compare equal averaging and registered within-field seeded permutation of the original gate, preserving its weight distribution. Reuse existing fits and predictions. Fit only the sixteen control models. Use training-only cutoffs and the original block 6 recall target. Seal held-out predictions before scoring. Average fields within regions and weight regions equally. Inspect field-level profile error, route preference, review hits, faint reach, seams, interiors and validation precision–recall curves.

Reserve 16 fits across two draws. Keep the gated and single-block predictions fixed. Fit uniform and shuffled weighting.

<a id="model-investigations-measured-cofi-lung"></a>

## 2026-12-17 · 13:19 UTC | CoFi · separate the coarse, filtering and decoder effects

Measured result · [cofi-lung](../threads/cofi-lung.md) · [cofi](../threads/cofi.md) · [cofi-coarse](../threads/cofi-coarse.md) · [cofi-prompts](../threads/cofi-prompts.md) · [cofi-decoder](../threads/cofi-decoder.md) · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [Source](../experiments/cofi-lung/results.json)

7.09% Dice across all five studied regions. -36.498 pp against archived overlap (-83.74% relative). Precision -39.245 pp, recall -34.472 pp. Dice increased in 0 of five regions. Average longest missed stretch changed by -64.6 nm against the published prompts. The registered protection hypothesis failed.

The raw coarse mask reached 11.17% Dice.

Unpruned points reached 15.10% Dice, source points 7.29% and protected points 7.09%.

T05 · 6060 of 6134 centerline sites were missing before pruning. Area removed 1, extent removed 73. 0 rejected negatives hit the drawing. The longest miss changed by +0.0 nm after protection.

T11 · 4168 of 4719 centerline sites were missing before pruning. Area removed 0, extent removed 264. 0 rejected negatives hit the drawing. The longest miss changed by +0.0 nm after protection.

T17 · 3009 of 3132 centerline sites were missing before pruning. Area removed 0, extent removed 59. 0 rejected negatives hit the drawing. The longest miss changed by +0.0 nm after protection.

T26 · 4179 of 4963 centerline sites were missing before pruning. Area removed 0, extent removed 371. 0 rejected negatives hit the drawing. The longest miss changed by +58.1 nm after protection.

T28 · 4878 of 5346 centerline sites were missing before pruning. Area removed 0, extent removed 468. 0 rejected negatives hit the drawing. The longest miss changed by +0.0 nm after protection.

T38 · 1900 of 2709 centerline sites were missing before pruning. Area removed 0, extent removed 730. 0 rejected negatives hit the drawing. The longest miss changed by -766.3 nm after protection.

T39 · 3752 of 4102 centerline sites were missing before pruning. Area removed 59, extent removed 291. 0 rejected negatives hit the drawing. The longest miss changed by +0.0 nm after protection.

T44 · 5172 of 5721 centerline sites were missing before pruning. Area removed 0, extent removed 452. 0 rejected negatives hit the drawing. The longest miss changed by +4.0 nm after protection.

T46 · 2967 of 3084 centerline sites were missing before pruning. Area removed 7, extent removed 110. 0 rejected negatives hit the drawing. The longest miss changed by +0.0 nm after protection.

<a id="model-investigations-interpreted-cofi-lung"></a>

## 2026-12-17 · 13:20 UTC | CoFi · examine recognition

Investigator · [cofi-lung](../threads/cofi-lung.md) · [cofi](../threads/cofi.md) · [cofi-coarse](../threads/cofi-coarse.md) · [cofi-prompts](../threads/cofi-prompts.md) · [cofi-decoder](../threads/cofi-decoder.md) · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [Source](../cycles/model-investigations/references/cofi/interpretation.json)

Reject promotion. The registered continuity prediction passed directionally, but both Dice safeguards failed. Protected minus source shortened the mean longest omission by 64.6 nm while reducing Dice by 0.0020. Against unpruned decoding, Dice fell by 0.0801 and omissions lengthened by 1478.6 nm.

All six native stages underperformed the common archive reference (Dice 0.4359). Dice and signed differences from archive were coarse 0.1117 (−0.3242), area 0.1113 (−0.3246), extent 0.0473 (−0.3886), unpruned 0.1510 (−0.2849), source 0.0729 (−0.3630) and protected 0.0709 (−0.3650).

Protected minus coarse, area and extent changed mean longest omissions by +334.9, +304.9 and −659.8 nm respectively. Against the prior tanh model, protected lost 0.3870 Dice and added 2427.6 nm. Against archive, it added 2444.7 nm. Both references outperformed protection on Dice and continuity in every group.

The proposed negative-sampling mechanism lacks support. Only one source negative occupied rejected foreground, and none occupied rejected annotated foreground. The sole improving group drove the mean continuity gain, shortening omissions by 383.1 nm despite no source negative on rejected annotated foreground. Two groups worsened and two were unchanged. Changes in sampled negative locations remain a competing explanation.

Initial recognition is the strongest bottleneck. Coarse recall was only 0.1032. Area filtering changed little, while extent filtering reduced recall to 0.0285 and eliminated all positive prompts in three fields. Unpruned decoding recovered recall to 0.4271 but precision remained 0.1006.

In one field, extent filtering removed every remaining annotated proposal. Both filtered decoders reached no annotated sites, while unpruned decoding reached 2737. Elsewhere, all 64 retained sites were lost during decoding, showing that retention alone cannot guarantee recovery.

One support draw cannot establish sensitivity to training-image selection or distinguish stable transfer failure from an unfavorable draw. Previously studied fields provide exploratory evidence only. Undefined extent precision limits comparison. The directional continuity result is fragile and does not establish causation.

Does improving coarse recognition through scale-aware training across repeated support draws recover thin membrane coverage and improve final continuity without sacrificing Dice? Hold prompting and decoding fixed and retain an unpruned control.

few-shot transmission electron microscopy thin membrane segmentation multiscale feature learning foreground recall

electron microscopy membrane segmentation cross-dataset generalization failure scale variation limited annotations

<a id="model-investigations-followup-cofi-lung"></a>

## 2026-12-17 · 13:20 UTC | CoFi · propose the next intervention

Literature review · [cofi-lung](../threads/cofi-lung.md) · [cofi](../threads/cofi.md) · [cofi-coarse](../threads/cofi-coarse.md) · [cofi-prompts](../threads/cofi-prompts.md) · [cofi-decoder](../threads/cofi-decoder.md) · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [Source](../cycles/model-investigations/references/cofi/followup/review.json)

Close the negative-protection intervention. Its 64.6 nm mean omission improvement accompanied a 0.0020 Dice loss and depended on one group. No source negative occupied rejected annotated foreground. Coarse recall of 0.1032 motivates testing recognition before pruning. Multiscale EM representation learning and aligned intermediate features provide a plausible intervention (2308.09917v3, 32863491). Resolution-sensitive membrane transfer supplies indirect motivation (2305.02569v1).

The abstracts establish neither a lung benefit nor scale mismatch as the cause of failure. One previous support draw cannot distinguish unstable sampling from systematic recognition failure. Partial drawings cannot establish whole-field precision or true membrane thickness.

Train the coarse recognizer with a feature-fusion head that bilinearly aligns shallow, intermediate and deep encoder maps to the prediction grid, projects each to equal width and concatenates them before classification. Prespecify repeated group-disjoint support draws and paired initialization seeds. Change only the feature inputs to the head.

Use the identical three-branch head supplied with the deepest encoder map in every branch. Match branch input widths through fixed channel selection or padding in both arms. Hold encoder, trainable parameter count, support images, crops, augmentation, loss, updates, threshold, evaluation fields and random seeds fixed. Apply identical original pruning, prompting and frozen decoding to both arms. Also decode both arms unpruned using the same prompting rules. Keep archive and prior tanh predictions as fixed references.

Multiscale fusion increases coarse recall on drawn membrane sites and shortens final mean longest annotated omissions without reducing Dice. Improvement should persist under unpruned decoding and across support draws.

Reject advancement unless paired group-level 95% confidence intervals favor higher coarse recall and shorter final omissions, with a Dice difference lower bound of at least zero, in both decoding paths. Average repeated draws within groups before inference. Reject the stability claim if fewer than half the draws improve both recall and continuity. Recall gains without continuity gains refute the proposed downstream benefit. Retain the archive if the candidate fails either archive safeguard on Dice or omissions.

Clean TEM and partial binary drawings support an exploratory paired training test if enough independent support groups exist. Restrict scoring to the established annotation protocol, exclude unknown pixels from supervised negatives, and retain physical calibration for omission lengths. Verify group identities, calibration, support availability and valid scoring regions before registration. Defer confirmatory promotion pending independent unseen groups and adjudicated evaluation regions. Defer thickness-specific and cross-domain causal claims because the required measurements and source-domain evidence are absent.

<a id="model-investigations-adjacent-encoder-depth-repeat-result-controls-fusion-encoder-depth"></a>

## 2026-12-17 · 13:25 UTC | Does spatial weighting improve block 6 and 9 fusion? · offset 0

Measured result · [controls-fusion-encoder-depth](../threads/controls-fusion-encoder-depth.md) · [fusion-encoder-depth](../threads/fusion-encoder-depth.md) · [fusion-encoder-depth-repeat](../threads/fusion-encoder-depth-repeat.md) · [encoder-depth](../threads/encoder-depth.md) · [encoder-depth-repeat](../threads/encoder-depth-repeat.md) · [Source](../experiments/controls-fusion-encoder-depth/results.json)

41.39% Dice. +1.662 pp over block 6. Native mask comparisons passed. Matched uniform comparison passed.

late · Dice +5.526 pp (+15.41% relative), precision +4.806 pp, recall +3.175 pp. Matched training recall · Dice +5.573 pp.

shuffled · Dice +0.180 pp (+0.44% relative), precision +0.065 pp, recall -0.023 pp. Matched training recall · Dice +0.062 pp.

uniform · Dice +0.080 pp (+0.19% relative), precision +0.047 pp, recall -0.002 pp. Matched training recall · Dice +0.052 pp.

middle · Dice +1.662 pp (+4.18% relative), precision -1.883 pp, recall +3.491 pp. Matched training recall · Dice +1.602 pp.

Against uniform mixing · T01 Dice +0.077 pp, recall +0.007 pp, T24 Dice -0.027 pp, recall -0.126 pp, T32 Dice +0.145 pp, recall -0.065 pp, T40 Dice +0.125 pp, recall +0.178 pp.

<a id="model-investigations-adjacent-encoder-depth-repeat-result-controls-fusion-encoder-depth-repeat"></a>

## 2026-12-17 · 13:28 UTC | Does spatial weighting improve block 6 and 9 fusion? · offset 10000

Measured result · [controls-fusion-encoder-depth-repeat](../threads/controls-fusion-encoder-depth-repeat.md) · [fusion-encoder-depth](../threads/fusion-encoder-depth.md) · [fusion-encoder-depth-repeat](../threads/fusion-encoder-depth-repeat.md) · [encoder-depth](../threads/encoder-depth.md) · [encoder-depth-repeat](../threads/encoder-depth-repeat.md) · [Source](../experiments/controls-fusion-encoder-depth-repeat/results.json)

40.92% Dice. +1.867 pp over block 6. Native mask comparisons failed. Matched uniform comparison failed.

late · Dice +5.006 pp (+13.94% relative), precision +5.325 pp, recall +2.588 pp. Matched training recall · Dice +4.911 pp.

shuffled · Dice +0.092 pp (+0.23% relative), precision -0.202 pp, recall +0.265 pp. Matched training recall · Dice -0.055 pp.

uniform · Dice -0.035 pp (-0.09% relative), precision +0.052 pp, recall -0.129 pp. Matched training recall · Dice -0.055 pp.

middle · Dice +1.867 pp (+4.78% relative), precision -1.565 pp, recall +4.050 pp. Matched training recall · Dice +1.475 pp.

Against uniform mixing · T01 Dice +0.018 pp, recall -0.172 pp, T24 Dice -0.066 pp, recall -0.126 pp, T32 Dice +0.012 pp, recall -0.085 pp, T40 Dice -0.105 pp, recall -0.133 pp.

<a id="model-investigations-adjacent-encoder-depth-repeat-decision"></a>

## 2026-12-17 · 13:28 UTC | Does spatial weighting improve block 6 and 9 fusion?

Paired decision · [controls-fusion-encoder-depth](../threads/controls-fusion-encoder-depth.md) · [controls-fusion-encoder-depth-repeat](../threads/controls-fusion-encoder-depth-repeat.md) · [fusion-encoder-depth](../threads/fusion-encoder-depth.md) · [fusion-encoder-depth-repeat](../threads/fusion-encoder-depth-repeat.md) · [encoder-depth](../threads/encoder-depth.md) · [encoder-depth-repeat](../threads/encoder-depth-repeat.md) · [Source](../cycles/model-investigations/fusion-controls/encoder-depth-repeat/decision.json)

Five-region promotion closed.

Native controls on both draws · fail.

Uniform controls after recall matching · fail.

<a id="model-investigations-adjacent-encoder-depth-repeat-report"></a>

## 2026-12-17 · 13:28 UTC | Does spatial weighting improve block 6 and 9 fusion? · close

Investigator · [controls-fusion-encoder-depth](../threads/controls-fusion-encoder-depth.md) · [controls-fusion-encoder-depth-repeat](../threads/controls-fusion-encoder-depth-repeat.md) · [fusion-encoder-depth](../threads/fusion-encoder-depth.md) · [fusion-encoder-depth-repeat](../threads/fusion-encoder-depth-repeat.md) · [encoder-depth](../threads/encoder-depth.md) · [encoder-depth-repeat](../threads/encoder-depth-repeat.md) · [Source](../cycles/model-investigations/fusion-controls/encoder-depth-repeat/report.json)

Close the gated 6 + 9 investigation. The final deterministic decision is mask_eligible=false, mechanism=false and eligible=false. Across the two draws, Dice improved over middle by +0.01662 and +0.01867, with only 2/4 regional wins each, and over late by +0.05526 and +0.05006, with 4/4 wins each. The original T40 region gained +0.06458 and +0.11103 over middle. Its target T44 gained +0.08132 and +0.12315 over middle, yet only +0.001405 and −0.001345 over uniform. The target benefit therefore does not establish a gating advantage.

Mask eligibility concerns segmentation performance under the registered rules. The matched uniform comparison separately tests whether learned weighting adds value beyond combining depths. Raw Dice versus uniform changed +0.000799 and −0.000352. Matched Dice changed +0.000523 and −0.000555. Shuffling weights yielded raw gated advantages of +0.001801 and +0.000923, shrinking and reversing under matching to +0.000616 and −0.000548. T40 retained raw advantages over shuffled of +0.004574 and +0.004138, but the aggregate matched results provide no reproducible evidence for adaptive weighting.

T26 in T24 is the strongest repeat loss against middle. Dice fell −0.01568 then −0.03954 despite recall gains of +0.05908 and +0.04403. Precision fell −0.07231 and −0.09975. T32 also lost in both draws. Structural costs against middle persisted in P (−0.01850, −0.01643) and Err (+0.83681, +0.52262). F changed −0.00316 then +0.02864 and Q10 −0.18056 then +0.00556. Against uniform, first-draw Q10 fell −0.11042 and Err rose +0.02768. These costs undermine a general structural improvement claim.

Absolute training-recall residuals stayed below 0.0000016. Realized validation recall still differed. Gated recall was 0.484564 and 0.481195 versus uniform 0.484242 and 0.482145, shuffled 0.484373 and 0.481568, middle 0.468689 and 0.466202, and late 0.449579 and 0.454794. Training matching does not guarantee equal validation recall. Both draws reused the same fields. Neither is independent validation, and uncertain unmarked anatomy prevents interpreting every apparent excess prediction as anatomical error.

None. Close this gating claim under the unchanged registered decision.

Matched uniform fusion and shuffled weights already tested the proposed weighting mechanism.

The registered decision is final. No retrospective threshold or target-region exception is warranted.

<a id="paired-draws-screening"></a>

## 2026-12-17 · 14:12 UTC | Does centerline support shorten omissions across training draws?

Evidence review · [paired-draws](../threads/paired-draws.md) · [foreground-five-nonlinear-head-grids](../threads/foreground-five-nonlinear-head-grids.md) · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [Source](../cycles/paired-draws/review/screening.json)

The first matched draw changed the equal-region longest missed run by -80.99 nm and Dice by +0.727 pp against equal-count painted support.

Repeat the paired centerline versus foreground comparison across independently randomized training draws and matched initialization seeds. Prespecify equal-region overlap longest omission as primary, with five-region Dice, original-grid interaction, T40 and all registered secondary metrics retained.

Reject the directional mechanism if the replicated equal-region overlap mean is nonnegative. Require a draw-level uncertainty interval entirely below zero before claiming reproducibility. Assess the Dice advantage separately and flag persistent T40 harm.

<a id="paired-draws-proposal"></a>

## 2026-12-17 · 14:12 UTC | Frame the paired training test

Investigator · [paired-draws](../threads/paired-draws.md) · [foreground-five-nonlinear-head-grids](../threads/foreground-five-nonlinear-head-grids.md) · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [Source](../cycles/paired-draws/review/proposal.json)

Does centerline sampling reproducibly shorten the longest segmentation omissions on these exact lung TEM images across independently randomized training draws? The current single draw supports the registered direction. Repeated paired draws can estimate the effect and its uncertainty conditional on these images and the training protocol. They cannot establish generalization to independent tissue, specimens or imaging conditions, or prove the underlying biological mechanism. Reused grids and leave-one-region-out analyses provide sensitivity checks, not independent replications.

Centerline sampling may concentrate supervision along thin, continuous structures, reducing extended gaps in predicted masks. The overlap-grid equal-region omission difference was −80.986 nm, favoring centerline in seven of nine fields and four of five regions. Every leave-one-region-out mean remained negative. The original grid also favored centerline (−68.140 nm). Overlap Dice increased by 0.007272 across all five regions, with higher mean precision and recall. Dice remains a separate endpoint.

Random training-sample composition and initialization may produce an apparent continuity advantage that depends on grid placement. T40 reversed from favorable on the original grid (−27.774 nm) to adverse on overlap (+13.919 nm), where both T44 and T46 worsened despite improved regional Dice. Repeat paired draws with matched initialization, sample budgets, eligible populations, optimization and evaluation settings. Record shared samples and analyze paired differences by draw and region. Prespecify equal-region overlap longest omission as primary. Reject the directional mechanism if the replicated mean is nonnegative. Require a draw-level uncertainty interval entirely below zero for reproducibility, and retain grid interactions, contrary regions and registered secondary metrics.

<a id="paired-draws-review"></a>

## 2026-12-17 · 14:12 UTC | Screen the evidence for replication

Valency review · [paired-draws](../threads/paired-draws.md) · [foreground-five-nonlinear-head-grids](../threads/foreground-five-nonlinear-head-grids.md) · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [Source](../cycles/paired-draws/review/review.json)

Connectivity-aware supervision can reduce discontinuities in elongated structures, and training randomness can produce apparently significant segmentation differences. Neither abstract establishes the registered effect directly. The local matched control supplies the strongest justification. Centerline minus foreground averaged −80.986 nm on overlap, favoring seven of nine fields and four of five regions. Every omitted-region mean remained negative. The original-grid mean was −68.140 nm. Separately, overlap Dice increased by 0.007272, or 0.727 percentage points and 1.58% relative to foreground, across all five regions.

The connectivity study used 3D fluorescence microscopy, different losses and discontinuity counts. The seed study used multiclass 3D medical segmentation and Dice. Neither establishes the expected magnitude, variance or power for lung TEM longest omissions. The local evidence comes from one draw. T40 reversed from −27.774 nm on the original grid to +13.919 nm on overlap despite improved overlap Dice. Reused fields, grids and omitted-region analyses provide sensitivity checks. Five draws give limited precision and assume independent, approximately normal draw effects for the t interval. These runs cannot establish generalization across tissue sources, specimens or imaging conditions, or prove a biological mechanism.

Authorize the registered 100 logical fits. The signed question explicitly requests independent paired training draws and matched initialization on the same nine available fields. Both motivating directional criteria passed. The fresh draws can distinguish a repeatable conditional advantage from a favorable training realization and reveal recurring grid-dependent harm. This information warrants replication despite the absence of an exact external precedent.

Preserve the registered five draws, five folds and four fits per fold. Match coordinates, initialization, batches, scaler, optimization and per-field support counts while varying support location as registered. Record shared samples, verify ordinary versus zero-weight reproduction and the archived comparator, and calibrate each arm using training fields only. Verify all nine fields, both grids and all scored arms. Retain registered secondary metrics, field weighting, omitted-region estimates, grid interaction and explicit T40 reporting.

Across five fresh draws, the mean centerline-minus-foreground equal-region longest missed run on the overlapping grid will be negative in nm. Concentrating supervision along thin structures may reduce extended gaps. Separately, predict a positive equal-region overlap Dice difference.

Reject the missed-length direction if the five-draw mean is nonnegative. A negative mean with a two-sided 95% Student t interval reaching zero is inconclusive. Require an upper endpoint below zero for reproducibility. Separately reject the Dice direction if its mean is nonpositive and require a lower endpoint above zero for support. Use four degrees of freedom, publish all five paired estimates and exclude the motivating draw. Flag repeated T40 harm. Withhold the aggregate for any failed or missing draw. No substitution, interim selection or early positive stopping.

<a id="paired-draws-registration"></a>

## 2026-12-17 · 14:12 UTC | Reserve all matched training draws

Registration · [paired-draws](../threads/paired-draws.md) · [foreground-five-nonlinear-head-grids](../threads/foreground-five-nonlinear-head-grids.md) · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [paired-draws-1](../threads/paired-draws-1.md) · [paired-draws-2](../threads/paired-draws-2.md) · [paired-draws-3](../threads/paired-draws-3.md) · [paired-draws-4](../threads/paired-draws-4.md) · [paired-draws-5](../threads/paired-draws-5.md) · [Source](../cycles/paired-draws/registrations.json)

100 fits across 5 paired draws. All comparisons use the same nine fields.

Each fold has an ordinary reference, a zero-weight reproduction and two equal-count supervision arms. Every draw must finish before the effect across draws is assessed.

<a id="model-investigations-interaction-centerline-joint-t28-0-results"></a>

## 2026-12-17 · 14:58 UTC | Can centerline supervision improve the joint classifier?

Measured result · [centerline-joint-t28-0](../threads/centerline-joint-t28-0.md) · [five-joint-t28-0](../threads/five-joint-t28-0.md) · [loss-five-nonlinear-head-layout](../threads/loss-five-nonlinear-head-layout.md) · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [Source](../experiments/centerline-joint-t28-0/results.json)

Primary · overlap-centerline-course-depth-examples-head · 48.81% Dice, 54.61% precision, 53.23% recall. +5.221 pp against archive (+11.98% relative). +0.162 pp against overlap-centerline-depth-examples-head. Interaction -0.577 pp. Passed all controls. 2 of 6 passed.

overlap-centerline-course-depth-head · 48.08% Dice, 53.13% precision, 54.20% recall. +4.490 pp against archive (+10.30% relative). -0.323 pp against overlap-course-depth-examples-head. Interaction -0.996 pp. Did not pass all controls.

overlap-centerline-course-examples-head · 47.39% Dice, 51.76% precision, 51.64% recall. +3.804 pp against archive (+8.73% relative). -1.008 pp against overlap-course-depth-examples-head. Interaction +0.060 pp. Did not pass all controls.

overlap-centerline-course-head · 46.81% Dice, 50.37% precision, 52.92% recall. +3.228 pp against archive (+7.40% relative). -1.585 pp against overlap-course-depth-examples-head. Interaction -0.290 pp. Did not pass all controls.

overlap-centerline-depth-examples-head · 48.64% Dice, 54.47% precision, 53.05% recall. +5.059 pp against archive (+11.61% relative). +0.246 pp against overlap-course-depth-examples-head. Interaction -0.582 pp. Passed all controls.

overlap-centerline-depth-head · 48.02% Dice, 53.34% precision, 53.91% recall. +4.437 pp against archive (+10.18% relative). -0.376 pp against overlap-course-depth-examples-head. Interaction -0.618 pp. Did not pass all controls.

overlap-centerline-course-depth-examples-head against overlap-course-depth-examples-head · T01 Dice -0.170 pp, recall -0.689 pp, longest omission -9.0 nm, T24 Dice -0.886 pp, recall -3.787 pp, longest omission -13.4 nm, T28 Dice +1.837 pp, recall +2.480 pp, longest omission -40.1 nm, T32 Dice -0.099 pp, recall +1.851 pp, longest omission +18.8 nm, T40 Dice +1.359 pp, recall +0.996 pp, longest omission -11.3 nm.

Recovery +1.311 pp, faint reach +0.346 pp, route preference +2.203 pp, ten-slot retrieval +14.325 pp. Original-grid interaction -0.320 pp.

<a id="model-investigations-interaction-centerline-joint-t28-0-report"></a>

## 2026-12-17 · 14:59 UTC | Can centerline supervision improve the joint classifier? · propose

Investigator · [centerline-joint-t28-0](../threads/centerline-joint-t28-0.md) · [five-joint-t28-0](../threads/five-joint-t28-0.md) · [loss-five-nonlinear-head-layout](../threads/loss-five-nonlinear-head-layout.md) · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [Source](../cycles/model-investigations/objective-matrix/centerline-joint-t28-0/report.json)

The registered primary succeeds on Dice but fails the complementarity prediction. Only depth plus examples independently supports a secondary case. All six beat the archive, but only two beat the strongest untreated model.

Scores below are Dice/precision/recall. Each comparison gives absolute changes in that order, followed by relative Dice change in parentheses. A denotes archive (0.43586/0.44642/0.50741), U the strongest untreated model (0.48398/0.53829/0.53057).

PRIMARY — Course+depth+examples: 0.48807/0.54607/0.53227. A +0.05221/+0.09965/+0.02486 (+0.11979). U +0.00408/+0.00778/+0.00170 (+0.00844).

SUPPORTED SECONDARY — Depth+examples: 0.48645/0.54474/0.53048. A +0.05059/+0.09832/+0.02307 (+0.11608). U +0.00246/+0.00645/−0.00009 (+0.00509).

REJECTED — Course+depth: 0.48076/0.53131/0.54204. A +0.04490/+0.08490/+0.03463 (+0.10302). U −0.00323/−0.00697/+0.01147 (−0.00667).
Depth: 0.48023/0.53337/0.53912. A +0.04437/+0.08696/+0.03171 (+0.10180). U −0.00376/−0.00491/+0.00855 (−0.00776).
Course+examples: 0.47390/0.51760/0.51641. A +0.03804/+0.07118/+0.00900 (+0.08729). U −0.01008/−0.02069/−0.01416 (−0.02084).
Course: 0.46813/0.50366/0.52921. A +0.03228/+0.05725/+0.02180 (+0.07405). U −0.01585/−0.03462/−0.00137 (−0.03276).

In the same case order, matched-parent Dice effects are +0.00408, +0.00404, −0.00010, +0.00367, +0.01045, +0.00696. Subtracting objective-alone effects gives signed interactions (Dice/field omission nm/faint reach): −0.00577/+151.20/−0.00856, −0.00582/+128.18/−0.01202, −0.00996/+130.78/−0.00789, −0.00618/+126.84/−0.00351, +0.00060/+28.74/−0.00228, −0.00290/+43.80/−0.00524. Positive omission interactions mean less shortening than additive. Only rejected course+examples shows positive Dice interaction. Primary misses 0.49384, with precision interaction +0.00377 and recall −0.01885. The evidence favors attenuation.

The strongest evidence for anatomical benefit is primary route preference +0.02203, exceeding objective-alone +0.01221, alongside profile error −0.19546 and Q10 +0.14325. Yet faint reach rises just 0.00346 and omissions shorten only 7.27 nm field-weighted or 10.99 nm region-weighted. The untreated parent already gained 0.07911 faint reach while losing 0.01863 route preference. Rejected course+depth improves route preference 0.02877 despite losing matched Dice. Morphology and overlap disagree.

Primary matched Dice falls in T01, T24 and T32, rising in T28 and T40. Only T40 has positive Dice interaction (+0.02079). There, versus archive, omissions shorten 105.29 nm while precision rises 0.26927, recall falls 0.13216 and Dice falls 0.02762. T24 loses 0.03787 matched recall despite gaining 0.02326 precision. T32 omissions lengthen 18.85 nm despite recall recovery.

The original grid gives primary gain +0.07076 and interaction −0.00320 versus +0.05221 and −0.00577 here. Direction persists, magnitude depends on grid. One training draw and nine reused drawings cannot establish seed stability, independent replication or generalization.

Run one paired, multi-seed objective comparison across all six combinations on independent drawings, preregistering the full primary and regional recall safeguards.

Compare centerline, count-matched uniform foreground and zero-weight supervision under identical training and calibration. Compare morphology at matched precision on both grids.

Reject centerline-specific complementarity if uniform weighting reproduces omission and faint-reach gains without inferior route preference, or if the primary fails to reproduce positive Dice and faint-reach interactions with greater-than-additive omission shortening.

<a id="paired-draws-2-result"></a>

## 2026-12-17 · 15:04 UTC | Centerline versus painted support · Draw 2

Measured result · [paired-draws-2](../threads/paired-draws-2.md) · [paired-draws](../threads/paired-draws.md) · [foreground-five-nonlinear-head-grids](../threads/foreground-five-nonlinear-head-grids.md) · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [Source](../experiments/paired-draws-2/results.json)

Centerline minus equal-count painted support changed the mean longest omission by -59.93 nm. Dice changed +0.866 pp (+1.91% relative), precision +1.049 pp and recall +0.852 pp.

With equal field weights the omission change was -49.69 nm. T40 changed -29.95 nm.

<a id="paired-draws-1-result"></a>

## 2026-12-17 · 15:04 UTC | Centerline versus painted support · Draw 1

Measured result · [paired-draws-1](../threads/paired-draws-1.md) · [paired-draws](../threads/paired-draws.md) · [foreground-five-nonlinear-head-grids](../threads/foreground-five-nonlinear-head-grids.md) · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [Source](../experiments/paired-draws-1/results.json)

Centerline minus equal-count painted support changed the mean longest omission by -88.17 nm. Dice changed +0.533 pp (+1.18% relative), precision +1.434 pp and recall +0.316 pp.

With equal field weights the omission change was -77.27 nm. T40 changed +60.14 nm.

<a id="directional-continuity-screen"></a>

## 2026-12-17 · 15:55 UTC | Does following local tangents improve profile localization?

Evidence review · [directional-continuity](../threads/directional-continuity.md) · [fusion-encoder-depth](../threads/fusion-encoder-depth.md) · [fusion-encoder-depth-repeat](../threads/fusion-encoder-depth-repeat.md) · [controls-fusion-encoder-depth](../threads/controls-fusion-encoder-depth.md) · [controls-fusion-encoder-depth-repeat](../threads/controls-fusion-encoder-depth-repeat.md) · [Source](../cycles/profile-localization/screening.json)

Close the gated 6 + 9 investigation. The final deterministic decision is mask_eligible=false, mechanism=false and eligible=false. Across the two draws, Dice improved over middle by +0.01662 and +0.01867, with only 2/4 regional wins each, and over late by +0.05526 and +0.05006, with 4/4 wins each. The original T40 region gained +0.06458 and +0.11103 over middle. Its target T44 gained +0.08132 and +0.12315 over middle, yet only +0.001405 and −0.001345 over uniform. The target benefit therefore does not establish a gating advantage.

Freeze the middle-block predictor and apply a directional continuity filter to its score map. Estimate local tangent orientation from the clean image using a structure tensor. Average neighboring scores along the tangent, weighted by orientation agreement, with no smoothing where orientation is unreliable. Fix scale and strength using training fields only. This tests directional propagation independently of depth fusion.

Correctly aligned propagation will lower existing profile error on drawn profiles at equal marked-region recall across both draws, without sacrificing Dice against the frozen middle block.

Reject if on either draw the aligned filter fails to achieve strictly lower mean field-level profile error than every control and both references at the common recall, or if its Dice falls below the middle block. Reject a claim of consistent field benefit if either T44 or T46 shows higher profile error than the middle block on either draw.

<a id="directional-continuity-assignment"></a>

## 2026-12-17 · 15:55 UTC | Assess the directional hypothesis

Investigator · [directional-continuity](../threads/directional-continuity.md) · [fusion-encoder-depth](../threads/fusion-encoder-depth.md) · [fusion-encoder-depth-repeat](../threads/fusion-encoder-depth-repeat.md) · [controls-fusion-encoder-depth](../threads/controls-fusion-encoder-depth.md) · [controls-fusion-encoder-depth-repeat](../threads/controls-fusion-encoder-depth-repeat.md) · [Source](../cycles/profile-localization/assignment.json)

Spend the comparison. The registered test isolates directional propagation on frozen block 6 and addresses the signed localization question. Perpendicular, confidence-preserving shuffled, isotropic and contrast-only controls share support, confidence, mixing weight and border handling. Both frozen references remain. Verified sources support the required measurements. Each draw and held region uses only its original training fields for calibration and selection among four settings. All eight selections freeze before validation prediction. The prespecified 50% marked recall diagnostic directly addresses the realized recall mismatch that weakened the fusion evidence. Exact or interpolated endpoint measurements preserve ties and prohibit extrapolation. Frozen-cutoff results remain separate.

Aligned propagation should strictly reduce mean paired field profile error against all six comparators on both draws without lowering equal-region Dice against block 6. Any error increase against block 6 on T44 or T46 on either draw defeats consistent field benefit.

Later fusion controls found matched Dice advantages over uniform of +0.000523 and −0.000555, and over shuffled weighting of +0.000616 and −0.000548. Profile error against middle rose by 0.83681 and 0.52262. T26 lost Dice twice despite recall gains. These results weaken the gating claim and justify testing directional localization independently. Coherent unrelated texture could still mislead propagation.

Support is unmeasured until registration. An empty training choice in any fold or missing common recall support for any validation arm or field leaves the mechanism unresolved. Profile error conditions on reached sites, so reach, displacement and paired common-site sensitivity matter. Empty intersections are unavailable. Held-drawing thresholds are diagnostic only. Reused fields and incomplete drawings cannot establish anatomical precision or generalization.

<a id="directional-continuity-registered"></a>

## 2026-12-17 · 15:56 UTC | Lock both draws and every control

Registration · [directional-continuity](../threads/directional-continuity.md) · [fusion-encoder-depth](../threads/fusion-encoder-depth.md) · [fusion-encoder-depth-repeat](../threads/fusion-encoder-depth-repeat.md) · [controls-fusion-encoder-depth](../threads/controls-fusion-encoder-depth.md) · [controls-fusion-encoder-depth-repeat](../threads/controls-fusion-encoder-depth-repeat.md) · [Source](../cycles/profile-localization/registrations.json)

Match marked recall at 50%. Compare the aligned filter with four matched controls and both original references. Use the frozen training cutoffs for a second reading.

All settings come from training fields. Predictions for both draws must finish before measurement.

Existing clean images and incomplete drawings support this restricted localization test if corresponding frozen score maps can be recovered, drawn profiles can be scored consistently and recall curves overlap. Lock the recall target before evaluation. Otherwise defer pending those inputs. Independent blinded adjudication of sampled additional predictions and fresh fields are required before claiming anatomical precision or generalization.

<a id="paired-draws-4-result"></a>

## 2026-12-17 · 15:56 UTC | Centerline versus painted support · Draw 4

Measured result · [paired-draws-4](../threads/paired-draws-4.md) · [paired-draws](../threads/paired-draws.md) · [foreground-five-nonlinear-head-grids](../threads/foreground-five-nonlinear-head-grids.md) · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [Source](../experiments/paired-draws-4/results.json)

Centerline minus equal-count painted support changed the mean longest omission by -54.67 nm. Dice changed +0.789 pp (+1.72% relative), precision +1.373 pp and recall +0.508 pp.

With equal field weights the omission change was -45.24 nm. T40 changed +4.85 nm.

<a id="paired-draws-3-result"></a>

## 2026-12-17 · 15:56 UTC | Centerline versus painted support · Draw 3

Measured result · [paired-draws-3](../threads/paired-draws-3.md) · [paired-draws](../threads/paired-draws.md) · [foreground-five-nonlinear-head-grids](../threads/foreground-five-nonlinear-head-grids.md) · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [Source](../experiments/paired-draws-3/results.json)

Centerline minus equal-count painted support changed the mean longest omission by -32.86 nm. Dice changed +1.118 pp (+2.49% relative), precision +1.190 pp and recall +1.676 pp.

With equal field weights the omission change was -25.96 nm. T40 changed +16.09 nm.

<a id="directional-continuity-measured"></a>

## 2026-12-17 · 16:04 UTC | Does following local tangents improve profile localization?

Measured result · [directional-continuity](../threads/directional-continuity.md) · [fusion-encoder-depth](../threads/fusion-encoder-depth.md) · [fusion-encoder-depth-repeat](../threads/fusion-encoder-depth-repeat.md) · [controls-fusion-encoder-depth](../threads/controls-fusion-encoder-depth.md) · [controls-fusion-encoder-depth-repeat](../threads/controls-fusion-encoder-depth-repeat.md) · [Source](../experiments/directional-continuity/results.json)

Draw 1 had higher or equal profile error against shuffled (+0.3035), higher error than block 6 on T46. Draw 2 had higher or equal profile error against shuffled (+0.1248). The filter stays out of the five-region comparison.

Draw 1 · Equal recall against block 6. Mean field error changed -0.1852 grey levels, mean profile reach +0.150 pp and equal-region Dice +0.710 pp (+1.66% relative). T44 error -0.1256 · T46 error +0.2629.

Draw 1 · Frozen cutoff against block 6. Mean field error changed -0.2782 grey levels, mean profile reach -0.146 pp and equal-region Dice +0.427 pp (+1.07% relative). T44 error -0.4909 · T46 error -0.4169.

Draw 2 · Equal recall against block 6. Mean field error changed -0.1802 grey levels, mean profile reach -0.477 pp and equal-region Dice +0.519 pp (+1.20% relative). T44 error -0.3983 · T46 error -0.1189.

Draw 2 · Frozen cutoff against block 6. Mean field error changed -0.1960 grey levels, mean profile reach -1.165 pp and equal-region Dice +0.328 pp (+0.84% relative). T44 error -0.4080 · T46 error -0.1768.

<a id="directional-continuity-interpretation"></a>

## 2026-12-17 · 16:04 UTC | Reconcile placement and coverage

Interpretation · [directional-continuity](../threads/directional-continuity.md) · [fusion-encoder-depth](../threads/fusion-encoder-depth.md) · [fusion-encoder-depth-repeat](../threads/fusion-encoder-depth-repeat.md) · [controls-fusion-encoder-depth](../threads/controls-fusion-encoder-depth.md) · [controls-fusion-encoder-depth-repeat](../threads/controls-fusion-encoder-depth-repeat.md) · [Source](../cycles/profile-localization/interpretation.json)

Reject promotion. Both draws pass matched Dice and five of six profile comparisons, but fail shuffled. The prediction is unmet, consistency fails and eligibility is false. Nothing is unresolved. Against middle, matched error improves by 0.185 and 0.180 grey levels, below 0.5, with Dice gains of 0.0071 and 0.0052. Frozen-threshold error improves by 0.278 and 0.196, with Dice gains of 0.0043 and 0.0033. Matched error improves in six of eight fields on each draw. Deployed error improves in seven and six respectively.

Shuffled beats aligned on both draws. Aligned error increases by 0.304 and 0.125 matched, and 0.179 and 0.092 deployed, despite higher Dice. On repeat, deployed error also rises against isotropic and contrast by 0.052 and 0.002. Against middle, the first draw’s worst matched field is T46 (+0.263), failing the guard despite T44 passing. Both guards pass on repeat, but T39 worsens by 0.413 matched. T39 is the worst deployed field on both draws (+0.345 and +0.404).

Coverage and contrast fidelity diverge. Against middle, matched reach changes by +0.0015 and −0.0048. Deployed reach falls by 0.0015 and 0.0117 despite small recall gains. T46 deployed reach falls by 0.0263 and 0.0762, with Dice losses of 0.0130 and 0.0211 despite lower error. Shared-site error improves in seven of eight fields on both draws. T39 alone worsens by 0.391 across 703 sites and 0.678 across 714 sites. Changing site coverage alone cannot explain that persistent error.

Matched recall uses the drawing. Only deployed thresholds are frozen. Shared-site comparisons condition on jointly reached sites and cannot establish performance at missed sites. Field deltas are against middle only. Reused drawings provide no independent validation or causal attribution.

Can local background correction distinguish contrast bias from boundary displacement at jointly reached sites, and reduce the worst-field error on independent lung TEM drawings without sacrificing frozen-threshold reach or Dice?

<a id="directional-continuity-research"></a>

## 2026-12-17 · 16:05 UTC | Screen the next localization question

Valency review · [directional-continuity](../threads/directional-continuity.md) · [fusion-encoder-depth](../threads/fusion-encoder-depth.md) · [fusion-encoder-depth-repeat](../threads/fusion-encoder-depth-repeat.md) · [controls-fusion-encoder-depth](../threads/controls-fusion-encoder-depth.md) · [controls-fusion-encoder-depth-repeat](../threads/controls-fusion-encoder-depth-repeat.md) · [Source](../cycles/profile-localization/followup/review.json)

Propose a controlled mechanism test. The hypothesis is that slowly varying local intensity offsets explain a measurable component of persistent shared-site error independently of boundary displacement. Profile modeling and localization uncertainty motivate this decomposition (21616152, 23085430, 15458626). An alternative boundary definition provides a competing explanation (25863868). The strongest counterevidence is that shuffled consistently beats aligned on error despite inferior Dice. T39 also worsens at jointly reached sites on both draws by 0.391 and 0.678 grey levels. These observations undermine a coverage-only explanation and leave displacement, profile distortion and annotation error plausible. They do not establish background bias.

The included abstracts concern predominantly three-dimensional EM or tomography. Their acquisition geometry, profile assumptions and validation targets differ from two-dimensional lung TEM. No reported effect size transfers. Existing clean images support controlled perturbations with known reference intensities and displacements. Incomplete drawings support sampling annotated stretches only. They cannot establish whole-field specificity, independent anatomical accuracy or performance at unmarked boundaries.

Freeze the existing estimator, thresholds, sampling coordinates and profile normals. Add a measurement-only correction that estimates a linear local background from fixed outer profile bands and subtracts its deviation from the clean reference background for diagnostic evaluation. For the deployable arm, estimate background from the observed profile alone and express membrane contrast relative to that baseline. Evaluate displacement separately using a prespecified asymmetric profile fit. Never supply clean reference values to the deployable arm.

On held-out clean-image patches subjected to known additive background gradients, the observed-only correction will reduce worst-field mean absolute contrast error relative to the uncorrected estimator. It will preserve localization under displacement-only perturbations and retain frozen-threshold reach and Dice. A correction benefit confined to reference-assisted measurements fails the hypothesis.

Use paired clean, background-only, displacement-only and combined perturbations at identical annotated sites. Include an unchanged-image sham and a position-only fitting arm. Freeze perturbation magnitudes, flank widths, exclusions and field allocation before evaluation. Score against clean-image contrast and injected displacement. Report each field separately, including T39 and T46 as exploratory stress cases. Keep segmentation fixed for the measurement experiment and verify identical masks.

Reject if the observed-only arm fails to strictly reduce maximum field mean absolute contrast error in either background-containing condition, increases that maximum in the sham, increases maximum field mean absolute displacement error in the displacement-only condition, or changes any frozen mask, reach or Dice. Reject a background-specific interpretation if position-only fitting achieves equal or lower worst-field contrast error in both background-containing conditions.

Confirm access to clean pixel arrays, annotated coordinates, frozen estimator outputs and sufficient uncontaminated flank samples. Reserve previously unused fields for confirmatory perturbation testing. Independent lung drawings with explicit evaluation regions remain necessary before claiming anatomical improvement or promotion. If no unused fields exist, restrict this experiment to exploratory mechanism identification and defer confirmation.

<a id="directional-continuity-scope"></a>

## 2026-12-17 · 16:08 UTC | Defer the perturbation proposal

Scope decision · [directional-continuity](../threads/directional-continuity.md) · [fusion-encoder-depth](../threads/fusion-encoder-depth.md) · [fusion-encoder-depth-repeat](../threads/fusion-encoder-depth-repeat.md) · [controls-fusion-encoder-depth](../threads/controls-fusion-encoder-depth.md) · [controls-fusion-encoder-depth-repeat](../threads/controls-fusion-encoder-depth-repeat.md) · [Source](../cycles/profile-localization/disposition.json)

The proposed gradient and displacement test requires manufactured perturbations. The project uses acquired images and observed measurements. No perturbed images, masks or scores were created.

A separate real-data question would need paired acquisitions with measured displacement or illumination differences, defined scoring regions and complete controls. Existing predictions remain available for inspection.

<a id="paired-draws-5-result"></a>

## 2026-12-17 · 16:33 UTC | Centerline versus painted support · Draw 5

Measured result · [paired-draws-5](../threads/paired-draws-5.md) · [paired-draws](../threads/paired-draws.md) · [foreground-five-nonlinear-head-grids](../threads/foreground-five-nonlinear-head-grids.md) · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [Source](../experiments/paired-draws-5/results.json)

Centerline minus equal-count painted support changed the mean longest omission by -60.26 nm. Dice changed +1.025 pp (+2.27% relative), precision +1.453 pp and recall +0.886 pp.

With equal field weights the omission change was -50.24 nm. T40 changed -99.72 nm.

<a id="paired-draws-result"></a>

## 2026-12-17 · 16:33 UTC | Does centerline support shorten omissions across training draws?

Replication · [paired-draws](../threads/paired-draws.md) · [foreground-five-nonlinear-head-grids](../threads/foreground-five-nonlinear-head-grids.md) · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [Source](../cycles/paired-draws/summary.json)

Across 5 new draws, the equal-region change in longest omission was -59.18 nm (95% interval -83.66 to -34.70). Dice changed +0.866 pp (+1.91% relative).

Omission conclusion · supported. Dice conclusion · supported.

<a id="paired-draws-decision"></a>

## 2026-12-17 · 16:33 UTC | Interpret the independent training draws

Investigator · [paired-draws](../threads/paired-draws.md) · [foreground-five-nonlinear-head-grids](../threads/foreground-five-nonlinear-head-grids.md) · [five-nonlinear-head](../threads/five-nonlinear-head.md) · [Source](../cycles/paired-draws/report.json)

Close as supported under the registered decision. Equal-region overlap omission averaged −59.18 nm, with a 95% interval of [−83.66, −34.70] nm. The five paired draws were −88.17, −59.93, −32.86, −54.67 and −60.26 nm. All favored centerline placement. All 25 leave-one-region-out estimates remained favorable, including those excluding T32.

Equal-count randomization supports a contribution from site placement beyond foreground sampling quantity. It does not establish the underlying geometric mechanism. Original-grid omission was also supported at −45.98 nm [−74.96, −17.00]. The paired overlap-minus-original interaction was −13.20 nm [−55.82, +29.42], inconclusive, with two draws favoring the original grid. Equal-field weighting yielded −49.68 nm on overlap and −56.16 nm on original, reversing the descriptive grid ordering while retaining both benefits.

Overlap adverse fields were T05 (4/5 draws), T11 (2/5), T26 (1/5), T28 (1/5), T44 (1/5) and T46 (3/5). T46 reached +130.71 nm. Adverse regions included T01 (+17.44), T24 (+65.67), T28 (+0.68) and T40. T40 recorded +60.14, −29.95, +16.09, +4.85 and −99.72 nm, averaging −9.72 despite three adverse draws. Its registered flag was false. Original-grid T40 improved every draw, while original T28 reached +243.58 nm. Excluding original T32 reversed three draws.

The intervals describe randomized site-draw uncertainty conditional on these images. Five draws provide limited precision and no independent-image population inference. Regional heterogeneity precludes a universal benefit claim.

Reopen for a preregistered independent-image replication stratified by local structure width and grid-boundary proximity, including T40-like regions. Test whether centerline placement preferentially reduces omissions near boundaries under overlap.

Retain paired equal-count painted foreground on both grids. Separately, overlap Dice improved +0.00866 [0.00585, 0.01148], relative +0.01914, versus original +0.00709. Mean overlap Dice differences versus untreated and archive were +0.00244 and +0.02601. Untreated draw three was −0.00021. T40 overlap recall declined in three draws despite four positive Dice draws. Dice therefore cannot establish omission recovery.

Reject the proposed boundary-specific mechanism if adequately powered replication excludes a practically meaningful preferential benefit near boundaries. Preserve the completed registered omission decision independently.

<a id="five-split-depth-screening"></a>

## 2026-12-17 · 16:35 UTC | Can one head use two depths without losing T40?

Evidence review · [five-split-depth](../threads/five-split-depth.md) · [centerline-joint-t28-0](../threads/centerline-joint-t28-0.md) · [Source](../cycles/shared-readouts/representation/screening.json)

The active model reached 48.81% Dice on nine reused drawings in five regions. Precision was 54.61% and recall 53.23%.

Including the tested factor changed Dice by +1.417 pp with centerline supervision and +2.054 pp without it.

Recall fell in both comparisons in T24, T32, T40.

Paired regional recall changes with and without centerline supervision. T01 +15.142 pp / +16.611 pp · T24 -5.073 pp / -0.927 pp · T28 +6.268 pp / +8.946 pp · T32 -2.801 pp / -2.469 pp · T40 -5.605 pp / -10.844 pp.

<a id="five-split-depth-admit"></a>

## 2026-12-17 · 16:35 UTC | Review the representation comparison

Investigator · [five-split-depth](../threads/five-split-depth.md) · [centerline-joint-t28-0](../threads/centerline-joint-t28-0.md) · [Source](../cycles/shared-readouts/representation/assignment.json)

Admit the registered 15-fit comparison. Block 6 raises mean Dice by 1.417 points with centerline supervision and 2.054 without it, while recall falls in T24, T32 and T40 under both objectives. T46 particularly motivates preserving separate projections because block 12 improves both precision and recall there. The two frozen depths, matched training evidence and released heads support the exact intervention. Five fits each for split, reversed assignment and early averaging distinguish routing, initialization sensitivity and premature mixing. The frozen late ensemble adds no fits. This is an informative use of the budget on the reused panel.

The fixed 8+8 split will beat the parent and every required comparator on unrounded equal-region overlap Dice. Against the parent, T38 and T46 recall will increase under both calibration rules, T46 Dice will improve, and neither T32 nor T40 will lose regional Dice. Reversed assignment will retain a positive gain over the parent.

Block 6 already wins T44 by 9.088 Dice points and T38 by 2.260 despite losing 12.886 recall points on T38. Earlier depth fusion improved T40 while damaging T24. The earlier T32 recall deficit also nearly disappeared after training-recall matching. Complementarity may therefore be a calibration or precision trade-off, and halving block 6 capacity could erase genuine gains.

A tie or loss against any required comparator defeats advancement. Failure of either field's recall gain under either calibration, failure to improve T46 Dice, or a regional Dice loss in T32 or T40 defeats the recovery prediction. A nonpositive reversed-assignment gain defeats assignment stability. Keep these findings separate and never substitute the reversal.

Equal parameter count leaves extra feature information and scaler statistics uncontrolled. Raw early averaging may obscure useful coordinates, while late averaging has twice the fitted parameters and may benefit from ensembling. The split is additive and cannot select depth adaptively. The literature offers indirect motivation only. Reused drawings and incomplete markings limit conclusions to exploratory agreement on this panel.

<a id="five-split-depth-registered"></a>

## 2026-12-17 · 16:35 UTC | Separate depth projections · 15 fits

Registration · [five-split-depth](../threads/five-split-depth.md) · [centerline-joint-t28-0](../threads/centerline-joint-t28-0.md) · [Source](../cycles/shared-readouts/representation/registration.json)

Locked primary split. Newly scored arms include split, reversed, early, late.

Active comparator centerline-course-depth-examples-head. The unchanged model, archived overlap and registered removals keep their original fitted states and training cutoffs.

A tie or loss against any required comparator defeats advancement. Failure of either field's recall gain under either calibration, failure to improve T46 Dice, or a regional Dice loss in T32 or T40 defeats the recovery prediction. A nonpositive reversed-assignment gain defeats assignment stability. Keep these findings separate and never substitute the reversal.

<a id="serial-frozen-depth-screening"></a>

## 2026-12-17 · 17:34 UTC | Do the TEM localization gains transfer to the marked serial face?

Evidence review · [serial-frozen-depth](../threads/serial-frozen-depth.md) · [centerline-joint-t28-0](../threads/centerline-joint-t28-0.md) · [Source](../cycles/serial-recognition/recognition/screening.json)

The frozen TEM primary scored 48.81% on five regions. Reading the middle block changed Dice by +1.42 pp against the final block.

Individual TEM regions · T01 +3.65 pp, T24 -0.05 pp, T28 +4.47 pp, T32 +1.99 pp, T40 -2.98 pp.

The earlier serial detector scored 9.26% on face 0031, with 5.08% precision and 52.51% recall.

Only one serial drawing is available. The other planes support coverage measurements only.

<a id="serial-frozen-depth-assignment"></a>

## 2026-12-17 · 17:35 UTC | Admit a transfer test on the serial stack

Investigator · [serial-frozen-depth](../threads/serial-frozen-depth.md) · [centerline-joint-t28-0](../threads/centerline-joint-t28-0.md) · [Source](../cycles/serial-recognition/recognition/assignment.json)

The registered frozen comparison is eligible. Exploratory five-region TEM Dice improved by 5.22 percentage points over the archive and 1.42 points over the matched final block. Compare blocks 6 and 12 at original and half-core spacing, holding the centerline objective, training examples, exclusions, five folds, frozen heads, source cutoffs and native inference conditions paired. Seal all seven planes before evaluation. Use the existing serial mask without refitting or tuning.

On 0031, middle-block half-core overlap will exceed the archived serial Dice of 9.2634%, final-block overlap and middle-block original spacing. Measure both block contrasts, both spacing effects and their interaction. Report precision, recall, predicted area and paired marked-pixel gains and losses.

T40 is the strongest reversal. Against the matched final block, middle-block Dice fell 2.98 points despite precision rising 10.99 points because recall fell 5.60 points. T24 also lost 0.05 Dice points. T28 gained 4.47 and T01 gained 3.65 points. The middle readout may selectively suppress genuine course under changed contrast.

A tie or loss against any of the three registered Dice comparators falsifies the primary prediction. A gain over the archived mask alone cannot establish a middle-block or overlap benefit. Disclose recall loss or excess predicted area even if Dice wins.

One marked face in one stack cannot distinguish reproducible modality transfer from face-specific contrast, morphology or drawing conventions. The six unmarked planes provide area checks only. Pixels and related source folds supply no independent biological replication or valid uncertainty interval for generalization. A win warrants inspecting source contours and traces only. It cannot establish membrane identity, physical boundaries, useful 3D prediction or biological inversion.

<a id="serial-frozen-depth-registered"></a>

## 2026-12-17 · 17:35 UTC | Transfer both readouts without adaptation

Registration · [serial-frozen-depth](../threads/serial-frozen-depth.md) · [centerline-joint-t28-0](../threads/centerline-joint-t28-0.md) · [Source](../cycles/serial-recognition/recognition/registration.json)

Freeze every decision across 7 serial planes before opening the drawing.

Hold every source cutoff fixed. Cross both encoder readouts with both tile layouts. Open the single drawing only after all clean predictions are sealed.

Source training cutoffs remain fixed. Each fold votes once. Vote fractions are not calibrated probabilities.

<a id="five-split-depth-measured"></a>

## 2026-12-17 · 17:45 UTC | Can one head use two depths without losing T40?

Measured result · [five-split-depth](../threads/five-split-depth.md) · [centerline-joint-t28-0](../threads/centerline-joint-t28-0.md) · [Source](../experiments/five-split-depth/results.json)

The primary did not beat overlap-late. Averaging the two single-depth scores reached 52.30% Dice (+3.497 pp vs the parent). It was a registered control. All three trained arms inherited the original weights, so no weight reassignment was required. Recovery passed the field and region checks. Reversing the initialized columns changed Dice by +3.077 pp.

Original Dice 48.12% → 50.11% (+1.996 pp, +4.15% relative). Precision +2.506 pp and recall +0.978 pp. Mean longest omission changed by +113.49 nm.

Original regional Dice changes. T01 +3.252 pp · T24 +2.142 pp · T28 -3.067 pp · T32 +3.308 pp · T40 +4.342 pp.

Overlap Dice 48.81% → 51.77% (+2.966 pp, +6.08% relative). Precision +2.724 pp and recall +1.600 pp. Mean longest omission changed by +131.43 nm.

Overlap regional Dice changes. T01 +3.211 pp · T24 +2.867 pp · T28 +0.143 pp · T32 +3.288 pp · T40 +5.322 pp.

68.6 elapsed minutes across 94 job attempts.

<a id="five-split-depth-interpret"></a>

## 2026-12-17 · 17:45 UTC | Review the representation result

Interpretation · [five-split-depth](../threads/five-split-depth.md) · [centerline-joint-t28-0](../threads/centerline-joint-t28-0.md) · [Source](../cycles/shared-readouts/representation/interpretation.json)

Retain the signed mask decision. The split is unsupported on both grids. On nine reused drawings, overlap Dice, precision and recall were 0.51773, 0.57331 and 0.54828. Candidate-minus-incumbent effects were +0.02966, +0.02724 and +0.01600, with relative Dice +0.06077. Against the archive they were +0.08187, +0.12689 and +0.04087, with relative Dice +0.18784. All five regions gained overlap Dice, and the minimum leave-one-region-out gain was +0.02377. However, the frozen late ensemble won. Split-minus-late effects were −0.00531 Dice, −0.03230 precision and +0.00653 recall. Its greater fitted capacity complicates attribution but does not waive the registered comparison. No efficacy claim follows.

T28 gained only +0.00143 overlap Dice despite +0.01304 precision, with recall −0.00361 and omission +308.82 nm, the worst regional omission increase. Matching training recall exposed Dice −0.03168 and recall −0.05550. On the original grid, Dice fell −0.03067 and omission increased 408.13 nm. Aggregate agreement conceals substantial missing extent.

The recovery prediction passed. T38 and T46 gained recall under both calibrations, T46 gained Dice, and T32 and T40 gained regional Dice. Overlap recovery rose +0.02295 and route preference +0.05250, while faint reach fell −0.00499, review retrieval fell −0.09040, grey-level error increased +0.11341 and omission increased 131.43 nm. This is consistent with selective recovery alongside missed faint structure. Matching training recall within 0.000001 left evaluation Dice +0.01668, precision +0.06214 and recall −0.03737. Calibration materially changes the interpretation.

Original-grid incumbent effects were +0.01996 Dice, +0.02506 precision and +0.00978 recall, with four regional wins. Matched recall fell −0.04842. Grey-level error and review retrieval reversed direction across grids. Reversal retained +0.03077 overlap Dice against the incumbent and exceeded the registered split by 0.00111. The assignment record is empty, preventing independent verification. Do not substitute the reversal. Incomplete markings and panel reuse limit inference.

Can local contrast guide depth selection where fixed mixing misses faint continuations? Test a single contrast-dependent gate between frozen depth predictions, calibrated exclusively on training drawings. Compare against constant late averaging on both grids using the existing drawings and signed masks. Require lower regional omission without sacrificing Dice or matched recall, especially in T28. Close this hypothesis if constant averaging matches or exceeds it.

<a id="five-split-depth-followup"></a>

## 2026-12-17 · 17:46 UTC | Follow the representation evidence

Valency review · [five-split-depth](../threads/five-split-depth.md) · [centerline-joint-t28-0](../threads/centerline-joint-t28-0.md) · [Source](../cycles/shared-readouts/representation/followup/review.json)

Test whether directional agreement across short gaps identifies missing drawn filament extent beyond what local contrast alone predicts. Orientation-based extraction motivates this mechanism (33859868), and topology-sensitive proofreading motivates measuring individual interruptions (1612.08036v2). The strongest counterevidence is that constant late averaging already beat the split by 0.00531 Dice and 0.03230 precision. T28 lost 308.82 nm of extent despite improved precision, while matched-recall evaluation exposed a 0.03168 Dice loss. Reversing the earlier assignment also slightly improved Dice. These observations undermine any presumed advantage from depth specialization.

The abstracts establish neither contrast-dependent depth selection nor transfer of fluorescence filament geometry to lung TEM. Clean images cannot establish noise robustness. Incomplete drawings make unmarked continuations ambiguous (2611.06624v1). The nine reused drawings support an exploratory paired test of marked extent only. They cannot establish true connectivity, false-bridge rates across unmarked tissue, or independent efficacy.

Keep the signed masks and frozen constant late ensemble. Identify short interruptions between predicted endpoints. Within each gap, increase foreground scores only where opposing endpoint tangents agree with the connecting direction and the clean image supports a continuous intensity profile. Fit one correction strength on training drawings. Freeze gap length, tangent window and intensity criterion using training data before evaluation. Do not refit depth mixing or repeat the split.

Directional correction will reduce mean regional drawn omission and T28 omission on both grids while preserving overlap Dice and evaluation recall at matched training recall. Gains should concentrate in marked gaps with aligned endpoints.

Compare paired results against unchanged late averaging and an otherwise identical intensity-only correction with the same training-selected pixel budget. Use identical frozen predictions, masks and physical distances on both grids. Calibrate each arm exclusively on training drawings under the registered operating rule and separately match training recall within 0.000001. Report all five regions and leave-one-region-out omission differences.

Close if, against either control on either grid, candidate-minus-control mean regional omission or T28 omission is ≥0 nm, overlap Dice is <0 difference, or matched-training-recall evaluation recall is <0 difference. Also close if any leave-one-region-out mean omission difference is ≥0 nm. No post hoc reversal or threshold rescue.

Verify frozen prediction provenance, training/evaluation separation, drawing registration, physical pixel scales and signed masks. Reconstruct the missing assignment record wherever needed to reproduce the frozen inputs. Confirm that marked internal gaps exist in training and evaluation, including T28, before fitting. Defer if these checks fail. Independent complete tracing with adjudicated junctions is required for subsequent connectivity or efficacy claims.

<a id="five-local-ranking-screening"></a>

## 2026-12-17 · 17:46 UTC | Can local ranks recover recall without losing the T40 gain?

Evidence review · [five-local-ranking](../threads/five-local-ranking.md) · [centerline-joint-t28-0](../threads/centerline-joint-t28-0.md) · [Source](../cycles/shared-readouts/sampling/screening.json)

The active model reached 48.81% Dice on nine reused drawings in five regions. Precision was 54.61% and recall 53.23%.

Including the tested factor changed Dice by +0.731 pp with centerline supervision and +0.312 pp without it.

Recall fell in both comparisons in T01, T28, T32.

Paired regional recall changes with and without centerline supervision. T01 -2.739 pp / -1.725 pp · T24 -1.763 pp / +0.311 pp · T28 -1.532 pp / -2.255 pp · T32 -1.704 pp / -1.241 pp · T40 +2.854 pp / +1.905 pp.

<a id="five-local-ranking-admit"></a>

## 2026-12-17 · 17:46 UTC | Review the sampling comparison

Investigator · [five-local-ranking](../threads/five-local-ranking.md) · [centerline-joint-t28-0](../threads/centerline-joint-t28-0.md) · [Source](../cycles/shared-readouts/sampling/assignment.json)

The matched examples contrasts satisfy admission. Hard weighting gains 0.731 pp Dice with centerline supervision and 0.312 pp without it, while recall falls in T01, T28 and T32 under both objectives. The registered spatial and ordered assignments use the available rows, preserve weight distributions and marked supervision, and isolate the assignment change at ten paired fits across five folds. All five training checks show substantially lower real-core concentration under spatial ranking than under either comparator. The ordered control makes this an informative test of whether spatial grouping adds value beyond regrouping alone. The bounded cost is justified for this exploratory question.

Spatial ranking will improve equal-region overlap Dice over every registered control, including the active parent, ordered ranking and removal of hard weighting. Mean recall will exceed both active and ordered controls, with recovery against the parent in at least two of T01, T28 and T32.

T40 strongly favors existing hard weighting, gaining 3.231 pp Dice and 2.854 pp recall with centerline supervision. Both fields benefit, including the weakest field T46. Excluding T40 leaves only a 0.106 pp Dice gain with centerline supervision and reverses the untreated gain to −0.041 pp. Redistribution could sacrifice the principal benefit.

Any tie or loss in primary overlap Dice against any required control defeats the Dice prediction. Failure to exceed both recall comparators or recover at least two recurring-loss regions defeats the recall prediction. Report T40 Dice or recall losses, reduced route preference and longer mean omissions as trade-offs. Invalid manipulations or missing evidence leave the comparison unresolved.

The ordered control preserves group sizes and weight distributions but uses one sample-order partition and barely reduces spatial concentration. Spatial weighting lowers weighted teacher logits by 1.512–1.925 versus ordered across folds. Easier negatives, incidental grouping or calibration shifts could explain recovery. Examine matched-training-recall and both-grid diagnostics separately. The reused drawings cannot establish a spatial mechanism, biological negative status or independent transfer.

<a id="five-local-ranking-registered"></a>

## 2026-12-17 · 17:46 UTC | Local teacher ranks · 10 fits

Registration · [five-local-ranking](../threads/five-local-ranking.md) · [centerline-joint-t28-0](../threads/centerline-joint-t28-0.md) · [Source](../cycles/shared-readouts/sampling/registration.json)

Locked primary spatial. Newly scored arms include spatial, ordered.

Active comparator centerline-course-depth-examples-head. The unchanged model, archived overlap and registered removals keep their original fitted states and training cutoffs.

Any tie or loss in primary overlap Dice against any required control defeats the Dice prediction. Failure to exceed both recall comparators or recover at least two recurring-loss regions defeats the recall prediction. Report T40 Dice or recall losses, reduced route preference and longer mean omissions as trade-offs. Invalid manipulations or missing evidence leave the comparison unresolved.

<a id="native-flank-boundaries-screening"></a>

## 2026-12-17 · 18:18 UTC | Can two flanks predict the native edges between them?

Evidence review · [native-flank-boundaries](../threads/native-flank-boundaries.md) · [directional-continuity](../threads/directional-continuity.md) · [Source](../cycles/flank-boundaries/boundaries/screening.json)

fusion-encoder-depth · at matched recall, direction versus shuffle changed Dice by +1.909 pp and contrast error by +0.304 grey levels.

fusion-encoder-depth-repeat · at matched recall, direction versus shuffle changed Dice by +1.013 pp and contrast error by +0.125 grey levels.

T38-1 · mismatched pixels fell from 63.56% to 41.92%, while overlap with the marked course fell from 74 to 39 of 74 pixels.

<a id="native-flank-boundaries-assignment"></a>

## 2026-12-17 · 18:19 UTC | Assess Can two flanks predict the native edges between them?

Investigator · [native-flank-boundaries](../threads/native-flank-boundaries.md) · [directional-continuity](../threads/directional-continuity.md) · [Source](../cycles/flank-boundaries/boundaries/assignment.json)

The controlled protocol asks a distinct question about predicting reserved native profiles with recognition fixed. Both draws gained Dice against shuffling (+1.909 and +1.013 percentage points) while field contrast error rose (+0.304 and +0.125 grey levels). Shared-site errors also rose. Against frozen block 6, both aggregate measures improved, although T39 lost contrast fidelity twice. At T38-1, gradients reduced mismatch from 63.56% to 41.92% while retaining only 39 of 74 marks, down from 74. Guidance retained 50 at 46.03% mismatch. This was the sole unguided change among 36 assessed windows. These losses justify testing placement independently of overlap. The 52 locked windows and reproduced archived decisions on all 104 flanks support the comparison. Flat selection isolates the slope effect, archived gradients provide the existing comparator, and the line-only fit tests whether a band adds predictive value. All band arms share the affine readout.

The primary sloping-band search will predict lower reserved-row mean absolute intensity error than all three controls and higher joint entry-fall and exit-rise support than both band controls, without fewer supported pairs across all 52 windows.

A neighbouring dark structure could persist across both flanks and the centre. The slope could absorb surrounding tissue while the endpoints follow that structure, improving both error and transition signs even when the intended course is split or absent.

On common sites, average within fields, then regions, weighting regions equally. Any tie or loss in a strict error or joint-support comparison fails. Fewer supported pairs across all 52 than either band control also fails. A field without common support makes the result unresolved.

These previously examined windows were selected for bilateral support. Nearby rows share tissue and noise. Even a pass establishes only exploratory predictive performance on these windows. Apparent horizontal intercepts cannot establish generalization, anatomical boundaries, perpendicular thickness or genuine gaps.

<a id="native-flank-boundaries-registration"></a>

## 2026-12-17 · 18:19 UTC | Flank-only native profile prediction

Registration · [native-flank-boundaries](../threads/native-flank-boundaries.md) · [directional-continuity](../threads/directional-continuity.md) · [Source](../cycles/flank-boundaries/boundaries/registration.json)

The primary sloping-band search will predict lower reserved-row mean absolute intensity error than all three controls and higher joint entry-fall and exit-rise support than both band controls, without fewer supported pairs across all 52 windows.

Hold the sites fixed. Compare the original gradients, flat band and line without a band.

On common sites, average within fields, then regions, weighting regions equally. Any tie or loss in a strict error or joint-support comparison fails. Fewer supported pairs across all 52 than either band control also fails. A field without common support makes the result unresolved.

<a id="five-local-references-screening"></a>

## 2026-12-17 · 18:19 UTC | Can annotated local references recover the correct course?

Evidence review · [five-local-references](../threads/five-local-references.md) · [centerline-joint-t28-0](../threads/centerline-joint-t28-0.md) · [five-split-depth](../threads/five-split-depth.md) · [Source](../cycles/training-references/references/screening.json)

Hard-example weighting changed mean Dice by +0.731 pp and recall by -0.977 pp.

Regions losing recall and route preference despite higher precision · T01, T28, T32.

The separate score-average control reached 52.30% Dice.

<a id="five-local-references-assignment"></a>

## 2026-12-17 · 18:19 UTC | Assess Can annotated local references recover the correct course?

Investigator · [five-local-references](../threads/five-local-references.md) · [centerline-joint-t28-0](../threads/centerline-joint-t28-0.md) · [five-split-depth](../threads/five-split-depth.md) · [Source](../cycles/training-references/references/assignment.json)

The matched comparison supports admission. M improved equal-region Dice by 0.731 percentage points and precision by 1.476 points, while recall fell 0.977 points and route preference fell 1.180 points. T01, T28 and T32 meet the joint failure criterion, exceeding the required two regions. T28 also lost 0.307 Dice points. The cutoff-independent route losses motivate testing whether spatially aligned local references recover missed courses. This question is distinct from depth averaging, hidden-interval completion and prompted segmentation. The nine drawings, frozen features, regional exclusions and nine competing controls support a controlled exploratory comparison.

The registered local primary, the equal average of ranked M and N, will achieve strictly higher unrounded equal-region Dice than every control and improve both recall and route preference over M in at least two of T01, T28 and T32.

The late depth average already reaches 52.304% Dice, 60.560% precision and 54.175% recall, exceeding M on all three measures. Complementary depth information may recover localization without retrieval. T40 also gained 3.231 Dice points, 2.854 recall points and 5.263 route points under weighting alone. It must remain included. The mean, shifted, paired and rank controls further challenge whether nearest spatial matches contribute independently.

Reject the proposed gain if the primary ties or loses to any control on unrounded five-region Dice. A strict Dice victory without joint recall and route recovery in at least two triggered regions is mixed. Keep the registered primary and original prediction regardless of outcome.

The reused panel supports exploratory comparison only. Route losses involve few credits, unmarked pixels lack independent negative adjudication, and T05 has no matching-pitch source. Neither retrieval similarity nor agreement with drawings establishes generalization, scale invariance, true anatomical boundaries or membrane width.

<a id="five-local-references-registration"></a>

## 2026-12-17 · 18:19 UTC | Local examples from training drawings

Registration · [five-local-references](../threads/five-local-references.md) · [centerline-joint-t28-0](../threads/centerline-joint-t28-0.md) · [five-split-depth](../threads/five-split-depth.md) · [Source](../cycles/training-references/references/registration.json)

The registered local primary, the equal average of ranked M and N, will achieve strictly higher unrounded equal-region Dice than every control and improve both recall and route preference over M in at least two of T01, T28 and T32.

Match source rows, projections and aggregation. Compare the nearest bank with pooled, displaced, rank-only, two-classifier and late-average controls.

Reject the proposed gain if the primary ties or loses to any control on unrounded five-region Dice. A strict Dice victory without joint recall and route recovery in at least two triggered regions is mixed. Keep the registered primary and original prediction regardless of outcome.

<a id="five-local-ranking-measured"></a>

## 2026-12-17 · 18:21 UTC | Can local ranks recover recall without losing the T40 gain?

Measured result · [five-local-ranking](../threads/five-local-ranking.md) · [centerline-joint-t28-0](../threads/centerline-joint-t28-0.md) · [Source](../experiments/five-local-ranking/results.json)

The primary did not beat overlap-centerline-course-depth-examples-head, overlap-centerline-depth-examples-head, overlap-ordered. The recall prediction failed. Trade-offs include dice, recall, route.

Original Dice 48.12% → 47.65% (-0.469 pp, -0.97% relative). Precision -0.754 pp and recall -0.395 pp. Mean longest omission changed by -13.04 nm.

Original regional Dice changes. T01 +0.107 pp · T24 -0.536 pp · T28 +0.181 pp · T32 -0.461 pp · T40 -1.636 pp.

Overlap Dice 48.81% → 48.55% (-0.256 pp, -0.52% relative). Precision -0.631 pp and recall -0.320 pp. Mean longest omission changed by -41.91 nm.

Overlap regional Dice changes. T01 +0.151 pp · T24 -0.389 pp · T28 +0.550 pp · T32 -0.349 pp · T40 -1.240 pp.

33.3 elapsed minutes across 66 job attempts.

<a id="native-flank-boundaries-result"></a>

## 2026-12-17 · 18:21 UTC | Can two flanks predict the native edges between them?

Measured result · [native-flank-boundaries](../threads/native-flank-boundaries.md) · [directional-continuity](../threads/directional-continuity.md) · [Source](../experiments/native-flank-boundaries/results.json)

18 of 52 sites support every comparison. No common sites in T17, T25

Error, edge signs and apparent width use common sites with equal region weights. Counts include every site. The original segmentation is unchanged.

0.0 minutes across 26 attempts. No new fits.

<a id="five-local-ranking-interpret"></a>

## 2026-12-17 · 18:22 UTC | Review the sampling result

Interpretation · [five-local-ranking](../threads/five-local-ranking.md) · [centerline-joint-t28-0](../threads/centerline-joint-t28-0.md) · [Source](../cycles/shared-readouts/sampling/interpretation.json)

Retain the incumbent and the signed mask decision. On nine reused drawings, spatial sampling failed both forecast predictions. Overlap Dice, precision and recall were 0.48551, 0.53976 and 0.52907. Candidate-minus-control differences in that order were −0.00256, −0.00631 and −0.00320 against the incumbent, and +0.04966, +0.09334 and +0.02166 against the archive. The ordered regrouping control also beat spatial sampling on all three measures (−0.00211, −0.00486, −0.00541). Removing course supervision likewise beat spatial sampling on Dice by 0.00094. Only two of five regions gained Dice, and every leave-one-region-out mean remained negative.

Protected T40 had the largest regional overlap losses against the incumbent in Dice (−0.01240), precision (−0.01212) and recall (−0.00908) considered jointly. Dice trailed ordered sampling by 0.01056 and even the archive by 0.04002. T46 lost 0.01960 Dice. Both T40 drawings lost Dice despite regional omission shortening by 5.81 nm. Only T28 passed the overlap recovery check, short of two required regions. Its recall gain of 0.01535 cost 0.01649 precision, and its 169.13 nm omission reduction dominated the mean.

All five changed-weight assignments passed. Spatial concentration fell to approximately 0.00030 versus 0.19–0.21 for ordered and incumbent weighting. Weight distributions and marked supervision were preserved, but weighted teacher logits fell by 1.512–1.925 against ordered sampling. Easier negatives could explain the differences. One ordered partition provides limited evidence about incidental regrouping. Admission justified testing, independently of the failed forecast.

Matching training recall within 0.000002 left overlap Dice, precision and recall differences of −0.00380, −0.00912 and +0.00036 against the incumbent. T40 still lost 0.00970 Dice. Original-grid matched differences were −0.00412, −0.01080 and +0.00062. Threshold adjustment did not resolve the precision deficit. Original-grid primary Dice fell 0.00469 despite two recovery checks passing. Original-to-overlap effects changed for P (+0.00215 to −0.00611), Q10 (+0.05992 to −0.09659) and omission (−13.04 to −41.91 nm). Err worsened on both grids, while R and F declined. These exploratory results establish neither efficacy nor independent transfer.

Does spatial dispersion preserve precision when negative difficulty is held fixed? Reassign existing weights within narrow training-only teacher-logit strata, compare spatial allocation with repeated randomized partitions preserving group sizes, and require verified dispersion, matched difficulty and T40 protection before interpreting recovery.

<a id="five-local-ranking-followup"></a>

## 2026-12-17 · 18:22 UTC | Follow the sampling evidence

Valency review · [five-local-ranking](../threads/five-local-ranking.md) · [centerline-joint-t28-0](../threads/centerline-joint-t28-0.md) · [Source](../cycles/shared-readouts/sampling/followup/review.json)

Retain the incumbent and signed mask decision. Test whether spatial dispersion improves drawn-overlap Dice without sacrificing precision when teacher-estimated negative difficulty is matched. The previous allocation substantially lowered weighted teacher logits, leaving this mechanism unresolved. Error-guided segmentation and pathology mining reports support taking difficulty seriously. None establishes a benefit from dispersion at fixed difficulty.

The strongest contrary evidence is local. Ordered regrouping beat dispersion on all three overlap measures. Both T40 drawings lost Dice despite shorter regional omissions, and recall matching left a 0.00912 precision deficit against the incumbent. T28 alone drove much of the apparent omission benefit. Published mining successes also challenge any assumption that difficult negatives inherently damage performance. Their anatomy, labels, endpoints and bundled interventions preclude effect-size transfer. Teacher logits proxy difficulty imperfectly. Undrawn structures can be genuine positives, so measured precision cannot establish biological false-positive rates. Nine reused drawings support exploratory paired comparisons only.

Within each training fold and image, freeze incumbent teacher logits and bin eligible negative pixels into intervals of width 0.05 logit. Redistribute the existing weights within each interval to minimize spatial concentration using the previous spatial statistic. Preserve each interval's weight multiset, marked supervision and signed mask. Leave singleton bins unchanged. Freeze all other training and inference settings.

At matched difficulty, dispersion will improve equal-region mean overlap Dice against both the incumbent and randomized regrouping while preserving precision and recall, including in protected T40.

Use 20 prespecified random partitions within the same strata, preserving spatial-arm group sizes and applying the same weight assignment rule. Pair initialization, training order and augmentation across arms. Average randomized results within drawing before regional aggregation. Use fixed incumbent thresholds and report original-grid sensitivity separately.

After admission, reject if against either comparator mean overlap Dice gain is ≤0, precision or recall gain is <0, fewer than three of five regions gain Dice, either T40 drawing loses Dice, or any leave-one-region-out mean Dice gain is ≤0. Reject grid robustness if original-grid mean Dice gain is ≤0 against either comparator.

Existing clean images and incomplete drawings suffice conditionally. Verify fold isolation, recoverable eligible-pixel weights, coordinates, training-only logits and reproducible incumbent scoring. Before scoring require exact weight and supervision preservation, absolute weighted mean logit difference ≤0.01 against each control per fold, and at least 50% lower spatial concentration than the randomized median in every fold. These are proposed admission thresholds. If infeasible, defer for adequate within-stratum spatial variation. Independent efficacy and true negative assessment require fresh, exhaustively adjudicated regions.

<a id="native-flank-boundaries-interpretation"></a>

## 2026-12-17 · 18:23 UTC | Can two flanks predict the native edges between them?

Interpretation · [native-flank-boundaries](../threads/native-flank-boundaries.md) · [directional-continuity](../threads/directional-continuity.md) · [Source](../cycles/flank-boundaries/boundaries/interpretation.json)

Unresolved. Only 18 of 52 windows supported a common comparison, and two fields had none. The prespecified region-weighted effects on image error and transition support are therefore unavailable. Across all windows, the sloping band yielded 18 supported pairs (0.346), versus 5 (0.096) for gradients and 16 (0.308) for flat selection. The respective differences were +13 (+0.250) and +2 (+0.038). Availability was 52, 19 and 50, respectively. The line-only control covered all 52 and predicts no transitions. The supported-count condition was met, but efficacy remains unresolved.

The forecast broke down locally. In one evaluable region, error decreased by 5.000 grey levels against gradients, 1.645 against flat selection and 10.466 against line only, yet joint support fell by 0.250 against both band controls. In another region, error increased by 0.687 against flat selection despite joint support increasing by 0.167. These reversals undermine the expectation that better profile prediction consistently accompanies better edge placement. They do not constitute a signed aggregate failure.

A local background slope could separate gradual intensity variation from abrupt dark-band transitions, improving endpoint selection. The common affine readout isolates the contribution of selection. The strongest alternative is that spatially correlated neighbouring tissue produces a persistent dark structure across both flanks and the reserved centre. A broad fitted band could predict that structure and both transition signs even where the intended anatomical course is absent. Differential abstention also makes the supported-count advantage difficult to attribute to localization.

Recognition was fixed. Earlier overlap gains accompanied worse contrast fidelity. Native intensity prediction and adjacent-pixel transition signs assess image evidence only. Previously examined windows selected for bilateral support cannot establish generalization, anatomical identity, perpendicular thickness or genuine interruptions.

Does slope-based selection preferentially recover the intended structure when adjacent dark tissue competes for the same boundaries? Prospectively sample independent fields with blinded anatomical tracing from serial sections. Freeze recognition, flank distances, search bounds and readout. Compare all four estimators on reserved profiles and independently assess whether predicted pairs bracket the traced structure or a neighbour. Prespecify field coverage, retain abstentions and require common comparisons in every field. A selective gain in target localization under background asymmetry would support the mechanism. Gains confined to neighbouring structures would favor the alternative.

<a id="native-flank-boundaries-followup"></a>

## 2026-12-17 · 18:24 UTC | Flank-only native profile prediction · propose

Literature review · [native-flank-boundaries](../threads/native-flank-boundaries.md) · [directional-continuity](../threads/directional-continuity.md) · [Source](../cycles/flank-boundaries/boundaries/followup/review.json)

Test whether a coherent neighbouring dark band captures the apparent edge estimator more often than an equally dark but spatially incoherent distractor. Biological TEM reconstruction uses continuity cues alongside human proofreading and encounters ambiguous locations (18834903). This motivates a controlled susceptibility test. Neither abstract establishes the proposed effect.

The strongest local counterevidence is that better intensity prediction coincided with worse transition support, and the reverse also occurred. Only 18 of 52 windows supported the previous common comparison. Continuity may genuinely recover obscured structure. Beam orientation changes fine-structure visibility, and serial sectioning can lose material (13242595), so even serial continuity is an imperfect anatomical reference. Neural reconstruction results supply neither lung-specific accuracy nor transferable effect sizes. Existing drawings cannot establish neighbour identity or label undrawn tissue as negative.

Freeze the existing estimator and recognition. On clean images, select drawn segments with an unambiguous baseline apparent pair using a rule fixed before perturbation. Add a synthetic competing dark band at a known lateral offset within the search range, leaving the original pair untouched. Compare longitudinally coherent and incoherent versions. This tests susceptibility to imposed competition without rerunning the slope-selection comparison.

Use identical distractor cross-sections and the same multiset of lateral offsets in both versions. Order offsets smoothly for the coherent version and randomly permute them for the incoherent version, fixing the evaluation-centre offset. Match intensity, width and modified pixel count. Include an unchanged image. Count a switch only when both endpoints fall within one native pixel of their imposed counterparts and outside the baseline tolerances. Retain abstentions as nonswitches and report them separately. Average paired switch-rate differences equally across fields.

Coherent distractors will cause more complete switches from the baseline pair to the imposed pair than incoherent distractors.

Reject the directional prediction on the tested images if the field-weighted coherent minus incoherent switch rate is zero or negative. Declare the test inconclusive if any prespecified field lacks eligible pairs, the unchanged control fails to reproduce baseline endpoints, or differential abstention alone can account for the positive difference.

Verify access to native clean pixels, registered drawing fragments, a reproducible frozen estimator and sufficient nonoverlapping search space in every field. Freeze eligibility, offsets, permutation seeds and field membership before scoring. Existing material conditionally supports this image-level stress test. Independent blinded anatomical references and new fields remain necessary to establish natural neighbour misidentification or generalization.

<a id="five-split-ranking-screening"></a>

## 2026-12-17 · 18:24 UTC | Do separate depth projections and local ranks reinforce each other?

Evidence review · [five-split-ranking](../threads/five-split-ranking.md) · [centerline-joint-t28-0](../threads/centerline-joint-t28-0.md) · [five-split-depth](../threads/five-split-depth.md) · [five-local-ranking](../threads/five-local-ranking.md) · [Source](../cycles/shared-readouts/interaction/screening.json)

Representation changed Dice by +2.966 pp. The required comparisons failed against overlap-late.

Sampling changed Dice by -0.256 pp. The required comparisons failed against overlap-centerline-course-depth-examples-head, overlap-centerline-depth-examples-head, overlap-ordered.

<a id="native-flank-boundaries-inputs"></a>

## 2026-12-17 · 18:28 UTC | Excluded by the acquisition rule · Can two flanks predict the native edges between them?

Source decision · [native-flank-boundaries](../threads/native-flank-boundaries.md) · [Source](../cycles/flank-boundaries/boundaries/followup/inputs.json)

The investigation requires fabricated competing bands and imposed offsets that alter acquired pixels. Matching and permuting those distractors does not remove their fabricated origin. The unchanged images and baseline measurements are permissible, but the synthetic competition violates the stated input restrictions. Independent anatomical references and new fields are needed only for later claims and are excluded.

Use only supplied acquisitions, their annotations and verifiable products derived from those observations. Never create artificial training or test material, introduce competing anatomy, simulate an acquisition, supply missing labels or substitute another dataset. Ranking a score map, assigning weights, withholding observed data and shuffling an existing control are allowed. A virtual section must trace to acquired contours. Additional evidence needed only for a later biological claim is not a dependency of an exploratory measurement.

<a id="five-split-depth-inputs"></a>

## 2026-12-17 · 18:28 UTC | Needs additional evidence · Can one head use two depths without losing T40?

Source decision · [five-split-depth](../threads/five-split-depth.md) · [Source](../cycles/shared-readouts/representation/followup/inputs.json)

The missing assignment record is consequential because reproducing the frozen inputs requires recovering the original assignments. The proposal does not establish whether they can be recovered from supplied observations or verifiable derived products. Inventing assignments would be impermissible. The marked gaps must already exist. Independent adjudicated tracing is needed only for subsequent claims.

Use only supplied acquisitions, their annotations and verifiable products derived from those observations. Never create artificial training or test material, introduce competing anatomy, simulate an acquisition, supply missing labels or substitute another dataset. Ranking a score map, assigning weights, withholding observed data and shuffling an existing control are allowed. A virtual section must trace to acquired contours. Additional evidence needed only for a later biological claim is not a dependency of an exploratory measurement.

<a id="five-local-ranking-inputs"></a>

## 2026-12-17 · 18:29 UTC | Eligible for a feasibility check · Can local ranks recover recall without losing the T40 gain?

Source decision · [five-local-ranking](../threads/five-local-ranking.md) · [Source](../cycles/shared-readouts/sampling/followup/inputs.json)

The investigation requires recoverable training-only logits and existing pixel weights with sufficient spatial variation to satisfy every fold’s admission thresholds. Redistribution and randomized controls use observed data without fabricating examples. Fresh adjudicated regions are needed only for later independent efficacy and true negative claims, so they are not experimental dependencies.

Use only supplied acquisitions, their annotations and verifiable products derived from those observations. Never create artificial training or test material, introduce competing anatomy, simulate an acquisition, supply missing labels or substitute another dataset. Ranking a score map, assigning weights, withholding observed data and shuffling an existing control are allowed. A virtual section must trace to acquired contours. Additional evidence needed only for a later biological claim is not a dependency of an exploratory measurement.

<a id="matched-dispersion-bound-registration"></a>

## 2026-12-17 · 18:39 UTC | Can weights be spread within narrow teacher-score intervals enough to justify the proposed training contrast?

Registration · [matched-dispersion-bound](../threads/matched-dispersion-bound.md) · [five-local-ranking](../threads/five-local-ranking.md) · [Source](../cycles/difficulty-check/registration.json)

Mean training logits changed by -2.026 to -1.599 across the folds.

The proposed weights must stay within intervals of width 0.05 logit.

Concentration must fall by at least 50% against the randomized median in every fold.

<a id="late-gap-inventory-registration"></a>

## 2026-12-17 · 18:39 UTC | Do the same two frozen heads produce measurable internal omissions in both training and held fields?

Registration · [late-gap-inventory](../threads/late-gap-inventory.md) · [five-split-depth](../threads/five-split-depth.md) · [Source](../cycles/omission-check/registration.json)

The strongest frozen average beat the registered split on both grids.

The omission metric includes chain ends and fully missed chains.

Verify two recovered neighbours around each internal span on both grids, including T28.

<a id="five-local-references-result"></a>

## 2026-12-17 · 18:46 UTC | Can annotated local references recover the correct course?

Measured result · [five-local-references](../threads/five-local-references.md) · [centerline-joint-t28-0](../threads/centerline-joint-t28-0.md) · [five-split-depth](../threads/five-split-depth.md) · [Source](../experiments/five-local-references/results.json)

Recovered recall and route preference in no target region. Failed Dice comparisons · overlap-archive, overlap-centerline-course-depth-examples-head, overlap-centerline-course-depth-head, overlap-late, overlap-paired, overlap-rank.

Compared with overlap-centerline-course-depth-head · 48.08% → 36.64% Dice (-11.440 pp, -23.80% relative).

Compared with overlap-late · 52.30% → 36.64% Dice (-15.668 pp, -29.96% relative).

Compared with overlap-archive · 43.59% → 36.64% Dice (-6.949 pp, -15.94% relative).

Compared with overlap-mean · 31.75% → 36.64% Dice (+4.883 pp, +15.38% relative).

Compared with overlap-shift · 16.02% → 36.64% Dice (+20.617 pp, +128.70% relative).

Compared with overlap-paired · 48.67% → 36.64% Dice (-12.037 pp, -24.73% relative).

Compared with overlap-rank · 48.94% → 36.64% Dice (-12.306 pp, -25.14% relative).

Compared with overlap-nearest · 20.48% → 36.64% Dice (+16.152 pp, +78.85% relative).

Compared with overlap-centerline-course-depth-examples-head · 48.81% → 36.64% Dice (-12.171 pp, -24.94% relative).

22.2 minutes across 130 attempts. No new fits.

<a id="matched-dispersion-bound-result"></a>

## 2026-12-17 · 18:47 UTC | Training weight feasibility

Measured result · [matched-dispersion-bound](../threads/matched-dispersion-bound.md) · [five-local-ranking](../threads/five-local-ranking.md) · [Source](../experiments/matched-dispersion-bound/results.json)

The required reduction is impossible in T01, T24, T28, T32, T40.

These are conservative bounds on training weights. No segmentation changed.

Held group · Original · Lower bound · Upper bound · Max reduction · Ruled out

T01 · 0.21045 · 0.20826 · 0.21264 · 2.06% · Yes

T24 · 0.19698 · 0.19434 · 0.19961 · 2.64% · Yes

T28 · 0.19774 · 0.19529 · 0.20018 · 2.44% · Yes

T32 · 0.19993 · 0.19739 · 0.20247 · 2.51% · Yes

T40 · 0.19465 · 0.19218 · 0.19712 · 2.50% · Yes

5 job attempts and 15.06 CPU seconds. No new fits.

<a id="five-local-references-interpretation"></a>

## 2026-12-17 · 18:47 UTC | Can annotated local references recover the correct course?

Interpretation · [five-local-references](../threads/five-local-references.md) · [centerline-joint-t28-0](../threads/centerline-joint-t28-0.md) · [five-split-depth](../threads/five-split-depth.md) · [Source](../cycles/training-references/references/interpretation.json)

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

Late depth averaging gave the strongest result. Complementary classifier depths may preserve spatial discrimination that equal weighting with noisy prototype similarities dilutes. The loss against ranking alone implicates retrieval even under matched normalization. Cutoff selection alone cannot explain lower P.

Spatial alignment and nearest selection improved recognition relative to shifted and mean references. Against the weighted classifier, Dice, precision and recall fell in every region. In the three triggered regions P changed by +2.88, −3.23 and +6.07 points while omission lengthened by 98.47, 51.58 and 78.94 nm, respectively. The other two regions also lost P and lengthened omission by 349.63 and 211.61 nm.

Common fixed-area recovery and native image-edge error comparisons are unavailable. Recognition of drawn courses leaves native edge placement unresolved. Reused drawings, sparse route credits, unadjudicated negatives and one field without matching pitch limit inference about generalization, anatomy and membrane width.

Does retrieval add native edge evidence beyond complementary depths? On independent acquisition regions, compare frozen depth averaging with and without aligned retrieval and a shifted retrieval control at identical predicted area. Prespecify lower native edge error and shorter omission against both controls, using blinded independent boundary annotations and retaining route preference as a recognition endpoint.

<a id="five-local-references-followup"></a>

## 2026-12-17 · 18:48 UTC | Local examples from training drawings · propose

Literature review · [five-local-references](../threads/five-local-references.md) · [centerline-joint-t28-0](../threads/centerline-joint-t28-0.md) · [five-split-depth](../threads/five-split-depth.md) · [Source](../cycles/training-references/references/followup/review.json)

Test whether spatially coherent reference matches can resolve ambiguous classifier rankings. Patch querying supports candidate discovery, while non-local correlation suggests that relationships among matches may help distinguish continuous structures. The strongest counterevidence is local. Previous fusion lost 15.67 Dice points and 9.97 route-preference points against late depth averaging. Even where route preference improved against the weighted classifier, omission lengthened. Better retrieval alignment alone therefore provides little justification for another additive fusion test.

Volume retrieval, learned instance embeddings and recursive neuronal boundary networks establish neither the proposed mechanism nor its expected magnitude in lung TEM. Existing clean images and incomplete drawings support an exploratory paired recognition test on marked courses. They cannot establish native edge accuracy, specificity on unlabeled tissue, membrane width or independent generalization.

Freeze late depth averaging and the reference library. Within each region, permit exchanges only between pixels immediately above and below the baseline area cutoff, using a band containing 5% of image pixels on each side. Rank these pixels by the fraction of their eight neighbors whose nearest reference patch belongs to the same reference image and preserves the query displacement within one feature-grid step. Keep the original classifier rank for ties. This tests correspondence consistency without adding similarity scores.

Compare unchanged frozen depth averaging and identical reranking after randomly permuting reference coordinates within each reference image, preserving match identities, similarities and image membership. Use 100 predetermined permutations and their median endpoint per region. Freeze area budgets, drawing tolerance, route scoring and tie rules before inspecting outcomes. Exclude target-region references in every arm.

At identical predicted area, coherent reranking will shorten the longest missed drawn-course run and increase existing route preference against both controls in at least three of five regions, with no decrease in pooled drawn-course recall against either control.

Reject if fewer than three of five regions show both strict improvements against both controls simultaneously, or if pooled drawn-course recall falls below either control. Count ties as failures. Measure missed runs in native pixels within each region to avoid assuming matching pitch.

Verify recoverable reference coordinates, common feature grids, region-disjoint reference provenance, frozen classifier maps and five regions with evaluable drawn routes. Defer if any are unavailable. The 5% band and decision thresholds are proposed design choices. Independent acquisition regions and blinded boundary annotations remain necessary for a subsequent native-edge claim.

<a id="five-local-references-inputs"></a>

## 2026-12-17 · 18:48 UTC | Eligible for a feasibility check · Can annotated local references recover the correct course?

Source decision · [five-local-references](../threads/five-local-references.md) · [Source](../cycles/training-references/references/followup/inputs.json)

The investigation requires recoverable reference matches and classifier maps linked to supplied images and drawn routes across five regions. Permuting existing coordinates produces a derived control without fabricating examples. Independent acquisition regions and blinded boundary annotations are reserved for a subsequent claim and are not required for this exploratory measurement.

Use only supplied acquisitions, their annotations and verifiable products derived from those observations. Never create artificial training or test material, introduce competing anatomy, simulate an acquisition, supply missing labels or substitute another dataset. Ranking a score map, assigning weights, withholding observed data and shuffling an existing control are allowed. A virtual section must trace to acquired contours. Additional evidence needed only for a later biological claim is not a dependency of an exploratory measurement.

<a id="matched-dispersion-bound-assessment"></a>

## 2026-12-17 · 18:49 UTC | Training weight feasibility · close

Reassessment · [matched-dispersion-bound](../threads/matched-dispersion-bound.md) · [five-local-ranking](../threads/five-local-ranking.md) · [Source](../cycles/difficulty-check/assessment.json)

Close the exact proposal as infeasible on acquired data. The concentration reduction cannot exceed 2.06% in T01, 2.64% in T24, 2.44% in T28, 2.51% in T32 or 2.50% in T40. Every fold independently rules out the required 50%. The frozen release checks establish the training routing, original weights, teacher states and hashes, sampled coordinates, labels, scores and prior assignments underlying the bound.

Even granting an optimal spatial assignment and the largest possible randomized median, every fold has L > 0.5H. The bound generously permits incompatible weight choices and exchanges across bin boundaries. Neither better optimization nor favorable random partitions can rescue the experiment. Ordered regrouping previously won all three overlap measures. Both T40 drawings lost Dice, recall matching retained a 0.00912 precision deficit, and T28 drove much of the omission benefit.

The acquired images, incomplete drawings and marked supervision support the feasibility assessment. Actual candidate allocations, 20 randomized controls, logit matching, incumbent scoring reproduction and within-drawing randomized averages are not established by these bounds. Their absence cannot reverse the failed necessary condition. Dispersion efficacy remains unresolved. A marked omission establishes no anatomical interruption, and incomplete drawings cannot establish biological false-positive rates.

Record the five-fold infeasibility result in the sampling thread, retain the incumbent and signed mask decision, and withhold all 105 proposed fits. Stop under the original design and thresholds.

<a id="depth-pair-cost-trigger"></a>

## 2026-12-17 · 19:02 UTC | How much work does an independent pairing cost?

Evidence review · [depth-pair-cost](../threads/depth-pair-cost.md) · [five-split-depth](../threads/five-split-depth.md) · [Source](../cycles/depth-pairing/trigger.json)

Original grid · Late average 50.69% Dice. Change against the middle head +2.578 pp, final head +4.934 pp and split head +0.582 pp.

Overlap grid · Late average 52.30% Dice. Change against the middle head +3.497 pp, final head +4.914 pp and split head +0.531 pp.

Regions beating both constituents on both grids · T01, T24, T32.

<a id="depth-pair-cost-registered"></a>

## 2026-12-17 · 19:02 UTC | How much work does an independent pairing cost?

Registration · [depth-pair-cost](../threads/depth-pair-cost.md) · [five-split-depth](../threads/five-split-depth.md) · [Source](../cycles/depth-pairing/pilot/registration.json)

Ten archived heads and six training maps. No held prediction or new fit.

<a id="late-gap-inventory-result"></a>

## 2026-12-17 · 19:07 UTC | Internal omissions in marked chains

Measured result · [late-gap-inventory](../threads/late-gap-inventory.md) · [five-split-depth](../threads/five-split-depth.md) · [Source](../experiments/late-gap-inventory/results.json)

Internal omissions were verified in both partitions on both grids.

Distinct bounded spans along marked chains. Training fields recur in different folds. The counts establish eligibility only. They do not identify anatomical interruptions.

Held group · Partition · original · overlap

T01 · Training · 83 · 91

T01 · Evaluation · 118 · 129

T24 · Training · 252 · 221

T24 · Evaluation · 31 · 20

T28 · Training · 257 · 227

T28 · Evaluation · 50 · 47

T32 · Training · 167 · 158

T32 · Evaluation · 43 · 38

T40 · Training · 226 · 193

T40 · Evaluation · 51 · 49

14 job attempts and 956.09 CPU seconds. No new fits.

<a id="late-gap-inventory-assessment"></a>

## 2026-12-17 · 19:08 UTC | Internal omissions in marked chains · investigate

Reassessment · [late-gap-inventory](../threads/late-gap-inventory.md) · [five-split-depth](../threads/five-split-depth.md) · [Source](../cycles/omission-check/assessment.json)

The supplied audit resolves the assignment concern. All fifteen routed fits retained their recorded parent weights. Both original classifier state hashes are recorded per fold. Late averaging uses the two parent logits before thresholding. No reassignment or reconstruction is needed. The audit confirms frozen provenance, separated training and evaluation, calibration, registered drawings, physical scales and signed masks. Distinct bounded marked omissions occur in every fold and partition on both grids. T28 has 50 original and 47 overlap held spans, with training coverage confirmed. The acquired images and drawings support investigating intensity profiles, training-only correction and calibration. The controls are derivable from the frozen inputs.

Intensity alone may explain any improvement. Constant late averaging already beat the split by 0.00531 Dice and 0.03230 precision. T28 lost 308.82 nm despite improved precision, matched-recall Dice fell 0.03168, and reversed assignment slightly improved Dice. Late averaging itself increased mean longest omission by 71.34 nm versus the middle readout. None establishes a directional advantage.

The inventory establishes eligibility only. Bounded marked omissions need not be short, directionally aligned, intensity-supported or anatomically continuous. They provide no evidence of a real anatomical interruption. The nine reused drawings cannot establish independent efficacy, connectivity, false-bridge rates or noise robustness.

Register a separate controlled protocol for the exact proposed correction. The completed audit authorizes no fit. Preserve frozen inputs, training-only parameter selection and calibration, unchanged late averaging and the equal-budget intensity-only control. Match training recall within 0.000001. Against either control on either grid, close for nonnegative mean regional, T28 or any leave-one-region-out omission difference, negative overlap Dice difference or negative matched-training-recall evaluation recall difference. Preserve every failure without threshold rescue.

<a id="depth-pair-cost-result"></a>

## 2026-12-17 · 19:13 UTC | How much work does an independent pairing cost?

Measured result · [depth-pair-cost](../threads/depth-pair-cost.md) · [five-split-depth](../threads/five-split-depth.md) · [Source](../experiments/depth-pair-cost/results.json)

The rehearsal verified 6 operating points. The projected 100 fits and 900 held score planes fit within the allowance.

Projected from T01 training only. Extrapolated storage includes ledger and receipt copies. The first training field supplies the measured proposal and assessment sizes.

Resource · Estimate · With margin · Allowance

CPU hours · 6.01 · 9.01 · 54.00

Elapsed hours · 6.04 · 9.06 · 24.00

GB · 15.29 · 22.93 · 64.00

7 attempts · 302.6 CPU seconds · 310.1 elapsed seconds · 102,393,978 local bytes.

<a id="correspondence-capacity-proof"></a>

## 2026-12-17 · 19:13 UTC | Can the proposed equal-area exchange draw its registered band from the frozen late masks?

Feasibility · [correspondence-capacity](../threads/correspondence-capacity.md) · [five-local-references](../threads/five-local-references.md) · [Source](../cycles/correspondence-capacity/check.json)

The required band exceeds both selection budgets in every region.

Pixel counts favor the proposal by rounding the band down and available area up. Both controls remain untested. There is no effect estimate.

Region · Routes · Band per side ≥ · Selected · Shortfall · Fixed-area shortfall

T01 · 127 · 629,145 · 248,384 · 380,761 · 377,486

T24 · 17 · 209,715 · 130,581 · 79,134 · 125,828

T28 · 31 · 209,715 · 99,810 · 109,905 · 125,828

T32 · 34 · 419,430 · 199,858 · 219,572 · 251,657

T40 · 29 · 419,430 · 137,326 · 282,104 · 251,657

<a id="correspondence-capacity-review"></a>

## 2026-12-17 · 19:13 UTC | Can the proposed equal-area exchange draw its registered band from the frozen late masks?

Reassessment · [correspondence-capacity](../threads/correspondence-capacity.md) · [five-local-references](../threads/five-local-references.md) · [Source](../cycles/correspondence-capacity/assessment.json)

The controller’s infeasibility decision is correct. A symmetric 5% band requires at least floor(N/20) pixels on each side. The selected side binds in all nine fields and all five regions. Even rounding the requirement down, deployed regional shortfalls are T01 380,761, T24 79,134, T28 109,905, T32 219,572 and T40 282,104 pixels, totaling 1,071,476. Even the closest field has only 130,581 of 209,715 required pixels. At fixed 2% area, rounding selection up gives 83,887 per field, still 125,828 short. Regional shortfalls total 1,132,456, or 1,132,452 with independent field rounding.

The strongest favorable evidence is that all 238 drawn routes are evaluable across five region-disjoint regions, with nine held traces and baseline route preference reaching 1.0 in T39. These support evaluation readiness but cannot supply the missing selected pixels. T39 also has no field-level headroom for strict preference improvement.

Correspondence consistency remains scientifically untested. Winner selection, view aggregation, matched coordinates, displacement, neighborhood handling and permutation assignment remain underspecified. Local verification is outstanding. Resolving these ambiguities cannot remove the arithmetic impossibility.

Close this exact proposal as infeasible before permutation. Zero of 100 permutations ran. Neither the predicted benefit nor its empirical rejection criterion was evaluated. No conclusion about native-edge accuracy follows.

<a id="five-depth-pairing-screen"></a>

## 2026-12-17 · 19:14 UTC | Does averaging two depths beat two heads at one depth?

Cost review · [five-depth-pairing](../threads/five-depth-pairing.md) · [five-split-depth](../threads/five-split-depth.md) · [depth-pair-cost](../threads/depth-pair-cost.md) · [Source](../cycles/depth-pairing/pairing/screening.json)

Original grid · Late average 50.69% Dice. Change against the middle head +2.578 pp, final head +4.934 pp and split head +0.582 pp.

Overlap grid · Late average 52.30% Dice. Change against the middle head +3.497 pp, final head +4.914 pp and split head +0.531 pp.

Regions beating both constituents on both grids · T01, T24, T32.

The rehearsal verified 6 operating points. The projected 100 fits and 900 held score planes fit within the allowance.

<a id="five-depth-pairing-review"></a>

## 2026-12-17 · 19:14 UTC | Does averaging two depths beat two heads at one depth?

Investigator · [five-depth-pairing](../threads/five-depth-pairing.md) · [five-split-depth](../threads/five-split-depth.md) · [depth-pair-cost](../threads/depth-pair-cost.md) · [Source](../cycles/depth-pairing/pairing/assignment.json)

The controlled protocol addresses a distinct attribution question. The released late blend beats M, F, split, reversed and early on both grids. Original/overlap Dice gains in percentage points are respectively 2.578/3.497, 4.934/4.914, 0.582/0.531, 0.841/0.420 and 1.138/0.959. T01, T24 and T32 satisfy the common-region trigger. Matched supervision and schedules support the comparison. Both same-depth ensembles, crossed orientations, shared schedules and singles adequately control for ordinary ensembling. The training pilot and margin-inclusive reservation of 32,429 CPU seconds, 32,629 wall seconds and 22,929,155,310 bytes fit the caps for 100 fits.

Across five fresh schedule pairs, complementary depth information will produce positive mean overlap Dice C − (U + V)/2, with a positive lower 95% Student interval limit and C strictly above both U and V. C averages separately scored crossed maps.

T28 loses 2.178/0.176 Dice points against M and lengthens omission by 396.44/174.80 nm despite improved overlap precision. Mean overlap omission increases 71.34 nm. T40 loses 1.279 original Dice points against F and 1.553 overlap points against split. Removing T32 reverses the original advantage over split. Ordinary ensemble diversity or precision gains masking lost coverage could explain the apparent benefit.

A nonpositive primary mean contradicts the prediction. A positive mean whose interval includes zero remains unresolved. Require superiority over both rivals, positive balanced means on both grids, three common regions and every leave-one-region-out mean. Withhold advancement for longer mean or T28 omission versus U or the M-single mean on either grid, lower held recall versus U after training-recall matching, or missing decision evidence.

Admission supports a controlled exploratory comparison conditional on nine reused drawings. Five schedule pairs measure optimization variability. They cannot establish generalization, true anatomical boundaries or superiority to a wider single model. The supplied audit supports the trigger, but raw count triples were unavailable for independent reconstruction.

<a id="five-depth-pairing-registered"></a>

## 2026-12-17 · 19:14 UTC | Does averaging two depths beat two heads at one depth?

Registration · [five-depth-pairing](../threads/five-depth-pairing.md) · [five-split-depth](../threads/five-split-depth.md) · [depth-pair-cost](../threads/depth-pair-cost.md) · [Source](../cycles/depth-pairing/pairing/registration.json)

100 reserved fits and 69,120 updates. Ten fixed schedules.

500 training cutoffs and 900 sealed planes.

The original schedule contributes no estimate. All outer groups must finish before scoring.

<a id="five-directional-gaps-screening"></a>

## 2026-12-17 · 19:39 UTC | Do opposing tips recover more marked membrane than intensity alone?

Evidence review · [five-directional-gaps](../threads/five-directional-gaps.md) · [five-split-depth](../threads/five-split-depth.md) · [late-gap-inventory](../threads/late-gap-inventory.md) · [Source](../cycles/late-correction/interruptions/screening.json)

All five exclusion folds have bounded marked omissions in training and evaluation on both grids.

T28 · 50 on original, 47 on overlap.

The signed routing audit recovered both unchanged heads. No examples changed weights.

Each training fold sets one physical rule and fits one shared strength.

<a id="five-directional-gaps-assignment"></a>

## 2026-12-17 · 19:39 UTC | Assess Do opposing tips recover more marked membrane than intensity alone?

Investigator · [five-directional-gaps](../threads/five-directional-gaps.md) · [five-split-depth](../threads/five-split-depth.md) · [late-gap-inventory](../threads/late-gap-inventory.md) · [Source](../cycles/late-correction/interruptions/assignment.json)

Admit the controlled exploratory comparison. Endpoint direction adds a distinct test beyond depth mixing and native contrast. Late averaging reached 52.30% overlap Dice, gaining 3.497 percentage points over the middle head while increasing mean longest omission by 71.34 nm. T28 lost 396.44 nm on the original grid and 174.80 nm on overlap. T32 and T40 also lost extent on both grids. The audit resolved assignment provenance and confirmed registered inputs, training separation and bounded misses throughout, including 50/47 held T28 spans. Frozen late averaging and equal-budget intensity-only correction adequately control the comparison. Preserve the shared training-only increment, calibration and prediction lock.

Opposing aligned tips will preferentially recover marked internal gaps beyond intensity alone, strictly shortening mean regional, T28 and every leave-one-region-out mean longest omission against both controls on both grids, while preserving overlap Dice and matched-training-recall held recall.

Intensity alone may select the same useful pixels. The earlier split lost 308.82 nm on T28 despite improved precision, and matched-recall Dice fell 0.03168. Late averaging beat the split by 0.00531 Dice and 0.03230 precision, while reversed assignment slightly improved Dice. A dark straight chord can also join unrelated fragments while missing a curved marked chain.

Close on any training recall residual above 0.000001 in absolute value, any nonnegative candidate-minus-control omission difference for the mean, T28 or any leave-one-region-out mean on either grid, any negative held recall difference at matched training recall on either grid, or any negative overlap Dice difference against either control. Retain terminal and whole-chain misses, null interventions and all failures without threshold rescue.

The inventory establishes bounded marked misses without establishing directional support or recoverability. Nine reused acquisitions across five regions permit exploratory comparison only. They cannot establish generalization, true anatomical boundaries, connectivity, false-bridge rates or acquisition robustness. No directional gain has yet been measured.

<a id="five-directional-gaps-registration"></a>

## 2026-12-17 · 19:39 UTC | Opposing endpoints and native contrast

Registration · [five-directional-gaps](../threads/five-directional-gaps.md) · [five-split-depth](../threads/five-split-depth.md) · [late-gap-inventory](../threads/late-gap-inventory.md) · [Source](../cycles/late-correction/interruptions/registration.json)

Opposing aligned tips will preferentially recover marked internal gaps beyond intensity alone, strictly shortening mean regional, T28 and every leave-one-region-out mean longest omission against both controls on both grids, while preserving overlap Dice and matched-training-recall held recall.

Compare paired results against unchanged late averaging and an otherwise identical intensity-only correction with the same training-selected pixel budget. Use identical frozen predictions, masks and physical distances on both grids. Calibrate each arm exclusively on training drawings under the registered operating rule and separately match training recall within 0.000001. Report all five regions and leave-one-region-out omission differences.

Close on any training recall residual above 0.000001 in absolute value, any nonnegative candidate-minus-control omission difference for the mean, T28 or any leave-one-region-out mean on either grid, any negative held recall difference at matched training recall on either grid, or any negative overlap Dice difference against either control. Retain terminal and whole-chain misses, null interventions and all failures without threshold rescue.

<a id="serial-frozen-depth-measured"></a>

## 2026-12-17 · 20:01 UTC | Do the TEM localization gains transfer to the marked serial face?

Measured result · [serial-frozen-depth](../threads/serial-frozen-depth.md) · [centerline-joint-t28-0](../threads/centerline-joint-t28-0.md) · [Source](../experiments/serial-frozen-depth/results.json)

Face 0031 · 0.00% primary Dice. The primary missed its joint rule.

block-12-original-vs-prior · Dice -6.85 pp · 458 marked pixels recovered, 69,862 lost.

block-12-overlap-vs-prior · Dice -8.54 pp · 19 marked pixels recovered, 70,945 lost.

block-6-original-vs-prior · Dice -9.26 pp · 0 marked pixels recovered, 71,501 lost.

block-6-overlap-vs-prior · Dice -9.26 pp · 0 marked pixels recovered, 71,501 lost.

depth-original · Dice -2.42 pp · 0 marked pixels recovered, 2,097 lost.

depth-overlap · Dice -0.73 pp · 0 marked pixels recovered, 575 lost.

grid-12 · Dice -1.69 pp · 51 marked pixels recovered, 1,573 lost.

grid-6 · Dice +0.00 pp · 0 marked pixels recovered, 0 lost.

Single marked SBF-SEM face. Changes are against the prior serial detector. These arms are separate from the five-region TEM ranking.

<a id="serial-frozen-depth-interpret"></a>

## 2026-12-17 · 20:02 UTC | Where did recognition transfer?

Interpretation · [serial-frozen-depth](../threads/serial-frozen-depth.md) · [centerline-joint-t28-0](../threads/centerline-joint-t28-0.md) · [Source](../cycles/serial-recognition/recognition/interpretation.json)

The registered prediction is falsified. Middle-block overlap scored zero Dice, precision and recall, predicting 107 pixels, all false positives (coverage 0.00000567). Against the evaluation-exposed prior, Dice fell 0.092634, precision 0.050798 and recall 0.525052, with 71,501 marked pixels lost and none recovered. Against final-block overlap, the respective losses were 0.007281, 0.026408 and 0.004222, with 575 lost and none recovered. Middle-block original spacing tied on all three scores, with zero lost or recovered and 147 false positives.

The positive Dice interaction of 0.016869 reflects a floor effect. Overlap hurt the final block by 0.016869 Dice, losing 1,573 marked pixels and recovering 51, while leaving middle-block Dice unchanged at zero. Reversing the depth contrast gives −0.016869. Switching from final to middle lost 0.024150 Dice at original spacing and 0.007281 with overlap, losing 2,097 and 575 marked pixels respectively without recovery. Even final-block original spacing gained 0.005144 precision over the prior at the cost of 0.509653 recall, losing 69,862 marked pixels and recovering only 458.

Modality-dependent contrast or texture shifts may suppress middle-layer responses below the frozen source cutoff. Across all six unlabeled fields, middle-block overlap coverage ranged from 0.00000085 to 0.00000694, versus 0.000829 to 0.002523 for final-block overlap. Both middle-block grids were consistently sparse. Overlap reduced middle-block area in four fields and increased it in two, while reducing final-block area in all six. The strongest alternative is cutoff miscalibration despite preserved feature discrimination.

The prior has already seen evaluation here. The six unlabeled fields establish sparsity only. One marked face cannot establish generalization, distinguish drawing conventions from modality effects, or certify tracked contour identity. Related pixels and folds provide no independent biological replication.

On independently marked serial faces, do frozen middle-block continuous scores retain comparable precision–recall area to final-block scores despite near-zero recall at the source cutoff? Preserved ranking would favor miscalibration, while consistently poorer ranking would support loss of discriminative information.

<a id="serial-frozen-depth-followup"></a>

## 2026-12-17 · 20:03 UTC | Serial recognition · defer

Literature review · [serial-frozen-depth](../threads/serial-frozen-depth.md) · [centerline-joint-t28-0](../threads/centerline-joint-t28-0.md) · [Source](../cycles/serial-recognition/recognition/followup/review.json)

The next hypothesis is that frozen middle-block scores retain useful target-domain discrimination comparable to final-block scores despite failure at the TEM cutoff. Cross-acquisition visual correspondences make this plausible (31603817). The strongest local counterevidence is that both middle-block grids recovered zero marked pixels, while final-block original spacing retained 2,097 that middle-block original spacing lost. Persistent sparsity across six fields strengthens concern about representation failure. The positive overlap interaction arose from deterioration in the final block and provides no evidence of middle-block recovery.

Encoder alignment and structural adaptation improved other EM tasks (1810.09734v2, 2305.02569v1), making genuine feature degradation a credible alternative. Neither establishes frozen ranking preservation in lung TEM to serial block-face imaging. Tissue, acquisition direction, resolution, structures and training interventions differ. No external effect size transfers. Incomplete drawings leave unmarked positives unknown, biasing measured precision and average precision. The exposed face cannot provide independent confirmation.

Replace the prior binary depth-by-overlap experiment with a paired continuous-score ranking diagnostic at fixed original spacing. Freeze both existing models and extract scores before thresholding. Compute non-interpolated average precision separately on each independently annotated face, then average paired differences within specimens and weight specimens equally. No retraining or target cutoff selection.

Use identical clean input regions, preprocessing, valid masks and annotation conventions for both models. Blind annotators to predictions. Exclude the exposed face from confirmation. Compare each ranking with within-face randomized scores and report source-cutoff recall separately. Preserve specimen grouping in uncertainty estimates.

Middle-block mean average precision will be within 0.02 absolute units of final-block performance or better, and both will exceed their face-specific positive-prevalence baselines. The 0.02 margin is a proposed local decision tolerance, independent of published effects.

Reject comparable ranking if the upper endpoint of a one-sided 95% specimen-bootstrap confidence interval for mean middle-minus-final average precision is below −0.02. Reject useful middle-block discrimination if the corresponding upper bound for middle-block average precision minus prevalence is at most zero. Otherwise require lower bounds above both respective margins to support the hypothesis, leaving intermediate results inconclusive. Comparable ranking alone cannot establish calibration.

Existing clean images support score extraction and distribution checks only. Obtain frozen continuous-score access, independently sampled held-out lung specimens with serial faces, exhaustive blinded positive and negative adjudication within predefined evaluation regions, and specimen identifiers. Prespecify a specimen count adequate for the decision margin using independent pilot variance. Defer confirmatory testing until these requirements are met.

<a id="censored-tem-ranking-screening"></a>

## 2026-12-17 · 20:13 UTC | Can visible flanks rank hidden TEM windows that contain a marked course?

Evidence review · [censored-tem-ranking](../threads/censored-tem-ranking.md) · [five-split-depth](../threads/five-split-depth.md) · [Source](../cycles/context-ranking/selection/screening.json)

W reached 5 of 36 slots (13.89% pooled, 17.50% with equal region weights).

No marked windows in T01, T28.

Late averaging scored 52.30% Dice on whole images. The hidden-window result is separate.

Censor all target bands together. Seal every ordering before reading any new outcome.

<a id="censored-tem-ranking-assignment"></a>

## 2026-12-17 · 20:13 UTC | Assess Can visible flanks rank hidden TEM windows that contain a marked course?

Investigator · [censored-tem-ranking](../threads/censored-tem-ranking.md) · [five-split-depth](../threads/five-split-depth.md) · [Source](../cycles/context-ranking/selection/assignment.json)

Admit the controlled exploratory comparison. The distinct question is whether reranking improves access to drawn marks under the unchanged review budget. The verified depth comparison meets eligibility. Late Dice was 0.5230, with gains of 0.0350 over middle, 0.0491 over final, 0.0053 over split, 0.0042 over reversed and 0.0096 over early. T01, T24 and T32 met the common regional criterion. W reached only 5/36 slots (13.89% pooled, 17.50% equal-region), with 521/15,660 marked pixels and no hits in T01 or T28. Replay recovered all 52 selections and censored hashes. The 144 drawn opportunities support paired comparison. Keep the 64 repeat opportunities descriptive. W remains the active control, middle and final diagnostic controls, and late versus W the sole primary.

At four slots per field, late will gain more hits than it loses against W, improve the equal-region mean, improve at least three regions and retain positive means after omitting each region, even under adverse cutoff ties.

T28 had no W hits, yet late lost 0.00176 Dice against middle and omission worsened by 174.8 nm. Censoring may remove the useful signal entirely. Even T32 showed 99.1 nm worse omission despite Dice gains against both heads. Late could discard existing hits while favoring easy regions. Report retained, lost and gained hits alongside each field’s retrospective opportunity ceiling.

Reject if any of the four strict conditions fails even with favorable per-field ties. Support only if all pass under adverse ties. Otherwise record unresolved tie sensitivity. Missing evidence or a broken lock leaves the comparison unresolved.

Whole-image Dice with visible targets cannot establish censored ranking performance. The reused drawings permit exploratory assessment of mark availability only. Empty windows cannot establish anatomical absence, and gains cannot demonstrate generalization, true boundaries or cross-modal advantage.

<a id="censored-tem-ranking-registration"></a>

## 2026-12-17 · 20:13 UTC | Rank censored TEM windows using opposing flanks

Registration · [censored-tem-ranking](../threads/censored-tem-ranking.md) · [five-split-depth](../threads/five-split-depth.md) · [Source](../cycles/context-ranking/selection/registration.json)

At four slots per field, late will gain more hits than it loses against W, improve the equal-region mean, improve at least three regions and retain positive means after omitting each region, even under adverse cutoff ties.

Keep each W winner fixed. Compare late averaging with W, middle and final rankings.

Reject if any of the four strict conditions fails even with favorable per-field ties. Support only if all pass under adverse ties. Otherwise record unresolved tie sensitivity. Missing evidence or a broken lock leaves the comparison unresolved.

<a id="five-directional-gaps-result"></a>

## 2026-12-17 · 20:21 UTC | Do opposing tips recover more marked membrane than intensity alone?

Measured result · [five-directional-gaps](../threads/five-directional-gaps.md) · [five-split-depth](../threads/five-split-depth.md) · [late-gap-inventory](../threads/late-gap-inventory.md) · [Source](../experiments/five-directional-gaps/results.json)

Original vs intensity · Dice +0.00202 pp, matched held recall +0.00237 pp, omission +0.00000 nm, T28 +0.00000 nm (+0.0040% relative Dice).

Original vs late · Dice +0.00073 pp, matched held recall -0.00043 pp, omission +0.00000 nm, T28 +0.00000 nm (+0.0014% relative Dice).

Overlap vs intensity · Dice +0.00000 pp, matched held recall -0.00067 pp, omission +0.00000 nm, T28 +0.00000 nm (+0.0000% relative Dice).

Overlap vs late · Dice +0.00047 pp, matched held recall +0.00005 pp, omission +0.00000 nm, T28 +0.00000 nm (+0.0009% relative Dice).

32 conditions failed. Marked omissions do not establish anatomical continuity.

Failed conditions · original/T28/directional/training_recall, original/T28/intensity/training_recall, original/late/region_mean_nm, original/late/T28_nm, original/late/without_T01, original/late/without_T24, original/late/without_T28, original/late/without_T32, original/late/without_T40, original/late/matched_recall, original/intensity/region_mean_nm, original/intensity/T28_nm, original/intensity/without_T01, original/intensity/without_T24, original/intensity/without_T28, original/intensity/without_T32, original/intensity/without_T40, overlap/late/region_mean_nm, overlap/late/T28_nm, overlap/late/without_T01, overlap/late/without_T24, overlap/late/without_T28, overlap/late/without_T32, overlap/late/without_T40, overlap/intensity/region_mean_nm, overlap/intensity/T28_nm, overlap/intensity/without_T01, overlap/intensity/without_T24, overlap/intensity/without_T28, overlap/intensity/without_T32, overlap/intensity/without_T40, overlap/intensity/matched_recall

18.8 minutes across 32 attempts. 5 training-only strengths.

<a id="five-directional-gaps-interpretation"></a>

## 2026-12-17 · 20:22 UTC | Do opposing tips recover more marked membrane than intensity alone?

Interpretation · [five-directional-gaps](../threads/five-directional-gaps.md) · [five-split-depth](../threads/five-split-depth.md) · [late-gap-inventory](../threads/late-gap-inventory.md) · [Source](../cycles/late-correction/interruptions/interpretation.json)

Close the directional recovery claim under the signed decision. On the original grid, directional correction changed Dice by +0.00000728 against late averaging and +0.00002019 against intensity alone. Corresponding held recall differences at matched training recall were −0.00000430 and +0.00002368. On the overlapping grid, Dice differences were +0.00000471 and 0, with matched held recall differences of +0.00000052 and −0.00000667. Mean longest omission, every regional omission and every leave-one-region-out mean changed by 0 nm against both controls on both grids. Route preference and faint-site differences were zero throughout.

The forecast required strictly shorter omissions throughout. None shortened. Both corrections exceeded the original-grid training recall tolerance of 0.000001, reaching 0.000001082 in the focal region. Matched held recall also declined against late averaging on the original grid and intensity alone on overlap. Overlap Dice passed both comparisons. Despite 50 and 47 bounded focal-region misses, neither correction selected a pixel there on either grid.

Opposing endpoint tangents were expected to identify membrane continuation beyond native intensity. On overlap, two internal chain sites gained coverage against late averaging, both requiring raised logits. Neither gained against intensity alone. No chain sites gained on the original grid, no terminal or whole-chain sites gained anywhere, and no sites were lost. The strongest alternative is that native contrast already identifies the useful pixels, while sparse proposals and straight chords exclude curved continuations. The focal-region abstention leaves recoverability there unresolved.

Recognition against nine reused drawings across five regions provides exploratory evidence only. Agreement with marked pixels cannot establish native edge support, anatomical continuity or false-bridge frequency. The experiment supplies no independent anatomical comparison. An absent intervention cannot establish efficacy or biological absence.

Can curvature-adaptive paths recover marked internal gaps beyond contrast alone without increasing false bridges? Compare curvature-constrained paths with equal-budget contrast-only paths, straight directional chords and frozen late averaging on independent acquisitions. Freeze calibration and proposal budgets before evaluation. Measure proposal coverage, longest omission, matched held recall and independently adjudicated false bridges on both grids. Assess native transverse intensity profiles separately from blinded anatomical tracing, retaining abstentions and terminal and whole-chain misses.

<a id="five-directional-gaps-followup"></a>

## 2026-12-17 · 20:23 UTC | Opposing endpoints and native contrast · propose

Literature review · [five-directional-gaps](../threads/five-directional-gaps.md) · [five-split-depth](../threads/five-split-depth.md) · [late-gap-inventory](../threads/late-gap-inventory.md) · [Source](../cycles/late-correction/interruptions/followup/review.json)

The prior directional claim remains closed. Every regional longest omission was unchanged on both grids. The only two newly covered chain sites against late averaging had no advantage against intensity alone. Focal abstention despite numerous bounded misses also implicates proposal coverage. The strongest alternative is that contrast and thresholding explain apparent recovery, consistent with the bundled gap-closing method in 25143802. Curved extraction (26956730), orientation correlation (17116405) and anisotropic voting (24625523) motivate testing whether orientation along a path adds information once curved routes are equally available to both arms. Ridge modeling (23085430) motivates a competitive local contrast score.

The abstracts establish no isolated directional advantage in lung TEM. Closed organelles, neuronal tissue and 3D tomograms differ in geometry, imaging and evaluation. No external effect size transfers. Nine reused incomplete drawings across five regions support an exploratory marked-pixel comparison only. Unmarked pixels cannot establish false bridges or anatomical absence.

Generate a shared set of curved paths between frozen prediction endpoints using a fixed spatial corridor and curvature bound independent of drawings and image orientation. Rank paths by native transverse ridge contrast alone or by the identical score plus agreement between successive path tangents and local image orientations. Keep candidate generation identical. This isolates distributed orientation scoring from the prior straight-chord intervention.

Freeze baseline predictions, endpoint eligibility, candidate lengths, overlap handling and per-image budgets. Fit score weights and recall calibration using training regions only. Evaluate paired held regions on both grids. Include shuffled orientation fields as a specificity control. Report candidate coverage before ranking, abstentions, terminal and whole-chain misses, and unchanged cases. Retain frozen late averaging as a descriptive reference.

At equal added-pixel budgets, orientation scoring will strictly reduce the regional mean longest contiguous marked internal omission in nanometres against contrast alone on both grids without lowering matched held recall.

Reject the exploratory prediction if either grid has a five-region mean paired longest-omission difference of zero or greater against contrast alone, any leave-one-region-out mean difference of zero or greater, or lower matched held recall. Reject directional specificity if shuffled orientations match or exceed the omission improvement on either grid. Treat calibration error above 0.000001 as an invalid comparison.

Verify access to aligned clean images, drawings, frozen predictions, physical pixel scales and region assignments. Before scoring, verify that shared candidates reach marked internal misses and permit competing routes on both grids. If absent, defer the ranking test and report proposal failure. Independent acquisitions and blinded anatomical adjudication of proposed connections are required before claiming generalization or unchanged false-bridge frequency.

<a id="five-directional-gaps-inputs"></a>

## 2026-12-17 · 20:23 UTC | Eligible for a feasibility check · Do opposing tips recover more marked membrane than intensity alone?

Source decision · [five-directional-gaps](../threads/five-directional-gaps.md) · [Source](../cycles/late-correction/interruptions/followup/inputs.json)

The curved paths are candidate model outputs constrained by observed prediction endpoints. They do not insert anatomy or fabricate image examples. Ranking uses acquired image information and derived orientation scores, with shuffled fields as an allowed control. The test depends on candidate coverage of annotated misses. Independent acquisitions and blinded adjudication are required only for subsequent biological claims.

Use only supplied acquisitions, their annotations and verifiable products derived from those observations. Never create artificial training or test material, introduce competing anatomy, simulate an acquisition, supply missing labels or substitute another dataset. Ranking a score map, assigning weights, withholding observed data and shuffling an existing control are allowed. A virtual section must trace to acquired contours. Additional evidence needed only for a later biological claim is not a dependency of an exploratory measurement.

<a id="five-axis-exchange-screening"></a>

## 2026-12-17 · 20:42 UTC | Does a transposed view add recognition beyond either orientation alone?

Evidence review · [five-axis-exchange](../threads/five-axis-exchange.md) · [five-split-depth](../threads/five-split-depth.md) · [Source](../cycles/axis-exchange/orientation/screening.json)

Overlap changed Dice by +1.610 pp and recall by +2.002 pp.

Both rose in T01, T24, T28, T32, T40.

Against block 6 the average lost recall on both grids in T01, T28.

Original vs block 6 · Dice +2.578 pp · Longest omission +165.05 nm.

Overlap vs block 6 · Dice +3.497 pp · Longest omission +71.34 nm.

<a id="five-axis-exchange-assignment"></a>

## 2026-12-17 · 20:42 UTC | Assess Does a transposed view add recognition beyond either orientation alone?

Investigator · [five-axis-exchange](../threads/five-axis-exchange.md) · [five-split-depth](../threads/five-split-depth.md) · [Source](../cycles/axis-exchange/orientation/assignment.json)

All three admission gates pass. Overlap improves equal-region Dice by 1.610 points and recall by 2.002 points, with joint gains in all five regions. Against block 6, the late average gains 2.578 and 3.497 Dice points while increasing mean omission by 165.052 and 71.335 nm on original and overlap grids respectively. T01 and T28 lose recall on both grids. T32 also loses 0.226 precision points with overlap. These persistent failures motivate testing orientation complementarity independently of grid placement and depth averaging. The nine fields, five exclusions, frozen heads, acquired and transpose controls, and shared-cutoff evaluation support the controlled exploratory comparison. Retain the prescribed 3,249 additional encoder passes and all existing limits.

The completed-logit mean will strictly outperform both individual orientations in equal-region overlap Dice, with distributed gains against acquired that survive the shared cutoff and original-grid comparison, without lower overlap recall or longer mean chain omissions.

T28 gains 2.475 Dice points from overlap yet remains 0.176 points below block 6 on overlap, loses 2.156 recall points and adds 174.799 nm of omission. Both orientations could miss the same weak structures, while recalibration or a stronger transpose alone produces an apparent aggregate improvement.

Reject the forecast if any of the eight signed conditions fails, including a tie against either individual orientation, gains in fewer than three regions, any nonpositive leave-one-region-out gain, failure on the original grid or shared cutoff, lower recall, or increased omission. Missing results, changed inputs or inexact replay stop the comparison unresolved.

Admission relies on the supplied released measurements. Exact archival replay remains required. The trigger was formulated after inspecting prior outcomes. Reusing the same tissue permits exploratory assessment of agreement with drawings only. It cannot establish independent generalization, true anatomical boundaries or calibrated biological uncertainty.

<a id="five-axis-exchange-registration"></a>

## 2026-12-17 · 20:43 UTC | Test a second orientation on the same pixels

Registration · [five-axis-exchange](../threads/five-axis-exchange.md) · [five-split-depth](../threads/five-split-depth.md) · [Source](../cycles/axis-exchange/orientation/registration.json)

The completed-logit mean will strictly outperform both individual orientations in equal-region overlap Dice, with distributed gains against acquired that survive the shared cutoff and original-grid comparison, without lower overlap recall or longer mean chain omissions.

Compare the mean with each orientation alone, then freeze the acquired cutoff.

Reject the forecast if any of the eight signed conditions fails, including a tie against either individual orientation, gains in fewer than three regions, any nonpositive leave-one-region-out gain, failure on the original grid or shared cutoff, lower recall, or increased omission. Missing results, changed inputs or inexact replay stop the comparison unresolved.

<a id="curved-route-opportunity-screening"></a>

## 2026-12-17 · 20:43 UTC | Can equally sized bends reach different marked misses?

Evidence review · [curved-route-opportunity](../threads/curved-route-opportunity.md) · [five-directional-gaps](../threads/five-directional-gaps.md) · [Source](../cycles/route-opportunity/opportunity/screening.json)

Straight correction failed 32 conditions.

No regional mean longest omission improved against intensity alone on either grid.

Generate both routes without the image or drawing and seal every field before measuring.

A mark reached by only one route establishes an opportunity to choose. No mask changes.

<a id="curved-route-opportunity-assignment"></a>

## 2026-12-17 · 20:43 UTC | Assess Can equally sized bends reach different marked misses?

Investigator · [curved-route-opportunity](../threads/curved-route-opportunity.md) · [five-directional-gaps](../threads/five-directional-gaps.md) · [Source](../cycles/route-opportunity/opportunity/assignment.json)

Admit the controlled geometry census only. The earlier directional method changed longest omission by 0 nm against intensity in all five regions on both grids. It gained zero original and two overlap chain sites against late averaging, with no advantage over intensity. Both T28 comparisons abstained. Original T28 training recall failed for both methods, and region means, T28, leave-one-region-out and some matched-recall criteria failed. These results motivate testing whether equal-cost curved choices can reach different misses. The released T28 replay found 87 original and 75 overlap matched contests, with 86 and 111 differential sites respectively. Mirrored alternatives control endpoints, digital length and added area. The full census remains necessary.

Across the nine frozen fields, at least one distinct marked internal missed site on each grid will be reached by exactly one member of a matched pair. Seal all 18 geometry records before opening drawings. Retain zero opportunities, exclusions, abstentions and regional concentration.

T28 alone could satisfy both thresholds while every other region offers no differential coverage. Even there, alternatives reached only 9 of 50 original and 12 of 47 overlap internal spans. Conflicting routes could make much of their combined coverage unattainable.

Zero differential sites on either grid in the complete authenticated census fails the opportunity criterion and defers ranking. Missing required fields or unverifiable frozen inputs also preclude a complete decision.

The T28 replay already supports the minimum prediction. The census establishes the distribution of potential coverage only. No fitting, ranking or mask changes are admitted. Scoring requires separate review with contrast-only, added-orientation and shuffled-orientation controls. Nine reused incomplete drawings cannot establish segmentation improvement, generalization, true anatomical boundaries or false-bridge frequency.

<a id="curved-route-opportunity-registration"></a>

## 2026-12-17 · 20:43 UTC | Count competing routes through missed marks

Registration · [curved-route-opportunity](../threads/curved-route-opportunity.md) · [five-directional-gaps](../threads/five-directional-gaps.md) · [Source](../cycles/route-opportunity/opportunity/registration.json)

Across the nine frozen fields, at least one distinct marked internal missed site on each grid will be reached by exactly one member of a matched pair. Seal all 18 geometry records before opening drawings. Retain zero opportunities, exclusions, abstentions and regional concentration.

Keep predictions, endpoints, length and added area fixed. Count reach before ranking.

Zero differential sites on either grid in the complete authenticated census fails the opportunity criterion and defers ranking. Missing required fields or unverifiable frozen inputs also preclude a complete decision.

<a id="censored-tem-ranking-result"></a>

## 2026-12-17 · 21:06 UTC | Can visible flanks rank hidden TEM windows that contain a marked course?

Measured result · [censored-tem-ranking](../threads/censored-tem-ranking.md) · [five-split-depth](../threads/five-split-depth.md) · [Source](../experiments/censored-tem-ranking/results.json)

Late reached 20 of 36 slots against 5 for W. Equal-region hit rate 17.50% → 65.00% (+47.500 pp, +271.43% relative).

Pool ceiling 25 of 36 slots. 32 of 144 scored windows contain marks. The other 64 windows have no drawing.

Strict regional gains in 5 groups. Decision under cutoff ties · support.

w · 5/36 · 13.89% pooled · 17.50% equal regions · 521 marked of 15,660 pixels.

middle · 19/36 · 52.78% pooled · 63.33% equal regions · 2,564 marked of 15,660 pixels.

final · 21/36 · 58.33% pooled · 67.50% equal regions · 2,790 marked of 15,660 pixels.

late · 20/36 · 55.56% pooled · 65.00% equal regions · 2,606 marked of 15,660 pixels.

44.0 minutes across 22 attempts. No new fits.

<a id="censored-tem-ranking-interpretation"></a>

## 2026-12-17 · 21:06 UTC | Can visible flanks rank hidden TEM windows that contain a marked course?

Interpretation · [censored-tem-ranking](../threads/censored-tem-ranking.md) · [five-split-depth](../threads/five-split-depth.md) · [Source](../cycles/context-ranking/selection/interpretation.json)

Support the primary forecast for access to hidden marks. At four reviews per field, the late average reached 20/36 hits versus 5/36 for the original localizer. Pooled recognition increased by 0.4167 and the equal-region mean by 0.4750. Regional changes were +0.2500, +0.5000, +0.7500, +0.2500 and +0.6250. Leave-one-region-out gains ranged from +0.4063 to +0.5313. No cutoff ties occurred. Against the middle readout, the average gained 0.0278 pooled and 0.0167 equal-region. Against the final readout, it lost 0.0278 and 0.0250 respectively. Both diagnostic readouts improved all five regions over the original localizer.

The registered forecast passed. The expectation that superior whole-image overlap would translate into the best hidden-window ranking failed. The final readout recovered one additional hit. The average retained only two original hits, lost three and gained eighteen. In one field it displaced both original hits while reaching the four-hit ceiling. In another it lost the sole original hit and recovered two of four possible hits, versus three for the final readout. One field with a single marked opportunity was missed by every ranking.

Concordant recognition on opposite visible flanks may identify structures continuing across the censored interval. The strongest alternative is preferential selection of extensive, densely annotated structures. The average sampled 2,606 marked pixels versus 521 originally, 2,564 for the middle readout and 2,790 for the final readout, each from 15,660 pixels. A single marked pixel sufficed for recognition, so greater coverage could improve yield without precise continuation.

The retrospective ceiling was 25 hits across nine drawn fields. The 64 repeat opportunities lack drawing outcomes. Reused annotations establish exploratory recognition only. Native edge correspondence remains unresolved, and neither marked nor empty windows establish anatomical continuity or absence. No independent generalization or cross-modal advantage follows.

Does spatial alignment between flanks improve hidden-mark recognition beyond visible mark density? On independently drawn acquisition groups, compare aligned bilateral ranking with a within-field permutation of opposite flanks matched for visible coverage and strength. Freeze candidates, censoring and review budget. Measure paired recognition gains and separately assess native edge localization against blinded edge annotations.

<a id="censored-tem-ranking-followup"></a>

## 2026-12-17 · 21:07 UTC | Rank censored TEM windows using opposing flanks · propose

Literature review · [censored-tem-ranking](../threads/censored-tem-ranking.md) · [five-split-depth](../threads/five-split-depth.md) · [Source](../cycles/context-ranking/selection/followup/review.json)

Test whether positional agreement across visible flanks adds hidden-mark yield after preserving each flank's entire score distribution. Contextual prediction and gap completion make this plausible. The strongest counterevidence is that the final readout recovered 21/36 versus 20/36 for the average despite the latter's superior whole-image overlap. The average also sampled 2,606 marked pixels versus 521 originally and displaced three original hits. A one-pixel hit rule could reward extensive drawings alone. No supplied abstract establishes this ranking mechanism.

The abstracts report different tasks, tissues, masking conditions and endpoints. None supplies a transferable effect size. Nine reused drawn fields permit exploratory paired testing only, with a 25-hit ceiling. Incomplete drawings cannot establish anatomical absence, precise edge correspondence or continuity. The 64 undrawn opportunities have no recognition outcomes.

Freeze the final readout. Censor each candidate before inference, including any image-dependent preprocessing. Average membrane probabilities across the width of each opposing visible strip to obtain two equal-length profiles in common spatial coordinates. Rank by their mean pointwise product. This changes spatial scoring alone and requires no retraining or readout averaging.

For every nonzero circular offset, shift the opposite profile by that offset within each candidate and rerank the entire field. Average recognition across offsets. This preserves each candidate's flank strength, coverage and marginal values exactly. Freeze strip dimensions, tile origins, normalization, candidates, censoring, tie order and hidden one-pixel hit definition. Report paired gains, losses and regional sensitivity. Circular wraparound and genuine oblique continuations can weaken interpretation.

At four reviews per field, aligned profiles will recover more drawn windows than the mean shifted-profile ranking, both pooled and averaged equally across regions.

Reject the exploratory forecast if aligned hits across the 36 reviews are less than or equal to the mean shifted hit count, or if the equal-region mean paired recognition difference is less than or equal to zero. Identical selections also fail the forecast.

Existing clean images and registered incomplete drawings support this distinct retrospective test if candidate coordinates, censoring geometry and frozen inference are reproducible and profiles contain multiple positions. Verify that hidden pixels cannot influence either profile. Defer independent confirmation until acquisition-disjoint fields have blinded drawings. Require separate native-edge annotations before claiming localization or anatomical continuation.

<a id="censored-tem-ranking-inputs"></a>

## 2026-12-17 · 21:07 UTC | Eligible for a feasibility check · Can visible flanks rank hidden TEM windows that contain a marked course?

Source decision · [censored-tem-ranking](../threads/censored-tem-ranking.md) · [Source](../cycles/context-ranking/selection/followup/inputs.json)

The test requires reproducible, leakage-free membrane probability profiles derived from the supplied images and registered drawings. Circular offsets shuffle existing profile values without fabricating examples. Acquisition-disjoint fields and separate native-edge annotations are deferred requirements for independent confirmation or anatomical claims, so they are not inputs to this exploratory test.

Use only supplied acquisitions, their annotations and verifiable products derived from those observations. Never create artificial training or test material, introduce competing anatomy, simulate an acquisition, supply missing labels or substitute another dataset. Ranking a score map, assigning weights, withholding observed data and shuffling an existing control are allowed. A virtual section must trace to acquired contours. Additional evidence needed only for a later biological claim is not a dependency of an exploratory measurement.

<a id="curved-route-opportunity-result"></a>

## 2026-12-17 · 21:09 UTC | Can equally sized bends reach different marked misses?

Measured result · [curved-route-opportunity](../threads/curved-route-opportunity.md) · [five-directional-gaps](../threads/five-directional-gaps.md) · [Source](../experiments/curved-route-opportunity/results.json)

Original · 1,658 competing pairs reached 62 of 293 bounded spans. 955 marked pixels could distinguish the two routes across 5 regions.

Overlap · 1,603 competing pairs reached 77 of 283 bounded spans. 1,214 marked pixels could distinguish the two routes across 5 regions.

Both grids permit a ranking comparison. These are possible contacts. No segmentation has changed.

0.5 minutes across 36 attempts. No new fits.

<a id="curved-route-opportunity-interpretation"></a>

## 2026-12-17 · 21:10 UTC | Can equally sized bends reach different marked misses?

Interpretation · [curved-route-opportunity](../threads/curved-route-opportunity.md) · [five-directional-gaps](../threads/five-directional-gaps.md) · [Source](../cycles/route-opportunity/opportunity/interpretation.json)

The geometry census passed the signed opportunity criterion on both grids. Among 1,658 original and 1,603 overlap contests, matched bends differentially reached 955/9,998 (0.0955) and 1,214/9,580 (0.1267) internal missed sites, respectively. They distinguished 62/293 (0.2116) and 77/283 (0.2721) bounded spans. Opportunities occurred in eight of nine original fields and all nine overlap fields, spanning all five regions on both grids. The decision permits separate review of scoring feasibility only.

The minimum forecast held, and the anticipated concentration in a single region did not occur. Coverage nevertheless failed for 231 original and 206 overlap internal spans. One field contributed zero original differential sites and only four overlap sites. The earlier directional correction changed longest omission by 0 nm against intensity in every region on both grids. Against late averaging it gained zero original and two overlap chain sites, with no advantage over intensity. Both comparisons in the replayed field abstained, and both methods failed original training recall there. Regional means, leave-one-region-out and some matched-recall criteria also failed.

Local orientation continuity could distinguish curved continuations with identical endpoints, digital length and added area. Nearly every reachable internal site was differential, with 955/959 original and 1,214/1,223 overlap sites. This establishes geometric discrimination potential. The strongest alternative is that transverse intensity contrast alone identifies the preferred route, with orientation contributing redundant information. Geometric reach alone cannot distinguish these explanations.

Conflicting alternatives make union coverage an optimistic bound. Terminal and whole omissions remain outside the bounded-span comparison. No route preference, common image-error comparison or omission reduction was measured in this census. Recognition of previously drawn chains does not establish independent native edge evidence. Neither establishes anatomical continuity or false-bridge frequency. Nine reused incomplete drawings limit generalization.

Does orientation improve held-out route preference beyond transverse contrast? After separate approval, freeze the matched library and compare contrast alone, contrast plus native orientation and contrast plus shuffled orientation under identical training, regional holdouts, budgets and abstention rules. Measure paired differences in P on common informative contests, retain ties and exclusions, and evaluate image error and longest omission at matched recall. Require independent native-image edge assessment and blinded anatomical adjudication of proposed connections. Leave unavailable common comparisons unresolved.

<a id="curved-route-opportunity-followup"></a>

## 2026-12-17 · 21:10 UTC | Count competing routes through missed marks · propose

Literature review · [curved-route-opportunity](../threads/curved-route-opportunity.md) · [five-directional-gaps](../threads/five-directional-gaps.md) · [Source](../cycles/route-opportunity/opportunity/followup/review.json)

Test whether coherent native tangent alignment across a bend improves held-out route preference beyond transverse intensity contrast. Directional grouping is plausible (21421432, 2111.11322v1), and orientation can be perturbed independently of position (29026194). Grouping may improve without comparable pixelwise gains (27168599). Existing clean images and incomplete drawings support a distinct retrospective scoring experiment on the frozen contests. The census established opportunities only.

The strongest local counterevidence is zero longest-omission improvement over intensity in every region on both grids, alongside recall failures and abstentions. Most bounded spans lacked differential coverage. Contrast alone may explain apparent alignment. Human detection survives contrast variability (9624429), yet relative contrast can generate compelling illusory contours (30876910). Neither perceptual result identifies native membrane evidence. Fluorescence junctions and natural-image completion supply mechanisms only. No external effect size transfers. Nine reused fields cannot establish generalization or anatomical correctness.

Freeze identical-endpoint, equal-length, equal-added-area curved pairs. Score each route using transverse contrast, then add mean axial agreement between its tangent and independently extracted local image orientation along its exclusive interior. Keep shared pixels and endpoint evidence identical. Fit weights exclusively outside each held-out region. This tests route ranking without regenerating candidates or repeating directional correction.

Compare contrast alone and contrast plus shuffled orientations. Permute axial orientations within field, contrast and orientation-confidence strata while preserving positions, confidence and candidate geometry. Freeze permutation seeds and aggregate across permutations. Match training, tuning budgets, abstention rules and regional splits. Separately compare common image error and longest omission at matched recall.

Native alignment increases region-balanced held-out preference P over both controls on each grid. Define P as the fraction favoring the route covering more drawn missed sites, counting score ties as half. Restrict to common contests with unequal drawn coverage. Report abstentions, exclusions and regional denominators separately.

Reject the predicted incremental preference if either native-minus-contrast or native-minus-mean-shuffled region-balanced P is zero or negative on either grid with complete common comparisons. Missing regional comparisons remain unresolved. Claim omission benefit only if longest omission decreases against intensity at matched recall on both grids without increased common image error.

Obtain separate scoring approval. Freeze the library, scoring definitions, orientation estimator, strata, splits and missing-data rules before evaluation. Verify access to registered clean images and drawing-independent native edge assessment. Require blinded anatomical adjudication of proposed connections before making continuity or false-bridge claims. Incomplete drawings alone cannot supply those labels.

<a id="curved-route-opportunity-inputs"></a>

## 2026-12-17 · 21:11 UTC | Needs additional evidence · Can equally sized bends reach different marked misses?

Source decision · [curved-route-opportunity](../threads/curved-route-opportunity.md) · [Source](../cycles/route-opportunity/opportunity/followup/inputs.json)

The frozen curved-pair library is essential, but its provenance is unspecified. Matching geometric properties does not establish whether the routes were derived from observations or artificially constructed. Shuffled orientations are permitted derived controls. Blinded anatomical adjudication is required only for later biological claims and is excluded from the exploratory measurement’s dependencies.

Use only supplied acquisitions, their annotations and verifiable products derived from those observations. Never create artificial training or test material, introduce competing anatomy, simulate an acquisition, supply missing labels or substitute another dataset. Ranking a score map, assigning weights, withholding observed data and shuffling an existing control are allowed. A virtual section must trace to acquired contours. Additional evidence needed only for a later biological claim is not a dependency of an exploratory measurement.

<a id="spatial-head-cost-screening"></a>

## 2026-12-17 · 21:18 UTC | Does the complete two-head training comparison fit its allowance?

Evidence review · [spatial-head-cost](../threads/spatial-head-cost.md) · [five-split-depth](../threads/five-split-depth.md) · [five-directional-gaps](../threads/five-directional-gaps.md) · [depth-pair-cost](../threads/depth-pair-cost.md) · [Source](../cycles/spatial-readout/cost/screening.json)

Original · Mean vs block 6 · Dice +2.578 pp · Longest omissions +165.05 nm.

Overlap · Mean vs block 6 · Dice +3.497 pp · Longest omissions +71.34 nm.

Recall fell on both grids in T01, T28.

The straight correction shortened no regional mean omission on either grid.

Measure T24 with 8 training fields and no held scoring.

<a id="spatial-head-cost-assignment"></a>

## 2026-12-17 · 21:18 UTC | Assess Does the complete two-head training comparison fit its allowance?

Investigator · [spatial-head-cost](../threads/spatial-head-cost.md) · [five-split-depth](../threads/five-split-depth.md) · [five-directional-gaps](../threads/five-directional-gaps.md) · [depth-pair-cost](../threads/depth-pair-cost.md) · [Source](../cycles/spatial-readout/cost/assignment.json)

Admit the training-only cost comparison on T24, the largest training fold after tie-breaking. Authorize two paired fits and twelve calibration jobs, with no evaluation scoring. The frozen mean shows repeated gains over both constituents. Against block 6, original and overlap Dice rose 2.578 and 3.497 percentage points while mean longest omission increased 165.052 and 71.335 nm. T01 and T28 lost recall on both grids. Directional correction shortened no regional omission. These failures motivate testing whether adjacent depth responses add information beyond center-only recalibration and fixed smoothing. The nine calibrated fields, five exclusions, matched-capacity rival, frozen mean, fixed stencil, both Gaussians and archived W+E provide adequate exploratory controls. The six-plane sealing and assessment witness is complete.

The sole learned spatial candidate will exceed every control in equal-region overlap Dice. Against the frozen mean it will improve at least three regions and every one-region deletion, improve original and matched-training-recall overlap Dice, shorten overlap mean longest omission and preserve aggregate overlap precision and recall.

T28 is the hardest case. Despite improved precision, Dice fell 2.178 and 0.176 points against block 6, recall fell on both grids and omissions lengthened 396.437 and 174.799 nm. Directional correction produced no proposal there. Neighboring responses may lack useful evidence or simply spread false selections.

Any failed primary condition defeats advancement. A pointwise tie leaves recalibration or depth mixing viable. A fixed-filter tie leaves smoothing viable. Report T01 and T28 separately without substituting another arm.

Admission covers cost measurement only. Full evaluation requires a separate decision after the complete forecast, including 108 planes and the 1.5 margin, passes all four unchanged ceilings. Reuse requires identical receipts. Within-training predictions may exaggerate confidence. Reused fields support exploratory recognition against existing drawings only and cannot establish generalization or true anatomical boundaries.

<a id="spatial-head-cost-registration"></a>

## 2026-12-17 · 21:18 UTC | Training cost for two five-parameter readouts

Registration · [spatial-head-cost](../threads/spatial-head-cost.md) · [five-split-depth](../threads/five-split-depth.md) · [five-directional-gaps](../threads/five-directional-gaps.md) · [depth-pair-cost](../threads/depth-pair-cost.md) · [Source](../cycles/spatial-readout/cost/registration.json)

The sole learned spatial candidate will exceed every control in equal-region overlap Dice. Against the frozen mean it will improve at least three regions and every one-region deletion, improve original and matched-training-recall overlap Dice, shorten overlap mean longest omission and preserve aggregate overlap precision and recall.

Both original late cutoffs must reproduce exactly. Include the published cost of held assessment.

Any failed primary condition defeats advancement. A pointwise tie leaves recalibration or depth mixing viable. A fixed-filter tie leaves smoothing viable. Report T01 and T28 separately without substituting another arm.

<a id="visible-flank-alignment-screening"></a>

## 2026-12-17 · 21:32 UTC | Do matching positions across the visible flanks help find marked windows?

Evidence review · [visible-flank-alignment](../threads/visible-flank-alignment.md) · [censored-tem-ranking](../threads/censored-tem-ranking.md) · [Source](../cycles/flank-alignment/alignment/screening.json)

Final reached 21 of 36 against 20 for late averaging. The pool permits 25.

Compare original positions with 24 to 118 displacements per field.

Require higher pooled and equal-region yield. Preserve the separate original final order.

All target counts were published in the preceding test. This is an exploratory comparison.

<a id="visible-flank-alignment-assignment"></a>

## 2026-12-17 · 21:32 UTC | Assess Do matching positions across the visible flanks help find marked windows?

Investigator · [visible-flank-alignment](../threads/visible-flank-alignment.md) · [censored-tem-ranking](../threads/censored-tem-ranking.md) · [Source](../cycles/flank-alignment/alignment/assignment.json)

The controlled protocol isolates whether column correspondence adds information beyond flank strength. W, middle, final and late recovered 5, 19, 21 and 20 of 36 slots, respectively, with 521, 2564, 2790 and 2606 marked pixels. Their equal-region yields were 17.5%, 63.33%, 67.5% and 65%. Late improved over W in all five regions, yet lost one net hit and 184 marked pixels relative to final. Final remains four hits below the attainable ceiling of 25. These results motivate a distinct spatial comparison without establishing its outcome. The frozen censored maps, original final ranking and exhaustive marginal-preserving shifts provide adequate controls.

At four reviews per field, same-column products will recover more marked windows than the within-field mean over all nonzero circular shifts, both pooled across 36 slots and averaged equally across five regions.

A genuine oblique continuation can place strong opposing responses in different columns. A shifted ranking could recover its marked window while alignment loses it to coincident texture. Even a positive alignment effect could yield fewer hits than the original final ranking.

Reject if either exact paired yield difference is zero or negative, or if selections never differ on drawn fields. Retain shared, gained and lost hits, cutoff ties, leave-one-region-out sensitivity and the final comparator.

Admission is exploratory. The released aggregates establish net losses but do not identify individual paired losses. Verify all 13 censored prediction receipts and seal all orders before evaluating the 144 targets on nine drawn fields. Leave the other 64 windows unscored. Reused incomplete drawings, circular wraparound and spatial artifacts limit interpretation. This cannot establish generalization, true anatomical boundaries or continuity.

<a id="visible-flank-alignment-registration"></a>

## 2026-12-17 · 21:32 UTC | Test positional agreement between visible profiles

Registration · [visible-flank-alignment](../threads/visible-flank-alignment.md) · [censored-tem-ranking](../threads/censored-tem-ranking.md) · [Source](../cycles/flank-alignment/alignment/registration.json)

At four reviews per field, same-column products will recover more marked windows than the within-field mean over all nonzero circular shifts, both pooled across 36 slots and averaged equally across five regions.

Use the same final projection, all nonzero shifts within each field and four reviews.

Reject if either exact paired yield difference is zero or negative, or if selections never differ on drawn fields. Retain shared, gained and lost hits, cutoff ties, leave-one-region-out sensitivity and the final comparator.

<a id="route-provenance-proof"></a>

## 2026-12-17 · 21:37 UTC | Where did the paired curved paths come from?

Input provenance · [route-provenance](../threads/route-provenance.md) · [curved-route-opportunity](../threads/curved-route-opportunity.md) · [Source](../cycles/route-provenance/check.json)

18 geometry packets reproduced byte for byte from the original native predictions.

Each pair probes two paths between the same predicted tips. No path was scored or painted.

Region · Field · Grid · Cutoff · Mask pixels · Tips · Paired paths

T01 · T05 · original · 2.69120 · 128,664 · 297 · 47

T01 · T05 · overlap · 2.57839 · 119,059 · 342 · 66

T01 · T11 · original · 2.69120 · 78,531 · 118 · 109

T01 · T11 · overlap · 2.57839 · 83,530 · 92 · 70

T01 · T17 · original · 2.69120 · 47,439 · 108 · 159

T01 · T17 · overlap · 2.57839 · 45,795 · 113 · 250

T24 · T26 · original · 2.71887 · 133,711 · 144 · 394

T24 · T26 · overlap · 2.68292 · 130,581 · 115 · 291

T28 · T28 · original · 2.88804 · 94,069 · 104 · 87

T28 · T28 · overlap · 2.71205 · 99,810 · 102 · 75

T32 · T38 · original · 2.62220 · 114,333 · 150 · 196

T32 · T38 · overlap · 2.53983 · 120,638 · 141 · 204

T32 · T39 · original · 2.62220 · 77,152 · 154 · 199

T32 · T39 · overlap · 2.53983 · 79,220 · 134 · 140

T40 · T44 · original · 2.98220 · 106,676 · 117 · 331

T40 · T44 · overlap · 2.80961 · 111,253 · 116 · 282

T40 · T46 · original · 2.98220 · 23,017 · 68 · 136

T40 · T46 · overlap · 2.80961 · 26,073 · 69 · 225

<a id="route-provenance-review"></a>

## 2026-12-17 · 21:37 UTC | Where did the paired curved paths come from?

Source reassessment · [route-provenance](../threads/route-provenance.md) · [curved-route-opportunity](../threads/curved-route-opportunity.md) · [Source](../cycles/route-provenance/assessment.json)

All three inputs trace to the same frozen geometry library. The supplied replay reproduced all 18 sealed packets from native acquisition-derived scores, thresholds, predicted skeleton tips and matched geometric transforms. Every arm uses identical candidate coordinates. The parabolic arcs and reflections specify where to query existing pixels. They introduce no synthetic observations, anatomical structures or labels. Their coordinates are derived model hypotheses and provide no independent evidence of anatomical continuity. Blinded adjudication remains necessary for later continuity or false-bridge claims, but is unnecessary for establishing the exploratory measurement’s input provenance. The prerequisites classification covers the frozen library only. All other classifications remain unchanged. This reassessment authorizes no scoring, training or mask changes.

Check feasibility under a separate protocol. No scoring has been approved.

<a id="curved-route-denominators-screening"></a>

## 2026-12-17 · 21:56 UTC | How many curved paths can be compared without seeing which side wins?

Evidence review · [curved-route-denominators](../threads/curved-route-denominators.md) · [curved-route-opportunity](../threads/curved-route-opportunity.md) · [route-provenance](../threads/route-provenance.md) · [Source](../cycles/route-denominators/denominators/screening.json)

Original · 955 sites distinguish paths in 62 of 293 spans. There are 1,658 accepted bends.

Overlap · 1,214 sites distinguish paths in 77 of 283 spans. There are 1,603 accepted bends.

Different sites can still give a tie in coverage. Keep the identity of the better path sealed.

No direction, weight, preference score or mask change enters this check.

<a id="curved-route-denominators-assignment"></a>

## 2026-12-17 · 21:56 UTC | Assess How many curved paths can be compared without seeing which side wins?

Investigator · [curved-route-denominators](../threads/curved-route-denominators.md) · [curved-route-opportunity](../threads/curved-route-opportunity.md) · [route-provenance](../threads/route-provenance.md) · [Source](../cycles/route-denominators/denominators/assignment.json)

Admit the controlled counts-only comparison. It asks whether frozen alternatives cover unequal numbers of missed sites, a distinct question from the earlier union census. All 18 provenance packets reproduced. The released totals reconcile to 1,658 original and 1,603 overlap contests, with distinguishing sites in only 62/293 and 77/283 bounded spans. Straight directional correction improved longest omission by 0 nm against intensity everywhere. Both methods recovered the same two additional overlap sites over late averaging, with directional recall 0.00067 percentage points lower. Both original T28 residuals exceeded tolerance and T28 abstained twice. These failures justify checking whether informative curved contests exist. Matched bends provide adequate controls for counting. Retain the 18-packet, zero-fit budget and all authentication requirements.

Every region on each grid contains at least one valid accepted contest with unequal counts of distinct drawn missed sites. Reconcile zero/zero, equal positive, unequal and invalid counts against every accepted inventory.

T32 has 58 distinguishing original-grid sites entirely from T39. Every distinguishing contest could nevertheless reach equal numbers of different marked sites on its two bends. Repeated bends could also concentrate apparent support in one endpoint pair.

One authenticated region-grid cell with zero unequal contests defeats the prediction. Report every missing cell without substitution. Missing, duplicate or unverifiable records stop measurement and leave feasibility unresolved.

The released unions cannot establish the result. Report field coverage and distinct endpoint counts because repeated bends and single-field regions limit independent support. Passing permits consideration of separately approved scoring against contrast and stratified shuffled orientations only after common support is verified. It establishes neither ranking nor omission benefit. Reused fields support exploratory comparison only, without generalization or true anatomical boundary claims.

<a id="curved-route-denominators-registration"></a>

## 2026-12-17 · 21:56 UTC | Check the denominator before training a path scorer

Registration · [curved-route-denominators](../threads/curved-route-denominators.md) · [curved-route-opportunity](../threads/curved-route-opportunity.md) · [route-provenance](../threads/route-provenance.md) · [Source](../cycles/route-denominators/denominators/registration.json)

Every region on each grid contains at least one valid accepted contest with unequal counts of distinct drawn missed sites. Reconcile zero/zero, equal positive, unequal and invalid counts against every accepted inventory.

Keep the original paths. Separate zero contact, equal positive counts and invalid contests.

One authenticated region-grid cell with zero unequal contests defeats the prediction. Report every missing cell without substitution. Missing, duplicate or unverifiable records stop measurement and leave feasibility unresolved.

<a id="five-axis-exchange-result"></a>

## 2026-12-17 · 22:13 UTC | Does a transposed view add recognition beyond either orientation alone?

Measured result · [five-axis-exchange](../threads/five-axis-exchange.md) · [five-split-depth](../threads/five-split-depth.md) · [Source](../experiments/five-axis-exchange/results.json)

Original vs transpose · 52.2040% Dice (+1.299 pp, +2.551% relative) · Shared cutoff +2.423 pp · Longest miss +46.07 nm.

Original vs acquired · 52.2040% Dice (+1.510 pp, +2.978% relative) · Shared cutoff -0.367 pp · Longest miss -64.51 nm. Precision fell.

Overlap vs transpose · 52.5783% Dice (+1.568 pp, +3.074% relative) · Shared cutoff +2.323 pp · Longest miss +39.01 nm.

Overlap vs acquired · 52.5783% Dice (+0.274 pp, +0.525% relative) · Shared cutoff -0.910 pp · Longest miss -30.13 nm. Precision fell.

Failed · majority, every_exclusion, common_cutoff.

Original · Recall against block 6 · T01 -1.750 pp · T28 -1.134 pp.

Overlap · Recall against block 6 · T01 -2.029 pp · T28 -0.838 pp.

This measures sensitivity to one axis exchange on the existing drawings.

60.8 minutes across 41 attempts. No new fits.

<a id="five-axis-exchange-interpretation"></a>

## 2026-12-17 · 22:14 UTC | Does a transposed view add recognition beyond either orientation alone?

Interpretation · [five-axis-exchange](../threads/five-axis-exchange.md) · [five-split-depth](../threads/five-split-depth.md) · [Source](../cycles/axis-exchange/orientation/interpretation.json)

Reject the signed forecast. The orientation mean improved overlap Dice by 0.002745 against acquired and 0.015680 against transpose. Corresponding precision changes were −0.009689 and +0.057023, recall changes +0.017907 and −0.016918, and omission changes −30.126 and +39.008 nm. On the original grid, Dice improved by 0.015098 and 0.012986, precision changed by −0.012840 and +0.053166, recall by +0.041771 and −0.014238, and omission by −64.511 and +46.069 nm, respectively. Five of eight signed conditions passed.

Only two of five regions gained overlap Dice against acquired. Excluding the strongest favorable region reversed the mean gain to −0.000540. At the common acquired cutoff, overlap Dice fell by 0.009096 against acquired despite improving by 0.023227 against transpose. Original-grid common-cutoff Dice likewise changed by −0.003673 and +0.024229. One region gained 0.059414 recall while losing 0.060133 precision and 0.002792 Dice on overlap. Another incurred 86.283 nm longer omission. Both previously affected regions retained recall deficits against the middle-depth control on both grids, respectively −0.017497 and −0.011340 on the original grid and −0.020294 and −0.008376 on overlap.

Axis exchange could expose complementary orientation-sensitive features in a frozen encoder. Against acquired, the overlap mean recovered 45,590 marked pixels and lost 31,837. The strongest alternative is a calibration-dependent shift in the precision–recall operating point. At the common cutoff, precision rose by 0.017344 and recall fell by 0.025609 against acquired, reversing both independently calibrated effects. The evidence does not establish distributed complementary recognition.

The comparison measures recognition of existing drawings on reused tissue. Native image filters remained unchanged. No independent native edge measurement establishes improved boundary localization, and drawing agreement cannot establish anatomy or biological uncertainty. The archival anchor lacks a reported matched candidate-minus-archive comparison, leaving that contrast unresolved.

Does orientation averaging improve spatial ranking at matched prediction area? On independent tissue, freeze both heads and compare the mean with each individual view at identical per-field selected pixel counts across a prespecified range. Require reproducible regional gains in marked-pixel recall and shorter chain omissions against both controls. Disappearance of gains would favor operating-point recalibration.

<a id="five-axis-exchange-followup"></a>

## 2026-12-17 · 22:15 UTC | Test a second orientation on the same pixels · propose

Literature review · [five-axis-exchange](../threads/five-axis-exchange.md) · [five-split-depth](../threads/five-split-depth.md) · [Source](../cycles/axis-exchange/orientation/followup/review.json)

Test whether averaging promotes drawn structures in the spatial ranking at equal prediction area. The strongest counterevidence is the common-cutoff overlap Dice loss of 0.009096 against acquired, accompanied by reversal of both precision and recall changes. Only two of five regions improved independently calibrated Dice, and removing the strongest region reversed the mean gain. Complementarity remains unestablished. Ensemble error diversity (38978709) supplies a possible mechanism, while calibration effects (2209.09563v1) supply a competing explanation.

Channel asymmetry can persist without segmentation gains (2505.14105v3). Neither slice-channel attribution nor separately trained CT/MRI ensembles establishes spatial complementarity in frozen lung TEM views. Distance implementation matters (2509.05670v1), but surface-distance findings do not validate chain omissions. No external effect size transfers. Reused clean images and incomplete drawings support an exploratory ranking test only. Unmarked pixels cannot establish false positives, anatomical accuracy or boundary localization.

Replace threshold comparisons with within-field top-k selection from acquired scores, inverse-mapped transpose scores and their previously defined mean. Set k to the rounded acquired prediction count at the locked archival cutoff multiplied by 0.8, 1.0 and 1.2, capped at valid field size. Use identical counts for all three maps at each budget. Record gained and lost marked pixels and longest contiguous missed drawn-chain length in nm.

Freeze both heads, preprocessing, score aggregation and native filters. Use common valid support, identical coordinate-based tie breaking and fixed physical chain geometry. Evaluate overlap and original grids separately. Verify that strictly increasing score transformations preserve selections. Aggregate fields within regions before comparisons.

At every budget, the mean increases marked-pixel recall and shortens the longest missed chain against each single view in at least four of five regions, with favorable equal-region mean differences surviving deletion of any one region.

Reject if either grid at any budget has fewer than four regions jointly showing strictly higher recall and strictly shorter omissions against both controls, or if any leave-one-region-out mean recall difference is nonpositive or omission difference is nonnegative against either control. Ties fail. Failure weakens the distributed ranking hypothesis without proving calibration alone.

Require aligned continuous scores or reproducible frozen inference, the locked acquired cutoff, field and region identities, valid masks, physical spacing and ordered drawing chains. Verify nondegenerate budgets and evaluable marked chains before scoring. Defer if these are unavailable. Independent tissue with a locked protocol is required for confirmation. Complete or independently adjudicated annotations are required for anatomical precision claims.

<a id="five-axis-exchange-inputs"></a>

## 2026-12-17 · 22:15 UTC | Eligible for a feasibility check · Does a transposed view add recognition beyond either orientation alone?

Source decision · [five-axis-exchange](../threads/five-axis-exchange.md) · [Source](../cycles/axis-exchange/orientation/followup/inputs.json)

The exploratory measurement requires aligned scores derived from supplied observations and acquired drawing chains with physical calibration. Ranking, budget scaling and monotonic score transformations introduce no fabricated examples. Independent tissue and additional adjudication are reserved for later confirmation and anatomical precision claims, so neither is an external dependency of this experiment.

Use only supplied acquisitions, their annotations and verifiable products derived from those observations. Never create artificial training or test material, introduce competing anatomy, simulate an acquisition, supply missing labels or substitute another dataset. Ranking a score map, assigning weights, withholding observed data and shuffling an existing control are allowed. A virtual section must trace to acquired contours. Additional evidence needed only for a later biological claim is not a dependency of an exploratory measurement.

<a id="visible-flank-alignment-stop"></a>

## 2026-12-17 · 22:16 UTC | Test positional agreement between visible profiles

Implementation stop · [visible-flank-alignment](../threads/visible-flank-alignment.md) · [censored-tem-ranking](../threads/censored-tem-ranking.md) · [Source](../cycles/flank-alignment/alignment/pre-reveal-stop.json)

The exporter referenced an undefined profile pair. The corrected reader stores both visible vectors for their own window and requires a new admission.

name 'pair' is not defined

0.0469 CPU seconds. No predictions committed. No evaluation drawing opened.

<a id="visible-flank-profiles-screening"></a>

## 2026-12-17 · 22:20 UTC | Do matching positions across the visible flanks help find marked windows?

Evidence review · [visible-flank-profiles](../threads/visible-flank-profiles.md) · [censored-tem-ranking](../threads/censored-tem-ranking.md) · [Source](../cycles/flank-profiles/alignment/screening.json)

Final reached 21 of 36 against 20 for late averaging. The pool permits 25.

Compare original positions with 24 to 118 displacements per field.

Require higher pooled and equal-region yield. Preserve the separate original final order.

All target counts were published in the preceding test. This is an exploratory comparison.

<a id="visible-flank-profiles-assignment"></a>

## 2026-12-17 · 22:20 UTC | Assess Do matching positions across the visible flanks help find marked windows?

Investigator · [visible-flank-profiles](../threads/visible-flank-profiles.md) · [censored-tem-ranking](../threads/censored-tem-ranking.md) · [Source](../cycles/flank-profiles/alignment/assignment.json)

The controlled question isolates spatial correspondence beyond flank strength. W, middle, final and late achieved 5, 19, 21 and 20 hits respectively in 36 reviews, with 521, 2564, 2790 and 2606 marked pixels. Late improved over W in all five regions, yet lost one net hit against final. Final still missed four attainable hits below the ceiling of 25. All 13 fields permit nonzero shifts. Frozen censored maps, exhaustive circular shifts and the original final ranking provide appropriate competing controls. The earlier export failure committed no predictions and supplies no scientific evidence. Retain its charged costs and require the prescribed receipt and order checks.

At four reviews per field, same-column scoring will outperform the within-field mean across all nonzero shifts in both pooled recognition and equally weighted regional recognition, with different selections on at least one drawn field.

Strong flanks around genuine oblique continuations may produce more hits after displacement. Conversely, shared spatial artifacts could favor alignment even while it loses useful windows against final. Report paired gains and losses, cutoff ties and leave-one-region-out sensitivity.

Reject if either exact aligned-minus-shifted recognition difference is zero or negative, or if selections are identical across drawn fields. Failure to beat final limits practical value without changing the primary rejection criteria.

The nine previously exposed drawings support only retrospective exploratory comparison. Keep the other four fields unscored. Aggregate predecessor counts cannot establish individual paired losses. Circular wraparound, incomplete markings and the one-pixel criterion limit interpretation. Independent acquisitions and separate native-edge annotations are needed for generalization and anatomical claims.

<a id="visible-flank-profiles-registration"></a>

## 2026-12-17 · 22:20 UTC | Test positional agreement between visible profiles

Registration · [visible-flank-profiles](../threads/visible-flank-profiles.md) · [censored-tem-ranking](../threads/censored-tem-ranking.md) · [Source](../cycles/flank-profiles/alignment/registration.json)

At four reviews per field, same-column scoring will outperform the within-field mean across all nonzero shifts in both pooled recognition and equally weighted regional recognition, with different selections on at least one drawn field.

Use the same final projection, all nonzero shifts within each field and four reviews.

Reject if either exact aligned-minus-shifted recognition difference is zero or negative, or if selections are identical across drawn fields. Failure to beat final limits practical value without changing the primary rejection criteria.

<a id="spatial-head-cost-result"></a>

## 2026-12-17 · 22:23 UTC | Does the complete two-head training comparison fit its allowance?

Measured result · [spatial-head-cost](../threads/spatial-head-cost.md) · [five-split-depth](../threads/five-split-depth.md) · [five-directional-gaps](../threads/five-directional-gaps.md) · [depth-pair-cost](../threads/depth-pair-cost.md) · [Source](../experiments/spatial-head-cost/results.json)

The forecast fits the reservation. The remaining eight fits require a new decision.

Memory sums the controller and largest worker peaks. The forecast includes the timed fold, nine held predictions and both grids. There is no held efficacy estimate at this stage.

CPU time (s) · 297.438 · 2,986.000 · 28,800.000

Job time (s) · 327.942 · 3,244.000 · 10,800.000

Storage (GB) · 0.538 · 6.784 · 10.000

Peak memory (GB) · 1.907 · 2.861 · 6.000

5.5 minutes across 23 attempts. 2 new residual fits.

<a id="visible-flank-profiles-result"></a>

## 2026-12-17 · 22:23 UTC | Do matching positions across the visible flanks help find marked windows?

Measured result · [visible-flank-profiles](../threads/visible-flank-profiles.md) · [censored-tem-ranking](../threads/censored-tem-ranking.md) · [Source](../experiments/visible-flank-profiles/results.json)

Aligned reached 21 of 36 slots. Across displacements the field-weighted expectation was 20.390 hits (+1.695 pp pooled).

Equal-region yield 66.48% shifted → 67.50% aligned (+1.017 pp). Relative change +1.53%.

Original final ranking reached 21 slots. Aligned minus final +0.000 pp across regions. 64 windows lack drawings.

T01 · 3/12 aligned vs 2.390 shifted. Excluding T01, the regional change was +0.000 pp.

T24 · 4/4 aligned vs 4.000 shifted. Excluding T24, the regional change was +1.271 pp.

T28 · 3/4 aligned vs 3.000 shifted. Excluding T28, the regional change was +1.271 pp.

T32 · 4/8 aligned vs 4.000 shifted. Excluding T32, the regional change was +1.271 pp.

T40 · 7/8 aligned vs 7.000 shifted. Excluding T40, the regional change was +1.271 pp.

0.0 minutes across 22 attempts. No new fits.

<a id="curved-route-denominators-result"></a>

## 2026-12-17 · 22:23 UTC | How many curved paths can be compared without seeing which side wins?

Measured result · [curved-route-denominators](../threads/curved-route-denominators.md) · [curved-route-opportunity](../threads/curved-route-opportunity.md) · [route-provenance](../threads/route-provenance.md) · [Source](../experiments/curved-route-denominators/results.json)

Original · 255 of 1,658 pairs (15.38%) reached unequal counts.

Overlap · 320 of 1,603 pairs (19.96%) reached unequal counts.

All ten region and grid combinations have a nonempty denominator. No ranking was tested.

0.0 minutes across 1 attempts. No new fits.

<a id="visible-flank-profiles-interpretation"></a>

## 2026-12-17 · 22:24 UTC | Do matching positions across the visible flanks help find marked windows?

Interpretation · [visible-flank-profiles](../threads/visible-flank-profiles.md) · [censored-tem-ranking](../threads/censored-tem-ranking.md) · [Source](../cycles/flank-profiles/alignment/interpretation.json)

Support the registered prediction. At four reviews per field, aligned recognition was 0.58333 (21/36) versus 0.56638 under exhaustive nonzero shifts, Δ +0.01695. Equal-region recognition was 0.67500 versus 0.66483, Δ +0.01017. Both differences were strictly positive and selections changed. The original final ranking matched aligned recognition in every field, with pooled and regional Δ 0. Historical pooled recognition was 0.13889 for the initial representation, 0.52778 for the intermediate representation and 0.55556 for the late representation, giving respective differences of +0.44444, +0.05556 and +0.02778. These historical contrasts do not isolate alignment.

The forecast passed, but the advantage was concentrated in one of nine fields, where recognition rose from 0.59746 to 0.75000, Δ +0.15254. Its region gained 0.05085. The other four regions gained zero. Omitting the responsive region eliminated the regional advantage, whereas omitting any other region left +0.01271. There were no cutoff ties. Alignment recovered none of the four additional attainable hits in aggregate relative to the original final ranking.

Spatially corresponding responses across a concealed strip may identify continuations more effectively than marginal flank strength alone. Circular displacement preserves each flank's response distribution while disrupting correspondence. The strongest alternative is spatially correlated acquisition or staining artifacts that also produce coincident responses across the strip. Circular wraparound could further disadvantage displaced controls.

The nine previously exposed drawings establish retrospective recognition under a one-marked-pixel criterion. They provide no independent native-edge validation or anatomical continuity evidence. The 64 undrawn windows remain unscored. Shared, gained and lost hit identities are unavailable, so equal counts cannot establish identical recognition or exclude compensating losses. Generalization and incremental practical efficacy remain unresolved.

Does alignment retain an advantage on independent acquisitions after controlling for spatially correlated background? Preregister four reviews per field and compare aligned, nonwrapping displaced and original final rankings on identical valid support. Match background texture and stain intensity, include artifact-rich negative controls, and obtain blinded native-edge annotations separately from recognition drawings. Require replication across regions and report paired gains and losses. Reserve anatomical continuity claims for independent serial-section verification.

<a id="visible-flank-profiles-followup"></a>

## 2026-12-17 · 22:25 UTC | Test positional agreement between visible profiles · propose

Literature review · [visible-flank-profiles](../threads/visible-flank-profiles.md) · [censored-tem-ranking](../threads/censored-tem-ranking.md) · [Source](../cycles/flank-profiles/alignment/followup/review.json)

Test whether compatible local contour orientations across the concealed strip add recognition beyond the existing aligned ranking. Anisotropic completion (18834903), orientation correlation (17116405) and structural coherence (24625523) motivate this hypothesis. The strongest counterevidence is that the previous alignment advantage came entirely from one field and disappeared when its region was omitted. The original final ranking already matched aligned recognition in every field. Directional artifacts (1901.08001v1) could also satisfy an orientation test.

These abstract-level reports establish methodological plausibility only. Neural TEM, tomograms and directional artifact restoration do not establish lung performance or transferable effect sizes. Previously exposed drawings permit retrospective recognition testing only. Missing marks cannot establish biological absence, and clean images cannot independently identify acquisition artifacts or anatomical continuity.

Freeze the existing aligned candidate scores. Estimate unsigned local contour tangents from visible upper and lower image neighborhoods using a fixed structure tensor. At each existing corresponding position compute cos(2 times the tangent-angle difference), averaging over positions with the existing response weights. Rank candidates by the equal-weight mean of their within-field baseline and orientation-agreement percentile ranks. Freeze neighborhood scale, zero-confidence handling and tie-breaking before scoring. Never expose concealed pixels to feature extraction.

Keep correspondence, image support, response weights and candidate sets fixed. Within each field permute whole lower-flank orientation descriptors among candidates matched on baseline score, flank strength and visible texture using preregistered strata. Compare against mean recognition over admissible permutations. Preserve the unmodified aligned ranking as an additional baseline. Record paired gained and lost hit identities and inspect gains for dominant image-axis orientation.

At four reviews per field, orientation agreement improves both pooled and equal-region marked-pixel recognition over the frozen original final ranking and the orientation control. The equal-region improvement over each comparator remains positive after dropping any single region.

Reject if selections remain unchanged, either pooled or equal-region recognition difference is zero or negative against any baseline or the permutation mean, or any leave-one-region-out equal-region difference against those comparators is zero or negative. Unattainable matched permutations make the test inconclusive.

Existing clean images and nine drawings support this distinct retrospective test if registered masks, candidate coordinates, frozen scores, region assignments and sufficient matched permutations are recoverable. Verify these before execution. Leave all 64 undrawn windows unscored. Independent acquisitions, blinded native-edge labels and artifact-rich controls remain necessary for validation.

<a id="visible-flank-profiles-inputs"></a>

## 2026-12-17 · 22:25 UTC | Eligible for a feasibility check · Do matching positions across the visible flanks help find marked windows?

Source decision · [visible-flank-profiles](../threads/visible-flank-profiles.md) · [Source](../cycles/flank-profiles/alignment/followup/inputs.json)

The test requires recoverable results from the supplied observations and enough matched candidates for the permutation control. Shuffling existing orientation descriptors creates a derived control. The independent acquisitions, native-edge labels and artifact-rich controls are reserved for later validation and are not required for this retrospective measurement.

Use only supplied acquisitions, their annotations and verifiable products derived from those observations. Never create artificial training or test material, introduce competing anatomy, simulate an acquisition, supply missing labels or substitute another dataset. Ranking a score map, assigning weights, withholding observed data and shuffling an existing control are allowed. A virtual section must trace to acquired contours. Additional evidence needed only for a later biological claim is not a dependency of an exploratory measurement.

<a id="curved-route-denominators-interpretation"></a>

## 2026-12-17 · 22:26 UTC | How many curved paths can be compared without seeing which side wins?

Interpretation · [curved-route-denominators](../threads/curved-route-denominators.md) · [curved-route-opportunity](../threads/curved-route-opportunity.md) · [route-provenance](../threads/route-provenance.md) · [Source](../cycles/route-denominators/denominators/interpretation.json)

The signed counts-only precondition passed in all ten region–grid cells. Across 1,658 original contests, 1,383 had zero contacts on both routes, 20 tied positively and 255 were unequal (0.1538). Across 1,603 overlap contests, the corresponding counts were 1,240, 43 and 320 (0.1996). Neither grid had invalid contests. The descriptive difference in unequal fractions was +0.0458. No comparison was missing.

In released regional order, original versus overlap unequal counts were 87/315 versus 125/386, 74/394 versus 42/291, 21/87 versus 21/75, 11/395 versus 43/344 and 62/467 versus 89/507. Distinct endpoint counts were respectively 138/147, 132/132, 39/40, 161/121 and 163/148. Field coverage was 3/3 versus 3/3, 1/1 versus 1/1, 1/1 versus 1/1, 1/2 versus 2/2 and 2/2 versus 2/2.

The regional forecast held. Its stronger field-level extension failed in one field with 0/196 unequal original contests and only 2/204 on overlap. Earlier straight directional correction shortened the longest omission by 0 nm against intensity everywhere. Both recovered the same two additional overlap sites against late averaging, with directional recall lower by 0.0000067. Both original residuals in one single-field region exceeded tolerance, and that region abstained twice.

Spatially coherent native edge orientation could distinguish curved continuations where intensity alone is ambiguous. Unequal drawing contacts establish an opportunity to test recognition. They provide no evidence that native edges identify the better route or that drawings establish anatomical boundaries.

Repeated bends between shared endpoints and concentrated drawing contacts could produce apparent support through geometry alone. Two regions contain only one field each. Common support across methods remains unverified. Route preference, image error and omission benefits remain unresolved. The signed decision permits consideration of separate blinded evaluation only.

Does native orientation improve blinded route preference over both intensity contrast and stratified shuffled orientations on identical supported contests? In a separately approved evaluation, exclude each held region from all training and geometry-producing heads, match pixel budgets, weight endpoint pairs equally and report field-level effects on both grids. Require independent anatomical validation before biological interpretation.

<a id="curved-route-denominators-followup"></a>

## 2026-12-17 · 22:27 UTC | Check the denominator before training a path scorer · defer

Literature review · [curved-route-denominators](../threads/curved-route-denominators.md) · [curved-route-opportunity](../threads/curved-route-opportunity.md) · [route-provenance](../threads/route-provenance.md) · [Source](../cycles/route-denominators/denominators/followup/review.json)

The next hypothesis is that local orientation alignment improves agreement with observed drawing preferences across independent spatial groups after accounting for shared endpoints and annotation concentration. Orientation context provides a mechanism (27870613), while search complexity and interpolation geometry provide competing explanations (30629496, 18262216, 19757914). The strongest external counterevidence is the shape-dependent reversal of orientation benefits (28144224). Locally, straight directional correction produced no longest-omission gain over intensity, slightly lower recall and two abstentions in one region. One field supplied zero unequal original contests and only two on overlap. Regional opportunity therefore does not establish independent replication.

The 255 original and 320 overlap unequal contests are dependent observations. Distinct endpoint totals cannot establish independent pair counts. Shared endpoints, nearby drawing fragments, overlapping pixels and repeated grids can link otherwise different contests. Two single-field regions cannot demonstrate within-region replication. Human perception, natural images and light microscopy provide design rationale only. No outside effect size transfers. Incomplete drawings support conditional agreement testing only. Unmarked routes are not verified negatives.

Before scoring, construct a blinded dependency audit on each grid. Link contests sharing endpoints, overlapping route footprints or the same local drawing fragment using a frozen spatial rule. Report connected-component sizes, largest weight share and effective component count (sum of weights squared in the numerator divided by the sum of squared weights). Treat this as a concentration diagnostic. A distinct test would evaluate whether directional gains survive equal weighting of components and removal of the dominant component, beyond the earlier counts-only assessment.

Freeze identical supported routes, pixel budgets and endpoint geometry across methods. Hold each region out of training and geometry generation. Shuffle orientation blocks within field and matched intensity, separation, turning-angle and curvature-shape strata while preserving local coherence. Blind scores to drawings. Score unequal contacts only, assign prediction ties half credit, average bends within endpoint pairs, pairs within components, then fields within regions and regions equally. Report abstentions and field effects separately.

On both grids, native orientation will improve component-balanced preference accuracy over intensity and shuffled orientation, with both improvements remaining positive after deleting the largest component in each evaluable field.

Reject the prediction if either grid has a region-balanced native-minus-intensity or native-minus-mean-shuffle accuracy difference of zero or less, either before or after dominant-component deletion. An undefined comparison is inconclusive.

Obtain separate evaluation approval, verify common support and held-out provenance, establish endpoint and drawing-fragment identities, freeze component and shuffle rules, and verify exchangeable blocks and residual informative components after deletion. Establish specimen-level independence before population inference. Existing clean images and drawings permit the proposed audit, but the released counts cannot establish test feasibility. Independent anatomical validation remains necessary.

<a id="five-spatial-head-screening"></a>

## 2026-12-17 · 22:27 UTC | Do adjacent responses at two depths recover drawn membrane beyond pointwise mixing?

Evidence review · [five-spatial-head](../threads/five-spatial-head.md) · [five-split-depth](../threads/five-split-depth.md) · [five-directional-gaps](../threads/five-directional-gaps.md) · [depth-pair-cost](../threads/depth-pair-cost.md) · [spatial-head-cost](../threads/spatial-head-cost.md) · [Source](../cycles/spatial-readout/neighborhood/screening.json)

Original · Mean vs block 6 · Dice +2.578 pp · Longest omissions +165.05 nm.

Overlap · Mean vs block 6 · Dice +3.497 pp · Longest omissions +71.34 nm.

Recall fell on both grids in T01, T28.

The straight correction shortened no regional mean omission on either grid.

The largest training fold reproduced the original cutoffs. The full forecast includes 1.50 times measured costs.

<a id="five-spatial-head-assignment"></a>

## 2026-12-17 · 22:27 UTC | Assess Do adjacent responses at two depths recover drawn membrane beyond pointwise mixing?

Investigator · [five-spatial-head](../threads/five-spatial-head.md) · [five-split-depth](../threads/five-split-depth.md) · [five-directional-gaps](../threads/five-directional-gaps.md) · [depth-pair-cost](../threads/depth-pair-cost.md) · [spatial-head-cost](../threads/spatial-head-cost.md) · [Source](../cycles/spatial-readout/neighborhood/assignment.json)

The controlled experiment asks a distinct question about the incremental information in neighboring frozen responses. The mean beat both constituents in all five regions, with overlap Dice of 52.304% versus 51.77% for the trainable split. Against block 6, Dice improved by 2.578 and 3.497 percentage points on original and overlap grids, while mean longest omission worsened by 165.052 and 71.335 nm. T01 and T28 lost recall twice. Directional correction shortened no regional omission on either grid. These failures motivate an ungated spatial test. The equal-capacity pointwise head, frozen mean, uniform stencil, both Gaussians and archived W+E provide adequate competing controls. The completed T24 pilot supports the forecast including the 1.5 margin. All four resource ceilings pass. Admit eight additional fits with identical pilot reuse.

The sole learned spatial primary will exceed every control in equal-region overlap Dice, beat the frozen mean in at least three regions and after every single-region deletion, improve original and matched-recall overlap Dice, and shorten overlap mean longest omission without reducing aggregate overlap precision or recall.

T28 remains the strongest challenge. Against block 6, overlap Dice fell 0.176 percentage points, recall fell 2.156 points and omission increased 174.799 nm despite higher precision. Directional correction produced no proposal there. Spatial averaging could bridge genuine interruptions or add unmarked selections without recovering the drawn extent.

Any failed primary criterion prevents advancement. A pointwise tie leaves recalibration or depth mixing sufficient. A fixed-filter tie leaves simple smoothing sufficient. Report T01 and T28 separately and retain every failed contrast without substituting another arm.

The nine reused fields support controlled exploratory comparison only. Within-training projections may exaggerate confidence, and upstream features already contain context. Agreement with existing drawings cannot establish generalization, true anatomical boundaries or genuine gap completion. A pass warrants an independent training draw before combination.

<a id="five-spatial-head-registration"></a>

## 2026-12-17 · 22:27 UTC | Spatial readout on frozen native logits

Registration · [five-spatial-head](../threads/five-spatial-head.md) · [five-split-depth](../threads/five-split-depth.md) · [five-directional-gaps](../threads/five-directional-gaps.md) · [depth-pair-cost](../threads/depth-pair-cost.md) · [spatial-head-cost](../threads/spatial-head-cost.md) · [Source](../cycles/spatial-readout/neighborhood/registration.json)

The sole learned spatial primary will exceed every control in equal-region overlap Dice, beat the frozen mean in at least three regions and after every single-region deletion, improve original and matched-recall overlap Dice, and shorten overlap mean longest omission without reducing aggregate overlap precision or recall.

Compare the frozen average, pointwise head, fixed stencil and both Gaussian scales.

Any failed primary criterion prevents advancement. A pointwise tie leaves recalibration or depth mixing sufficient. A fixed-filter tie leaves simple smoothing sufficient. Report T01 and T28 separately and retain every failed contrast without substituting another arm.

<a id="five-spatial-head-result"></a>

## 2026-12-17 · 22:55 UTC | Do adjacent responses at two depths recover drawn membrane beyond pointwise mixing?

Measured result · [five-spatial-head](../threads/five-spatial-head.md) · [five-split-depth](../threads/five-split-depth.md) · [five-directional-gaps](../threads/five-directional-gaps.md) · [depth-pair-cost](../threads/depth-pair-cost.md) · [spatial-head-cost](../threads/spatial-head-cost.md) · [Source](../experiments/five-spatial-head/results.json)

Original vs archive · Dice 50.7187% · +9.678 pp (+23.582% relative) · Longest miss -272.87 nm.

Original vs pointwise · Dice 50.7187% · +0.062 pp (+0.122% relative) · Longest miss -10.34 nm.

Original vs gaussian100 · Dice 50.7187% · +10.396 pp (+25.781% relative) · Longest miss -458.92 nm.

Original vs gaussian50 · Dice 50.7187% · +3.954 pp (+8.456% relative) · Longest miss -275.94 nm.

Original vs uniform · Dice 50.7187% · +1.957 pp (+4.014% relative) · Longest miss -123.96 nm.

Original vs late · Dice 50.7187% · +0.025 pp (+0.048% relative) · Longest miss -10.33 nm.

Overlap vs archive · Dice 52.1574% · +8.572 pp (+19.667% relative) · Longest miss -294.82 nm.

Overlap vs pointwise · Dice 52.1574% · -0.109 pp (-0.209% relative) · Longest miss +36.40 nm.

Overlap vs gaussian100 · Dice 52.1574% · +11.372 pp (+27.882% relative) · Longest miss -418.89 nm.

Overlap vs gaussian50 · Dice 52.1574% · +5.195 pp (+11.061% relative) · Longest miss -259.97 nm.

Overlap vs uniform · Dice 52.1574% · +2.635 pp (+5.320% relative) · Longest miss -118.14 nm.

Overlap vs late · Dice 52.1574% · -0.146 pp (-0.280% relative) · Longest miss +64.63 nm.

Failed · better_late, better_pointwise, majority, every_exclusion, matched, omission, precision.

The first two fits came from the timed fold. No encoder update was made.

25.8 minutes across 111 attempts. 8 new residual fits.

<a id="five-field-centering-screening"></a>

## 2026-12-17 · 22:55 UTC | Can a cutoff travel between acquisitions after centering each score field?

Evidence review · [five-field-centering](../threads/five-field-centering.md) · [five-split-depth](../threads/five-split-depth.md) · [spatial-head-cost](../threads/spatial-head-cost.md) · [five-spatial-head](../threads/five-spatial-head.md) · [Source](../cycles/field-calibration/centering/screening.json)

Repeated excess on both grids. Area ratios on overlap · T05 1.93×, T38 3.29×.

Repeated shortfall on both grids. Area ratios on overlap · T28 0.59×, T44 0.64×, T46 0.25×.

T38 and T28 differ in direction at 5.510 nm per pixel.

Compare every transformation on the same stored native score. Keep each group out of calibration.

<a id="five-field-centering-assignment"></a>

## 2026-12-17 · 22:56 UTC | Assess Can a cutoff travel between acquisitions after centering each score field?

Investigator · [five-field-centering](../threads/five-field-centering.md) · [five-split-depth](../threads/five-split-depth.md) · [spatial-head-cost](../threads/spatial-head-cost.md) · [five-spatial-head](../threads/five-spatial-head.md) · [Source](../cycles/field-calibration/centering/assignment.json)

The failure supports a distinct test of field-wide cutoff transfer. Both grids meet the count inequalities for excess selection in T05 and T38 and deficient selection in T28, T44 and T46 across four regions. T38 and T28 share pitch. Overlap improves Dice in all nine fields, yet T38 precision falls from 25.48% to 25.45%, T39 from 41.37% to 40.95% and T46 from 87.24% to 87.21%. The frozen late, opposite-shift and midrank controls address the relevant alternatives. Eligibility stands, but the controlled protocol requires 36 verified fold-specific training projection pairs. Their completed publication and ledger/hash verification are not established by the supplied release. Defer pending that evidence, without commissioning replacement projections.

Median subtraction will improve region-balanced overlap Dice over all three controls, with improved precision on T38 and recall on T46 expected as diagnostic signs of corrected displacement.

T44 and T46 share pitch, fitted model and cutoff, yet overlap recall is 47.87% versus 21.96%. Genuine differences in tissue prevalence or drawing coverage could shift the median itself. Poor within-field ranking could also leave missed courses unrecoverable by centering.

Close the forecast if centered overlap Dice fails to strictly beat any control, if its gain over late is nonpositive on the original grid or after any single overlap region omission, or if overlap mean precision or recall falls or mean longest omission increases against late. Retain all losses without retuning.

The trigger was selected after inspecting nine reused fields. Both grids measure the same tissue. Area ratio restates recall divided by precision and cannot establish score drift. A scalar shift preserves ranking apart from storage ties. Success could warrant replication but cannot establish generalization or true anatomical boundaries.

<a id="five-spatial-head-interpretation"></a>

## 2026-12-17 · 22:56 UTC | Do adjacent responses at two depths recover drawn membrane beyond pointwise mixing?

Interpretation · [five-spatial-head](../threads/five-spatial-head.md) · [five-split-depth](../threads/five-split-depth.md) · [five-directional-gaps](../threads/five-directional-gaps.md) · [depth-pair-cost](../threads/depth-pair-cost.md) · [spatial-head-cost](../threads/spatial-head-cost.md) · [Source](../cycles/spatial-readout/neighborhood/interpretation.json)

Do not advance the spatial readout. The signed forecast failed seven criteria. Equal-region Dice was 0.507187 original and 0.521574 overlap. Candidate-minus-control Dice deltas (original, overlap) were frozen mean (+0.000246, −0.001464), equal-capacity pointwise (+0.000617, −0.001095), uniform (+0.019572, +0.026348), Gaussian 50 nm (+0.039544, +0.051945), Gaussian 100 nm (+0.103956, +0.113720) and archive (+0.096782, +0.085718). Corresponding overlap longest-omission deltas were +64.63, +36.40, −118.14, −259.97, −418.89 and −294.82 nm. Against the frozen mean, overlap precision fell 0.001712 and recall rose 0.001253. Only one of five regions gained Dice. Every single-region deletion retained a deficit. Original Dice and overlap recall passed their criteria.

The first previously recall-vulnerable region lost 0.003771 overlap Dice despite gaining 0.004517 recall and shortening omission by 1.57 nm. The other lost 0.000706 Dice and 0.000933 recall while omission increased 2.89 nm. Its original Dice gain of 0.007449 reversed on overlap. The pilot region showed the largest omission increase, 206.83 nm, and lost 0.003910 overlap Dice.

Neighboring responses could reinforce interrupted membrane recognition. The strongest alternative is pointwise recalibration of already contextual depth responses. At training-matched recall, overlap Dice remained lower than the mean by 0.001491 and pointwise by 0.000397, with omission 68.23 nm longer than the mean. Overlap recovered 9,164 marked selections and lost 7,904, while adding 25,497 unmarked selections and removing 10,473. This pattern supports expansion without reliable continuity gains. Image error improved 0.088847 originally but worsened 0.002505 on overlap. Route preference decreased 0.000694 and 0.022837 respectively.

Held-minus-training overlap Dice was −0.175220 versus −0.173184 for the mean and −0.174254 for pointwise. Nine reused fields establish exploratory recognition against drawings only. Unmarked selections are not necessarily errors. Native image-edge support and anatomical continuity remain unestablished. The archive lacks a common matched-recall comparison.

Does independent native intensity-gradient evidence distinguish genuine membrane interruptions from contextual response expansion? On independent fields, compare a gradient-conditioned readout with an equal-capacity pointwise control and spatially shuffled gradients at training-matched recall. Prespecify held-region Dice, longest omission and blinded anatomical adjudication of changed segments.

<a id="five-spatial-head-followup"></a>

## 2026-12-17 · 22:57 UTC | Spatial readout on frozen native logits · defer

Literature review · [five-spatial-head](../threads/five-spatial-head.md) · [five-split-depth](../threads/five-split-depth.md) · [five-directional-gaps](../threads/five-directional-gaps.md) · [depth-pair-cost](../threads/depth-pair-cost.md) · [spatial-head-cost](../threads/spatial-head-cost.md) · [Source](../cycles/spatial-readout/neighborhood/followup/review.json)

The defensible hypothesis is that native ridge orientation selectively validates proposed membrane continuations beyond information already encoded in contextual responses. Orientation correlation and differential ridge models motivate this distinction. The strongest external counterevidence is reported improvement from probability maps alone (1506.05849v1). Locally, the previous spatial model lost overlap Dice against matched pointwise mixing even at training-matched recall, with longer omissions against the mean. Its advantage over fixed smoothing therefore fails to establish useful learned spatial integration.

Tomographic geometry, neuronal tissue, preparation, contrast and supervision differ from lung TEM. No included abstract establishes the required matched comparison or resolves incomplete annotations. Directional coherence can connect unrelated edges. The nine reused clean fields permit an exploratory test of drawing agreement and image dependence, but cannot establish anatomical completion or provide independent confirmation. No external effect size transfers.

Freeze the contextual predictions. Test a learned gate that accepts proposed gap continuations according to alignment between the proposed tangent and native membrane ridge orientation. Restrict changes to a predetermined common set of candidate gaps. This isolates directional verification from unrestricted spatial expansion.

Use identical candidate gaps, splits, training budgets and threshold-selection rules. Compare equal-capacity pointwise contextual mixing, fixed uniform and Gaussian smoothing, a magnitude-only gate and the identical directional gate with orientations randomly permuted within field and magnitude strata. Preserve native responses and gradient magnitudes. Freeze all choices before independent evaluation.

At training-matched recall, correctly aligned native evidence improves equal-region overlap Dice and shortens longest marked omission relative to every control, while increasing the blinded proportion of anatomically supported accepted continuations.

Reject if any control equals or exceeds the candidate's equal-region overlap Dice, equals or improves its mean regional longest omission, or equals or exceeds its blinded anatomical support proportion. Also reject if either drawing-based advantage against matched pointwise mixing or shuffled orientation disappears after deleting any single held region. Treat unavailable adjudication as unresolved.

Acquire independent lung TEM fields with calibrated native pixels and specimen-level separation. Prespecify gap eligibility, orientation scale, recall target, overlap support and handling of indeterminate segments. Obtain blinded anatomical review of the union of changed segments, including unmarked additions, with a common adjudication protocol. Existing images can establish feasibility only. Defer advancement until these prerequisites are met.

<a id="five-axis-budget-screening"></a>

## 2026-12-17 · 22:58 UTC | At identical areas, does averaging orientations recover more marked course than either view?

Evidence review · [five-axis-budget](../threads/five-axis-budget.md) · [five-axis-exchange](../threads/five-axis-exchange.md) · [Source](../cycles/axis-budget/allocation/screening.json)

Original · Separate cutoffs give +1.510 pp Dice. Sharing the cutoff gives -0.367 pp.

Overlap · Separate cutoffs give +0.274 pp Dice. Sharing the cutoff gives -0.910 pp.

Select 80%, 100% and 120% of each acquired mask area. Keep every tie in coordinate order and repeat all regional exclusions.

<a id="five-axis-budget-assignment"></a>

## 2026-12-17 · 22:58 UTC | Assess At identical areas, does averaging orientations recover more marked course than either view?

Investigator · [five-axis-budget](../threads/five-axis-budget.md) · [five-axis-exchange](../threads/five-axis-exchange.md) · [Source](../cycles/axis-budget/allocation/assignment.json)

The controlled protocol tests a distinct question. Does averaging improve within-field ranking when predicted area is identical? Separate cutoffs yielded Dice gains of 1.510 and 0.274 percentage points on original and overlap grids, alongside precision losses of 1.284 and 0.969 points. Shared-cutoff Dice fell by 0.367 and 0.910 points. Overlap gained 45,590 marks and lost 31,837 while selecting 38,135 additional pixels. These results motivate controlling area. Regional wins were only three and two respectively, and excluding T01 reversed the overlap advantage. The released measurements provide distinct, nonexhaustive budgets for all nine fields on both grids. The controlled protocol provides frozen acquired and inverse-transpose competitors, archived maps, drawing recovery and authentication checks. Admission remains subject to those checks.

At 80%, 100% and 120% of acquired area on each grid, the mean will improve marked recall and reduce the field mean of per-chain longest missed lengths against both individual orientations jointly in at least four of five regions. Both improvements will survive every single-region exclusion under equal regional weighting.

Overlap T40 is the strongest challenge. Transpose alone beat the mean, while averaging lost 0.540 Dice percentage points against acquired and increased omission by 86.28 nm. Averaging may dilute useful orientation-specific rankings even when overall recall rises.

Reject if any of the six grid-budget combinations has fewer than four joint regional wins, or if any leave-one-region-out recall difference is nonpositive or omission difference is nonnegative against either competitor. Ties fail.

The nine reused fields support exploratory comparison only. Failure weakens distributed ranking improvement without establishing calibration as the sole explanation. Incomplete drawings cannot establish true anatomical boundaries or anatomical precision. Independent tissue is needed for confirmation. The deployed primary, eligibility, evidence and reserved costs remain unchanged.

<a id="five-axis-budget-registration"></a>

## 2026-12-17 · 22:58 UTC | Compare equal areas on the same two views

Registration · [five-axis-budget](../threads/five-axis-budget.md) · [five-axis-exchange](../threads/five-axis-exchange.md) · [Source](../cycles/axis-budget/allocation/registration.json)

At 80%, 100% and 120% of acquired area on each grid, the mean will improve marked recall and reduce the field mean of per-chain longest missed lengths against both individual orientations jointly in at least four of five regions. Both improvements will survive every single-region exclusion under equal regional weighting.

Use the acquired view and inverse-mapped transpose separately on both grids.

Reject if any of the six grid-budget combinations has fewer than four joint regional wins, or if any leave-one-region-out recall difference is nonpositive or omission difference is nonnegative against either competitor. Ties fail.

<a id="curved-route-dependence-screening"></a>

## 2026-12-17 · 22:59 UTC | Do informative path pairs survive removal of the largest shared group in each field?

Evidence review · [curved-route-dependence](../threads/curved-route-dependence.md) · [curved-route-denominators](../threads/curved-route-denominators.md) · [Source](../cycles/route-dependence/dependence/screening.json)

T01 · 87 original and 125 overlap contests.

T24 · 74 original and 42 overlap contests.

T28 · 21 original and 21 overlap contests.

T32 · 11 original and 43 overlap contests.

T40 · 62 original and 89 overlap contests.

Report connected sets and concentration. Keep each winner sealed.

<a id="curved-route-dependence-assignment"></a>

## 2026-12-17 · 23:01 UTC | Assess Do informative path pairs survive removal of the largest shared group in each field?

Investigator · [curved-route-dependence](../threads/curved-route-dependence.md) · [curved-route-denominators](../threads/curved-route-denominators.md) · [Source](../cycles/route-dependence/dependence/assignment.json)

The controlled protocol asks a distinct, zero-fit question about spatial concentration and residual support. The authenticated census, paired alternatives, omission inventories and original chains supply the inputs for the frozen grouping operation. The released totals reconcile on both grids, including 1,383/1,240 zero-contact ties, 20/43 positive ties, 255/320 unequal contests and zero invalid contests. The paired equal-area alternatives provide the relevant competing controls. Dependence among repeated heights and shared spatial features directly motivates this audit. Directional scoring remains deferred.

After removing one largest connected component from every nonempty field, each of the five regions retains at least one unequal contest on each grid.

T32 has only 11 original-grid unequal contests, all in T39, while T38 contributes zero. Shared tips, footprints or missed intervals could transitively connect all 11, leaving the region empty despite its positive census.

Zero residual unequal contests in any region on either grid falsifies the prediction. Apply the frozen linkage and tie-breaking rules without relaxing the regional criterion.

Aggregate counts cannot establish the component structure in advance. A pass permits further design review only. Residual components need not be independent, grids repeat acquisitions, and T24 and T28 each have one field. The audit establishes neither directional superiority nor generalization or true anatomical boundaries.

<a id="curved-route-dependence-registration"></a>

## 2026-12-17 · 23:01 UTC | Check dependence among unequal route comparisons

Registration · [curved-route-dependence](../threads/curved-route-dependence.md) · [curved-route-denominators](../threads/curved-route-denominators.md) · [Source](../cycles/route-dependence/dependence/registration.json)

After removing one largest connected component from every nonempty field, each of the five regions retains at least one unequal contest on each grid.

Connect contests by shared tips, added pixels or bounded missed spans.

Zero residual unequal contests in any region on either grid falsifies the prediction. Apply the frozen linkage and tie-breaking rules without relaxing the regional criterion.

<a id="five-axis-budget-result"></a>

## 2026-12-17 · 23:02 UTC | At identical areas, does averaging orientations recover more marked course than either view?

Measured result · [five-axis-budget](../threads/five-axis-budget.md) · [five-axis-exchange](../threads/five-axis-exchange.md) · [Source](../experiments/five-axis-budget/results.json)

0 of 6 grid and area combinations passed all criteria.

Original · 0.8× area · Both contrasts improved recall and shortened omissions in T01.

Against acquired · recall +0.823 pp, omission -80.53 nm, 43,114 marks gained and 36,734 lost at equal area.

Against transpose · recall +2.456 pp, omission +9.35 nm, 51,933 marks gained and 33,521 lost at equal area.

Original · 1.0× area · Both contrasts improved recall and shortened omissions in T01 and T32.

Against acquired · recall +1.044 pp, omission -28.12 nm, 43,509 marks gained and 35,515 lost at equal area.

Against transpose · recall +2.494 pp, omission +30.46 nm, 51,620 marks gained and 32,399 lost at equal area.

Original · 1.2× area · Both contrasts improved recall and shortened omissions in T01 and T24.

Against acquired · recall +1.216 pp, omission -1.44 nm, 43,019 marks gained and 33,201 lost at equal area.

Against transpose · recall +2.473 pp, omission -11.69 nm, 50,239 marks gained and 30,777 lost at equal area.

Overlap · 0.8× area · Both contrasts improved recall and shortened omissions in T01 and T32.

Against acquired · recall +0.265 pp, omission -131.65 nm, 38,837 marks gained and 37,438 lost at equal area.

Against transpose · recall +2.487 pp, omission +3.45 nm, 49,981 marks gained and 30,428 lost at equal area.

Overlap · 1.0× area · Both contrasts improved recall and shortened omissions in T01 and T32.

Against acquired · recall +0.385 pp, omission -21.98 nm, 37,876 marks gained and 35,657 lost at equal area.

Against transpose · recall +2.498 pp, omission -15.18 nm, 49,852 marks gained and 29,514 lost at equal area.

Overlap · 1.2× area · Both contrasts improved recall and shortened omissions in T01 and T32.

Against acquired · recall +0.619 pp, omission -25.93 nm, 37,314 marks gained and 33,020 lost at equal area.

Against transpose · recall +2.630 pp, omission -4.11 nm, 49,805 marks gained and 28,115 lost at equal area.

2.2 minutes across 36 attempts. No new fits.

<a id="five-axis-budget-interpretation"></a>

## 2026-12-17 · 23:02 UTC | At identical areas, does averaging orientations recover more marked course than either view?

Interpretation · [five-axis-budget](../threads/five-axis-budget.md) · [five-axis-exchange](../threads/five-axis-exchange.md) · [Source](../cycles/axis-budget/allocation/interpretation.json)

Rejected. At equal selected area, averaging consistently improved recognition of drawn marks, but failed the forecast of distributed improvement in continuity. At 80%, 100% and 120% of acquired area, respectively, candidate-minus-control effects were as follows. Recall differences are percentage points and omission differences are nanometres.

Original grid versus acquired: recall +0.823, +1.044, +1.216 and omission −80.53, −28.12, −1.44. Versus transpose: recall +2.456, +2.494, +2.473 and omission +9.35, +30.46, −11.69.

Overlap grid versus acquired: recall +0.265, +0.385, +0.619 and omission −131.65, −21.98, −25.93. Versus transpose: recall +2.487, +2.498, +2.630 and omission +3.45, −15.18, −4.11.

All six comparisons failed. Joint regional wins numbered 1, 2, 2 on the original grid and 2, 2, 2 on the overlap grid, below four required. Every recall advantage survived single-region exclusion. Omission improvement survived only three of six comparisons against acquired and none against transpose. At the original 100% budget, averaging gained 2.494 recall points against transpose while increasing mean omission by 30.46 nm and maximum missed length by 201.96 nm.

Averaging may suppress orientation-dependent prediction noise and improve the ranking of isolated drawn marks. The strongest alternative is dilution of orientation-specific responses along coherent contours. Redistributing a fixed pixel budget toward scattered marks can increase recall while opening longer contiguous gaps. Equal area excludes increased selection volume as a sufficient explanation for the recall gains. Calibration alone remains unproven.

Nine reused fields with incomplete drawings establish exploratory recognition differences only. Native-resolution predictions provide no independent image-edge evidence. Anatomical boundary accuracy, precision and generalization remain unresolved. The deployed choice remains unchanged.

Does local contour orientation predict where averaging disrupts continuity? On independent tissue, compare a prespecified orientation-selective fusion rule with averaging, both single orientations and a spatially shuffled orientation gate at identical areas. Stratify missed lengths by independently measured native image-edge direction and strength. Require blinded anatomical tracing to assess boundary accuracy separately.

<a id="curved-route-dependence-result"></a>

## 2026-12-17 · 23:03 UTC | Do informative path pairs survive removal of the largest shared group in each field?

Measured result · [curved-route-dependence](../threads/curved-route-dependence.md) · [curved-route-denominators](../threads/curved-route-denominators.md) · [Source](../experiments/curved-route-dependence/results.json)

Every region retained at least one contest on each grid. A scoring decision is still required.

T01 · original · 11 components cover 87 contests. 49 remain after removing the largest component in each field.

T01 · overlap · 25 components cover 125 contests. 80 remain after removing the largest component in each field.

T24 · original · 5 components cover 74 contests. 43 remain after removing the largest component in each field.

T24 · overlap · 5 components cover 42 contests. 14 remain after removing the largest component in each field.

T28 · original · 6 components cover 21 contests. 13 remain after removing the largest component in each field.

T28 · overlap · 10 components cover 21 contests. 17 remain after removing the largest component in each field.

T32 · original · 4 components cover 11 contests. 7 remain after removing the largest component in each field.

T32 · overlap · 8 components cover 43 contests. 22 remain after removing the largest component in each field.

T40 · original · 12 components cover 62 contests. 40 remain after removing the largest component in each field.

T40 · overlap · 13 components cover 89 contests. 43 remain after removing the largest component in each field.

0.1 minutes across 1 attempts. No new fits.

<a id="curved-route-dependence-interpretation"></a>

## 2026-12-17 · 23:04 UTC | Do informative path pairs survive removal of the largest shared group in each field?

Interpretation · [curved-route-dependence](../threads/curved-route-dependence.md) · [curved-route-denominators](../threads/curved-route-denominators.md) · [Source](../cycles/route-dependence/dependence/interpretation.json)

The forecast held in all five regions on both grids. Removing the largest connected component per nonempty field retained 152/255 (0.5961) original-grid contests and 176/320 (0.5500) overlap-grid contests. Relative to the unpruned denominators, retention changed by −0.4039 and −0.4500, respectively. Overlap retention was 0.0461 lower. Regional residual counts were 49, 43, 13, 7 and 40 on the original grid and 80, 14, 17, 22 and 43 in corresponding regions on the overlap grid. The signed decision permits further design review only.

No registered forecast failed. The anticipated collapse in the sparsest original-grid region did not occur. Seven of eleven contests survived across three components, although only one field contributed. Its companion field had zero original contests and lost both overlap contests. Elsewhere, one overlap component contained 0.6667 of its field’s contests.

Spatially dispersed omissions could provide multiple opportunities for native image gradients to discriminate between equal-area routes. Grouping shared endpoints, intersecting footprints and common missed intervals reduced redundancy while preserving regional coverage. Recognition of marked drawing sites establishes an opportunity for discrimination. Native edge evidence requires an independent image measurement, and anatomical validity requires separate reference evidence.

The strongest alternative is residual dependence from common acquisition conditions, drawing conventions or geometry across disconnected components. Two regions each contain a single field, and both grids reuse acquisitions. The equal-area alternatives control added area but direction was discarded. P, image-error deltas and omission-length deltas against either alternative or an unchanged baseline remain unresolved. No efficacy or anatomical gain follows.

Does independent native edge evidence predict which geometry-matched, equal-area route recovers more marked sites? Seek separate admission for a blinded paired experiment with frozen edge measurements, exchangeable orientation blocks and region-level inference. Compare intact images with spatially shifted edge maps preserving local texture, using identical route pairs and common denominators. Require a reproducible preference advantage over the shifted control before considering segmentation changes.

<a id="curved-route-dependence-followup"></a>

## 2026-12-17 · 23:05 UTC | Check dependence among unequal route comparisons · propose

Literature review · [curved-route-dependence](../threads/curved-route-dependence.md) · [curved-route-denominators](../threads/curved-route-denominators.md) · [Source](../cycles/route-dependence/dependence/followup/review.json)

The existing clean images and incomplete drawings support a distinct retrospective discrimination experiment in principle. Previous component removal established regional availability of contests. It left the direction of image preference unresolved. The next hypothesis is that native gradient alignment predicts which equal-area route recovers more marked drawing sites after controlling for geometry and shared drawing fragments.

The strongest counterevidence is that integrated region and gradient methods reportedly outperform conventional gradient-only boundary finding. Higher-order curvature dependencies could also produce apparent preference despite endpoint matching. A single contributing field sustained the sparsest original-grid region, and both grids reuse acquisitions. Drawing conventions may favor conspicuous edges. Medical segmentation, ophthalmic skeletons, natural photographs and brain-map nulls provide methodological motivation only. No external effect size transfers. Marked-site recovery cannot establish anatomical correctness or performance on genuinely unmarked boundaries.

Freeze existing candidate pairs before inspecting native scores. Match endpoint configuration, route length, curvature, endpoint tangents and added area within preregistered tolerances. Score each route by mean absolute native intensity-gradient projection onto its local normal, excluding shared pixels and endpoint neighborhoods. Blind scoring to drawing outcomes. Restore paired preference direction and group contests transitively by shared endpoints, drawing fragments, missed intervals or intersecting footprints.

Use identical eligible pairs and denominators for intact and shifted maps. Apply preregistered common within-field displacements to gradient vector maps, preserving local texture and checking orientation distributions, autocorrelation and valid support. Exclude drawing-outcome ties before scoring and count score ties as half agreement. Average contests within dependency components, components within fields and fields within regions. Treat grids as paired sensitivity analyses. Evaluate regional contrasts using only justified exchangeable orientation blocks.

On each grid, intact image alignment will yield greater component-balanced agreement with the route recovering more marked sites than spatially shifted alignment in every represented region.

Reject the registered prediction if any of the five regions on either grid has intact agreement minus mean shifted agreement less than or equal to zero. Withhold a positive inference if the prespecified regional randomization test fails its one-sided 0.05 threshold or its exchangeability assumptions fail.

Obtain separate experiment admission, registered image-to-drawing alignment, recoverable directed route pairs, fragment identities, acquisition provenance, frozen gradient scale and matching tolerances, and sufficient eligible components and valid shifts in every region. Verify exchangeability and attainable test resolution before unblinding. If these checks fail, defer inference. Independent anatomical references are required for any subsequent efficacy claim.

<a id="curved-route-dependence-inputs"></a>

## 2026-12-17 · 23:05 UTC | Eligible for a feasibility check · Do informative path pairs survive removal of the largest shared group in each field?

Source decision · [curved-route-dependence](../threads/curved-route-dependence.md) · [Source](../cycles/route-dependence/dependence/followup/inputs.json)

The decisive requirement is recoverable directed route pairs linked to registered native images and drawings. Their geometry, gradient scores and displaced controls are derived from observed data. Shifting existing gradient maps is an allowed control transformation. Independent anatomical references concern a subsequent efficacy claim and are unnecessary for this exploratory measurement.

Use only supplied acquisitions, their annotations and verifiable products derived from those observations. Never create artificial training or test material, introduce competing anatomy, simulate an acquisition, supply missing labels or substitute another dataset. Ranking a score map, assigning weights, withholding observed data and shuffling an existing control are allowed. A virtual section must trace to acquired contours. Additional evidence needed only for a later biological claim is not a dependency of an exploratory measurement.

<a id="five-axis-budget-followup"></a>

## 2026-12-17 · 23:07 UTC | Compare equal areas on the same two views · propose

Literature review · [five-axis-budget](../threads/five-axis-budget.md) · [five-axis-exchange](../threads/five-axis-exchange.md) · [Source](../cycles/axis-budget/allocation/followup/review.json)

Geometric merging can improve microscopy segmentation (32193485). Two boundary studies support treating gaps and topology as separate outcomes (2002.01036v1, 2404.18539v2). None establishes that local image direction identifies the better orientation response. The next hypothesis is that orientation-specific responses supported by neighboring evidence along the native image tangent can recover drawn contour gaps at fixed area.

The strongest counterevidence is the previous original-grid 100% result against transpose. Averaging gained 2.494 recall points while mean omission increased 30.46 nm and maximum missed length increased 201.96 nm. No comparison achieved distributed joint improvement. Directional disagreement may reflect noise or unrelated texture. Neuronal membrane topology and nuclei segmentation do not establish lung anatomy or transferable effect sizes. Abstract claims remain unverified.

Freeze both aligned response maps. Estimate tangent and coherence independently from clean native grayscale images using a Gaussian structure tensor with derivative scale one pixel and integration scale three pixels. Where coherence is at least 0.5, choose the orientation whose response averages higher at offsets ±2 and ±4 pixels along the tangent, excluding the center. Use its center score. Elsewhere and on ties use the arithmetic mean. Rank globally within each field with fixed tie breaking.

Compare averaging, acquired, inverse-aligned transpose and 999 seeded within-field circular shifts of the orientation-choice map, retaining the original coherence mask. Match exact pixel counts at the previous three budgets on both grids. Freeze drawing correspondence and omission scoring. Report coherent and weak-edge strata separately.

At equal area, neighboring tangent evidence will shorten contiguous omissions on coherent drawn contours without sacrificing overall drawn-mark recall. The advantage should weaken when gate location is randomized.

Require all six grid-budget combinations to show lower mean coherent-contour omission and nondecreasing overall recall versus each deterministic control, jointly in at least four regions per comparison. Require pooled omission improvement over averaging to exceed the 95th percentile of shifted-gate improvements in every combination and remain positive after each single-region exclusion. Reject if any requirement fails.

Existing clean images and incomplete drawings support this distinct exploratory test if aligned continuous orientation scores, spatial calibration, ordered drawn contours and sufficient coherent segments in at least four regions are available. Verify these before scoring and defer if absent. Freeze all choices before inspecting results. Independent tissue and blinded anatomical tracing remain necessary for confirmation, precision and deployment changes.

<a id="five-axis-budget-inputs"></a>

## 2026-12-17 · 23:08 UTC | Eligible for a feasibility check · At identical areas, does averaging orientations recover more marked course than either view?

Source decision · [five-axis-budget](../threads/five-axis-budget.md) · [Source](../cycles/axis-budget/allocation/followup/inputs.json)

The exploratory test requires existing aligned orientation scores and sufficient coherent segments derived from the supplied observations. Circular shifts rearrange an existing choice map and introduce no fabricated anatomy. Independent tissue and blinded tracing are reserved for subsequent confirmation and are not inputs to this test.

Use only supplied acquisitions, their annotations and verifiable products derived from those observations. Never create artificial training or test material, introduce competing anatomy, simulate an acquisition, supply missing labels or substitute another dataset. Ranking a score map, assigning weights, withholding observed data and shuffling an existing control are allowed. A virtual section must trace to acquired contours. Additional evidence needed only for a later biological claim is not a dependency of an exploratory measurement.

<a id="five-verified-centering-screening"></a>

## 2026-12-17 · 23:16 UTC | Does median centering transfer with verified training projections?

Evidence review · [five-verified-centering](../threads/five-verified-centering.md) · [five-split-depth](../threads/five-split-depth.md) · [spatial-head-cost](../threads/spatial-head-cost.md) · [five-spatial-head](../threads/five-spatial-head.md) · [five-field-centering](../threads/five-field-centering.md) · [Source](../cycles/verified-field-calibration/centering/screening.json)

Reopened after the missing evidence was checked. Verified 36 training field and fold pairs and 144 map hashes before review.

Repeated excess on both grids. Area ratios on overlap · T05 1.93×, T38 3.29×.

Repeated shortfall on both grids. Area ratios on overlap · T28 0.59×, T44 0.64×, T46 0.25×.

T38 and T28 differ in direction at 5.510 nm per pixel.

Compare every transformation on the same stored native score. Keep each group out of calibration.

<a id="five-verified-centering-assignment"></a>

## 2026-12-17 · 23:16 UTC | Assess Does median centering transfer with verified training projections?

Investigator · [five-verified-centering](../threads/five-verified-centering.md) · [five-split-depth](../threads/five-split-depth.md) · [spatial-head-cost](../threads/spatial-head-cost.md) · [five-spatial-head](../threads/five-spatial-head.md) · [five-field-centering](../threads/five-field-centering.md) · [Source](../cycles/verified-field-calibration/centering/assignment.json)

The controlled protocol tests a distinct question about field-wide cutoff transfer using frozen scores. Both grids satisfy the integer area inequalities for excess selection in T05 and T38 and deficient selection in T28, T44 and T46 across four distinct regions. T38 and T28 share pitch. Overlap improves Dice in all nine fields, but precision falls in T38, T39 and T46. The verified bank resolves the earlier deferral with 36 fold-specific training pairs and 144 hash-verified native maps, matched to ledger receipts and excluded-group parents. Frozen late, opposite shift and midrank adequately control baseline performance, shift direction and area equalization. Retain zero new fits or projections, 40 training cutoffs and all ten raw replay checks.

Median subtraction, the sole primary, will strictly outperform all three controls on region-balanced overlap Dice. Its gain over late will remain positive on the original grid and after each overlap region omission, without reducing overlap mean precision or recall or increasing mean longest omission.

T44 and T46 share pitch, fitted parents and cutoff, yet overlap recall is 47.87% versus 21.96%. Genuine tissue prevalence, annotation coverage or poor ranking could produce these differences. Centering could remove meaningful variation or worsen omissions. Midrank matching or beating centering would challenge the displacement explanation.

Any control tying or beating centered overlap Dice, any nonpositive required gain over late, or any safeguard violation closes the forecast without tuning. Retain every loss and explicitly report T38 precision and T46 recall. A raw replay mismatch requires stopping for source diagnosis.

The trigger was chosen after inspecting nine reused fields. Both grids measure the same acquisitions. Area ratios cannot establish score drift, and scalar centering preserves ranking apart from storage ties. Even success would warrant independent replication and establish neither generalization nor true anatomical boundaries.

<a id="five-verified-centering-registration"></a>

## 2026-12-17 · 23:16 UTC | Transfer a training cutoff between acquisitions

Registration · [five-verified-centering](../threads/five-verified-centering.md) · [five-split-depth](../threads/five-split-depth.md) · [spatial-head-cost](../threads/spatial-head-cost.md) · [five-spatial-head](../threads/five-spatial-head.md) · [five-field-centering](../threads/five-field-centering.md) · [Source](../cycles/verified-field-calibration/centering/registration.json)

Median subtraction, the sole primary, will strictly outperform all three controls on region-balanced overlap Dice. Its gain over late will remain positive on the original grid and after each overlap region omission, without reducing overlap mean precision or recall or increasing mean longest omission.

Compare the original response, adding the median and a tied midrank on the whole field.

Any control tying or beating centered overlap Dice, any nonpositive required gain over late, or any safeguard violation closes the forecast without tuning. Retain every loss and explicitly report T38 precision and T46 recall. A raw replay mismatch requires stopping for source diagnosis.

<a id="five-verified-centering-result"></a>

## 2026-12-17 · 23:33 UTC | Does median centering transfer with verified training projections?

Measured result · [five-verified-centering](../threads/five-verified-centering.md) · [five-split-depth](../threads/five-split-depth.md) · [spatial-head-cost](../threads/spatial-head-cost.md) · [five-spatial-head](../threads/five-spatial-head.md) · [five-field-centering](../threads/five-field-centering.md) · [Source](../experiments/five-verified-centering/results.json)

Original vs archive · Dice 51.1099% · +10.069 pp (+24.535% relative) · Longest miss -213.13 nm.

Original vs midrank · Dice 51.1099% · -0.517 pp (-1.002% relative) · Longest miss +173.04 nm.

Original vs opposite · Dice 51.1099% · +1.986 pp (+4.043% relative) · Longest miss +112.00 nm.

Original vs late · Dice 51.1099% · +0.416 pp (+0.820% relative) · Longest miss +49.41 nm.

Overlap vs archive · Dice 52.9547% · +9.369 pp (+21.496% relative) · Longest miss -285.97 nm.

Overlap vs midrank · Dice 52.9547% · -0.165 pp (-0.310% relative) · Longest miss +139.45 nm.

Overlap vs opposite · Dice 52.9547% · +2.593 pp (+5.148% relative) · Longest miss +112.42 nm.

Overlap vs late · Dice 52.9547% · +0.651 pp (+1.244% relative) · Longest miss +73.48 nm.

T38 · precision changed by +3.834 pp on overlap.

T46 · recall changed by +7.267 pp on overlap.

Failed · better_midrank, every_exclusion, recall, omission.

14.6 minutes across 67 attempts. No new fits.

<a id="five-verified-centering-interpretation"></a>

## 2026-12-17 · 23:34 UTC | Does median centering transfer with verified training projections?

Interpretation · [five-verified-centering](../threads/five-verified-centering.md) · [five-split-depth](../threads/five-split-depth.md) · [spatial-head-cost](../threads/spatial-head-cost.md) · [five-spatial-head](../threads/five-spatial-head.md) · [five-field-centering](../threads/five-field-centering.md) · [Source](../cycles/verified-field-calibration/centering/interpretation.json)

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

Midrank exceeded centered Dice on both grids. Removing the most favorable region reversed the overlap gain against baseline to −0.00333. Three of five regions lost overlap Dice. In one, recall fell 0.13245 and omission increased 395.37 nm. Aggregate recall and omission safeguards both failed. The prespecified excess-selection field gained precision by 0.03834 on overlap and 0.03745 on original. The deficient-selection field gained recall by 0.07267 and 0.06708 respectively, yet its overlap recall remained 0.29225 versus 0.58452 with midrank.

Subtracting the field median changes the effective cutoff and may compensate for additive detector drift. Genuine differences in basal lamina prevalence or annotation coverage could instead shift the marginal distribution and make centering suppress valid tissue. Midrank performance weakens the displacement hypothesis. Poor within-field ranking remains plausible.

Equal-area skeleton recovery was identical across all four frozen-map transformations at fractions 0.01, 0.02 and 0.04 despite merged levels. Rounding changed no cutoff decisions. Against baseline, native image error, route preference, displacement and other placement measures were unchanged. Recognition changes establish neither improved native edge evidence nor anatomical accuracy. Nine retrospectively selected fields and two grids of the same acquisitions provide no independent replication.

Does detector displacement persist conditional on tissue class? In independent regions, obtain blinded exhaustive annotations and repeat acquisitions of identical tissue under randomized imaging conditions. Compare frozen baseline, median subtraction and midrank at training-only cutoffs. Test whether foreground and background distributions shift together within paired acquisitions while independently varying tissue prevalence across fields. Require improved held-region Dice without recall or omission deterioration.

<a id="five-verified-centering-followup"></a>

## 2026-12-17 · 23:35 UTC | Transfer a training cutoff between acquisitions · propose

Literature review · [five-verified-centering](../threads/five-verified-centering.md) · [five-split-depth](../threads/five-split-depth.md) · [spatial-head-cost](../threads/spatial-head-cost.md) · [five-spatial-head](../threads/five-spatial-head.md) · [five-field-centering](../threads/five-field-centering.md) · [Source](../cycles/verified-field-calibration/centering/followup/review.json)

Hypothesis: changing surrounding membrane representation alone can suppress recognition of an unchanged drawn membrane through a field-wide percentile cutoff. Joint score mass determines threshold-dependent confusion counts (2611.14279v1). Systematic drawing preferences can distort apparent class proportions (2111.13410v3). Neither abstract establishes this mechanism in lung TEM.

The strongest counterevidence is that midrank beat centering on both grids and substantially recovered the deficient field. Equal-area recovery was identical across transformations, leaving weak local ranking plausible. The earlier aggregate gain reversed after removing one region. Joint prediction also lacked clear superiority over direct utility in the reported reference comparison. Outside tasks supply no transferable effect size. Existing drawings support a controlled sensitivity experiment only. Undrawn pixels have unknown class, and the two grids share acquisitions.

Freeze clean-image detector maps before intervention. Within each field, reserve a fixed drawn target and divide the disjoint remainder into equal-area tiles. Using drawings alone, pair tiles with high versus low traced membrane length per area. Construct two equal-size score pools containing the identical target and common remainder, exchanging only the paired context tiles. Recompute the previously frozen midrank cutoff on each pool and score only the unchanged target. Never rerun inference on mosaics.

Apply the frozen absolute cutoff to both pools. Target decisions must be identical. Include equal-density tile exchanges matched for area and tile count. Freeze target selection, pairing, tie handling and the existing recognition tolerance before inspecting scores. Average paired effects within regions, then weight regions equally.

Greater surrounding traced density raises the effective raw cutoff and reduces target skeleton recall, with longer contiguous omissions. This tests dependence on context composition independently of changes in target evidence.

Reject the directional hypothesis if, on either grid, the region-mean high-minus-low raw cutoff is nonpositive, target recall is nonnegative, or longest omission is nonpositive, or if the recall loss does not exceed the mean absolute recall change under matched equal-density exchanges. Any absolute-cutoff target change invalidates the experiment.

Require recoverable frozen scores, original cutoff conventions, registered drawings and sufficient disjoint tiles for both exchanges in each region. Defer if these are unavailable. Establishing true prevalence effects or selecting a replacement cutoff requires independent fields with blinded exhaustive labels and measured acquisition conditions. No retuning or anatomical accuracy claim follows from this diagnostic.

<a id="five-verified-centering-inputs"></a>

## 2026-12-17 · 23:36 UTC | Eligible for a feasibility check · Does median centering transfer with verified training projections?

Source decision · [five-verified-centering](../threads/five-verified-centering.md) · [Source](../cycles/verified-field-calibration/centering/followup/inputs.json)

The diagnostic requires recoverable detector scores and enough disjoint tiles selected from registered drawings. Exchanging observed scores creates derived comparison pools without fabricating images or anatomy. Independent fields and exhaustive labels are needed only for subsequent biological claims or cutoff selection, so they are excluded from the diagnostic’s dependencies.

Use only supplied acquisitions, their annotations and verifiable products derived from those observations. Never create artificial training or test material, introduce competing anatomy, simulate an acquisition, supply missing labels or substitute another dataset. Ranking a score map, assigning weights, withholding observed data and shuffling an existing control are allowed. A virtual section must trace to acquired contours. Additional evidence needed only for a later biological claim is not a dependency of an exploratory measurement.

<a id="five-depth-pairing-result"></a>

## 2026-12-18 · 00:08 UTC | Does averaging two depths beat two heads at one depth?

Measured result · [five-depth-pairing](../threads/five-depth-pairing.md) · [five-split-depth](../threads/five-split-depth.md) · [depth-pair-cost](../threads/depth-pair-cost.md) · [Source](../experiments/five-depth-pairing/results.json)

Cross-depth pairing changed overlap Dice by +3.869 pp (+8.04% relative). The paired 95% interval was +3.629 pp to +4.109 pp. Withheld for original/matched_recall_vs_u, original/omission_nm_vs_u, original/T28_omission_nm_vs_u, original/omission_nm_vs_m, original/T28_omission_nm_vs_m, overlap/matched_recall_vs_u, overlap/omission_nm_vs_u, overlap/T28_omission_nm_vs_u, overlap/omission_nm_vs_m, overlap/T28_omission_nm_vs_m.

The two crossed cells were scored separately. U uses two middle heads. The interval describes five schedule pairs on the same acquisitions. No individual seed enters the leaderboard.

Grid · Pair or region · Two middle · Two final · Crossed · Balanced Δ · Matched recall Δ vs U

Original · p1 · 47.98% · 46.07% · 50.44% · +3.419 pp · -5.714 pp

Original · p2 · 47.64% · 45.62% · 50.20% · +3.572 pp · -6.002 pp

Original · p3 · 47.79% · 45.61% · 50.60% · +3.899 pp · -5.268 pp

Original · p4 · 47.94% · 45.95% · 50.38% · +3.435 pp · -5.727 pp

Original · p5 · 47.87% · 46.07% · 50.57% · +3.601 pp · -5.255 pp

Original · T01 · 38.68% · 34.29% · 41.84% · +5.358 pp · -16.608 pp

Original · T24 · 64.13% · 60.86% · 65.72% · +3.229 pp · -0.510 pp

Original · T28 · 59.04% · 52.85% · 57.31% · +1.360 pp · -7.422 pp

Original · T32 · 36.73% · 35.60% · 43.15% · +6.988 pp · -1.317 pp

Original · T40 · 40.64% · 45.71% · 44.17% · +0.993 pp · -2.107 pp

Original · Mean · 47.84% · 45.86% · 50.44% · +3.586 pp · -5.593 pp

Overlap · p1 · 48.66% · 47.94% · 51.93% · +3.630 pp · -4.133 pp

Overlap · p2 · 48.20% · 47.43% · 51.68% · +3.870 pp · -4.573 pp

Overlap · p3 · 48.70% · 47.59% · 52.32% · +4.170 pp · -3.988 pp

Overlap · p4 · 48.68% · 47.54% · 51.93% · +3.826 pp · -4.496 pp

Overlap · p5 · 48.71% · 48.05% · 52.23% · +3.849 pp · -3.967 pp

Overlap · T01 · 39.65% · 35.79% · 43.90% · +6.179 pp · -14.564 pp

Overlap · T24 · 64.10% · 62.75% · 66.82% · +3.395 pp · +0.401 pp

Overlap · T28 · 59.91% · 56.23% · 59.61% · +1.542 pp · -5.708 pp

Overlap · T32 · 37.99% · 37.21% · 43.39% · +5.784 pp · -0.270 pp

Overlap · T40 · 41.28% · 46.57% · 46.37% · +2.445 pp · -1.015 pp

Overlap · Mean · 48.59% · 47.71% · 52.02% · +3.869 pp · -4.231 pp

260 attempts · 18369.0 CPU seconds · 17384.3 elapsed seconds · 15,335,015,379 local bytes.

<a id="five-depth-pairing-interpretation"></a>

## 2026-12-18 · 00:09 UTC | Does averaging two depths beat two heads at one depth?

Interpretation · [five-depth-pairing](../threads/five-depth-pairing.md) · [five-split-depth](../threads/five-split-depth.md) · [depth-pair-cost](../threads/depth-pair-cost.md) · [Source](../cycles/depth-pairing/pairing/interpretation.json)

Recognition improved, but advancement is withheld. Original/overlap Dice deltas were +0.03586/+0.03869 against balanced same-depth ensembles, +0.02595/+0.03431 against middle-depth ensembles, +0.04576/+0.04307 against final-depth ensembles, +0.02735/+0.03607 against middle singles and +0.04685/+0.04344 against final singles. Shared schedules yielded −0.00022/−0.00025. Against the two crossed orientations, deltas were +0.00015/+0.00030 and −0.00015/−0.00030. The five overlap paired effects were +0.03630, +0.03870, +0.04170, +0.03826 and +0.03849, with 95% Student interval [0.03629, 0.04109]. All five regions and every leave-one-region-out mean were positive on both grids.

The recognition forecast passed. The anticipated preservation of coverage failed every morphology criterion. After training-recall matching, held recall fell 0.05593/0.04231 against middle ensembles. Mean omission increased 134.06/110.18 nm against middle ensembles and 137.81/112.55 nm against middle singles. In the prespecified vulnerable region, increases reached 405.82/155.87 and 427.95/183.49 nm respectively. Another region lost matched Dice by 0.02463/0.01868 against balanced ensembles. Its weakest field gained precision by 0.21969/0.17892 while losing recall by 0.03557/0.01748.

Complementary depth representations could improve discrimination of native edges. Against balanced ensembles, fixed-area recovery increased 0.06374/0.06165, faint reach 0.05537/0.05071 and route preference 0.02527/0.01679. Reported paired image error decreased 0.59489/0.61851 and displacement decreased 1.37/1.04 nm. The strongest alternative is selective suppression of ambiguous segments through logit averaging and calibration. Precision gained 0.07844/0.07086 versus recall gains of only 0.00512/0.01302. Matched omission increased 58.13/32.96 nm. Shared schedules reproduced the recognition benefit.

Five schedule pairs quantify optimization variability conditional on nine reused drawings. Native edge agreement cannot establish anatomical continuity, membrane width or chemical identity. All decision comparisons were available. Individual single-head effects were unavailable separately.

Can training-only normalization of each head’s logit scale preserve complementary edge information while preventing omission? Compare normalized and raw cross-depth averaging against identically normalized same-depth ensembles on independent tissue, holding supervision, schedules and calibration fixed. Require improved recognition and native edge retrieval without longer omissions or lower matched recall on either grid.

<a id="five-depth-pairing-literature"></a>

## 2026-12-18 · 00:09 UTC | Does averaging two depths beat two heads at one depth?

Literature review · [five-depth-pairing](../threads/five-depth-pairing.md) · [five-split-depth](../threads/five-split-depth.md) · [depth-pair-cost](../threads/depth-pair-cost.md) · [Source](../cycles/depth-pairing/pairing/followup/review.json)

Test whether unequal logit scales allow one depth to suppress faint segments supported by the other. Multiscale EM boundary detection motivates complementary information (1703.08493v2). Boundary ambiguity can distort confidence (42959760), while ensemble recovery depends on shared positive evidence (38978709). Calibration does not reliably improve sensitivity (2209.09563v1). These abstract-level claims motivate a hypothesis only.

The strongest counterevidence is the previous simultaneous improvement in fixed-area retrieval and deterioration in matched coverage. Against middle ensembles, held recall fell 0.05593/0.04231 and mean omission grew 134.06/110.18 nm, reaching 405.82/155.87 nm in the vulnerable region. Genuine disagreement about segment presence could survive normalization. Shared schedules reproduced recognition gains, weakening a schedule-diversity explanation. Recursive EM networks, MRI regularization and deliberately high-recall ensembles establish neither scale imbalance nor transferable effect sizes here. Incomplete drawings cannot establish true background, anatomical continuity or calibrated probabilities.

Freeze the existing heads. Within each training fold, estimate each head's logit standard deviation over the same valid image pixels. Divide each logit by its positive training standard deviation without centering, then average equally. Compare the normalization-by-depth interaction in a paired factorial experiment. Record whether raw disagreements on omitted drawn segments favor the larger-scale head and whether normalization reverses those decisions.

Cross raw and normalized fusion with both crossed orientations, middle-middle and final-final pairs. Preserve weights, schedules, supervision, folds, image processing, area budgets and training-only threshold-selection rules. Include a common positive rescaling of both logits as a ranking-invariant control. Average orientations and schedules within region before equal-region aggregation. Freeze the previously vulnerable region designation.

Normalization reduces cross-depth mean omission more than it reduces balanced same-depth omission, while retaining superior drawing Dice and fixed-area native-edge recovery. It restores matched coverage against middle-depth ensembles on both grids.

On either grid, reject if the raw-minus-normalized mean omission reduction for crossed pairs minus that for balanced same-depth pairs is ≤0, or normalized crossed Dice or fixed-area edge recovery minus normalized balanced performance is ≤0. Also reject if normalized crossed matched recall is lower or mean omission higher than normalized middle-middle overall, or if vulnerable-region omission exceeds normalized middle-middle. Require every gate independently.

Existing clean images and incomplete drawings support this distinct exploratory fusion intervention if separate frozen head logits or reproducible checkpoints, training-fold pixels, spatial calibration and region assignments are available. Aggregate prior results alone are insufficient. Verify nonzero scales and measurable relative scale differences before testing. Independent tissue with blinded, sufficiently complete contour annotations is required for confirmatory advancement. Reused drawings and schedule replicates cannot supply independent biological validation.

<a id="five-depth-pairing-inputs"></a>

## 2026-12-18 · 00:10 UTC | Eligible for a feasibility check · Does averaging two depths beat two heads at one depth?

Source decision · [five-depth-pairing](../threads/five-depth-pairing.md) · [Source](../cycles/depth-pairing/pairing/followup/inputs.json)

The exploratory intervention requires separate frozen head logits or reproducible checkpoints derived from the supplied observations. Aggregate results cannot recover the head-specific scales or disagreements. Independent annotated tissue is required only for subsequent confirmatory advancement and is therefore excluded from the exploratory input requirements.

Use only supplied acquisitions, their annotations and verifiable products derived from those observations. Never create artificial training or test material, introduce competing anatomy, simulate an acquisition, supply missing labels or substitute another dataset. Ranking a score map, assigning weights, withholding observed data and shuffling an existing control are allowed. A virtual section must trace to acquired contours. Additional evidence needed only for a later biological claim is not a dependency of an exploratory measurement.
