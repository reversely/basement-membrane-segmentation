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
