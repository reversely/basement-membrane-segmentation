# Which question does each experiment answer?

Each question follows a measured problem and a screened area review. The decision describes the evidence or what is missing. Only completed observations have results. Literature review cannot authorize training.

[Research map](../research-map.md) · [Reviewed papers](papers.md) · [Search procedures](README.md)

| Question | Decision | Why |
| --- | --- | --- |
| [Check whether the seam moves when cores overlap](#moving-seam) | Measured | The old jump fell and a new jump appeared halfway between the original joins. Their combined excess declined 12.98%. Every validation field showed partial redistribution. The simple seam-repair explanation failed. |
| [Test the reliability of central versus peripheral core predictions](#core-weighting) | Requires evidence | A mask gain by itself does not establish that the peripheral scores are worse. A reversed-weight control is needed to distinguish location from averaging. |
| [Compare central and peripheral predictions before blending](#unblended-core-errors) | Requires evidence | The old join weakened as a second one appeared. Equal averaging can suppress a change in score regardless of which contributor agrees with the drawing. This test removes averaging from the comparison. |
| [Test brightness alignment at the encoder input](#encoder-alignment) | Future protocol | The earlier local feature was added after encoding. That combination lost to W+E in the only complete search. It does not test input intensity alignment. |
| [Separate encoder working pitch from loss of fine detail](#encoder-pitch) | Trigger absent | The required grid-specific loss appeared in one fine-region comparison and did not recur within a search. |
| [Give represented centreline locations equal training weight](#course-weighting) | Requires evidence | Many intervals were lost before tracing. A longer unbroken prediction could still cross to another structure. Retain the observed gaps and check the route. |
| [Measure how normal direction affects apparent edge spacing](#profile-direction) | Future protocol | The current profiles measure agreement with drawn sites. They provide no independent anatomical thickness reference. |

<a id="context"></a>

## Image context and tiling

The near-halving of the original jump and the new jump at half stride are compatible with averaging a changing set of views. Even the ordinary control phases became smoother. A more accurate center remains unproven. Compare individual contributors on identical pixels before considering a weighting rule.

<a id="moving-seam"></a>

### Check whether the seam moves when cores overlap

[Overlapping encoder tiles](../threads/overlap.md) · [Patch origin and seam errors](../threads/grid.md)

**Measured** · The old jump fell and a new jump appeared halfway between the original joins. Their combined excess declined 12.98%. Every validation field showed partial redistribution. The simple seam-repair explanation failed.

[Measured comparison](../threads/moving-seam.md)

**Prediction** · If equal averaging repairs true stitching jumps, excess score gradients at old core boundaries should fall without an offsetting rise at the new half-stride boundaries.

**Matched comparison** · Use the same saved logits under both grids. For each axis compare one-pixel normal jumps at phases 0 and 112 of each complete 224-pixel period with all other 14-pixel-aligned phases. Match the same positions across maps and inspect the corresponding clean-image jumps.

**Measurement** · Keep the existing whole-field Dice as the segmentation endpoint. Report differences in mean absolute normal score jumps by phase, axis, field and region alongside the existing seam and interior route preferences. Describe this as a diagnostic.

**When to reject** · If the old jump excess is absent, does not fall, or shifts to the new boundaries, withhold the seam-repair explanation. If jumps fall while route preference worsens, keep that disagreement visible.

**Cost and data** · Read the 16 parent and overlap maps from the eight first-draw validation fields and the eight clean images. Zero fits, zero encoder passes and no additional drawing access for the gradient comparison.

[Federico Carrara et al.](papers.md#context-2607-18990v1) · [Elena Buglakova et al.](papers.md#context-2503-19545v1) · [Shi, Ruohua et al.](papers.md#context-37505461)

<a id="core-weighting"></a>

### Test the reliability of central versus peripheral core predictions

[Overlapping encoder tiles](../threads/overlap.md) · [Patch origin and seam errors](../threads/grid.md)

**Requires evidence** · Establish a location-dependent effect first. Register weighting and the matched reversal in a future protocol. Phase 5 G specifies uniform averaging.

First resolve [Check whether the seam moves when cores overlap](#moving-seam).

**Prediction** · If central context is more reliable, weighting central contributions should improve equal-region Dice over uniform and reversed weighting, with better preference on the same seam routes.

**Matched comparison** · Keep the same cores, token arrays, frozen heads and native term. Compare normalized separable Hann weights with the existing uniform blend and a reversed assignment that swaps weights across covered positions on each axis. Reuse the parent threshold protocol independently for each arm.

**Measurement** · Use equal-region Dice across all four development folds, followed by precision, recall and changes in seam and interior route preference, faint reach, displacement and retrieval. Compare both changed maps with the uniform parent and with each other.

**When to reject** · A tie or loss against reversed weights weakens the central-context explanation. If only Dice improves, record the route cost and decline a claim of better morphology.

**Cost and data** · Two new map-only arms in four folds using cached encoder tokens, with zero new fits. Per arm project 24 training and eight validation field appearances. Use the existing training drawings for calibration and reserve validation drawings for the evaluator.

[Pielawski, Nicolas et al.](papers.md#context-32163435) · [Seyedhosseini, Mojtaba et al.](papers.md#context-22003676) · [Shi, Ruohua et al.](papers.md#context-37505461) · [Alexander H. Berger et al.](papers.md#context-2412-14619v1)

<a id="unblended-core-errors"></a>

### Compare central and peripheral predictions before blending

[Overlapping encoder tiles](../threads/overlap.md) · [Patch origin and seam errors](../threads/grid.md)

**Requires evidence** · Prospectively approve a diagnostic that projects stored token crops. Freeze the contributor pairs, original parent thresholds, field-edge strata, fold assignments, costs and evaluator access first. Neither the prior gradient measurement nor this proposal authorizes weighted inference.

First resolve [Check whether the seam moves when cores overlap](#moving-seam).

**Prediction** · Within a fixed pixel and axis, the more central contributor should recover more painted pixels without adding predictions on unmarked pixels, or remove more unmarked predictions without sacrificing painted coverage. The pattern should persist away from reflected image edges.

**Matched comparison** · Use the same projected token features, native term, head and original training cutoff. Pair overlapping cores one stride apart along one axis at a time, holding the other origin fixed. Compare near-center and near-edge positions before any averaging. Analyze reflected support and missing contributors separately.

**Measurement** · For each class report both directions of discordant threshold decisions and their denominators. Average matched comparisons within pixel and axis, then within field, region and the four development regions. Preserve axis and orientation reversals. Keep the original whole-field Dice, precision, recall and route comparisons alongside this diagnostic.

**When to reject** · A reversal or tie on both class-specific comparisons gives no general central advantage. Opposing class effects are a trade-off. A gain restricted to reflected tiles implicates field-edge handling. Mixed directional effects or missing support preclude a general claim.

**Cost and data** · Subject to a new map-only reservation, project the cached token crops for eight first-draw fields in four folds. Zero refits and zero new encoder passes. Seal unblended contributor scores before the evaluator uses existing drawings. Charge projection, native feature calculation, storage and scoring.

[Sebastian Bullinger et al.](papers.md#context-2306-00823v2) · [Possolo, Michael et al.](papers.md#context-39015626) · [Reina, G Anthony et al.](papers.md#context-32116512) · [Jiawei Yang et al.](papers.md#context-2401-02957v2) · [Oguzhan Ercan](papers.md#context-2606-08132v1) · [Wang, Guotai et al.](papers.md#context-31595105)

<a id="robustness"></a>

## Contrast and physical scale

The existing brightness experiment changed the native features and left the encoder input untouched. No retrieved study isolates that contrast in lung TEM. Cross-site microscopy studies disagree on normalization, which makes a comparison of two encoder input mappings informative. The sampling evidence gives no current reason to refit at a different pitch.

<a id="encoder-alignment"></a>

### Test brightness alignment at the encoder input

[Brightness with the encoder](../threads/joint-brightness.md) · [Does the encoder change the brightness effect?](../threads/interaction.md) · [Local brightness on native features](../threads/brightness.md)

**Future protocol** · Specify a training-only reference, verify an eligible acquisition-linked loss and register both transformations for the frozen encoder in a new protocol.

**Prediction** · If differences in the shape of the gray-level distribution mask useful features, matching the encoder input to the training-region distribution will improve clean-image Dice and faint-site reach over both unchanged W+E and linear intensity scaling.

**Matched comparison** · Change only the frozen encoder input. Compare a monotone histogram mapping with a mean-and-standard-deviation mapping to the same reference and with the original input. Keep W, sampling, grid, encoder weights, head recipe and scoring fixed. Build the reference from the training regions only.

**Measurement** · Compare equal-region Dice, precision and recall on untouched validation fields. Then compare faint-site reach at 2% area, route preference and profile error on the original pixels. Record clipping, merged gray levels and competition from adjacent tissue.

**When to reject** · Reject the distribution-shape explanation if the histogram mapping fails to beat either comparator on mean Dice or faint-site reach. Report any segmentation gain with worse route or profile measures as a trade-off.

**Cost and data** · Proposed for a future protocol. Two new arms across four development splits require eight fits, 48 to 64 whole-image encoder passes when the reference changes by split, and no new labels. Time a real field before reservation. Confirmation and repeat views are additional.

[Cao, Lei et al.](papers.md#robustness-31019546) · [Caterina Fuster-Barcel'o et al.](papers.md#robustness-2602-08505v2) · [Desislav Ivanov et al.](papers.md#robustness-2406-02077v3) · [Gutiérrez Pérez, José Carlos et al.](papers.md#robustness-35877646) · [Michael Yeung et al.](papers.md#robustness-2311-06552v1)

<a id="encoder-pitch"></a>

### Separate encoder working pitch from loss of fine detail

[Pixel pitch versus information loss](../threads/sampling.md)

**Trigger absent** · Two distinct regions in the same search must show the relative grid loss. A branch-specific refit also requires a prospective protocol decision.

**Prediction** · If the encoder's physical support limits recognition on fine fields, coarser encoder input during fitting and prediction will outperform an equally degraded image returned to its original grid while the native W features remain at their original pitch.

**Matched comparison** · Keep the original W+E parent. On 3.377 nm fields compare the encoder at the realized coarse pitch with the same area-averaged input interpolated back to its native grid before encoding. Keep other fields unchanged. Sample each branch at the same original physical locations and recalibrate on the training fields.

**Measurement** · Lead with equal-region whole-field Dice, precision and recall. Show the fine-field subset, faint reach, displacement and lost stretches in nanometres. Keep original coordinates and contrasts throughout measurement.

**When to reject** · Defer until grid-specific loss recurs in two development regions of a single search and the new branch-specific protocol is approved. Reject a benefit of coarser encoder support if the coarse arm fails to beat both the round-trip arm and original parent on mean Dice.

**Cost and data** · Eight fits per eligible search and no new labels. At most two changed encoder extractions per authorized fine field, four to eight in total before reuse of identity-matched frozen features. Charge calibration, scoring and any later confirmation separately.

[Ferreira, Mariana G et al.](papers.md#robustness-42897196) · [Yuxiang An et al.](papers.md#robustness-2305-02569v1) · [Zou, Anqi et al.](papers.md#robustness-42039458)

<a id="morphology"></a>

## Continuity and measurement

Test whether redistributing existing training weight along the drawn course reduces contiguous omissions. Retain the original segmentation for a separate orientation study of apparent edge spacing. Never assume every gap should be closed.

<a id="course-weighting"></a>

### Give represented centreline locations equal training weight

[Finding faint stretches for review](../threads/retrieval.md) · [Orientation on short chains](../threads/tracing.md)

**Requires evidence** · Establish recurring missed drawn length within a search. Specify a prospective training rule that conserves class mass and includes permuted weights on the same sampled points.

**Prediction** · Where calibrated masks repeatedly omit long stretches, equalizing the contribution of sampled centreline locations will reduce missed length and raise mean Dice relative to the same model with unchanged or randomly reassigned weights.

**Matched comparison** · Use the accepted W+E overlap parent only in a search where it qualifies. Keep the training rows, classifier, scaling, features and tile geometry fixed. Compare uniform weights with inverse occupancy per represented training skeleton point and a seeded within-field permutation of those positive weights. Keep the total class weights identical.

**Measurement** · Report equal-region mean Dice, precision and recall, then the longest missed run per reference chain in nm, skeleton recovery, route preference and profile error on shared sites. Inspect gains on actual bends and changes in predictions outside the drawing.

**When to reject** · A gain confined to recall or matched by the shuffled weights fails the geometry prediction. A positive Dice difference with no reduction in missed length leaves the proposed mechanism unsupported.

**Cost and data** · Eight additional fits per eligible search for two arms over four splits, plus four parent evaluations from committed maps. Requires a prospective training-policy change.

[Chuni Liu et al.](papers.md#morphology-2404-18539v2) · [Yannick Kirchhoff et al.](papers.md#morphology-2404-03010v2) · [Joselyn Romero Avila et al.](papers.md#morphology-2609-04454v1) · [Adhikary, Souraj et al.](papers.md#morphology-43083645) · [Takaro, T et al.](papers.md#morphology-7103257)

<a id="profile-direction"></a>

### Measure how normal direction affects apparent edge spacing

[Repeat-view stability](../threads/repeats.md) · [Smoothing and profile placement](../threads/smoothing.md)

**Future protocol** · Freeze the image-edge definition, paired coverage and placement sensitivity rules, then verify registered repeats for an identical frozen parent in the same evaluation group.

**Prediction** · At the same predicted centres, choosing the normal from the image structure tensor instead of the predicted chain tangent will reduce repeat-view disagreement in apparent paired-edge spacing without losing usable profiles.

**Matched comparison** · Freeze the mask, chain proposals and their centres. Apply the same signed-gradient edge detector along both normal directions on the original images. Use the calibrated, registered repeat pairs from the current evaluation group. Carry the original centre into the second image, then estimate each direction on that view. Keep the reference normal confined to evaluator diagnostics.

**Measurement** · Dice, precision and recall are identical by construction. Report the fraction of proposed sites with two unambiguous edges, signed and absolute spacing differences in nm on paired sites, and profile losses per view. Separate the direction effect from a one-pixel centre perturbation.

**When to reject** · Do not promote a narrower error obtained by dropping more sites. Opposite effects across groups, absent paired sites or changes within placement sensitivity leave the benefit unresolved. No outcome validates anatomical thickness.

**Cost and data** · Zero new fits. Two direction measurements per saved placement on each eligible view plus evaluator controls. Requires a prospective measurement specification and repeat maps for the same frozen parent.

[Wu, Hai-Shan et al.](papers.md#morphology-19646774) · [Wu, Hai-Shan et al.](papers.md#morphology-20675608) · [Viana, Débora Leal et al.](papers.md#morphology-35012461) · [Das, A K et al.](papers.md#morphology-8672019) · [Uner, Meral et al.](papers.md#morphology-34387014)
