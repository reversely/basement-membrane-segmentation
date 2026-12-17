# Which question does each experiment answer?

Each question follows a measured problem and a screened area review. The decision describes the evidence or what is missing. Only completed observations have results. Literature review cannot authorize training.

[Research map](../research-map.md) · [Reviewed papers](papers.md) · [Search procedures](README.md)

| Question | Decision | Why |
| --- | --- | --- |
| [Compare frozen blocks 6, 9 and 12 with a matched linear head](#encoder-depth) | Measured | Middle changed Dice by +2.446 pp against the parent (+6.56% relative) and +3.865 pp against late. Route preference changed by +0.257 pp against the parent and +1.925 pp against late. |
| [Can a shallow nonlinear classifier recover more membrane from the same features?](#nonlinear-head) | Measured | Tanh changed Dice by +3.201 pp against the parent (+8.59% relative) and +0.488 pp against identity. Dice increased in 3 of 4 regions versus the original classifier. Recall changed by +0.505 pp. |
| [Emphasize high-scoring unmarked training pixels](#example-selection) | Measured | Hard changed Dice by +0.279 pp against the parent (+0.75% relative) and +0.779 pp against permuted. Precision changed by +0.208 pp against the parent and +0.653 pp against permuted. |
| [Check whether the seam moves when cores overlap](#moving-seam) | Measured | The old jump fell and a new jump appeared halfway between the original joins. Their combined excess declined 12.98%. Every validation field showed partial redistribution. The simple seam-repair explanation failed. |
| [Test the reliability of central versus peripheral core predictions](#core-weighting) | Withheld | With T28 excluded, central predictions lost 2.11 percentage points of marked coverage and removed 0.27 points of unmarked predictions. All four regions showed a trade-off, even without reflected inputs. The controller withheld both weighting arms. |
| [Compare central and peripheral predictions before blending](#unblended-core-errors) | Measured | With T28 excluded, central predictions lost 2.11 percentage points of marked coverage and removed 0.27 points of unmarked predictions. All four regions showed a trade-off, even without reflected inputs. The controller withheld both weighting arms. |
| [Test brightness alignment at the encoder input](#encoder-alignment) | Measured | Histogram changed Dice by -6.157 pp against the parent (-16.55% relative) and -5.945 pp against affine. Faint reach changed by -0.908 pp against the parent and -2.562 pp against affine. |
| [Separate encoder working pitch from loss of fine detail](#encoder-pitch) | Trigger absent | The required grid-specific loss appeared in one fine-region comparison and did not recur within a search. |
| [Does weighting gray levels by local gradient reduce sensitivity to tissue coverage?](#gradient-histogram) | Requires evidence | Ordinary histograms give large homogeneous interiors a large vote. A better distribution match can therefore suppress useful intensity differences. Gradient information helped under density changes in other microscopy, but strong edges can also belong to other structures. |
| [Give represented centreline locations equal training weight](#course-weighting) | Measured | Course changed Dice by +0.425 pp against the parent (+1.08% relative) and +0.635 pp against permuted. Mean longest missed length changed by -15.4 nm against the parent and -23.1 nm against permutation. |
| [Measure how normal direction affects apparent edge spacing](#profile-direction) | Future protocol | The current profiles measure agreement with drawn sites. They provide no independent anatomical thickness reference. |

<a id="representation"></a>

## Encoder and learned features

A frozen layer probe found local edges decodable earlier than depth. The matched comparison changes only the block supplying the 384 learned channels. Transfer to this membrane task is unresolved.

<a id="encoder-depth"></a>

### Compare frozen blocks 6, 9 and 12 with a matched linear head

[Which transformer block follows the drawing?](../threads/encoder-depth.md)

**Measured** · Middle changed Dice by +2.446 pp against the parent (+6.56% relative) and +3.865 pp against late. Route preference changed by +0.257 pp against the parent and +1.925 pp against late.

[Measured comparison](../threads/encoder-depth.md)

**Prediction** · Block 6 improves whole-field Dice and marked-route preference against both block 9 and the original final block.

**Matched comparison** · Use the original W+E arm and an equally wide block 9 arm. Pass all three blocks through the same final normalization. Reuse the original native channels and estimator recipe.

**Measurement** · Equal-region Dice, precision, recall and route preference, with recovery, faint reach and review results on the same fields.

**When to reject** · If block 6 fails to beat either comparator on either primary Dice or the route check, withhold the joint explanation. Keep every regional effect and any mask-only gain.

**Cost and data** · Eight clean development images, 800 original-grid tiles in one shared pass, eight new fits and sixteen predictions. Reuse four original heads and reserve evaluation for the trusted controller.

[Jainum Sanghavi](papers.md#representation-2604-23452v1) · [Fangjian Lin et al.](papers.md#representation-2305-01279v1) · [Mohammad Sarhangzadeh et al.](papers.md#representation-2611-09133v1) · [Ani Vanyan et al.](papers.md#representation-2401-00463v2)

<a id="classifier"></a>

## Classifier and optimization

Test one shallow tanh head and a matched linear activation on the same pixels. Existing reports motivate a compact decoder but leave its incremental value unresolved.

<a id="nonlinear-head"></a>

### Can a shallow nonlinear classifier recover more membrane from the same features?

[Does nonlinear feature mixing help?](../threads/nonlinear-head.md)

**Measured** · Tanh changed Dice by +3.201 pp against the parent (+8.59% relative) and +0.488 pp against identity. Dice increased in 3 of 4 regions versus the original classifier. Recall changed by +0.505 pp.

[Measured comparison](../threads/nonlinear-head.md)

**Prediction** · A tanh classifier will improve mean whole-field Dice over both the matched identity head and original logistic regression.

**Matched comparison** · Use identical 393 input features, linear layers of width 16, initialization, batch order, AdamW updates and calibration recipe. Only the hidden activation differs. Compare both to the original W+E head.

**Measurement** · Equal-region Dice, precision and recall on eight fields. Report paired percentage points, relative Dice, faint reach, route preference, profile error and retrieval.

**When to reject** · Reject a nonlinear advantage if tanh ties or loses mean Dice against either control. Treat a gain with lower recall or poorer anatomy as a trade-off.

**Cost and data** · Eight fits, 48 training calibration maps and 16 validation maps. Reuse the original cached encoder and four verified parent fits. No new labels or encoder passes.

[Wei Jiang et al.](papers.md#classifier-2605-07221v1) · [Tommie Kerssies et al.](papers.md#classifier-2404-12172v2) · [Dietlmeier, Julia et al.](papers.md#classifier-32863491) · [Erfan Amidi et al.](papers.md#classifier-2611-27796v1) · [Zice Wang et al.](papers.md#classifier-2603-02293v3)

<a id="examples"></a>

## Supervision and example selection

Compare one fixed, bounded reweighting of existing unmarked rows with uniform and permuted weights. The literature also supports the competing risk of emphasizing annotation errors.

<a id="example-selection"></a>

### Emphasize high-scoring unmarked training pixels

[Learning from difficult unmarked tissue](../threads/example-selection.md)

**Measured** · Hard changed Dice by +0.279 pp against the parent (+0.75% relative) and +0.779 pp against permuted. Precision changed by +0.208 pp against the parent and +0.653 pp against permuted.

[Measured comparison](../threads/example-selection.md)

**Prediction** · Higher mean Dice and precision than uniform and permuted weights on the same original grid.

**Matched comparison** · Assign expected weights for retaining the higher scoring of two sampled unmarked rows. Compare their within-field permutation and the saved uniform parent, keeping class mass and all coordinates fixed.

**Measurement** · Compare equal-region Dice, precision and recall. Audit unmarked predictions, missed paint and faint-site reach separately.

**When to reject** · If Dice does not exceed both controls the method cannot advance. A precision loss against either leaves the precision prediction unsupported.

**Cost and data** · Eight refits across four folds. Reuse the original features and four archived heads.

[Lee, Jonghyun et al.](papers.md#examples-38116763) · [Xin Xiao et al.](papers.md#examples-2305-08462v1) · [Yi Li et al.](papers.md#examples-2206-06665v3) · [Zipei Zhao et al.](papers.md#examples-2302-08050v1) · [Li, Huazhang et al.](papers.md#examples-41868213)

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

**Withheld** · With T28 excluded, central predictions lost 2.11 percentage points of marked coverage and removed 0.27 points of unmarked predictions. All four regions showed a trade-off, even without reflected inputs. The controller withheld both weighting arms.

[Measured comparison](../threads/contributors.md)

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

**Measured** · With T28 excluded, central predictions lost 2.11 percentage points of marked coverage and removed 0.27 points of unmarked predictions. All four regions showed a trade-off, even without reflected inputs. The controller withheld both weighting arms.

[Measured comparison](../threads/contributors.md)

First resolve [Check whether the seam moves when cores overlap](#moving-seam).

**Prediction** · Within a fixed pixel and axis, the more central contributor should recover more painted pixels without adding predictions on unmarked pixels, or remove more unmarked predictions without sacrificing painted coverage. The pattern should persist away from reflected image edges.

**Matched comparison** · Use the same projected token features, native term, head and original training cutoff. Pair overlapping cores one stride apart along one axis at a time, holding the other origin fixed. Compare near-center and near-edge positions before any averaging. Analyze reflected support and missing contributors separately.

**Measurement** · For each class report both directions of discordant threshold decisions and their denominators. Average matched comparisons within pixel and axis, then within field, region and the four development regions. Preserve axis and orientation reversals. Keep the original whole-field Dice, precision, recall and route comparisons alongside this diagnostic.

**When to reject** · A reversal or tie on both class-specific comparisons gives no general central advantage. Opposing class effects are a trade-off. A gain restricted to reflected tiles implicates field-edge handling. Mixed directional effects or missing support preclude a general claim.

**Cost and data** · Subject to a new map-only reservation, project the cached token crops for eight first-draw fields in four folds. Zero refits and zero new encoder passes. Seal unblended contributor scores before the evaluator uses existing drawings. Charge projection, native feature calculation, storage and scoring.

[Sebastian Bullinger et al.](papers.md#context-2306-00823v2) · [Possolo, Michael et al.](papers.md#context-39015626) · [Reina, G Anthony et al.](papers.md#context-32116512) · [Jiawei Yang et al.](papers.md#context-2401-02957v2) · [Oguzhan Ercan](papers.md#context-2606-08132v1) · [Wang, Guotai et al.](papers.md#context-31595105)

<a id="robustness"></a>

## Contrast and physical scale

Test the existing encoder-alignment proposal on the four matched development folds. With T40 excluded, halving contrast reduced joint Dice and faint reach in T01 and T24. The prior native channel left encoder inputs unchanged. The new affine and histogram maps differ on every original field, so a controlled refit can test the effect of the input distribution.

<a id="encoder-alignment"></a>

### Test brightness alignment at the encoder input

[Brightness with the encoder](../threads/joint-brightness.md) · [Does the encoder change the brightness effect?](../threads/interaction.md) · [Local brightness on native features](../threads/brightness.md)

**Measured** · Histogram changed Dice by -6.157 pp against the parent (-16.55% relative) and -5.945 pp against affine. Faint reach changed by -0.908 pp against the parent and -2.562 pp against affine.

[Measured comparison](../threads/encoder-alignment.md)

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

<a id="gradient-histogram"></a>

### Does weighting gray levels by local gradient reduce sensitivity to tissue coverage?

[Brightness with the encoder](../threads/joint-brightness.md) · [Does the encoder change the brightness effect?](../threads/interaction.md)

**Requires evidence** · First complete encoder-alignment. In at least two validation regions of one search, the ordinary histogram must reduce mean gray-distribution distance relative to affine yet lose both Dice and faint reach to affine. Review clipping and level mergers per field before a separate registration and budget decision.

First resolve [Test brightness alignment at the encoder input](#encoder-alignment).

**Prediction** · If the link between intensity and local structure matters, gradient-weighted matching will improve mean clean Dice and faint reach over ordinary matching, spatially displaced weights, affine scaling and unchanged W+E.

**Matched comparison** · On original pixels, use gradient magnitude from centered differences at physical pitch with reflected edges as the mass in each gray bin. Normalize within each field. Average fields then training regions equally. Use the same rule for each separate source image. For a paired negative control move only the weights cyclically by half the field height and width before binning, keeping all images, samples and measurements in place. Block zero total weight. Retain the first-draw W+E splits, mapping by cumulative midrank, fixed encoder, native W and training-only calibration.

**Measurement** · Pair whole-field Dice, precision, recall, faint reach at 2% area, route preference, gray-level mergers and distance to the original training distribution by field and equal-region mean. Report change in percentage points and relative Dice change. Report the concentration of gradient weights separately. It cannot identify tissue type.

**When to reject** · Reject the proposed benefit if either mean Dice or mean faint reach fails to exceed any comparator. Equality with displaced weights leaves spatial weighting unsupported. Check competing boundaries and shared-site error before interpreting any gain. Tissue composition remains unverified without independent compartment measurements.

**Cost and data** · Conditional only. Eight further fits on four folds would require 56 field encodings, 42 training-field calibration maps and 14 validation predictions. Reuse verified ordinary, affine and parent records. A new allocation is required before execution.

[Sintorn, I-M et al.](papers.md#robustness-21077885) · [Dima, Alden A et al.](papers.md#robustness-21674772)

<a id="morphology"></a>

## Continuity and measurement

With T28 excluded, overlap gained 2.07 Dice percentage points but increased mean longest omissions in two of four development regions. Both losses recurred on a second draw. Test the existing course-weighting proposal against uniform and within-field permuted weights on identical rows, with separate cutoffs for each grid.

<a id="course-weighting"></a>

### Give represented centreline locations equal training weight

[Finding faint stretches for review](../threads/retrieval.md) · [Orientation on short chains](../threads/tracing.md)

**Measured** · Course changed Dice by +0.425 pp against the parent (+1.08% relative) and +0.635 pp against permuted. Mean longest missed length changed by -15.4 nm against the parent and -23.1 nm against permutation.

[Measured comparison](../threads/course-weighting.md)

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
