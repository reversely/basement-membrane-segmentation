# Is the gain specific to the training centerline?

[Investigator's proposed control](implementations/five-nonlinear-head/report.json) · [Source comparison](../../threads/loss-five-nonlinear-head-layout.md) · [Authorization](specificity.json)

The unit-weight training penalty shortened the longest omission by 148.17 nm versus zero weight with equal region weights. It also gained 0.986 Dice points on the overlapping grid. Extra positive supervision alone could explain that gain. The source investigator requested a count-matched control. These results motivate a new fixed exploratory comparison. These fields cannot supply independent validation.

## Who commissions a fit?

Reconstruct the registered effects and the investigator's report from every completed objective. Require higher mean Dice than every original matched comparator, an investigator verdict of support, a strict reduction in mean longest omission and no fall in faint-site reach or route preference against zero weight. For an eligible centerline objective, send the complete signed verdict, controls and limitations to the area investigator. Require two public Valency queries about competing explanations. Screen every unique result and record the limitations. Commission the count-matched control only if the investigator agrees that the prospective recipe tests the original proposal with the available data. A missing prerequisite or a different mechanism closes the branch with a reason.

## What stays fixed?

Reuse the verified agent revision and isolated training runtime with a separate allowance of five logical fits. Keep the same nine native features, 384 final-block features, training fields, coordinates, binary cross-entropy loss, scaler, initialization, epoch permutations, batch sizes, number of updates, unit penalty, per-drawing averaging and decision rule. Each fold receives only training images and drawings. Preserve all original cutoffs and maps for archive, fresh logistic refit, unchanged classifier and centerline classifier. Seal the new masks before scoring.

The only change is **where the additional penalty is applied**. For each training drawing, count the thinned positive sites. Take that many distinct positions uniformly without replacement from all painted pixels in the same drawing. Use PCG64 with the numeric field seed plus the same training offset. Sort the positions in row-major order. Cache the positions, their digest, counts, the intersection with the centerline and the total painted population. Reuse the exact positions on every update. Keep the opportunity for selected positions to overlap the centerline by chance. Never sample unmarked areas for this control. Reproduce the original training coordinates, feature digests, scaler, counts, initialization and update sequence exactly.

## What would distinguish the explanations?

On the overlap grid, subtract the count-matched mean longest omission from the centerline mean longest omission. The centerline-specific explanation requires a **strictly negative** difference. Report the nine paired changes, first averaging within each region and then weighting regions equally. Also show the unweighted field mean and the effect of leaving out each region. Do not replace the primary comparison with a favorable subset. Keep the nonoverlapping grid as a secondary comparison.

Measure the new foreground arm against all four references for Dice, precision, recall, faint reach, route preference, profile error and Q10. This deployable training alternative can enter the five-region ranking only on its own registered overlap predictions and must beat every reference in unrounded equal-region Dice to lead. Report structural losses separately. The investigator must interpret both outcomes, name adverse fields and distinguish an effect of selecting particular pixels from an effect of increasing positive supervision in general.
