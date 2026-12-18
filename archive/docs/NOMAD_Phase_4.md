# Phase 4 · How to compare segmentation methods

**NOMAD 1.12 · Proposed study protocol · 16 December 2026**  
[Phase 1 — Data and testable questions](NOMAD_Phase_1.md) · [Phase 2 — Methods and evidence](NOMAD_Phase_2.md) · [Phase 3 — Grounding hypotheses](NOMAD_Phase_3.md) · [Phase 5 — Agent decisions](NOMAD_Phase_5.md)

## 1. What every experiment reports

Compare the candidate with its parent on the same held-out images. Lead with the change in **whole-field Dice** against the supplied drawing. Show precision and recall, then identify the stretches gained or lost and the effect on measurements there. Use the same scoring procedure for every segmentation method.

| Question | Evidence | Role |
|---|---|---|
| Did segmentation improve? | Dice, precision and recall on the automatic binary mask | Common benchmark |
| Where did it change? | Omissions, displacement, route choice and performance by contrast and sampling | Explain robustness |
| What would a reader see? | Changes in continuity, course geometry and transverse profiles | Identify consequences for review |

A change to review ordering alone leaves the parent mask and its scores unchanged. Score the change in retrieval separately.

**Status and scope.** This is a specification for an exploratory comparison. Phase 2 Appendix A records earlier design checks, including two fitted baselines. All nine annotated TEM fields contributed to development. The group splits below estimate performance across the observed regions under a fixed procedure. An independent test of a selected method would require fresh regions. The focal editing exercise in Phase 1 §§5–6 and the previous forest sweep are outside the run schedule.

## 2. Three initial experiments

| Experiment | Paired comparison | Observation that would challenge the proposed explanation |
|---|---|---|
| Context. Wider physical context helps find stretches with weak local evidence | Add larger neighbourhoods to local intensity statistics. Compare recovery across the field and within the lowest quarter of reference contrast | A gain confined to strong profiles, or a gain on straight stretches accompanied by losses along turns |
| Representation. A learned representation adds information about the course beyond native image statistics | Compare combined features with each branch alone under the same classifier. Check the effect of moving the learned features out of alignment | The gain survives misalignment, disappears on the more curved routes or comes entirely from a single region |
| Smoothing. Spatial smoothing can recover coverage at the cost of local measurement fidelity | Compare a saved map with its smoothed versions. Measure selection and placement effects at the same sites | Recovered sites have comparable reference contrast and the paired placement error falls or stays unchanged across the tested scales |

Each experiment tests a way to improve the same segmentation. Wider neighbourhoods change the physical support of the image statistics. Adding encoder features changes both support and feature count. Smoothing changes only the saved score map. These differences determine which explanation the comparison can support.

## 3. Observations and separation of roles

Use the clean 2,048 × 2,048 image, calibrated pixel pitch and matching binary drawing described in Phase 1. Treat unpainted training pixels as examples of unmarked image. During evaluation, a prediction outside the drawing consumes area. Its anatomical identity is unknown.

| Held-out region | Marked targets | Corresponding repeat views for evaluation only |
|---|---|---|
| T01 | T05, T11, T17 | T11 → T13 and T17 → T18 |
| T24 | T26 | T26 → T25 |
| T28 | T28 | — |
| T32 | T38, T39 | — |
| T40 | T44, T46 | T44 → T45 |

In each fold train on the marked fields in the other four rows. Keep entire overlap groups together, including crops and relatives. Supply the model with clean images and calibration only at inference. Save full-resolution score maps before the evaluator opens the held-out drawings. The evaluator owns all normals, candidate curves, reference strata and repeat correspondences. An algorithm supplied with endpoints would answer a different question about assisted tracing.

Use the same reference coordinates for every method in a comparison. Compute a paired effect within each field, average fields equally within each region, then weight the five regions equally. Report the five effects beside the mean, the constituent fields and the five means obtained by dropping one region at a time. Retain counts of eligible and reached sites. Many positions on one drawing share tissue, so the number of positions is a denominator for coverage. Independent patient counts are unavailable.

## 4. Scoring

### A. Common benchmark

Each candidate produces a binary mask for every clean field. For methods returning continuous scores, choose one threshold per fitted method using training fields only. Apply the same threshold unchanged to every validation or test image in that split.

**Threshold rule for this benchmark.** After fitting, predict the complete training fields. Sweep the distinct score cutoffs, including the empty prediction. Select pixels at or above each cutoff. Choose the cutoff with the highest mean training Dice, averaging fields equally within regions and regions equally. Resolve ties with the higher cutoff. Store the threshold and reuse it on repeat views. Calibrate a changed score map by the same procedure. A change confined to placement or review ordering reuses the original mask. Training scores serve only to set the operating point.

For each held-out field, let A be predicted pixels, B painted pixels and I the number shared. Compute **Dice = 2I / (A + B)**, **precision = I / A**, **recall = I / B**, using pixel counts. On a marked field an empty prediction earns zero Dice and recall. Its precision is undefined. Report this explicitly. IoU, when needed for comparison, is I / (A + B − I).

Average paired differences as in §3. Report the result for every group alongside the mean. All scores refer to the supplied paint. A pathologist would need to identify the tissue in a disputed region.

### A1. Explain the change at equal selected area

The calibrated masks can differ in size. To tell whether a method ranks the right tissue higher, compare the top 2% of each score map, repeating at 1% and 4% around the pooled marked fraction of 2.24%. Give tied pixels fractional weight at the boundary to reach the exact area. **R** is mean selection weight on the reference skeleton. Record completely missed painted components, the longest missed run along each reference chain and the selected component count. For counts and run lengths use the strict cutoff and show the tie fraction.

Report the missed components and longest missed runs on the original binary mask as well. Define a missed run as consecutive reference chain pixels outside the mask. Assign each pixel half the length of each incident chain step, then sum these weights in nm over the run. For each eligible reference site, also record the nearest predicted-mask distance in nm. Report median and 95th percentile by field, with empty masks counted explicitly as missed. This complements the within-window displacement on reached sites. The following route and profile checks explain the result. Keep the calibrated-mask Dice in the first column throughout.

### B. When two routes are plausible, which does the map favour?

Use the [reference geometry implementation](reference/nomad_design_checks.py) for thinning, ordering chains and partitioning them. For each complete 1 µm interval, join the ends by a straight line and reflect the marked course across that line. This holds endpoints, length and bend magnitude fixed. Sample each path at 101 equally spaced fractions and compare mean bilinear scores over samples 25–75 inclusive. Give the marked course one point for a win, half for a tie and zero for a loss, rounding the difference to ten decimal places. Preserve the score difference and the corresponding comparison with the straight line.

Report **route preference** on all 238 eligible intervals. Show results separately where the reflected path spends less than half of its middle section in paint, using mean interpolated mask value. Report recovery on the marked middle section of the same intervals. This identifies cases where a relative preference exists far below the field’s selection cutoff. Order intervals by maximum perpendicular departure from the straight line in nm and show the lower and upper halves within field, splitting by rank with chain order breaking ties.

Repeat at 0.5 and 2 µm and offset the 1 µm partition by half an interval. The expected counts are 510, 105 and 213 respectively. Changes in ordering across these versions are part of the finding. Route preference is a conditional comparison to a constructed alternative, whose anatomical identity is unknown.

### C. Does finding the course change the measurement?

This is the link to the proposed use. Use the same fixed reference points for every map. As in Phase 2 Appendix B, take every fourth skeleton pixel in row order starting with the first. Estimate the tangent from skeleton coordinates within 175 nm by principal components. Require at least seven points and a leading variance more than four times the second. Smooth the clean 8-bit image with a 10 nm Gaussian standard deviation and sample bilinearly along the perpendicular. At centre *x* and unit normal *n*, measure

**C(x, r) = [I(x − rn) + I(x + rn)] / 2 − I(x).**

Start with *r* = 100 nm. Use 50 and 150 nm to check scale dependence. Require the full ±250 nm profile to fit so all offsets and placements have the same opportunity. Within each field order sites by reference C at 100 nm, breaking ties by row and column. Fix the bottom and top quarters, each of size floor(N/4), before opening model outputs. Retain the middle half in the overall result. A low quarter is a relative image stratum with no assigned disease status.

For each site sample the score map along the normal within ±100 nm at integer multiples of the calibrated pixel pitch, including zero. Choose the maximum, preferring the smallest absolute displacement then row and column. A site is **reached** when this maximum exceeds the whole-field cutoff. Record equality separately, with a sensitivity analysis counting ties as reached. Store signed offset using a normal pointing towards increasing row, then increasing column for a horizontal normal. Recompute C at the selected point with the original normal. The finite search window makes this a controlled measurement of transverse placement given a reference orientation. Whole-field search remains independently scored in A.

| Readout | Quantity | Failure exposed |
|---|---|---|
| Reach | Reached / eligible in each quarter and overall | Faint stretches disappear disproportionately |
| Selection bias | Mean reference C among reached sites minus mean reference C across all eligible sites | The returned sample already differs before moving a single profile |
| Placement bias | Mean selected C minus reference C on the same reached sites | The model moves the measurement toward a different intensity profile |
| Placement error | Median absolute change in C and median absolute displacement in nm | Opposite errors cancel in the signed mean |
| Total bias | Mean selected C among reached sites minus mean reference C over all eligible sites | The combined change in the summary delivered for review |

Selection bias plus placement bias must equal total bias within numerical precision. Repeat the placement comparison on the intersection of sites reached by both methods. List sites gained, lost, shared and missed by both. With zero sites reached, report zero reach and undefined conditional quantities. Exclude no such field silently. Report coverage for all five groups and the explicit available subset for conditional summaries.

For a placement control, move the reference centre one native pixel in each direction along the same normal and repeat C. Report this perturbation beside the observed error. The comparison establishes how sensitive the chosen measurement is to small coordinate changes at each sampling scale.

## 5. A bounded run series

The following engineering choices define one reproducible test of the hypotheses. The study uses four feature sets. **L** contains intensity and the mean and population standard deviation in square neighbourhoods with half-widths 50 and 100 nm. **W** adds the same moments at 250 and 500 nm. **E** contains frozen encoder features. **W+E** concatenates the latter two. Compare W with L, then W+E with W and with E separately. For the smoothing experiment apply a Gaussian filter to the W and W+E decision maps with standard deviations of 50 and 100 nm, corresponding to the two local supports. Preserve the raw maps. Smoothing is one specific continuity intervention.

**Fixed implementation for the first comparison.** Divide grayscale values by 255. Use reflected borders and window side 2 × round(half-width / pitch) + 1. For each training field use NumPy default_rng seeded by its numeric field ID. Draw 4,096 painted and then 4,096 unpainted pixels uniformly without replacement from row-major lists. Save the coordinates. Fit a StandardScaler on the sampled training rows and an L2 logistic regression with C = 1, LBFGS and at most 1,000 iterations. Use the signed decision function. A single fixed sample supports paired ablation. The resulting variation across regions leaves training-sample sensitivity unresolved.

For E, the proposed comparator is the frozen [DINOv2 ViT-S/14](https://github.com/facebookresearch/dinov2) in evaluation mode. Replicate grayscale across three channels, apply the pretrained ImageNet normalization and extract final normalized patch tokens, omitting the class token. Read 448-pixel tiles with a 112-pixel reflected halo around a 224-pixel output core. Interpolate the 32 × 32 token grid bilinearly to tile resolution with aligned corners disabled. Keep central cores on a grid starting at the top left and crop the final excess. Record the checkpoint digest and implementation revision. Native sampling makes the physical token width vary from approximately 47 to 219 nm. Keep per-field results visible for that reason.

This specification defines **four fits per fold, twenty in total**. These are the fixed outer benchmark fits. Phase 5 §2 accounts separately for inner development and adaptive fits. The additional maps reuse fitted weights. Use squared distance from the image centre, raw intensity and negative Gaussian gradient magnitude at 20 nm as controls. Add a constant map as an arithmetic check. For alignment, rescore W+E after rolling only the E channels by 1,024 pixels on both axes within the same field. Separately roll each completed map by the same amount to check location dependence. These are deliberate mismatches. A performance drop measures sensitivity to that mismatch.

## 6. How to explain a benchmark result

Run all seven comparisons. The first three are W against L, W+E against W, and W+E against E. For each of W and W+E, compare its 50 nm and 100 nm smoothed maps to its own raw map. These are the other four comparisons. Read Dice, precision and recall first. If Dice increases while recall falls, identify the lost stretches. If precision falls, locate the added predictions. Use the checks below to distinguish explanations. Phase 5 governs any subsequent experiments.

| Observed pattern within a region | Required examination | Return to the study designer |
|---|---|---|
| R rises while reach in the low quarter falls or stays flat | Tabulate gained and lost sites by reference quarter at all three area budgets | Which tissue accounted for the gain and whether the conclusion changed with area |
| R rises while route preference falls | Compare the two bend strata, low-overlap alternatives and shifted intervals, then inspect the same contrast by field | Whether the reversal persists where the two routes separate clearly |
| W+E exceeds W in R or low-quarter reach | Compare aligned and misaligned E in the same fold and report E alone | The part of the observed advantage sensitive to spatial alignment |
| Absolute total bias falls while either component’s magnitude rises | Show both signed components and common-site placement error | Whether the apparent gain depends on cancellation or changed site membership |
| Any primary contrast changes sign across groups or area budgets | Show the field effects, pixel pitch and leave-one-region-out means | Which observations reverse the conclusion. Keep the mixed result |
| No change or a uniform loss | Report the paired magnitudes and denominators | Close that comparison |

**Repeat views.** For every method translate the original and reflected routes using the four offsets in Phase 2 Appendix B. Both routes must fit completely. For the original-to-repeat translations, the [input manifest](reference/nomad_inputs.json) gives explicit row and column offsets. The eligible counts for T11, T17, T26 and T44 are 3, 3, 8 and 9. Tabulate the first and second choice jointly, preserving ties. For profiles, apply the same translation to reference points and normals, require both windows to fit, and report joint reach, median absolute paired C difference at the reference locations and at the two selected locations on the same shared sites. Keep the four pairs separate. Alignment error contributes to every comparison.

**Report one paired result per comparison.** State the overall Dice change, the regional changes, the error the intervention targeted and the consequence for review. A higher Dice with worse shape or placement is a trade-off. An unchanged mask with better profile placement is a measurement improvement. Keep the signed magnitudes of both effects.

## 7. Record, stop and hand off

One run record represents a dataset snapshot, code revision, fold and feature set. Use the Phase 5 trial ID and child job IDs to distinguish repeated fits, interventions and attempts. Store training and target IDs, image and mask hashes, pitch, sampled-coordinate digest, checkpoint, package versions, convergence status and model parameters. Attach native score maps, cutoffs, tie fractions, per-field results, site and interval tables with stable IDs, repeat correspondences and derived maps linked to their parent. Store distances in nm and intensities in original grey levels. Keep unavailable quantities distinct from zero.

Before interpretation verify split separation, drawing counts against Phase 1, complete interval inventories, constant-map behaviour and the bias identity. A failed check invalidates dependent comparisons. Correct an implementation error and recompute the affected records. If the inputs or required model are unavailable, mark the affected contrast incomplete and finish independent contrasts. Close the fixed benchmark after these checks. Return one row per comparison and pass eligible development results to the Phase 5 controller. Outer results remain sealed until the release barrier. The adaptive study stops under Phase 5 §9.

**Where classification enters.** A separate reader study would need independently selected intervals on the original fields, including intact stretches, competing structures and weak evidence. Readers blinded to predictions would record interface identity, assessability and the specified local finding separately. Preserve disagreements and unresolved intervals. Score identification on that reference, then finding classification at supplied locations and end-to-end detection over reviewed length, counting missed findings and false alerts per reviewed µm. This requires a new reference and its own sampling protocol.
