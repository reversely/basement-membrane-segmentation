# Which question does each experiment answer?

Each question follows a measured problem and a screened area review. The decision describes the evidence or what is missing. Only completed observations have results. Literature review cannot authorize training.

[Research map](../research-map.md) · [Reviewed papers](papers.md) · [Search procedures](README.md)

| Question | Decision | Why |
| --- | --- | --- |
| [Compare frozen blocks 6, 9 and 12 with a matched linear head](#encoder-depth) | Measured | Middle changed Dice by +2.446 pp against the parent (+6.56% relative) and +3.865 pp against late. Route preference changed by +0.257 pp against the parent and +1.925 pp against late. |
| [Development proposal · encoder-depth-repeat](#method-encoder-depth-repeat) | Measured | 40.35% Dice, +0.627 pp versus middle (+1.58% relative). Precision -4.600 pp, recall +3.599 pp. 2 of 4 regions improved. Failed the registered mechanism test. Worse on F, P, Q10, Err. 39.52% Dice, +0.470 pp versus middle (+1.20% relative). Precision -3.634 pp, recall +3.813 pp. 2 of 4 regions improved. Failed the registered mechanism test. Worse on Err. |
| [Does retrieval add native edge evidence beyond complementary depths? On independent acquisition regions, compare frozen depth averaging with and without aligned retrieval and a shifted retrieval control at identical predicted area. Prespecify lower native edge error and shorter omission against both controls, using blinded independent boundary annotations and retaining route preference as a recognition endpoint.](#after-five-local-references) | Withheld | The required band exceeds both selection budgets in every region. The controller’s infeasibility decision is correct. A symmetric 5% band requires at least floor(N/20) pixels on each side. The selected side binds in all nine fields and all five regions. Even rounding the requirement down, deployed regional shortfalls are T01 380,761, T24 79,134, T28 109,905, T32 219,572 and T40 282,104 pixels, totaling 1,071,476. Even the closest field has only 130,581 of 209,715 required pixels. At fixed 2% area, rounding selection up gives 83,887 per field, still 125,828 short. Regional shortfalls total 1,132,456, or 1,132,452 with independent field rounding. |
| [After two draws · Would membrane orientation and continuity cues improve profile fidelity at comparable recall? The next experiment should compare geometry-guided weighting with contrast, uniform and shuffled controls, retain adjacent-depth fusion, and measure profile error and field-level reversals alongside Dice. Independent adjudication of additional predictions would distinguish misplaced boundaries from incomplete annotation and determine whether to prioritize spatial selection or annotation coverage.](#method-fusion-encoder-depth) | Future protocol | Test whether directional continuity improves localization along drawn membrane profiles at fixed marked-region recall. TEM continuity enhancement and directional context motivate this mechanism (19169423, 22003676). Perceptual and connectivity studies motivate separate structural evaluation (37505461, 30483069). None establishes efficacy in lung TEM. |
| [Training proposal · overlap-middle](#method-five-encoder-depth) | Future protocol | Retain · Retain the screened proposal as an untested hypothesis. T28 omission harm, recurring T28/T32 recall deficits against late and weaker mean faint reach still justify targeting difficult skeleton positives. Keep the lowest-scoring quarter per batch using detached probabilities, mean negative log probability with coefficient one, and skip empty batches. Use training drawings only. |
| [On independently marked serial faces, do frozen middle-block continuous scores retain comparable precision–recall area to final-block scores despite near-zero recall at the source cutoff? Preserved ranking would favor miscalibration, while consistently poorer ranking would support loss of discriminative information.](#after-serial-frozen-depth) | Trigger absent | The next hypothesis is that frozen middle-block scores retain useful target-domain discrimination comparable to final-block scores despite failure at the TEM cutoff. Cross-acquisition visual correspondences make this plausible (31603817). The strongest local counterevidence is that both middle-block grids recovered zero marked pixels, while final-block original spacing retained 2,097 that middle-block original spacing lost. Persistent sparsity across six fields strengthens concern about representation failure. The positive overlap interaction arose from deterioration in the final block and provides no evidence of middle-block recovery. |
| [Can local contrast guide depth selection where fixed mixing misses faint continuations? Test a single contrast-dependent gate between frozen depth predictions, calibrated exclusively on training drawings. Compare against constant late averaging on both grids using the existing drawings and signed masks. Require lower regional omission without sacrificing Dice or matched recall, especially in T28. Close this hypothesis if constant averaging matches or exceeds it.](#after-five-split-depth) | Future protocol | Internal omissions were verified in both partitions on both grids. The supplied audit resolves the assignment concern. All fifteen routed fits retained their recorded parent weights. Both original classifier state hashes are recorded per fold. Late averaging uses the two parent logits before thresholding. No reassignment or reconstruction is needed. The audit confirms frozen provenance, separated training and evaluation, calibration, registered drawings, physical scales and signed masks. Distinct bounded marked omissions occur in every fold and partition on both grids. T28 has 50 original and 47 overlap held spans, with training coverage confirmed. The acquired images and drawings support investigating intensity profiles, training-only correction and calibration. The controls are derivable from the frozen inputs. |
| [Does orientation averaging improve spatial ranking at matched prediction area? On independent tissue, freeze both heads and compare the mean with each individual view at identical per-field selected pixel counts across a prespecified range. Require reproducible regional gains in marked-pixel recall and shorter chain omissions against both controls. Disappearance of gains would favor operating-point recalibration.](#after-five-axis-exchange) | Future protocol | Test whether averaging promotes drawn structures in the spatial ranking at equal prediction area. The strongest counterevidence is the common-cutoff overlap Dice loss of 0.009096 against acquired, accompanied by reversal of both precision and recall changes. Only two of five regions improved independently calibrated Dice, and removing the strongest region reversed the mean gain. Complementarity remains unestablished. Ensemble error diversity (38978709) supplies a possible mechanism, while calibration effects (2209.09563v1) supply a competing explanation. |
| [Does spatial alignment between flanks improve hidden-mark recognition beyond visible mark density? On independently drawn acquisition groups, compare aligned bilateral ranking with a within-field permutation of opposite flanks matched for visible coverage and strength. Freeze candidates, censoring and review budget. Measure paired recognition gains and separately assess native edge localization against blinded edge annotations.](#after-censored-tem-ranking) | Future protocol | Test whether positional agreement across visible flanks adds hidden-mark yield after preserving each flank's entire score distribution. Contextual prediction and gap completion make this plausible. The strongest counterevidence is that the final readout recovered 21/36 versus 20/36 for the average despite the latter's superior whole-image overlap. The average also sampled 2,606 marked pixels versus 521 originally and displaced three original hits. A one-pixel hit rule could reward extensive drawings alone. No supplied abstract establishes this ranking mechanism. |
| [Can training-only normalization of each head’s logit scale preserve complementary edge information while preventing omission? Compare normalized and raw cross-depth averaging against identically normalized same-depth ensembles on independent tissue, holding supervision, schedules and calibration fixed. Require improved recognition and native edge retrieval without longer omissions or lower matched recall on either grid.](#after-five-depth-pairing) | Future protocol | Test whether unequal logit scales allow one depth to suppress faint segments supported by the other. Multiscale EM boundary detection motivates complementary information (1703.08493v2). Boundary ambiguity can distort confidence (42959760), while ensemble recovery depends on shared positive evidence (38978709). Calibration does not reliably improve sensitivity (2209.09563v1). These abstract-level claims motivate a hypothesis only. |
| [Does local contour orientation predict where averaging disrupts continuity? On independent tissue, compare a prespecified orientation-selective fusion rule with averaging, both single orientations and a spatially shuffled orientation gate at identical areas. Stratify missed lengths by independently measured native image-edge direction and strength. Require blinded anatomical tracing to assess boundary accuracy separately.](#after-five-axis-budget) | Future protocol | Geometric merging can improve microscopy segmentation (32193485). Two boundary studies support treating gaps and topology as separate outcomes (2002.01036v1, 2404.18539v2). None establishes that local image direction identifies the better orientation response. The next hypothesis is that orientation-specific responses supported by neighboring evidence along the native image tangent can recover drawn contour gaps at fixed area. |
| [Does alignment retain an advantage on independent acquisitions after controlling for spatially correlated background? Preregister four reviews per field and compare aligned, nonwrapping displaced and original final rankings on identical valid support. Match background texture and stain intensity, include artifact-rich negative controls, and obtain blinded native-edge annotations separately from recognition drawings. Require replication across regions and report paired gains and losses. Reserve anatomical continuity claims for independent serial-section verification.](#after-visible-flank-profiles) | Future protocol | Test whether compatible local contour orientations across the concealed strip add recognition beyond the existing aligned ranking. Anisotropic completion (18834903), orientation correlation (17116405) and structural coherence (24625523) motivate this hypothesis. The strongest counterevidence is that the previous alignment advantage came entirely from one field and disappeared when its region was omitted. The original final ranking already matched aligned recognition in every field. Directional artifacts (1901.08001v1) could also satisfy an orientation test. |
| [Can curvature-adaptive paths recover marked internal gaps beyond contrast alone without increasing false bridges? Compare curvature-constrained paths with equal-budget contrast-only paths, straight directional chords and frozen late averaging on independent acquisitions. Freeze calibration and proposal budgets before evaluation. Measure proposal coverage, longest omission, matched held recall and independently adjudicated false bridges on both grids. Assess native transverse intensity profiles separately from blinded anatomical tracing, retaining abstentions and terminal and whole-chain misses.](#after-five-directional-gaps) | Future protocol | The prior directional claim remains closed. Every regional longest omission was unchanged on both grids. The only two newly covered chain sites against late averaging had no advantage against intensity alone. Focal abstention despite numerous bounded misses also implicates proposal coverage. The strongest alternative is that contrast and thresholding explain apparent recovery, consistent with the bundled gap-closing method in 25143802. Curved extraction (26956730), orientation correlation (17116405) and anisotropic voting (24625523) motivate testing whether orientation along a path adds information once curved routes are equally available to both arms. Ridge modeling (23085430) motivates a competitive local contrast score. |
| [Does orientation improve held-out route preference beyond transverse contrast? After separate approval, freeze the matched library and compare contrast alone, contrast plus native orientation and contrast plus shuffled orientation under identical training, regional holdouts, budgets and abstention rules. Measure paired differences in P on common informative contests, retain ties and exclusions, and evaluate image error and longest omission at matched recall. Require independent native-image edge assessment and blinded anatomical adjudication of proposed connections. Leave unavailable common comparisons unresolved.](#after-curved-route-opportunity) | Future protocol | 18 geometry packets reproduced byte for byte from the original native predictions. All three inputs trace to the same frozen geometry library. The supplied replay reproduced all 18 sealed packets from native acquisition-derived scores, thresholds, predicted skeleton tips and matched geometric transforms. Every arm uses identical candidate coordinates. The parabolic arcs and reflections specify where to query existing pixels. They introduce no synthetic observations, anatomical structures or labels. Their coordinates are derived model hypotheses and provide no independent evidence of anatomical continuity. Blinded adjudication remains necessary for later continuity or false-bridge claims, but is unnecessary for establishing the exploratory measurement’s input provenance. The prerequisites classification covers the frozen library only. All other classifications remain unchanged. This reassessment authorizes no scoring, training or mask changes. |
| [Does independent native intensity-gradient evidence distinguish genuine membrane interruptions from contextual response expansion? On independent fields, compare a gradient-conditioned readout with an equal-capacity pointwise control and spatially shuffled gradients at training-matched recall. Prespecify held-region Dice, longest omission and blinded anatomical adjudication of changed segments.](#after-five-spatial-head) | Trigger absent | The defensible hypothesis is that native ridge orientation selectively validates proposed membrane continuations beyond information already encoded in contextual responses. Orientation correlation and differential ridge models motivate this distinction. The strongest external counterevidence is reported improvement from probability maps alone (1506.05849v1). Locally, the previous spatial model lost overlap Dice against matched pointwise mixing even at training-matched recall, with longer omissions against the mean. Its advantage over fixed smoothing therefore fails to establish useful learned spatial integration. |
| [Does native orientation improve blinded route preference over both intensity contrast and stratified shuffled orientations on identical supported contests? In a separately approved evaluation, exclude each held region from all training and geometry-producing heads, match pixel budgets, weight endpoint pairs equally and report field-level effects on both grids. Require independent anatomical validation before biological interpretation.](#after-curved-route-denominators) | Trigger absent | The next hypothesis is that local orientation alignment improves agreement with observed drawing preferences across independent spatial groups after accounting for shared endpoints and annotation concentration. Orientation context provides a mechanism (27870613), while search complexity and interpolation geometry provide competing explanations (30629496, 18262216, 19757914). The strongest external counterevidence is the shape-dependent reversal of orientation benefits (28144224). Locally, straight directional correction produced no longest-omission gain over intensity, slightly lower recall and two abstentions in one region. One field supplied zero unequal original contests and only two on overlap. Regional opportunity therefore does not establish independent replication. |
| [Does independent native edge evidence predict which geometry-matched, equal-area route recovers more marked sites? Seek separate admission for a blinded paired experiment with frozen edge measurements, exchangeable orientation blocks and region-level inference. Compare intact images with spatially shifted edge maps preserving local texture, using identical route pairs and common denominators. Require a reproducible preference advantage over the shifted control before considering segmentation changes.](#after-curved-route-dependence) | Future protocol | The existing clean images and incomplete drawings support a distinct retrospective discrimination experiment in principle. Previous component removal established regional availability of contests. It left the direction of image preference unresolved. The next hypothesis is that native gradient alignment predicts which equal-area route recovers more marked drawing sites after controlling for geometry and shared drawing fragments. |
| [Can a shallow nonlinear classifier recover more membrane from the same features?](#nonlinear-head) | Measured | Tanh changed Dice by +3.201 pp against the parent (+8.59% relative) and +0.488 pp against identity. Dice increased in 3 of 4 regions versus the original classifier. Recall changed by +0.505 pp. |
| [Development proposal · nonlinear-head-repeat](#method-nonlinear-head-repeat) | Measured | 40.48% Dice, -0.001 pp versus original-tanh (-0.00% relative). Precision +0.012 pp, recall -0.006 pp. 0 of 4 regions improved. Failed the registered mechanism test. Worse on F, P, Q10, Err. 39.36% Dice, -0.005 pp versus original-tanh (-0.01% relative). Precision +0.011 pp, recall -0.010 pp. 0 of 4 regions improved. Failed the registered mechanism test. Worse on F, P, Q10, Err. |
| [After two draws · Would explicitly preserving weak structural continuity improve profile fidelity and review yield at matched recall? The next experiment should compare continuity-aware recovery with global calibration and shuffled spatial controls, using independently adjudicated faint structures and prespecified structural outcomes. Recovery under matched conditions would support a continuity mechanism. Disappearance of the deficit under fuller annotation would favor coverage bias.](#method-contour-nonlinear-head) | Trigger absent | The next hypothesis is that local directional agreement across weak membrane gaps improves structural recovery at matched recall. Orientation correlation offers a distinct mechanism. The strongest local counterevidence is T46, where Dice fell by 0.040599 and 0.038183 despite higher precision. On repeat, faint reach improved while profile error rose 0.634452 and review hits fell 0.125. Recovering more faint pixels can therefore coincide with worse structure. Shuffled tanh also repeatedly beat contour tanh, undermining the previous localization claim. |
| [Training proposal · overlap-tanh](#method-five-nonlinear-head) | Future protocol | Retain · Retain the screened proposal unchanged as a prospective hypothesis. Persistent omissions justify testing whether direct centerline supervision helps. Add unit-weight 1 − mean(p over S) to tanh training, using existing training-drawing skeletons only and skipping empty skeletons. Fixed skeletons may penalize valid displaced routes or encourage excess foreground. |
| [Emphasize high-scoring unmarked training pixels](#example-selection) | Measured | Hard changed Dice by +0.279 pp against the parent (+0.75% relative) and +0.779 pp against permuted. Precision changed by +0.208 pp against the parent and +0.653 pp against permuted. |
| [Does spatial dispersion preserve precision when negative difficulty is held fixed? Reassign existing weights within narrow training-only teacher-logit strata, compare spatial allocation with repeated randomized partitions preserving group sizes, and require verified dispersion, matched difficulty and T40 protection before interpreting recovery.](#after-five-local-ranking) | Withheld | The required reduction is impossible in T01, T24, T28, T32, T40. Close the exact proposal as infeasible on acquired data. The concentration reduction cannot exceed 2.06% in T01, 2.64% in T24, 2.44% in T28, 2.51% in T32 or 2.50% in T40. Every fold independently rules out the required 50%. The frozen release checks establish the training routing, original weights, teacher states and hashes, sampled coordinates, labels, scores and prior assignments underlying the bound. |
| [Development proposal · example-selection-repeat](#method-example-selection-repeat) | Deferred | The screened prior requires a blinded, independent audit of unmarked training locations with positive, negative and unresolved judgments. No such adjudications are available. |
| [Prompting · recognition](#method-cofi-lung) | Future protocol | Close the negative-protection intervention. Its 64.6 nm mean omission improvement accompanied a 0.0020 Dice loss and depended on one group. No source negative occupied rejected annotated foreground. Coarse recall of 0.1032 motivates testing recognition before pruning. Multiscale EM representation learning and aligned intermediate features provide a plausible intervention (2308.09917v3, 32863491). Resolution-sensitive membrane transfer supplies indirect motivation (2305.02569v1). |
| [Check whether the seam moves when cores overlap](#moving-seam) | Measured | The old jump fell and a new jump appeared halfway between the original joins. Their combined excess declined 12.98%. Every validation field showed partial redistribution. The simple seam-repair explanation failed. |
| [Test the reliability of central versus peripheral core predictions](#core-weighting) | Withheld | With T28 excluded, central predictions lost 2.11 percentage points of marked coverage and removed 0.27 points of unmarked predictions. All four regions showed a trade-off, even without reflected inputs. The controller withheld both weighting arms. |
| [Compare central and peripheral predictions before blending](#unblended-core-errors) | Measured | With T28 excluded, central predictions lost 2.11 percentage points of marked coverage and removed 0.27 points of unmarked predictions. All four regions showed a trade-off, even without reflected inputs. The controller withheld both weighting arms. |
| [Test brightness alignment at the encoder input](#encoder-alignment) | Measured | Histogram changed Dice by -6.157 pp against the parent (-16.55% relative) and -5.945 pp against affine. Faint reach changed by -0.908 pp against the parent and -2.562 pp against affine. |
| [Separate encoder working pitch from loss of fine detail](#encoder-pitch) | Trigger absent | The required grid-specific loss appeared in one fine-region comparison and did not recur within a search. |
| [Does weighting gray levels by local gradient reduce sensitivity to tissue coverage?](#gradient-histogram) | Requires evidence | Ordinary histograms give large homogeneous interiors a large vote. A better distribution match can therefore suppress useful intensity differences. Gradient information helped under density changes in other microscopy, but strong edges can also belong to other structures. |
| [Does detector displacement persist conditional on tissue class? In independent regions, obtain blinded exhaustive annotations and repeat acquisitions of identical tissue under randomized imaging conditions. Compare frozen baseline, median subtraction and midrank at training-only cutoffs. Test whether foreground and background distributions shift together within paired acquisitions while independently varying tissue prevalence across fields. Require improved held-region Dice without recall or omission deterioration.](#after-five-verified-centering) | Future protocol | Hypothesis: changing surrounding membrane representation alone can suppress recognition of an unchanged drawn membrane through a field-wide percentile cutoff. Joint score mass determines threshold-dependent confusion counts (2611.14279v1). Systematic drawing preferences can distort apparent class proportions (2111.13410v3). Neither abstract establishes this mechanism in lung TEM. |
| [Give represented centreline locations equal training weight](#course-weighting) | Measured | Course changed Dice by +0.425 pp against the parent (+1.08% relative) and +0.635 pp against permuted. Mean longest missed length changed by -15.4 nm against the parent and -23.1 nm against permutation. |
| [Does slope-based selection preferentially recover the intended structure when adjacent dark tissue competes for the same boundaries? Prospectively sample independent fields with blinded anatomical tracing from serial sections. Freeze recognition, flank distances, search bounds and readout. Compare all four estimators on reserved profiles and independently assess whether predicted pairs bracket the traced structure or a neighbour. Prespecify field coverage, retain abstentions and require common comparisons in every field. A selective gain in target localization under background asymmetry would support the mechanism. Gains confined to neighbouring structures would favor the alternative.](#after-native-flank-boundaries) | Withheld | Excluded by the acquisition rule · The investigation requires fabricated competing bands and imposed offsets that alter acquired pixels. Matching and permuting those distractors does not remove their fabricated origin. The unchanged images and baseline measurements are permissible, but the synthetic competition violates the stated input restrictions. Independent anatomical references and new fields are needed only for later claims and are excluded. |
| [Measure how normal direction affects apparent edge spacing](#profile-direction) | Future protocol | The current profiles measure agreement with drawn sites. They provide no independent anatomical thickness reference. |
| [Training proposal · overlap-course](#method-five-course-weighting) | Trigger absent | Defer · None. Defer the screened hard-alternative route-ranking loss. Persistent route failures justify the concern, but the completed comparison supplies no evidence that hard alternative selection addresses their cause or preserves faint reach. The screened connectivity precedents remain indirect. |

<a id="representation"></a>

## Encoder and learned features

Test whether unequal logit scales allow one depth to suppress faint segments supported by the other. Multiscale EM boundary detection motivates complementary information (1703.08493v2). Boundary ambiguity can distort confidence (42959760), while ensemble recovery depends on shared positive evidence (38978709). Calibration does not reliably improve sensitivity (2209.09563v1). These abstract-level claims motivate a hypothesis only.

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

<a id="method-encoder-depth-repeat"></a>

### Development proposal · encoder-depth-repeat

[Second draw · Which transformer block follows the drawing?](../threads/encoder-depth-repeat.md) · [Local contrast fusion · offset 0](../threads/fusion-encoder-depth.md) · [Local contrast fusion · offset 10000](../threads/fusion-encoder-depth-repeat.md)

**Measured** · 40.35% Dice, +0.627 pp versus middle (+1.58% relative). Precision -4.600 pp, recall +3.599 pp. 2 of 4 regions improved. Failed the registered mechanism test. Worse on F, P, Q10, Err. 39.52% Dice, +0.470 pp versus middle (+1.20% relative). Precision -3.634 pp, recall +3.813 pp. 2 of 4 regions improved. Failed the registered mechanism test. Worse on Err.

**Prediction** · Spatial gating improves equal-region Dice over both single blocks and uniform averaging, recovers region 4 recall and field 7 Dice versus block 6, and preserves block 6 route preference. Its Dice advantage persists at matched recall and exceeds shuffled gating.

**Matched comparison** · Compare single blocks 6 and 12, uniform 6+12 averaging, identically gated 6+9, and 6+12 with spatially shuffled gate weights within each field. Match training pixels, normalization, estimator, feature width and evaluation fields. Prespecify a threshold sweep and compare Dice at common recall, including threshold-adjusted block 6. Report equal-region results and individual regions and fields, especially region 4 and field 7.

**Measurement** · Test a parameter-free spatial gate distinct from uniform averaging. Separately normalize and align frozen blocks 6 and 12. Compute each block's local feature contrast as the Euclidean distance between its feature vector and the mean of its eight neighboring vectors. Convert contrasts to percentiles using training-pixel distributions. Weight block 12 by its percentile divided by the sum of both percentiles, using equal weights when both vanish. Fuse at native width and train the unchanged linear head. Freeze the rule before evaluation.

**When to reject** · Reject the proposed spatial-selection mechanism if any primary Dice comparison fails, region 4 recall or field 7 Dice fails to improve, route preference declines, or matched-recall or shuffled-gate comparisons erase the advantage. Reject block 12 specificity if gated 6+9 matches the gains.

**Cost and data** · Reuse existing marked references exclusively. Treat unmarked tissue as unknown. Make no inference about unmarked false positives or generalization to new images. No additional trainable parameters or annotations. Requires frozen feature extraction or cached features, local contrast computation, matched linear-head fits and threshold sweeps.

[Harshit Mittal et al.](papers.md#representation-2607-27835v1) · [Caterina Fuster-Barcel'o et al.](papers.md#representation-2602-08505v2)

<a id="after-five-local-references"></a>

### Does retrieval add native edge evidence beyond complementary depths? On independent acquisition regions, compare frozen depth averaging with and without aligned retrieval and a shifted retrieval control at identical predicted area. Prespecify lower native edge error and shorter omission against both controls, using blinded independent boundary annotations and retaining route preference as a recognition endpoint.

[Can annotated local references recover the correct course?](../threads/five-local-references.md)

**Withheld** · Close this exact proposal as infeasible before permutation. Zero of 100 permutations ran. Neither the predicted benefit nor its empirical rejection criterion was evaluated. No conclusion about native-edge accuracy follows.

**Prediction** · At identical predicted area, coherent reranking will shorten the longest missed drawn-course run and increase existing route preference against both controls in at least three of five regions, with no decrease in pooled drawn-course recall against either control.

**Matched comparison** · Compare unchanged frozen depth averaging and identical reranking after randomly permuting reference coordinates within each reference image, preserving match identities, similarities and image membership. Use 100 predetermined permutations and their median endpoint per region. Freeze area budgets, drawing tolerance, route scoring and tie rules before inspecting outcomes. Exclude target-region references in every arm.

**Measurement** · Freeze late depth averaging and the reference library. Within each region, permit exchanges only between pixels immediately above and below the baseline area cutoff, using a band containing 5% of image pixels on each side. Rank these pixels by the fraction of their eight neighbors whose nearest reference patch belongs to the same reference image and preserves the query displacement within one feature-grid step. Keep the original classifier rank for ties. This tests correspondence consistency without adding similarity scores.

**When to reject** · Reject if fewer than three of five regions show both strict improvements against both controls simultaneously, or if pooled drawn-course recall falls below either control. Count ties as failures. Measure missed runs in native pixels within each region to avoid assuming matching pitch.

**Cost and data** · Volume retrieval, learned instance embeddings and recursive neuronal boundary networks establish neither the proposed mechanism nor its expected magnitude in lung TEM. Existing clean images and incomplete drawings support an exploratory paired recognition test on marked courses. They cannot establish native edge accuracy, specificity on unlabeled tissue, membrane width or independent generalization.

[Vyncke, Niels et al.](papers.md#representation-42863279) · [Duan, Bin et al.](papers.md#representation-36747649) · [Wei Shen et al.](papers.md#representation-1703-08493v2)

<a id="method-fusion-encoder-depth"></a>

### After two draws · Would membrane orientation and continuity cues improve profile fidelity at comparable recall? The next experiment should compare geometry-guided weighting with contrast, uniform and shuffled controls, retain adjacent-depth fusion, and measure profile error and field-level reversals alongside Dice. Independent adjudication of additional predictions would distinguish misplaced boundaries from incomplete annotation and determine whether to prioritize spatial selection or annotation coverage.

[Local contrast fusion · offset 0](../threads/fusion-encoder-depth.md) · [Local contrast fusion · offset 10000](../threads/fusion-encoder-depth-repeat.md)

**Future protocol** · Existing clean images and incomplete drawings support this restricted localization test if corresponding frozen score maps can be recovered, drawn profiles can be scored consistently and recall curves overlap. Lock the recall target before evaluation. Otherwise defer pending those inputs. Independent blinded adjudication of sampled additional predictions and fresh fields are required before claiming anatomical precision or generalization.

First resolve [Development proposal · encoder-depth-repeat](#method-encoder-depth-repeat).

**Prediction** · Correctly aligned propagation will lower existing profile error on drawn profiles at equal marked-region recall across both draws, without sacrificing Dice against the frozen middle block.

**Matched comparison** · Compare identical processing with perpendicular tangents, spatially shuffled orientations preserving confidence, isotropic averaging and contrast-only weighting. Match neighborhood extent and total weight. Retain frozen middle-block and adjacent-depth references. Compare threshold curves at a common prespecified recall within shared support using interpolation. Report Dice, profile error and paired field differences separately, including T44 and T46.

**Measurement** · Freeze the middle-block predictor and apply a directional continuity filter to its score map. Estimate local tangent orientation from the clean image using a structure tensor. Average neighboring scores along the tangent, weighted by orientation agreement, with no smoothing where orientation is unreliable. Fix scale and strength using training fields only. This tests directional propagation independently of depth fusion.

**When to reject** · Reject if on either draw the aligned filter fails to achieve strictly lower mean field-level profile error than every control and both references at the common recall, or if its Dice falls below the middle block. Reject a claim of consistent field benefit if either T44 or T46 shows higher profile error than the middle block on either draw.

**Cost and data** · The strongest counterevidence is that shuffled gating consistently beat contrast gating, uniform fusion nearly tied it, and adjacent-depth fusion won Dice while losing profile fidelity. T44 consistently favored adjacent depth on Dice and T46 reversed. Increased recall also accompanied worse profile error against the middle block. Geometry could reinforce coherent unrelated texture or bridge genuine gaps. Neural EM results cannot establish lung-specific scales, acceptable displacement or effect sizes. Incomplete drawings cannot distinguish unmarked anatomy from false positives.

[Tasdizen, Tolga et al.](papers.md#representation-19169423) · [Seyedhosseini, Mojtaba et al.](papers.md#representation-22003676) · [Shi, Ruohua et al.](papers.md#representation-37505461) · [Plaza, Stephen M et al.](papers.md#representation-30483069)

<a id="method-five-encoder-depth"></a>

### Training proposal · overlap-middle

[Match training recall · overlap-middle](../threads/match-five-encoder-depth.md) · [Five regions · Which transformer block follows the drawing?](../threads/five-encoder-depth.md)

**Future protocol** · Retain · Retain the screened proposal as an untested hypothesis. T28 omission harm, recurring T28/T32 recall deficits against late and weaker mean faint reach still justify targeting difficult skeleton positives. Keep the lowest-scoring quarter per batch using detached probabilities, mean negative log probability with coefficient one, and skip empty batches. Use training drawings only.

**Prediction** · Targeted positive gradients shorten omissions and improve faint reach, especially in T28 and T32. Report T40 separately and check for false bridges and precision loss.

**Matched comparison** · Train the identical middle model with its original loss alone using identical initialization, clean inputs, folds, batches, optimizer, update budget and threshold protocol. Retain the fresh logistic reference.

**Measurement** · Train the middle model with one additional skeleton-weighted positive loss. Skeletonize training drawings, select the lowest-scoring quarter of annotated skeleton pixels per batch using detached current probabilities, and add their mean negative log probability with fixed coefficient one. Skip empty batches for this term.

**When to reject** · Reject if equally weighted mean validation Dice gain is nonpositive against either active control or refit, or mean omission length fails to decrease. Reject the recurrent-loss explanation if neither T28 nor T32 improves in recall.

**Cost and data** · Existing training drawings only. Derive skeletons within each training fold. No additional annotations or validation-derived training targets. One additional training arm, cached skeleton masks and per-batch pixel selection. No extra inference parameters or passes.

[Chuni Liu et al.](papers.md#representation-2404-18539v2) · [Zhimin Yuan et al.](papers.md#representation-2101-02877v1) · [Zhili Li et al.](papers.md#representation-2109-12363v1)

<a id="after-serial-frozen-depth"></a>

### On independently marked serial faces, do frozen middle-block continuous scores retain comparable precision–recall area to final-block scores despite near-zero recall at the source cutoff? Preserved ranking would favor miscalibration, while consistently poorer ranking would support loss of discriminative information.

[Do the TEM localization gains transfer to the marked serial face?](../threads/serial-frozen-depth.md)

**Trigger absent** · Existing clean images support score extraction and distribution checks only. Obtain frozen continuous-score access, independently sampled held-out lung specimens with serial faces, exhaustive blinded positive and negative adjudication within predefined evaluation regions, and specimen identifiers. Prespecify a specimen count adequate for the decision margin using independent pilot variance. Defer confirmatory testing until these requirements are met.

**Prediction** · Middle-block mean average precision will be within 0.02 absolute units of final-block performance or better, and both will exceed their face-specific positive-prevalence baselines. The 0.02 margin is a proposed local decision tolerance, independent of published effects.

**Matched comparison** · Use identical clean input regions, preprocessing, valid masks and annotation conventions for both models. Blind annotators to predictions. Exclude the exposed face from confirmation. Compare each ranking with within-face randomized scores and report source-cutoff recall separately. Preserve specimen grouping in uncertainty estimates.

**Measurement** · Replace the prior binary depth-by-overlap experiment with a paired continuous-score ranking diagnostic at fixed original spacing. Freeze both existing models and extract scores before thresholding. Compute non-interpolated average precision separately on each independently annotated face, then average paired differences within specimens and weight specimens equally. No retraining or target cutoff selection.

**When to reject** · Reject comparable ranking if the upper endpoint of a one-sided 95% specimen-bootstrap confidence interval for mean middle-minus-final average precision is below −0.02. Reject useful middle-block discrimination if the corresponding upper bound for middle-block average precision minus prevalence is at most zero. Otherwise require lower bounds above both respective margins to support the hypothesis, leaving intermediate results inconclusive. Comparable ranking alone cannot establish calibration.

**Cost and data** · Encoder alignment and structural adaptation improved other EM tasks (1810.09734v2, 2305.02569v1), making genuine feature degradation a credible alternative. Neither establishes frozen ranking preservation in lung TEM to serial block-face imaging. Tissue, acquisition direction, resolution, structures and training interventions differ. No external effect size transfers. Incomplete drawings leave unmarked positives unknown, biasing measured precision and average precision. The exposed face cannot provide independent confirmation.

[Joris Roels et al.](papers.md#representation-1810-09734v2) · [Bermudez-Chacon, Roger et al.](papers.md#representation-31603817) · [Yuxiang An et al.](papers.md#representation-2305-02569v1)

<a id="after-five-split-depth"></a>

### Can local contrast guide depth selection where fixed mixing misses faint continuations? Test a single contrast-dependent gate between frozen depth predictions, calibrated exclusively on training drawings. Compare against constant late averaging on both grids using the existing drawings and signed masks. Require lower regional omission without sacrificing Dice or matched recall, especially in T28. Close this hypothesis if constant averaging matches or exceeds it.

[Can one head use two depths without losing T40?](../threads/five-split-depth.md)

**Future protocol** · Register a separate controlled protocol for the exact proposed correction. The completed audit authorizes no fit. Preserve frozen inputs, training-only parameter selection and calibration, unchanged late averaging and the equal-budget intensity-only control. Match training recall within 0.000001. Against either control on either grid, close for nonnegative mean regional, T28 or any leave-one-region-out omission difference, negative overlap Dice difference or negative matched-training-recall evaluation recall difference. Preserve every failure without threshold rescue.

**Prediction** · Directional correction will reduce mean regional drawn omission and T28 omission on both grids while preserving overlap Dice and evaluation recall at matched training recall. Gains should concentrate in marked gaps with aligned endpoints.

**Matched comparison** · Compare paired results against unchanged late averaging and an otherwise identical intensity-only correction with the same training-selected pixel budget. Use identical frozen predictions, masks and physical distances on both grids. Calibrate each arm exclusively on training drawings under the registered operating rule and separately match training recall within 0.000001. Report all five regions and leave-one-region-out omission differences.

**Measurement** · Keep the signed masks and frozen constant late ensemble. Identify short interruptions between predicted endpoints. Within each gap, increase foreground scores only where opposing endpoint tangents agree with the connecting direction and the clean image supports a continuous intensity profile. Fit one correction strength on training drawings. Freeze gap length, tangent window and intensity criterion using training data before evaluation. Do not refit depth mixing or repeat the split.

**When to reject** · Close if, against either control on either grid, candidate-minus-control mean regional omission or T28 omission is ≥0 nm, overlap Dice is <0 difference, or matched-training-recall evaluation recall is <0 difference. Also close if any leave-one-region-out mean omission difference is ≥0 nm. No post hoc reversal or threshold rescue.

**Cost and data** · The abstracts establish neither contrast-dependent depth selection nor transfer of fluorescence filament geometry to lung TEM. Clean images cannot establish noise robustness. Incomplete drawings make unmarked continuations ambiguous (2611.06624v1). The nine reused drawings support an exploratory paired test of marked extent only. They cannot establish true connectivity, false-bridge rates across unmarked tissue, or independent efficacy.

[Liu, Yi et al.](papers.md#representation-33859868) · [Agata Mosinska et al.](papers.md#representation-1612-08036v2) · [Yusuke Uchida](papers.md#representation-2611-06624v1)

<a id="after-five-axis-exchange"></a>

### Does orientation averaging improve spatial ranking at matched prediction area? On independent tissue, freeze both heads and compare the mean with each individual view at identical per-field selected pixel counts across a prespecified range. Require reproducible regional gains in marked-pixel recall and shorter chain omissions against both controls. Disappearance of gains would favor operating-point recalibration.

[Does a transposed view add recognition beyond either orientation alone?](../threads/five-axis-exchange.md)

**Future protocol** · Require aligned continuous scores or reproducible frozen inference, the locked acquired cutoff, field and region identities, valid masks, physical spacing and ordered drawing chains. Verify nondegenerate budgets and evaluable marked chains before scoring. Defer if these are unavailable. Independent tissue with a locked protocol is required for confirmation. Complete or independently adjudicated annotations are required for anatomical precision claims.

**Prediction** · At every budget, the mean increases marked-pixel recall and shortens the longest missed chain against each single view in at least four of five regions, with favorable equal-region mean differences surviving deletion of any one region.

**Matched comparison** · Freeze both heads, preprocessing, score aggregation and native filters. Use common valid support, identical coordinate-based tie breaking and fixed physical chain geometry. Evaluate overlap and original grids separately. Verify that strictly increasing score transformations preserve selections. Aggregate fields within regions before comparisons.

**Measurement** · Replace threshold comparisons with within-field top-k selection from acquired scores, inverse-mapped transpose scores and their previously defined mean. Set k to the rounded acquired prediction count at the locked archival cutoff multiplied by 0.8, 1.0 and 1.2, capped at valid field size. Use identical counts for all three maps at each budget. Record gained and lost marked pixels and longest contiguous missed drawn-chain length in nm.

**When to reject** · Reject if either grid at any budget has fewer than four regions jointly showing strictly higher recall and strictly shorter omissions against both controls, or if any leave-one-region-out mean recall difference is nonpositive or omission difference is nonnegative against either control. Ties fail. Failure weakens the distributed ranking hypothesis without proving calibration alone.

**Cost and data** · Channel asymmetry can persist without segmentation gains (2505.14105v3). Neither slice-channel attribution nor separately trained CT/MRI ensembles establishes spatial complementarity in frozen lung TEM views. Distance implementation matters (2509.05670v1), but surface-distance findings do not validate chain omissions. No external effect size transfers. Reused clean images and incomplete drawings support an exploratory ranking test only. Unmarked pixels cannot establish false positives, anatomical accuracy or boundary localization.

[Zs'ofia Moln'ar et al.](papers.md#representation-2505-14105v3) · [Ma, Tianyu et al.](papers.md#representation-38978709) · [Thomas Buddenkotte et al.](papers.md#representation-2209-09563v1) · [Gasper Podobnik et al.](papers.md#representation-2509-05670v1)

<a id="after-censored-tem-ranking"></a>

### Does spatial alignment between flanks improve hidden-mark recognition beyond visible mark density? On independently drawn acquisition groups, compare aligned bilateral ranking with a within-field permutation of opposite flanks matched for visible coverage and strength. Freeze candidates, censoring and review budget. Measure paired recognition gains and separately assess native edge localization against blinded edge annotations.

[Can visible flanks rank hidden TEM windows that contain a marked course?](../threads/censored-tem-ranking.md)

**Future protocol** · Existing clean images and registered incomplete drawings support this distinct retrospective test if candidate coordinates, censoring geometry and frozen inference are reproducible and profiles contain multiple positions. Verify that hidden pixels cannot influence either profile. Defer independent confirmation until acquisition-disjoint fields have blinded drawings. Require separate native-edge annotations before claiming localization or anatomical continuation.

**Prediction** · At four reviews per field, aligned profiles will recover more drawn windows than the mean shifted-profile ranking, both pooled and averaged equally across regions.

**Matched comparison** · For every nonzero circular offset, shift the opposite profile by that offset within each candidate and rerank the entire field. Average recognition across offsets. This preserves each candidate's flank strength, coverage and marginal values exactly. Freeze strip dimensions, tile origins, normalization, candidates, censoring, tie order and hidden one-pixel hit definition. Report paired gains, losses and regional sensitivity. Circular wraparound and genuine oblique continuations can weaken interpretation.

**Measurement** · Freeze the final readout. Censor each candidate before inference, including any image-dependent preprocessing. Average membrane probabilities across the width of each opposing visible strip to obtain two equal-length profiles in common spatial coordinates. Rank by their mean pointwise product. This changes spatial scoring alone and requires no retraining or readout averaging.

**When to reject** · Reject the exploratory forecast if aligned hits across the 36 reviews are less than or equal to the mean shifted hit count, or if the equal-region mean paired recognition difference is less than or equal to zero. Identical selections also fail the forecast.

**Cost and data** · The abstracts report different tasks, tissues, masking conditions and endpoints. None supplies a transferable effect size. Nine reused drawn fields permit exploratory paired testing only, with a 25-hit ceiling. Incomplete drawings cannot establish anatomical absence, precise edge correspondence or continuity. The 64 undrawn opportunities have no recognition outcomes.

[Xundong Wu](papers.md#representation-1506-05849v1) · [Thanuja D. Ambegoda et al.](papers.md#representation-2002-01036v1) · [Elena Buglakova et al.](papers.md#representation-2503-19545v1) · [Jiménez, Laura Gálvez et al.](papers.md#representation-38796882)

<a id="after-five-depth-pairing"></a>

### Can training-only normalization of each head’s logit scale preserve complementary edge information while preventing omission? Compare normalized and raw cross-depth averaging against identically normalized same-depth ensembles on independent tissue, holding supervision, schedules and calibration fixed. Require improved recognition and native edge retrieval without longer omissions or lower matched recall on either grid.

[Does averaging two depths beat two heads at one depth?](../threads/five-depth-pairing.md)

**Future protocol** · Existing clean images and incomplete drawings support this distinct exploratory fusion intervention if separate frozen head logits or reproducible checkpoints, training-fold pixels, spatial calibration and region assignments are available. Aggregate prior results alone are insufficient. Verify nonzero scales and measurable relative scale differences before testing. Independent tissue with blinded, sufficiently complete contour annotations is required for confirmatory advancement. Reused drawings and schedule replicates cannot supply independent biological validation.

**Prediction** · Normalization reduces cross-depth mean omission more than it reduces balanced same-depth omission, while retaining superior drawing Dice and fixed-area native-edge recovery. It restores matched coverage against middle-depth ensembles on both grids.

**Matched comparison** · Cross raw and normalized fusion with both crossed orientations, middle-middle and final-final pairs. Preserve weights, schedules, supervision, folds, image processing, area budgets and training-only threshold-selection rules. Include a common positive rescaling of both logits as a ranking-invariant control. Average orientations and schedules within region before equal-region aggregation. Freeze the previously vulnerable region designation.

**Measurement** · Freeze the existing heads. Within each training fold, estimate each head's logit standard deviation over the same valid image pixels. Divide each logit by its positive training standard deviation without centering, then average equally. Compare the normalization-by-depth interaction in a paired factorial experiment. Record whether raw disagreements on omitted drawn segments favor the larger-scale head and whether normalization reverses those decisions.

**When to reject** · On either grid, reject if the raw-minus-normalized mean omission reduction for crossed pairs minus that for balanced same-depth pairs is ≤0, or normalized crossed Dice or fixed-area edge recovery minus normalized balanced performance is ≤0. Also reject if normalized crossed matched recall is lower or mean omission higher than normalized middle-middle overall, or if vulnerable-region omission exceeds normalized middle-middle. Require every gate independently.

**Cost and data** · The strongest counterevidence is the previous simultaneous improvement in fixed-area retrieval and deterioration in matched coverage. Against middle ensembles, held recall fell 0.05593/0.04231 and mean omission grew 134.06/110.18 nm, reaching 405.82/155.87 nm in the vulnerable region. Genuine disagreement about segment presence could survive normalization. Shared schedules reproduced recognition gains, weakening a schedule-diversity explanation. Recursive EM networks, MRI regularization and deliberately high-recall ensembles establish neither scale imbalance nor transferable effect sizes here. Incomplete drawings cannot establish true background, anatomical continuity or calibrated probabilities.

[Wei Shen et al.](papers.md#representation-1703-08493v2) · [Karani, Neerav et al.](papers.md#representation-42959760) · [Ma, Tianyu et al.](papers.md#representation-38978709) · [Thomas Buddenkotte et al.](papers.md#representation-2209-09563v1)

<a id="after-five-axis-budget"></a>

### Does local contour orientation predict where averaging disrupts continuity? On independent tissue, compare a prespecified orientation-selective fusion rule with averaging, both single orientations and a spatially shuffled orientation gate at identical areas. Stratify missed lengths by independently measured native image-edge direction and strength. Require blinded anatomical tracing to assess boundary accuracy separately.

[At identical areas, does averaging orientations recover more marked course than either view?](../threads/five-axis-budget.md)

**Future protocol** · Existing clean images and incomplete drawings support this distinct exploratory test if aligned continuous orientation scores, spatial calibration, ordered drawn contours and sufficient coherent segments in at least four regions are available. Verify these before scoring and defer if absent. Freeze all choices before inspecting results. Independent tissue and blinded anatomical tracing remain necessary for confirmation, precision and deployment changes.

**Prediction** · At equal area, neighboring tangent evidence will shorten contiguous omissions on coherent drawn contours without sacrificing overall drawn-mark recall. The advantage should weaken when gate location is randomized.

**Matched comparison** · Compare averaging, acquired, inverse-aligned transpose and 999 seeded within-field circular shifts of the orientation-choice map, retaining the original coherence mask. Match exact pixel counts at the previous three budgets on both grids. Freeze drawing correspondence and omission scoring. Report coherent and weak-edge strata separately.

**Measurement** · Freeze both aligned response maps. Estimate tangent and coherence independently from clean native grayscale images using a Gaussian structure tensor with derivative scale one pixel and integration scale three pixels. Where coherence is at least 0.5, choose the orientation whose response averages higher at offsets ±2 and ±4 pixels along the tangent, excluding the center. Use its center score. Elsewhere and on ties use the arithmetic mean. Rank globally within each field with fixed tie breaking.

**When to reject** · Require all six grid-budget combinations to show lower mean coherent-contour omission and nondecreasing overall recall versus each deterministic control, jointly in at least four regions per comparison. Require pooled omission improvement over averaging to exceed the 95th percentile of shifted-gate improvements in every combination and remain positive after each single-region exclusion. Reject if any requirement fails.

**Cost and data** · The strongest counterevidence is the previous original-grid 100% result against transpose. Averaging gained 2.494 recall points while mean omission increased 30.46 nm and maximum missed length increased 201.96 nm. No comparison achieved distributed joint improvement. Directional disagreement may reflect noise or unrelated texture. Neuronal membrane topology and nuclei segmentation do not establish lung anatomy or transferable effect sizes. Abstract claims remain unverified.

[Moshkov, Nikita et al.](papers.md#representation-32193485) · [Thanuja D. Ambegoda et al.](papers.md#representation-2002-01036v1) · [Chuni Liu et al.](papers.md#representation-2404-18539v2)

<a id="after-visible-flank-profiles"></a>

### Does alignment retain an advantage on independent acquisitions after controlling for spatially correlated background? Preregister four reviews per field and compare aligned, nonwrapping displaced and original final rankings on identical valid support. Match background texture and stain intensity, include artifact-rich negative controls, and obtain blinded native-edge annotations separately from recognition drawings. Require replication across regions and report paired gains and losses. Reserve anatomical continuity claims for independent serial-section verification.

[Do matching positions across the visible flanks help find marked windows?](../threads/visible-flank-profiles.md)

**Future protocol** · Existing clean images and nine drawings support this distinct retrospective test if registered masks, candidate coordinates, frozen scores, region assignments and sufficient matched permutations are recoverable. Verify these before execution. Leave all 64 undrawn windows unscored. Independent acquisitions, blinded native-edge labels and artifact-rich controls remain necessary for validation.

**Prediction** · At four reviews per field, orientation agreement improves both pooled and equal-region marked-pixel recognition over the frozen original final ranking and the orientation control. The equal-region improvement over each comparator remains positive after dropping any single region.

**Matched comparison** · Keep correspondence, image support, response weights and candidate sets fixed. Within each field permute whole lower-flank orientation descriptors among candidates matched on baseline score, flank strength and visible texture using preregistered strata. Compare against mean recognition over admissible permutations. Preserve the unmodified aligned ranking as an additional baseline. Record paired gained and lost hit identities and inspect gains for dominant image-axis orientation.

**Measurement** · Freeze the existing aligned candidate scores. Estimate unsigned local contour tangents from visible upper and lower image neighborhoods using a fixed structure tensor. At each existing corresponding position compute cos(2 times the tangent-angle difference), averaging over positions with the existing response weights. Rank candidates by the equal-weight mean of their within-field baseline and orientation-agreement percentile ranks. Freeze neighborhood scale, zero-confidence handling and tie-breaking before scoring. Never expose concealed pixels to feature extraction.

**When to reject** · Reject if selections remain unchanged, either pooled or equal-region recognition difference is zero or negative against any baseline or the permutation mean, or any leave-one-region-out equal-region difference against those comparators is zero or negative. Unattainable matched permutations make the test inconclusive.

**Cost and data** · These abstract-level reports establish methodological plausibility only. Neural TEM, tomograms and directional artifact restoration do not establish lung performance or transferable effect sizes. Previously exposed drawings permit retrospective recognition testing only. Missing marks cannot establish biological absence, and clean images cannot independently identify acquisition artifacts or anatomical continuity.

[Mishchenko, Yuriy](papers.md#representation-18834903) · [Sandberg, Kristian et al.](papers.md#representation-17116405) · [Martinez-Sanchez, Antonio et al.](papers.md#representation-24625523) · [Jonathan Schwartz et al.](papers.md#representation-1901-08001v1)

<a id="after-five-directional-gaps"></a>

### Can curvature-adaptive paths recover marked internal gaps beyond contrast alone without increasing false bridges? Compare curvature-constrained paths with equal-budget contrast-only paths, straight directional chords and frozen late averaging on independent acquisitions. Freeze calibration and proposal budgets before evaluation. Measure proposal coverage, longest omission, matched held recall and independently adjudicated false bridges on both grids. Assess native transverse intensity profiles separately from blinded anatomical tracing, retaining abstentions and terminal and whole-chain misses.

[Do opposing tips recover more marked membrane than intensity alone?](../threads/five-directional-gaps.md)

**Future protocol** · Verify access to aligned clean images, drawings, frozen predictions, physical pixel scales and region assignments. Before scoring, verify that shared candidates reach marked internal misses and permit competing routes on both grids. If absent, defer the ranking test and report proposal failure. Independent acquisitions and blinded anatomical adjudication of proposed connections are required before claiming generalization or unchanged false-bridge frequency.

**Prediction** · At equal added-pixel budgets, orientation scoring will strictly reduce the regional mean longest contiguous marked internal omission in nanometres against contrast alone on both grids without lowering matched held recall.

**Matched comparison** · Freeze baseline predictions, endpoint eligibility, candidate lengths, overlap handling and per-image budgets. Fit score weights and recall calibration using training regions only. Evaluate paired held regions on both grids. Include shuffled orientation fields as a specificity control. Report candidate coverage before ranking, abstentions, terminal and whole-chain misses, and unchanged cases. Retain frozen late averaging as a descriptive reference.

**Measurement** · Generate a shared set of curved paths between frozen prediction endpoints using a fixed spatial corridor and curvature bound independent of drawings and image orientation. Rank paths by native transverse ridge contrast alone or by the identical score plus agreement between successive path tangents and local image orientations. Keep candidate generation identical. This isolates distributed orientation scoring from the prior straight-chord intervention.

**When to reject** · Reject the exploratory prediction if either grid has a five-region mean paired longest-omission difference of zero or greater against contrast alone, any leave-one-region-out mean difference of zero or greater, or lower matched held recall. Reject directional specificity if shuffled orientations match or exceed the omission improvement on either grid. Treat calibration error above 0.000001 as an invalid comparison.

**Cost and data** · The abstracts establish no isolated directional advantage in lung TEM. Closed organelles, neuronal tissue and 3D tomograms differ in geometry, imaging and evaluation. No external effect size transfers. Nine reused incomplete drawings across five regions support an exploratory marked-pixel comparison only. Unmarked pixels cannot establish false bridges or anatomical absence.

[Tasel, Serdar F et al.](papers.md#representation-26956730) · [Sandberg, Kristian et al.](papers.md#representation-17116405) · [Jones, Cory et al.](papers.md#representation-25143802) · [Martinez-Sanchez, Antonio et al.](papers.md#representation-23085430) · [Martinez-Sanchez, Antonio et al.](papers.md#representation-24625523)

<a id="after-curved-route-opportunity"></a>

### Does orientation improve held-out route preference beyond transverse contrast? After separate approval, freeze the matched library and compare contrast alone, contrast plus native orientation and contrast plus shuffled orientation under identical training, regional holdouts, budgets and abstention rules. Measure paired differences in P on common informative contests, retain ties and exclusions, and evaluate image error and longest omission at matched recall. Require independent native-image edge assessment and blinded anatomical adjudication of proposed connections. Leave unavailable common comparisons unresolved.

[Can equally sized bends reach different marked misses?](../threads/curved-route-opportunity.md)

**Future protocol** · Check feasibility under a separate protocol. No scoring has been approved.

**Prediction** · Native alignment increases region-balanced held-out preference P over both controls on each grid. Define P as the fraction favoring the route covering more drawn missed sites, counting score ties as half. Restrict to common contests with unequal drawn coverage. Report abstentions, exclusions and regional denominators separately.

**Matched comparison** · Compare contrast alone and contrast plus shuffled orientations. Permute axial orientations within field, contrast and orientation-confidence strata while preserving positions, confidence and candidate geometry. Freeze permutation seeds and aggregate across permutations. Match training, tuning budgets, abstention rules and regional splits. Separately compare common image error and longest omission at matched recall.

**Measurement** · Freeze identical-endpoint, equal-length, equal-added-area curved pairs. Score each route using transverse contrast, then add mean axial agreement between its tangent and independently extracted local image orientation along its exclusive interior. Keep shared pixels and endpoint evidence identical. Fit weights exclusively outside each held-out region. This tests route ranking without regenerating candidates or repeating directional correction.

**When to reject** · Reject the predicted incremental preference if either native-minus-contrast or native-minus-mean-shuffled region-balanced P is zero or negative on either grid with complete common comparisons. Missing regional comparisons remain unresolved. Claim omission benefit only if longest omission decreases against intensity at matched recall on both grids without increased common image error.

**Cost and data** · The strongest local counterevidence is zero longest-omission improvement over intensity in every region on both grids, alongside recall failures and abstentions. Most bounded spans lacked differential coverage. Contrast alone may explain apparent alignment. Human detection survives contrast variability (9624429), yet relative contrast can generate compelling illusory contours (30876910). Neither perceptual result identifies native membrane evidence. Fluorescence junctions and natural-image completion supply mechanisms only. No external effect size transfers. Nine reused fields cannot establish generalization or anatomical correctness.

[Loss, Leandro A et al.](papers.md#representation-21421432) · [Morteza Rezanejad et al.](papers.md#representation-2111-11322v1) · [Ming, Yansheng et al.](papers.md#representation-27168599) · [Baldwin, Alex S et al.](papers.md#representation-29026194) · [Hess, R F et al.](papers.md#representation-9624429) · [Anderson, Barton L et al.](papers.md#representation-30876910)

<a id="after-five-spatial-head"></a>

### Does independent native intensity-gradient evidence distinguish genuine membrane interruptions from contextual response expansion? On independent fields, compare a gradient-conditioned readout with an equal-capacity pointwise control and spatially shuffled gradients at training-matched recall. Prespecify held-region Dice, longest omission and blinded anatomical adjudication of changed segments.

[Do adjacent responses at two depths recover drawn membrane beyond pointwise mixing?](../threads/five-spatial-head.md)

**Trigger absent** · Acquire independent lung TEM fields with calibrated native pixels and specimen-level separation. Prespecify gap eligibility, orientation scale, recall target, overlap support and handling of indeterminate segments. Obtain blinded anatomical review of the union of changed segments, including unmarked additions, with a common adjudication protocol. Existing images can establish feasibility only. Defer advancement until these prerequisites are met.

**Prediction** · At training-matched recall, correctly aligned native evidence improves equal-region overlap Dice and shortens longest marked omission relative to every control, while increasing the blinded proportion of anatomically supported accepted continuations.

**Matched comparison** · Use identical candidate gaps, splits, training budgets and threshold-selection rules. Compare equal-capacity pointwise contextual mixing, fixed uniform and Gaussian smoothing, a magnitude-only gate and the identical directional gate with orientations randomly permuted within field and magnitude strata. Preserve native responses and gradient magnitudes. Freeze all choices before independent evaluation.

**Measurement** · Freeze the contextual predictions. Test a learned gate that accepts proposed gap continuations according to alignment between the proposed tangent and native membrane ridge orientation. Restrict changes to a predetermined common set of candidate gaps. This isolates directional verification from unrestricted spatial expansion.

**When to reject** · Reject if any control equals or exceeds the candidate's equal-region overlap Dice, equals or improves its mean regional longest omission, or equals or exceeds its blinded anatomical support proportion. Also reject if either drawing-based advantage against matched pointwise mixing or shuffled orientation disappears after deleting any single held region. Treat unavailable adjudication as unresolved.

**Cost and data** · Tomographic geometry, neuronal tissue, preparation, contrast and supervision differ from lung TEM. No included abstract establishes the required matched comparison or resolves incomplete annotations. Directional coherence can connect unrelated edges. The nine reused clean fields permit an exploratory test of drawing agreement and image dependence, but cannot establish anatomical completion or provide independent confirmation. No external effect size transfers.

[Martinez-Sanchez, Antonio et al.](papers.md#representation-24625523) · [Sandberg, Kristian et al.](papers.md#representation-17116405) · [Martinez-Sanchez, Antonio et al.](papers.md#representation-21616152) · [Maeda, Gen et al.](papers.md#representation-36852576) · [Martinez-Sanchez, Antonio et al.](papers.md#representation-23085430) · [Seyedhosseini, Mojtaba et al.](papers.md#representation-22003676) · [Xundong Wu](papers.md#representation-1506-05849v1)

<a id="after-curved-route-denominators"></a>

### Does native orientation improve blinded route preference over both intensity contrast and stratified shuffled orientations on identical supported contests? In a separately approved evaluation, exclude each held region from all training and geometry-producing heads, match pixel budgets, weight endpoint pairs equally and report field-level effects on both grids. Require independent anatomical validation before biological interpretation.

[How many curved paths can be compared without seeing which side wins?](../threads/curved-route-denominators.md)

**Trigger absent** · Obtain separate evaluation approval, verify common support and held-out provenance, establish endpoint and drawing-fragment identities, freeze component and shuffle rules, and verify exchangeable blocks and residual informative components after deletion. Establish specimen-level independence before population inference. Existing clean images and drawings permit the proposed audit, but the released counts cannot establish test feasibility. Independent anatomical validation remains necessary.

**Prediction** · On both grids, native orientation will improve component-balanced preference accuracy over intensity and shuffled orientation, with both improvements remaining positive after deleting the largest component in each evaluable field.

**Matched comparison** · Freeze identical supported routes, pixel budgets and endpoint geometry across methods. Hold each region out of training and geometry generation. Shuffle orientation blocks within field and matched intensity, separation, turning-angle and curvature-shape strata while preserving local coherence. Blind scores to drawings. Score unequal contacts only, assign prediction ties half credit, average bends within endpoint pairs, pairs within components, then fields within regions and regions equally. Report abstentions and field effects separately.

**Measurement** · Before scoring, construct a blinded dependency audit on each grid. Link contests sharing endpoints, overlapping route footprints or the same local drawing fragment using a frozen spatial rule. Report connected-component sizes, largest weight share and effective component count (sum of weights squared in the numerator divided by the sum of squared weights). Treat this as a concentration diagnostic. A distinct test would evaluate whether directional gains survive equal weighting of components and removal of the dominant component, beyond the earlier counts-only assessment.

**When to reject** · Reject the prediction if either grid has a region-balanced native-minus-intensity or native-minus-mean-shuffle accuracy difference of zero or less, either before or after dominant-component deletion. An undefined comparison is inconclusive.

**Cost and data** · The 255 original and 320 overlap unequal contests are dependent observations. Distinct endpoint totals cannot establish independent pair counts. Shared endpoints, nearby drawing fragments, overlapping pixels and repeated grids can link otherwise different contests. Two single-field regions cannot demonstrate within-region replication. Human perception, natural images and light microscopy provide design rationale only. No outside effect size transfers. Incomplete drawings support conditional agreement testing only. Unmarked routes are not verified negatives.

[Zhao, Rongchang et al.](papers.md#representation-27870613) · [Khuu, Sieu K et al.](papers.md#representation-28144224) · [Ofir, Nati et al.](papers.md#representation-30629496) · [Fulvio, Jacqueline M et al.](papers.md#representation-18262216) · [Fulvio, Jacqueline M et al.](papers.md#representation-19757914)

<a id="after-curved-route-dependence"></a>

### Does independent native edge evidence predict which geometry-matched, equal-area route recovers more marked sites? Seek separate admission for a blinded paired experiment with frozen edge measurements, exchangeable orientation blocks and region-level inference. Compare intact images with spatially shifted edge maps preserving local texture, using identical route pairs and common denominators. Require a reproducible preference advantage over the shifted control before considering segmentation changes.

[Do informative path pairs survive removal of the largest shared group in each field?](../threads/curved-route-dependence.md)

**Future protocol** · Obtain separate experiment admission, registered image-to-drawing alignment, recoverable directed route pairs, fragment identities, acquisition provenance, frozen gradient scale and matching tolerances, and sufficient eligible components and valid shifts in every region. Verify exchangeability and attainable test resolution before unblinding. If these checks fail, defer inference. Independent anatomical references are required for any subsequent efficacy claim.

**Prediction** · On each grid, intact image alignment will yield greater component-balanced agreement with the route recovering more marked sites than spatially shifted alignment in every represented region.

**Matched comparison** · Use identical eligible pairs and denominators for intact and shifted maps. Apply preregistered common within-field displacements to gradient vector maps, preserving local texture and checking orientation distributions, autocorrelation and valid support. Exclude drawing-outcome ties before scoring and count score ties as half agreement. Average contests within dependency components, components within fields and fields within regions. Treat grids as paired sensitivity analyses. Evaluate regional contrasts using only justified exchangeable orientation blocks.

**Measurement** · Freeze existing candidate pairs before inspecting native scores. Match endpoint configuration, route length, curvature, endpoint tangents and added area within preregistered tolerances. Score each route by mean absolute native intensity-gradient projection onto its local normal, excluding shared pixels and endpoint neighborhoods. Blind scoring to drawing outcomes. Restore paired preference direction and group contests transitively by shared endpoints, drawing fragments, missed intervals or intersecting footprints.

**When to reject** · Reject the registered prediction if any of the five regions on either grid has intact agreement minus mean shifted agreement less than or equal to zero. Withhold a positive inference if the prespecified regional randomization test fails its one-sided 0.05 threshold or its exchangeability assumptions fail.

**Cost and data** · The strongest counterevidence is that integrated region and gradient methods reportedly outperform conventional gradient-only boundary finding. Higher-order curvature dependencies could also produce apparent preference despite endpoint matching. A single contributing field sustained the sparsest original-grid region, and both grids reuse acquisitions. Drawing conventions may favor conspicuous edges. Medical segmentation, ophthalmic skeletons, natural photographs and brain-map nulls provide methodological motivation only. No external effect size transfers. Marked-site recovery cannot establish anatomical correctness or performance on genuinely unmarked boundaries.

[Chakraborty, A et al.](papers.md#representation-18215965) · [Somkantha, Krit et al.](papers.md#representation-21062676) · [Zhang, Jiong et al.](papers.md#representation-29683430) · [Wang, S et al.](papers.md#representation-15794160) · [Matthew Lawlor et al.](papers.md#representation-1306-3285v1) · [Markello, R. et al.](papers.md#representation-10-1101-2020-08-13-249797v2) · [Geisler, Wilson S et al.](papers.md#representation-19216819)

<a id="classifier"></a>

## Classifier and optimization

Connectivity-aware supervision can reduce discontinuities in elongated structures, and training randomness can produce apparently significant segmentation differences. Neither abstract establishes the registered effect directly. The local matched control supplies the strongest justification. Centerline minus foreground averaged −80.986 nm on overlap, favoring seven of nine fields and four of five regions. Every omitted-region mean remained negative. The original-grid mean was −68.140 nm. Separately, overlap Dice increased by 0.007272, or 0.727 percentage points and 1.58% relative to foreground, across all five regions.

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

<a id="method-nonlinear-head-repeat"></a>

### Development proposal · nonlinear-head-repeat

[Second draw · Does nonlinear feature mixing help?](../threads/nonlinear-head-repeat.md) · [Boundary calibration · offset 0](../threads/contour-nonlinear-head.md) · [Boundary calibration · offset 10000](../threads/contour-nonlinear-head-repeat.md)

**Measured** · 40.48% Dice, -0.001 pp versus original-tanh (-0.00% relative). Precision +0.012 pp, recall -0.006 pp. 0 of 4 regions improved. Failed the registered mechanism test. Worse on F, P, Q10, Err. 39.36% Dice, -0.005 pp versus original-tanh (-0.01% relative). Precision +0.011 pp, recall -0.010 pp. 0 of 4 regions improved. Failed the registered mechanism test. Worse on F, P, Q10, Err.

**Prediction** · Boundary-localized calibration will recover missed membrane pixels more selectively than global calibration, improving tanh region 4 Dice and narrowing its recall deficit while retaining a positive equal-region Dice advantage over equally calibrated identity.

**Matched comparison** · Compare both heads under original thresholds, the proposed global recall-targeted calibration and the two-threshold rule. Use identical folds, recall targets, search grids, scoring masks and selection criteria. Include a spatially shuffled neighborhood mask matched in area to test whether boundary localization matters. Freeze features, weights and training pixels.

**Measurement** · Test a two-threshold decision rule using frozen score maps. Define candidate boundary neighborhoods from a fixed-width dilation of each head's original predicted contour, without annotations. Allow a lower threshold inside that neighborhood and a separate threshold elsewhere. With each region held out, select the threshold pair on the remaining annotated regions to maximize equal-region Dice subject to reaching the identity head's original calibration recall. Prespecify neighborhood width, threshold grid and tie-breaking. Apply the selected pair unchanged to the held-out region. Report both region 4 fields separately.

**When to reject** · Reject spatial calibration if tanh fails to improve equal-region and region 4 Dice over globally calibrated tanh, fails to narrow the original recall deficit, ties or loses against spatially calibrated identity, or fails to outperform the shuffled-mask control on equal-region Dice. Report precision, route preference, profile error and Q10 alongside recall. Treat deterioration in structural metrics as an unresolved cost.

**Cost and data** · Use only existing annotation-aware scoring domains. Exclude evaluated-region annotations from threshold selection. Leave unmarked tissue unknown throughout. Region exclusion applies to calibration and does not establish independent model-training validation. No new annotations or head fitting. Requires contour-mask construction, paired threshold searches across four regional folds and shuffled-mask evaluations. Runtime is unmeasured.

[Neerav Karani et al.](papers.md#classifier-2307-08163v1) · [Buddenkotte, Thomas et al.](papers.md#classifier-37302375) · [Anima Kujur](papers.md#classifier-2609-12892v2)

<a id="method-contour-nonlinear-head"></a>

### After two draws · Would explicitly preserving weak structural continuity improve profile fidelity and review yield at matched recall? The next experiment should compare continuity-aware recovery with global calibration and shuffled spatial controls, using independently adjudicated faint structures and prespecified structural outcomes. Recovery under matched conditions would support a continuity mechanism. Disappearance of the deficit under fuller annotation would favor coverage bias.

[Boundary calibration · offset 0](../threads/contour-nonlinear-head.md) · [Boundary calibration · offset 10000](../threads/contour-nonlinear-head-repeat.md)

**Trigger absent** · Clean images support computing directional evidence and a technical pilot. Defer the efficacy test until blinded independent experts exhaustively adjudicate presampled regions containing faint continuations, genuine separations and unmarked profiles. Reserve independent calibration and test fields, lock gap lengths and scoring rules before evaluation, and retain T46 and T44 as exploratory stress cases. Rescore the frozen baseline against both drawing sets to assess coverage bias.

First resolve [Development proposal · nonlinear-head-repeat](#method-nonlinear-head-repeat).

**Prediction** · At matched recall, directional rescoring will reduce mean profile error and increase review-hit rate against every control without increasing false joins.

**Matched comparison** · Compare frozen global calibration, orientation-blind gap rescoring and within-field shuffled orientations preserving candidate locations and orientation distributions. Use identical candidate generation, review budgets and held-out fields. Select thresholds on separate adjudicated calibration fields.

**Measurement** · Freeze the existing global model. Rescore short candidate gaps using agreement between endpoint tangents and intervening image orientations. Penalize incompatible directions. This changes connectivity evidence without retraining the nonlinear head.

**When to reject** · Require absolute recall differences of at most 0.005 against each control on the adjudicated test set. At matched recall, reject if any comparison gives mean profile-error difference ≥0, review-hit-rate difference ≤0, or false-join-rate difference >0. If recall matching fails, declare the test inconclusive. Define false-join rate as erroneous bridges divided by all adjudicated true gaps between distinct structures.

**Cost and data** · The abstracts establish plausible methods and evaluation concerns without demonstrating benefit in lung TEM. Neural membranes, fixation differences, tomographic context and correction costs limit transfer. No external effect size is adopted. Incomplete drawings cannot distinguish genuine missed continuations from correct gaps or unmarked structures. Repeated training on the same fields supplies no independent replication.

[Tasdizen, Tolga et al.](papers.md#classifier-19169423) · [Maeda, Gen et al.](papers.md#classifier-36852576) · [Sandberg, Kristian et al.](papers.md#classifier-17116405) · [Shi, Ruohua et al.](papers.md#classifier-37505461) · [Toufiq Parag](papers.md#classifier-1503-05430v3)

<a id="method-five-nonlinear-head"></a>

### Training proposal · overlap-tanh

[Match training recall · overlap-tanh](../threads/match-five-nonlinear-head.md) · [Five regions · Does nonlinear feature mixing help?](../threads/five-nonlinear-head.md)

**Future protocol** · Retain · Retain the screened proposal unchanged as a prospective hypothesis. Persistent omissions justify testing whether direct centerline supervision helps. Add unit-weight 1 − mean(p over S) to tanh training, using existing training-drawing skeletons only and skipping empty skeletons. Fixed skeletons may penalize valid displaced routes or encourage excess foreground.

**Prediction** · Direct supervision of drawn centerlines should shorten mean omissions and improve faint reach and route preference. Fixed skeletons may penalize valid displaced routes or encourage excess foreground.

**Matched comparison** · Train paired tanh models with identical clean inputs, folds, initialization, sampling, optimizer, updates and decision protocol. Set the penalty weight to zero for the active control. Retain the fresh logistic comparator.

**Measurement** · In a separate prospective training experiment, add one skeleton recall penalty to the existing tanh objective. For each training drawing skeleton S and predicted foreground probabilities p, add 1 − mean(p over S), with unit weight fixed beforehand. Skip empty skeletons.

**When to reject** · Reject if mean omission length fails to decrease against the active control, faint reach or route preference worsens, or mean validation Dice gain is not strictly positive against both active control and refit.

**Cost and data** · Derive binary skeletons exclusively from existing training drawings. Use no validation-derived targets, additional annotations or corrupted images. One paired training comparison, cached training-mask skeletonization and a masked probability reduction per update. No additional inference head or inference computation.

[Yannick Kirchhoff et al.](papers.md#classifier-2404-03010v2) · [Chuni Liu et al.](papers.md#classifier-2404-18539v2) · [Junho Moon et al.](papers.md#classifier-2610-22210v1) · [Karol Szustakowski et al.](papers.md#classifier-2509-03154v1)

<a id="examples"></a>

## Supervision and example selection

Retain the incumbent and signed mask decision. Test whether spatial dispersion improves drawn-overlap Dice without sacrificing precision when teacher-estimated negative difficulty is matched. The previous allocation substantially lowered weighted teacher logits, leaving this mechanism unresolved. Error-guided segmentation and pathology mining reports support taking difficulty seriously. None establishes a benefit from dispersion at fixed difficulty.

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

<a id="after-five-local-ranking"></a>

### Does spatial dispersion preserve precision when negative difficulty is held fixed? Reassign existing weights within narrow training-only teacher-logit strata, compare spatial allocation with repeated randomized partitions preserving group sizes, and require verified dispersion, matched difficulty and T40 protection before interpreting recovery.

[Can local ranks recover recall without losing the T40 gain?](../threads/five-local-ranking.md)

**Withheld** · Record the five-fold infeasibility result in the sampling thread, retain the incumbent and signed mask decision, and withhold all 105 proposed fits. Stop under the original design and thresholds.

**Prediction** · At matched difficulty, dispersion will improve equal-region mean overlap Dice against both the incumbent and randomized regrouping while preserving precision and recall, including in protected T40.

**Matched comparison** · Use 20 prespecified random partitions within the same strata, preserving spatial-arm group sizes and applying the same weight assignment rule. Pair initialization, training order and augmentation across arms. Average randomized results within drawing before regional aggregation. Use fixed incumbent thresholds and report original-grid sensitivity separately.

**Measurement** · Within each training fold and image, freeze incumbent teacher logits and bin eligible negative pixels into intervals of width 0.05 logit. Redistribute the existing weights within each interval to minimize spatial concentration using the previous spatial statistic. Preserve each interval's weight multiset, marked supervision and signed mask. Leave singleton bins unchanged. Freeze all other training and inference settings.

**When to reject** · After admission, reject if against either comparator mean overlap Dice gain is ≤0, precision or recall gain is <0, fewer than three of five regions gain Dice, either T40 drawing loses Dice, or any leave-one-region-out mean Dice gain is ≤0. Reject grid robustness if original-grid mean Dice gain is ≤0 against either comparator.

**Cost and data** · The strongest contrary evidence is local. Ordered regrouping beat dispersion on all three overlap measures. Both T40 drawings lost Dice despite shorter regional omissions, and recall matching left a 0.00912 precision deficit against the incumbent. T28 alone drove much of the apparent omission benefit. Published mining successes also challenge any assumption that difficult negatives inherently damage performance. Their anatomy, labels, endpoints and bundled interventions preclude effect-size transfer. Teacher logits proxy difficulty imperfectly. Undrawn structures can be genuine positives, so measured precision cannot establish biological false-positive rates. Nine reused drawings support exploratory paired comparisons only.

[Lorenz Berger et al.](papers.md#examples-1709-02764v4) · [Maxime W. Lafarge et al.](papers.md#examples-2301-01079v1) · [Lee, Jonghyun et al.](papers.md#examples-38116763)

<a id="method-example-selection-repeat"></a>

### Development proposal · example-selection-repeat

[Second draw · Learning from difficult unmarked tissue](../threads/example-selection-repeat.md)

**Deferred** · The screened prior requires a blinded, independent audit of unmarked training locations with positive, negative and unresolved judgments. No such adjudications are available.

**Prediction** · On each draw, PU correction improves equal-region recall, faint reach and route preference over hard weighting while retaining higher Dice than W+E. The joint benefit survives class matching. Examine region 2 route preference and field 8 Dice separately for persistent failures.

**Matched comparison** · Retain hard weighting and uniform W+E. Add conventional weighted binary loss matched to aggregate class contributions at each prior, without PU subtraction or clipping. Use identical splits, draws, initialization and optimization budgets.

**Measurement** · Test nonnegative PU risk in the frozen segmentation classifier. Estimate positive loss from painted pixels and subtract the prior-scaled positive contribution from negative loss estimated over the full training pixel population, clipping the corrected negative risk at zero. Account for pixel sampling probabilities. Prespecify an audit-supported prior range and evaluate its endpoints and central estimate separately. Freeze representation, coordinates, fitting budget, threshold and evaluation procedure.

**When to reject** · Reject if either draw fails any predicted improvement against hard weighting, fails to exceed W+E Dice, or fails to improve recall, faint reach and route preference while preserving Dice against the class-matched control. Treat gains confined to unsupported priors or substantial evidence of selective positive labeling that invalidates the estimator as insufficient evidence.

**Cost and data** · Keep existing painted positives. Blindly audit sampled unmarked training locations across regions and visibility levels, recording membrane, background and unresolved cases. Use sampling-adjusted estimates and uncertainty bounds for the prior. Keep evaluation labels untouched. Without independent adjudication, interpret apparent recovery as proxy evidence. Requires a bounded expert training-label audit and additional classifier fits across priors and matched controls. Reuse frozen features and existing pixel draws.

[Laurent Lejeune et al.](papers.md#examples-2107-08394v1) · [Junwen Wang et al.](papers.md#examples-2411-09553v4) · [Yi, Le et al.](papers.md#examples-40779832)

<a id="prompting"></a>

## Few-shot segmentation and automatic prompts

Close the negative-protection intervention. Its 64.6 nm mean omission improvement accompanied a 0.0020 Dice loss and depended on one group. No source negative occupied rejected annotated foreground. Coarse recall of 0.1032 motivates testing recognition before pruning. Multiscale EM representation learning and aligned intermediate features provide a plausible intervention (2308.09917v3, 32863491). Resolution-sensitive membrane transfer supplies indirect motivation (2305.02569v1).

<a id="method-cofi-lung"></a>

### Prompting · recognition

[Can protecting rejected foreground shorten missed stretches?](../threads/cofi-lung.md)

**Future protocol** · Clean TEM and partial binary drawings support an exploratory paired training test if enough independent support groups exist. Restrict scoring to the established annotation protocol, exclude unknown pixels from supervised negatives, and retain physical calibration for omission lengths. Verify group identities, calibration, support availability and valid scoring regions before registration. Defer confirmatory promotion pending independent unseen groups and adjudicated evaluation regions. Defer thickness-specific and cross-domain causal claims because the required measurements and source-domain evidence are absent.

**Prediction** · Multiscale fusion increases coarse recall on drawn membrane sites and shortens final mean longest annotated omissions without reducing Dice. Improvement should persist under unpruned decoding and across support draws.

**Matched comparison** · Use the identical three-branch head supplied with the deepest encoder map in every branch. Match branch input widths through fixed channel selection or padding in both arms. Hold encoder, trainable parameter count, support images, crops, augmentation, loss, updates, threshold, evaluation fields and random seeds fixed. Apply identical original pruning, prompting and frozen decoding to both arms. Also decode both arms unpruned using the same prompting rules. Keep archive and prior tanh predictions as fixed references.

**Measurement** · Train the coarse recognizer with a feature-fusion head that bilinearly aligns shallow, intermediate and deep encoder maps to the prediction grid, projects each to equal width and concatenates them before classification. Prespecify repeated group-disjoint support draws and paired initialization seeds. Change only the feature inputs to the head.

**When to reject** · Reject advancement unless paired group-level 95% confidence intervals favor higher coarse recall and shorter final omissions, with a Dice difference lower bound of at least zero, in both decoding paths. Average repeated draws within groups before inference. Reject the stability claim if fewer than half the draws improve both recall and continuity. Recall gains without continuity gains refute the proposed downstream benefit. Retain the archive if the candidate fails either archive safeguard on Dice or omissions.

**Cost and data** · The abstracts establish neither a lung benefit nor scale mismatch as the cause of failure. One previous support draw cannot distinguish unstable sampling from systematic recognition failure. Partial drawings cannot establish whole-field precision or true membrane thickness.

[Yinda Chen et al.](papers.md#prompting-2308-09917v3) · [Dietlmeier, Julia et al.](papers.md#prompting-32863491) · [Yuxiang An et al.](papers.md#prompting-2305-02569v1)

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

Hypothesis: changing surrounding membrane representation alone can suppress recognition of an unchanged drawn membrane through a field-wide percentile cutoff. Joint score mass determines threshold-dependent confusion counts (2611.14279v1). Systematic drawing preferences can distort apparent class proportions (2111.13410v3). Neither abstract establishes this mechanism in lung TEM.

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

<a id="after-five-verified-centering"></a>

### Does detector displacement persist conditional on tissue class? In independent regions, obtain blinded exhaustive annotations and repeat acquisitions of identical tissue under randomized imaging conditions. Compare frozen baseline, median subtraction and midrank at training-only cutoffs. Test whether foreground and background distributions shift together within paired acquisitions while independently varying tissue prevalence across fields. Require improved held-region Dice without recall or omission deterioration.

[Does median centering transfer with verified training projections?](../threads/five-verified-centering.md)

**Future protocol** · Require recoverable frozen scores, original cutoff conventions, registered drawings and sufficient disjoint tiles for both exchanges in each region. Defer if these are unavailable. Establishing true prevalence effects or selecting a replacement cutoff requires independent fields with blinded exhaustive labels and measured acquisition conditions. No retuning or anatomical accuracy claim follows from this diagnostic.

**Prediction** · Greater surrounding traced density raises the effective raw cutoff and reduces target skeleton recall, with longer contiguous omissions. This tests dependence on context composition independently of changes in target evidence.

**Matched comparison** · Apply the frozen absolute cutoff to both pools. Target decisions must be identical. Include equal-density tile exchanges matched for area and tile count. Freeze target selection, pairing, tie handling and the existing recognition tolerance before inspecting scores. Average paired effects within regions, then weight regions equally.

**Measurement** · Freeze clean-image detector maps before intervention. Within each field, reserve a fixed drawn target and divide the disjoint remainder into equal-area tiles. Using drawings alone, pair tiles with high versus low traced membrane length per area. Construct two equal-size score pools containing the identical target and common remainder, exchanging only the paired context tiles. Recompute the previously frozen midrank cutoff on each pool and score only the unchanged target. Never rerun inference on mosaics.

**When to reject** · Reject the directional hypothesis if, on either grid, the region-mean high-minus-low raw cutoff is nonpositive, target recall is nonnegative, or longest omission is nonpositive, or if the recall loss does not exceed the mean absolute recall change under matched equal-density exchanges. Any absolute-cutoff target change invalidates the experiment.

**Cost and data** · The strongest counterevidence is that midrank beat centering on both grids and substantially recovered the deficient field. Equal-area recovery was identical across transformations, leaving weak local ranking plausible. The earlier aggregate gain reversed after removing one region. Joint prediction also lacked clear superiority over direct utility in the reported reference comparison. Outside tasks supply no transferable effect size. Existing drawings support a controlled sensitivity experiment only. Undrawn pixels have unknown class, and the two grids share acquisitions.

[Shaokai Wu et al.](papers.md#robustness-2611-14279v1) · [Zehui Liao et al.](papers.md#robustness-2111-13410v3)

<a id="morphology"></a>

## Continuity and measurement

Test whether a coherent neighbouring dark band captures the apparent edge estimator more often than an equally dark but spatially incoherent distractor. Biological TEM reconstruction uses continuity cues alongside human proofreading and encounters ambiguous locations (18834903). This motivates a controlled susceptibility test. Neither abstract establishes the proposed effect.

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

<a id="after-native-flank-boundaries"></a>

### Does slope-based selection preferentially recover the intended structure when adjacent dark tissue competes for the same boundaries? Prospectively sample independent fields with blinded anatomical tracing from serial sections. Freeze recognition, flank distances, search bounds and readout. Compare all four estimators on reserved profiles and independently assess whether predicted pairs bracket the traced structure or a neighbour. Prespecify field coverage, retain abstentions and require common comparisons in every field. A selective gain in target localization under background asymmetry would support the mechanism. Gains confined to neighbouring structures would favor the alternative.

[Can two flanks predict the native edges between them?](../threads/native-flank-boundaries.md)

**Withheld** · Requires admissible acquired evidence.

**Prediction** · Coherent distractors will cause more complete switches from the baseline pair to the imposed pair than incoherent distractors.

**Matched comparison** · Use identical distractor cross-sections and the same multiset of lateral offsets in both versions. Order offsets smoothly for the coherent version and randomly permute them for the incoherent version, fixing the evaluation-centre offset. Match intensity, width and modified pixel count. Include an unchanged image. Count a switch only when both endpoints fall within one native pixel of their imposed counterparts and outside the baseline tolerances. Retain abstentions as nonswitches and report them separately. Average paired switch-rate differences equally across fields.

**Measurement** · Excluded by the acquisition rule · The investigation requires fabricated competing bands and imposed offsets that alter acquired pixels. Matching and permuting those distractors does not remove their fabricated origin. The unchanged images and baseline measurements are permissible, but the synthetic competition violates the stated input restrictions. Independent anatomical references and new fields are needed only for later claims and are excluded.

**When to reject** · Reject the directional prediction on the tested images if the field-weighted coherent minus incoherent switch rate is zero or negative. Declare the test inconclusive if any prespecified field lacks eligible pairs, the unchanged control fails to reproduce baseline endpoints, or differential abstention alone can account for the positive difference.

**Cost and data** · The strongest local counterevidence is that better intensity prediction coincided with worse transition support, and the reverse also occurred. Only 18 of 52 windows supported the previous common comparison. Continuity may genuinely recover obscured structure. Beam orientation changes fine-structure visibility, and serial sectioning can lose material (13242595), so even serial continuity is an imperfect anatomical reference. Neural reconstruction results supply neither lung-specific accuracy nor transferable effect sizes. Existing drawings cannot establish neighbour identity or label undrawn tissue as negative.

[Mishchenko, Yuriy](papers.md#morphology-18834903) · [WILLIAMS, R C et al.](papers.md#morphology-13242595)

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

<a id="method-five-course-weighting"></a>

### Training proposal · overlap-course

[Match training precision · overlap-course](../threads/match-five-course-weighting.md) · [Five regions · Recover long missed stretches](../threads/five-course-weighting.md)

**Trigger absent** · Defer · None. Defer the screened hard-alternative route-ranking loss. Persistent route failures justify the concern, but the completed comparison supplies no evidence that hard alternative selection addresses their cause or preserves faint reach. The screened connectivity precedents remain indirect.

**Prediction** · Hard alternatives should improve equal-area P in the three recurrent regions, preserve faint reach and shorten omissions without sacrificing mean Dice.

**Matched comparison** · Train the same model with identical initialization, batches, endpoints, candidate counts, loss weight, margin and update budget, replacing hardest alternative selection with uniform sampling among eligible alternatives. Retain the logistic refit reference.

**Measurement** · Add one differentiable route-ranking loss to the existing aligned model. Sample endpoint pairs along training drawing skeletons. Within a bounded corridor compare the drawn path with the highest-scoring length-matched alternative crossing confirmed background. Penalize failure of the drawn path's soft-minimum foreground logit to exceed the alternative's by a fixed margin using softplus. Skip ambiguous crossings. This adapts connectivity and repulsion principles without changing inference.

**When to reject** · Reject if mean P gain across T01, T32 and T40 is nonpositive against the active control, faint reach declines on average, or five-region mean Dice gain is nonpositive against either active control or refit.

**Cost and data** · Clean images and existing training drawings only. Derive skeletons and eligible background from training masks. Exclude unlabeled pixels and validation drawings from mining. Additional training-time skeleton extraction, bounded candidate search and path scoring. No new annotations, inference parameters or postprocessing. Fix search budget and loss settings before evaluation.

[Jan Funke et al.](papers.md#morphology-1709-02974v4) · [Karol Szustakowski et al.](papers.md#morphology-2509-03154v1) · [Anna Grim et al.](papers.md#morphology-2501-01022v3) · [Kisuk Lee et al.](papers.md#morphology-1909-09872v2)
