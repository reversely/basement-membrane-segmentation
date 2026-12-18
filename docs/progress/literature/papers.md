# Reviewed papers by area

101 Valency searches returned 777 records and 523 distinct source IDs. The workers retained 168 distinct IDs for 191 readings across areas. These counts use source IDs, so two versions of a study need separate screening.

Dates refer to the first availability reported by Valency. Month and year precision are preserved. These readings cover the abstracts. Follow the linked titles for the primary sources.

[Experiment proposals](agenda.md) · [Screening protocol](README.md) · [Research map](../research-map.md)

## Encoder and learned features

Does reading a middle transformer block help the same classifier follow membrane bends better than reading late or final tokens?

The strongest counterevidence is the previous simultaneous improvement in fixed-area retrieval and deterioration in matched coverage. Against middle ensembles, held recall fell 0.05593/0.04231 and mean omission grew 134.06/110.18 nm, reaching 405.82/155.87 nm in the vulnerable region. Genuine disagreement about segment presence could survive normalization. Shared schedules reproduced recognition gains, weakening a schedule-diversity explanation. Recursive EM networks, MRI regularization and deliberately high-recall ensembles establish neither scale imbalance nor transferable effect sizes here. Incomplete drawings cannot establish true background, anatomical continuity or calibrated probabilities.

[Review](representation/README.md) · [Queries](representation/queries.json) · [All screening decisions](representation/screening.json)

<a id="representation-18215965"></a>

### Chakraborty, A et al. · 1996 · journal issue

[Deformable boundary finding in medical images by integrating gradient and region information.](https://pubmed.ncbi.nlm.nih.gov/18215965/)

Screened for the residual follow-up. Combined region and gradient evidence challenges the sufficiency of local gradients alone.

**Transfer limit** · The strongest counterevidence is that integrated region and gradient methods reportedly outperform conventional gradient-only boundary finding. Higher-order curvature dependencies could also produce apparent preference despite endpoint matching. A single contributing field sustained the sparsest original-grid region, and both grids reuse acquisitions. Drawing conventions may favor conspicuous edges. Medical segmentation, ophthalmic skeletons, natural photographs and brain-map nulls provide methodological motivation only. No external effect size transfers. Marked-site recovery cannot establish anatomical correctness or performance on genuinely unmarked boundaries.

[pubmed 18215965](../cycles/route-dependence/dependence/followup/search-1.json) · [Does independent native edge evidence predict which geometry-matched, equal-area route recovers more marked sites? Seek separate admission for a blinded paired experiment with frozen edge measurements, exchangeable orientation blocks and region-level inference. Compare intact images with spatially shifted edge maps preserving local texture, using identical route pairs and common denominators. Require a reproducible preference advantage over the shifted control before considering segmentation changes.](agenda.md#after-curved-route-dependence)

<a id="representation-9624429"></a>

### Hess, R F et al. · 1998-03 · journal issue

[The role of "contrast enhancement" in the detection and appearance of visual contours.](https://pubmed.ncbi.nlm.nih.gov/9624429/)

Screened for the curved follow-up. Contrast variability and perceived-contrast controls challenge a simple contrast-enhancement account of grouping.

**Transfer limit** · The strongest local counterevidence is zero longest-omission improvement over intensity in every region on both grids, alongside recall failures and abstentions. Most bounded spans lacked differential coverage. Contrast alone may explain apparent alignment. Human detection survives contrast variability (9624429), yet relative contrast can generate compelling illusory contours (30876910). Neither perceptual result identifies native membrane evidence. Fluorescence junctions and natural-image completion supply mechanisms only. No external effect size transfers. Nine reused fields cannot establish generalization or anatomical correctness.

[pubmed 9624429](../cycles/route-opportunity/opportunity/followup/search-2.json) · [Does orientation improve held-out route preference beyond transverse contrast? After separate approval, freeze the matched library and compare contrast alone, contrast plus native orientation and contrast plus shuffled orientation under identical training, regional holdouts, budgets and abstention rules. Measure paired differences in P on common informative contests, retain ties and exclusions, and evaluate image error and longest omission at matched recall. Require independent native-image edge assessment and blinded anatomical adjudication of proposed connections. Leave unavailable common comparisons unresolved.](agenda.md#after-curved-route-opportunity)

<a id="representation-19169423"></a>

### Tasdizen, Tolga et al. · 2005 · journal issue

[ENHANCEMENT OF CELL BOUNDARIES IN TRANSMISSION ELECTRON MICROSCOPY IMAGES.](https://pubmed.ncbi.nlm.nih.gov/19169423/)

Screened for the gate follow-up. Directly motivates membrane continuity enhancement in textured TEM. Reports no comparative outcome.

**Transfer limit** · The strongest counterevidence is that shuffled gating consistently beat contrast gating, uniform fusion nearly tied it, and adjacent-depth fusion won Dice while losing profile fidelity. T44 consistently favored adjacent depth on Dice and T46 reversed. Increased recall also accompanied worse profile error against the middle block. Geometry could reinforce coherent unrelated texture or bridge genuine gaps. Neural EM results cannot establish lung-specific scales, acceptable displacement or effect sizes. Incomplete drawings cannot distinguish unmarked anatomy from false positives.

[pubmed 19169423](../cycles/model-investigations/refinements/encoder-depth-repeat/followup/search-1.json) · [After two draws · Would membrane orientation and continuity cues improve profile fidelity at comparable recall? The next experiment should compare geometry-guided weighting with contrast, uniform and shuffled controls, retain adjacent-depth fusion, and measure profile error and field-level reversals alongside Dice. Independent adjudication of additional predictions would distinguish misplaced boundaries from incomplete annotation and determine whether to prioritize spatial selection or annotation coverage.](agenda.md#method-fusion-encoder-depth) · [Also reviewed in classifier](#classifier-19169423)

<a id="representation-15794160"></a>

### Wang, S et al. · 2005-04 · journal issue

[Salient closed boundary extraction with ratio contour.](https://pubmed.ncbi.nlm.nih.gov/15794160/)

Screened for the residual follow-up. Gap length and curvature identify geometric confounders requiring explicit matching.

**Transfer limit** · The strongest counterevidence is that integrated region and gradient methods reportedly outperform conventional gradient-only boundary finding. Higher-order curvature dependencies could also produce apparent preference despite endpoint matching. A single contributing field sustained the sparsest original-grid region, and both grids reuse acquisitions. Drawing conventions may favor conspicuous edges. Medical segmentation, ophthalmic skeletons, natural photographs and brain-map nulls provide methodological motivation only. No external effect size transfers. Marked-site recovery cannot establish anatomical correctness or performance on genuinely unmarked boundaries.

[pubmed 15794160](../cycles/route-dependence/dependence/followup/search-1.json) · [Does independent native edge evidence predict which geometry-matched, equal-area route recovers more marked sites? Seek separate admission for a blinded paired experiment with frozen edge measurements, exchangeable orientation blocks and region-level inference. Compare intact images with spatially shifted edge maps preserving local texture, using identical route pairs and common denominators. Require a reproducible preference advantage over the shifted control before considering segmentation changes.](agenda.md#after-curved-route-dependence)

<a id="representation-17116405"></a>

### Sandberg, Kristian et al. · 2006-10-11 · electronic publication

[Segmentation of thin structures in electron micrographs using orientation fields.](https://pubmed.ncbi.nlm.nih.gov/17116405/)

Screened for the directional follow-up. Local orientation correlations provide a specific mechanism for following thin structures through variable contrast in 2D EM.

**Transfer limit** · The abstracts establish no isolated directional advantage in lung TEM. Closed organelles, neuronal tissue and 3D tomograms differ in geometry, imaging and evaluation. No external effect size transfers. Nine reused incomplete drawings across five regions support an exploratory marked-pixel comparison only. Unmarked pixels cannot establish false bridges or anatomical absence.

[pubmed 17116405](../cycles/late-correction/interruptions/followup/search-1.json) · [Does alignment retain an advantage on independent acquisitions after controlling for spatially correlated background? Preregister four reviews per field and compare aligned, nonwrapping displaced and original final rankings on identical valid support. Match background texture and stain intensity, include artifact-rich negative controls, and obtain blinded native-edge annotations separately from recognition drawings. Require replication across regions and report paired gains and losses. Reserve anatomical continuity claims for independent serial-section verification.](agenda.md#after-visible-flank-profiles) · [Can curvature-adaptive paths recover marked internal gaps beyond contrast alone without increasing false bridges? Compare curvature-constrained paths with equal-budget contrast-only paths, straight directional chords and frozen late averaging on independent acquisitions. Freeze calibration and proposal budgets before evaluation. Measure proposal coverage, longest omission, matched held recall and independently adjudicated false bridges on both grids. Assess native transverse intensity profiles separately from blinded anatomical tracing, retaining abstentions and terminal and whole-chain misses.](agenda.md#after-five-directional-gaps) · [Does independent native intensity-gradient evidence distinguish genuine membrane interruptions from contextual response expansion? On independent fields, compare a gradient-conditioned readout with an equal-capacity pointwise control and spatially shuffled gradients at training-matched recall. Prespecify held-region Dice, longest omission and blinded anatomical adjudication of changed segments.](agenda.md#after-five-spatial-head) · [Also reviewed in classifier](#classifier-17116405)

<a id="representation-18262216"></a>

### Fulvio, Jacqueline M et al. · 2008-02-08 · electronic publication

[Precision and consistency of contour interpolation.](https://pubmed.ncbi.nlm.nih.gov/18262216/)

Screened for the unequal follow-up. Offset and turning angle differentially affect interpolation precision and consistency, motivating geometry matching.

**Transfer limit** · The 255 original and 320 overlap unequal contests are dependent observations. Distinct endpoint totals cannot establish independent pair counts. Shared endpoints, nearby drawing fragments, overlapping pixels and repeated grids can link otherwise different contests. Two single-field regions cannot demonstrate within-region replication. Human perception, natural images and light microscopy provide design rationale only. No outside effect size transfers. Incomplete drawings support conditional agreement testing only. Unmarked routes are not verified negatives.

[pubmed 18262216](../cycles/route-denominators/denominators/followup/search-2.json) · [Does native orientation improve blinded route preference over both intensity contrast and stratified shuffled orientations on identical supported contests? In a separately approved evaluation, exclude each held region from all training and geometry-producing heads, match pixel budgets, weight endpoint pairs equally and report field-level effects on both grids. Require independent anatomical validation before biological interpretation.](agenda.md#after-curved-route-denominators)

<a id="representation-18834903"></a>

### Mishchenko, Yuriy · 2008-09-12 · electronic publication

[Automation of 3D reconstruction of neural tissue from large volume of conventional serial section transmission electron micrographs.](https://pubmed.ncbi.nlm.nih.gov/18834903/)

Screened for the aligned follow-up. Direct precedent for anisotropic completion of interrupted boundaries in conventional serial-section TEM.

**Transfer limit** · These abstract-level reports establish methodological plausibility only. Neural TEM, tomograms and directional artifact restoration do not establish lung performance or transferable effect sizes. Previously exposed drawings permit retrospective recognition testing only. Missing marks cannot establish biological absence, and clean images cannot independently identify acquisition artifacts or anatomical continuity.

[pubmed 18834903](../cycles/flank-profiles/alignment/followup/search-1.json) · [Does alignment retain an advantage on independent acquisitions after controlling for spatially correlated background? Preregister four reviews per field and compare aligned, nonwrapping displaced and original final rankings on identical valid support. Match background texture and stain intensity, include artifact-rich negative controls, and obtain blinded native-edge annotations separately from recognition drawings. Require replication across regions and report paired gains and losses. Reserve anatomical continuity claims for independent serial-section verification.](agenda.md#after-visible-flank-profiles) · [Also reviewed in morphology](#morphology-18834903)

<a id="representation-19757914"></a>

### Fulvio, Jacqueline M et al. · 2009-04-03 · electronic publication

[An experimental criterion for consistency in interpolation of partly occluded contours.](https://pubmed.ncbi.nlm.nih.gov/19757914/)

Screened for the unequal follow-up. Interpolation consistency covaries with geometric compatibility, offering an alternative explanation for apparent directional success.

**Transfer limit** · The 255 original and 320 overlap unequal contests are dependent observations. Distinct endpoint totals cannot establish independent pair counts. Shared endpoints, nearby drawing fragments, overlapping pixels and repeated grids can link otherwise different contests. Two single-field regions cannot demonstrate within-region replication. Human perception, natural images and light microscopy provide design rationale only. No outside effect size transfers. Incomplete drawings support conditional agreement testing only. Unmarked routes are not verified negatives.

[pubmed 19757914](../cycles/route-denominators/denominators/followup/search-2.json) · [Does native orientation improve blinded route preference over both intensity contrast and stratified shuffled orientations on identical supported contests? In a separately approved evaluation, exclude each held region from all training and geometry-producing heads, match pixel budgets, weight endpoint pairs equally and report field-level effects on both grids. Require independent anatomical validation before biological interpretation.](agenda.md#after-curved-route-denominators)

<a id="representation-21062676"></a>

### Somkantha, Krit et al. · 2010-11-09 · electronic publication

[Boundary detection in medical images using edge following algorithm based on intensity gradient and texture gradient features.](https://pubmed.ncbi.nlm.nih.gov/21062676/)

Screened for the residual follow-up. Medical boundary following supports evaluating image-derived gradient evidence, although texture contributes jointly.

**Transfer limit** · The strongest counterevidence is that integrated region and gradient methods reportedly outperform conventional gradient-only boundary finding. Higher-order curvature dependencies could also produce apparent preference despite endpoint matching. A single contributing field sustained the sparsest original-grid region, and both grids reuse acquisitions. Drawing conventions may favor conspicuous edges. Medical segmentation, ophthalmic skeletons, natural photographs and brain-map nulls provide methodological motivation only. No external effect size transfers. Marked-site recovery cannot establish anatomical correctness or performance on genuinely unmarked boundaries.

[pubmed 21062676](../cycles/route-dependence/dependence/followup/search-1.json) · [Does independent native edge evidence predict which geometry-matched, equal-area route recovers more marked sites? Seek separate admission for a blinded paired experiment with frozen edge measurements, exchangeable orientation blocks and region-level inference. Compare intact images with spatially shifted edge maps preserving local texture, using identical route pairs and common denominators. Require a reproducible preference advantage over the shifted control before considering segmentation changes.](agenda.md#after-curved-route-dependence)

<a id="representation-22003676"></a>

### Seyedhosseini, Mojtaba et al. · 2011 · journal issue

[Detection of neuron membranes in electron microscopy images using multi-scale context and radon-like features.](https://pubmed.ncbi.nlm.nih.gov/22003676/)

Screened for the gate follow-up. Radon-like features and multiscale context provide a concrete precedent for directional membrane detection.

**Transfer limit** · The strongest counterevidence is that shuffled gating consistently beat contrast gating, uniform fusion nearly tied it, and adjacent-depth fusion won Dice while losing profile fidelity. T44 consistently favored adjacent depth on Dice and T46 reversed. Increased recall also accompanied worse profile error against the middle block. Geometry could reinforce coherent unrelated texture or bridge genuine gaps. Neural EM results cannot establish lung-specific scales, acceptable displacement or effect sizes. Incomplete drawings cannot distinguish unmarked anatomy from false positives.

[pubmed 22003676](../cycles/model-investigations/refinements/encoder-depth-repeat/followup/search-1.json) · [After two draws · Would membrane orientation and continuity cues improve profile fidelity at comparable recall? The next experiment should compare geometry-guided weighting with contrast, uniform and shuffled controls, retain adjacent-depth fusion, and measure profile error and field-level reversals alongside Dice. Independent adjudication of additional predictions would distinguish misplaced boundaries from incomplete annotation and determine whether to prioritize spatial selection or annotation coverage.](agenda.md#method-fusion-encoder-depth) · [Does independent native intensity-gradient evidence distinguish genuine membrane interruptions from contextual response expansion? On independent fields, compare a gradient-conditioned readout with an equal-capacity pointwise control and spatially shuffled gradients at training-matched recall. Prespecify held-region Dice, longest omission and blinded anatomical adjudication of changed segments.](agenda.md#after-five-spatial-head) · [Also reviewed in context](#context-22003676)

<a id="representation-21421432"></a>

### Loss, Leandro A et al. · 2011-03-17 · electronic publication

[Iterative tensor voting for perceptual grouping of ill-defined curvilinear structures.](https://pubmed.ncbi.nlm.nih.gov/21421432/)

Screened for the curved follow-up. Microscopy evidence that concentrating directional votes can improve grouping of fragmented, heterogeneous junctions.

**Transfer limit** · The strongest local counterevidence is zero longest-omission improvement over intensity in every region on both grids, alongside recall failures and abstentions. Most bounded spans lacked differential coverage. Contrast alone may explain apparent alignment. Human detection survives contrast variability (9624429), yet relative contrast can generate compelling illusory contours (30876910). Neither perceptual result identifies native membrane evidence. Fluorescence junctions and natural-image completion supply mechanisms only. No external effect size transfers. Nine reused fields cannot establish generalization or anatomical correctness.

[pubmed 21421432](../cycles/route-opportunity/opportunity/followup/search-1.json) · [Does orientation improve held-out route preference beyond transverse contrast? After separate approval, freeze the matched library and compare contrast alone, contrast plus native orientation and contrast plus shuffled orientation under identical training, regional holdouts, budgets and abstention rules. Measure paired differences in P on common informative contests, retain ties and exclusions, and evaluate image error and longest omission at matched recall. Require independent native-image edge assessment and blinded anatomical adjudication of proposed connections. Leave unavailable common comparisons unresolved.](agenda.md#after-curved-route-opportunity)

<a id="representation-21616152"></a>

### Martinez-Sanchez, Antonio et al. · 2011-05-17 · electronic publication

[A differential structure approach to membrane segmentation in electron tomography.](https://pubmed.ncbi.nlm.nih.gov/21616152/)

Screened for the aligned follow-up. Local differential structure and membrane profile modeling motivate separate estimation of position and intensity.

**Transfer limit** · The included abstracts concern predominantly three-dimensional EM or tomography. Their acquisition geometry, profile assumptions and validation targets differ from two-dimensional lung TEM. No reported effect size transfers. Existing clean images support controlled perturbations with known reference intensities and displacements. Incomplete drawings support sampling annotated stretches only. They cannot establish whole-field specificity, independent anatomical accuracy or performance at unmarked boundaries.

[pubmed 21616152](../cycles/profile-localization/followup/search-1.json) · [Does independent native intensity-gradient evidence distinguish genuine membrane interruptions from contextual response expansion? On independent fields, compare a gradient-conditioned readout with an equal-capacity pointwise control and spatially shuffled gradients at training-matched recall. Prespecify held-region Dice, longest omission and blinded anatomical adjudication of changed segments.](agenda.md#after-five-spatial-head)

<a id="representation-23085430"></a>

### Martinez-Sanchez, Antonio et al. · 2012-10-17 · electronic publication

[A ridge-based framework for segmentation of 3D electron microscopy datasets.](https://pubmed.ncbi.nlm.nih.gov/23085430/)

Screened for the aligned follow-up. Asymmetric ridge modeling provides a concrete way to distinguish profile shape from position.

**Transfer limit** · The included abstracts concern predominantly three-dimensional EM or tomography. Their acquisition geometry, profile assumptions and validation targets differ from two-dimensional lung TEM. No reported effect size transfers. Existing clean images support controlled perturbations with known reference intensities and displacements. Incomplete drawings support sampling annotated stretches only. They cannot establish whole-field specificity, independent anatomical accuracy or performance at unmarked boundaries.

[pubmed 23085430](../cycles/profile-localization/followup/search-2.json) · [Can curvature-adaptive paths recover marked internal gaps beyond contrast alone without increasing false bridges? Compare curvature-constrained paths with equal-budget contrast-only paths, straight directional chords and frozen late averaging on independent acquisitions. Freeze calibration and proposal budgets before evaluation. Measure proposal coverage, longest omission, matched held recall and independently adjudicated false bridges on both grids. Assess native transverse intensity profiles separately from blinded anatomical tracing, retaining abstentions and terminal and whole-chain misses.](agenda.md#after-five-directional-gaps) · [Does independent native intensity-gradient evidence distinguish genuine membrane interruptions from contextual response expansion? On independent fields, compare a gradient-conditioned readout with an equal-capacity pointwise control and spatially shuffled gradients at training-matched recall. Prespecify held-region Dice, longest omission and blinded anatomical adjudication of changed segments.](agenda.md#after-five-spatial-head)

<a id="representation-25143802"></a>

### Jones, Cory et al. · 2013 · journal issue

[Neuron Segmentation in Electron Microscopy Images Using Partial Differential Equations.](https://pubmed.ncbi.nlm.nih.gov/25143802/)

Screened for the directional follow-up. Reported neuronal membrane gap closure provides a competing explanation involving growth and thresholding.

**Transfer limit** · The abstracts establish no isolated directional advantage in lung TEM. Closed organelles, neuronal tissue and 3D tomograms differ in geometry, imaging and evaluation. No external effect size transfers. Nine reused incomplete drawings across five regions support an exploratory marked-pixel comparison only. Unmarked pixels cannot establish false bridges or anatomical absence.

[pubmed 25143802](../cycles/late-correction/interruptions/followup/search-1.json) · [Can curvature-adaptive paths recover marked internal gaps beyond contrast alone without increasing false bridges? Compare curvature-constrained paths with equal-budget contrast-only paths, straight directional chords and frozen late averaging on independent acquisitions. Freeze calibration and proposal budgets before evaluation. Measure proposal coverage, longest omission, matched held recall and independently adjudicated false bridges on both grids. Assess native transverse intensity profiles separately from blinded anatomical tracing, retaining abstentions and terminal and whole-chain misses.](agenda.md#after-five-directional-gaps)

<a id="representation-1306-3285v1"></a>

### Matthew Lawlor et al. · 2013-06-14 · preprint posted

[Third-Order Edge Statistics: Contour Continuation, Curvature, and Cortical Connections](https://arxiv.org/abs/1306.3285v1)

Screened for the residual follow-up. Higher-order curvature structure challenges independence assumptions and pairwise geometric matching.

**Transfer limit** · The strongest counterevidence is that integrated region and gradient methods reportedly outperform conventional gradient-only boundary finding. Higher-order curvature dependencies could also produce apparent preference despite endpoint matching. A single contributing field sustained the sparsest original-grid region, and both grids reuse acquisitions. Drawing conventions may favor conspicuous edges. Medical segmentation, ophthalmic skeletons, natural photographs and brain-map nulls provide methodological motivation only. No external effect size transfers. Marked-site recovery cannot establish anatomical correctness or performance on genuinely unmarked boundaries.

[arxiv 1306.3285v1](../cycles/route-dependence/dependence/followup/search-2.json) · [Does independent native edge evidence predict which geometry-matched, equal-area route recovers more marked sites? Seek separate admission for a blinded paired experiment with frozen edge measurements, exchangeable orientation blocks and region-level inference. Compare intact images with spatially shifted edge maps preserving local texture, using identical route pairs and common denominators. Require a reproducible preference advantage over the shifted control before considering segmentation changes.](agenda.md#after-curved-route-dependence)

<a id="representation-24625523"></a>

### Martinez-Sanchez, Antonio et al. · 2014-03-10 · electronic publication

[Robust membrane detection based on tensor voting for electron tomography.](https://pubmed.ncbi.nlm.nih.gov/24625523/)

Screened for the directional follow-up. Anisotropic structural voting explicitly addresses membrane gaps and motivates distributed orientation evidence.

**Transfer limit** · The abstracts establish no isolated directional advantage in lung TEM. Closed organelles, neuronal tissue and 3D tomograms differ in geometry, imaging and evaluation. No external effect size transfers. Nine reused incomplete drawings across five regions support an exploratory marked-pixel comparison only. Unmarked pixels cannot establish false bridges or anatomical absence.

[pubmed 24625523](../cycles/late-correction/interruptions/followup/search-2.json) · [Does alignment retain an advantage on independent acquisitions after controlling for spatially correlated background? Preregister four reviews per field and compare aligned, nonwrapping displaced and original final rankings on identical valid support. Match background texture and stain intensity, include artifact-rich negative controls, and obtain blinded native-edge annotations separately from recognition drawings. Require replication across regions and report paired gains and losses. Reserve anatomical continuity claims for independent serial-section verification.](agenda.md#after-visible-flank-profiles) · [Can curvature-adaptive paths recover marked internal gaps beyond contrast alone without increasing false bridges? Compare curvature-constrained paths with equal-budget contrast-only paths, straight directional chords and frozen late averaging on independent acquisitions. Freeze calibration and proposal budgets before evaluation. Measure proposal coverage, longest omission, matched held recall and independently adjudicated false bridges on both grids. Assess native transverse intensity profiles separately from blinded anatomical tracing, retaining abstentions and terminal and whole-chain misses.](agenda.md#after-five-directional-gaps) · [Does independent native intensity-gradient evidence distinguish genuine membrane interruptions from contextual response expansion? On independent fields, compare a gradient-conditioned readout with an equal-capacity pointwise control and spatially shuffled gradients at training-matched recall. Prespecify held-region Dice, longest omission and blinded anatomical adjudication of changed segments.](agenda.md#after-five-spatial-head)

<a id="representation-25863868"></a>

### Page, Christopher et al. · 2015-03-30 · electronic publication

[Accurate membrane tracing in three-dimensional reconstructions from electron cryotomography data.](https://pubmed.ncbi.nlm.nih.gov/25863868/)

Screened for the aligned follow-up. Provides an alternative boundary-localization principle independent of explicit membrane tracing.

**Transfer limit** · The included abstracts concern predominantly three-dimensional EM or tomography. Their acquisition geometry, profile assumptions and validation targets differ from two-dimensional lung TEM. No reported effect size transfers. Existing clean images support controlled perturbations with known reference intensities and displacements. Incomplete drawings support sampling annotated stretches only. They cannot establish whole-field specificity, independent anatomical accuracy or performance at unmarked boundaries.

[pubmed 25863868](../cycles/profile-localization/followup/search-1.json)

<a id="representation-1506-05849v1"></a>

### Xundong Wu · 2015-06-18 · preprint posted

[An Iterative Convolutional Neural Network Algorithm Improves Electron Microscopy Image Segmentation](https://arxiv.org/abs/1506.05849v1)

Screened for the late follow-up. Removed-center membrane prediction supports testing contextual information in EM probability maps.

**Transfer limit** · The abstracts report different tasks, tissues, masking conditions and endpoints. None supplies a transferable effect size. Nine reused drawn fields permit exploratory paired testing only, with a 25-hit ceiling. Incomplete drawings cannot establish anatomical absence, precise edge correspondence or continuity. The 64 undrawn opportunities have no recognition outcomes.

[arxiv 1506.05849v1](../cycles/context-ranking/selection/followup/search-1.json) · [Does spatial alignment between flanks improve hidden-mark recognition beyond visible mark density? On independently drawn acquisition groups, compare aligned bilateral ranking with a within-field permutation of opposite flanks matched for visible coverage and strength. Freeze candidates, censoring and review budget. Measure paired recognition gains and separately assess native edge localization against blinded edge annotations.](agenda.md#after-censored-tem-ranking) · [Does independent native intensity-gradient evidence distinguish genuine membrane interruptions from contextual response expansion? On independent fields, compare a gradient-conditioned readout with an equal-capacity pointwise control and spatially shuffled gradients at training-matched recall. Prespecify held-region Dice, longest omission and blinded anatomical adjudication of changed segments.](agenda.md#after-five-spatial-head)

<a id="representation-26956730"></a>

### Tasel, Serdar F et al. · 2016-03-05 · electronic publication

[A validated active contour method driven by parabolic arc model for detection and segmentation of mitochondria.](https://pubmed.ncbi.nlm.nih.gov/26956730/)

Screened for the directional follow-up. Parabolic membrane extraction motivates curved candidates, although mitochondrial segmentation bundles several processing stages.

**Transfer limit** · The abstracts establish no isolated directional advantage in lung TEM. Closed organelles, neuronal tissue and 3D tomograms differ in geometry, imaging and evaluation. No external effect size transfers. Nine reused incomplete drawings across five regions support an exploratory marked-pixel comparison only. Unmarked pixels cannot establish false bridges or anatomical absence.

[pubmed 26956730](../cycles/late-correction/interruptions/followup/search-1.json) · [Can curvature-adaptive paths recover marked internal gaps beyond contrast alone without increasing false bridges? Compare curvature-constrained paths with equal-budget contrast-only paths, straight directional chords and frozen late averaging on independent acquisitions. Freeze calibration and proposal budgets before evaluation. Measure proposal coverage, longest omission, matched held recall and independently adjudicated false bridges on both grids. Assess native transverse intensity profiles separately from blinded anatomical tracing, retaining abstentions and terminal and whole-chain misses.](agenda.md#after-five-directional-gaps)

<a id="representation-27168599"></a>

### Ming, Yansheng et al. · 2016-05-06 · electronic publication

[Contour Completion Without Region Segmentation.](https://pubmed.ncbi.nlm.nih.gov/27168599/)

Screened for the curved follow-up. Common edge detector comparison separates grouping improvements from pixelwise precision-recall changes.

**Transfer limit** · The strongest local counterevidence is zero longest-omission improvement over intensity in every region on both grids, alongside recall failures and abstentions. Most bounded spans lacked differential coverage. Contrast alone may explain apparent alignment. Human detection survives contrast variability (9624429), yet relative contrast can generate compelling illusory contours (30876910). Neither perceptual result identifies native membrane evidence. Fluorescence junctions and natural-image completion supply mechanisms only. No external effect size transfers. Nine reused fields cannot establish generalization or anatomical correctness.

[pubmed 27168599](../cycles/route-opportunity/opportunity/followup/search-1.json) · [Does orientation improve held-out route preference beyond transverse contrast? After separate approval, freeze the matched library and compare contrast alone, contrast plus native orientation and contrast plus shuffled orientation under identical training, regional holdouts, budgets and abstention rules. Measure paired differences in P on common informative contests, retain ties and exclusions, and evaluate image error and longest omission at matched recall. Require independent native-image edge assessment and blinded anatomical adjudication of proposed connections. Leave unavailable common comparisons unresolved.](agenda.md#after-curved-route-opportunity)

<a id="representation-27870613"></a>

### Zhao, Rongchang et al. · 2016-11-21 · electronic publication

[Orientation Histogram-Based Center-Surround Interaction: An Integration Approach for Contour Detection.](https://pubmed.ncbi.nlm.nih.gov/27870613/)

Screened for the unequal follow-up. Orientation context offers a plausible mechanism for suppressing competing texture edges.

**Transfer limit** · The 255 original and 320 overlap unequal contests are dependent observations. Distinct endpoint totals cannot establish independent pair counts. Shared endpoints, nearby drawing fragments, overlapping pixels and repeated grids can link otherwise different contests. Two single-field regions cannot demonstrate within-region replication. Human perception, natural images and light microscopy provide design rationale only. No outside effect size transfers. Incomplete drawings support conditional agreement testing only. Unmarked routes are not verified negatives.

[pubmed 27870613](../cycles/route-denominators/denominators/followup/search-1.json) · [Does native orientation improve blinded route preference over both intensity contrast and stratified shuffled orientations on identical supported contests? In a separately approved evaluation, exclude each held region from all training and geometry-producing heads, match pixel budgets, weight endpoint pairs equally and report field-level effects on both grids. Require independent anatomical validation before biological interpretation.](agenda.md#after-curved-route-denominators)

<a id="representation-1612-08036v2"></a>

### Agata Mosinska et al. · 2016-12-23 · preprint posted

[Active Learning and Proofreading for Delineation of Curvilinear Structures](https://arxiv.org/abs/1612.08036v2)

Screened for the split follow-up. Demonstrates that local classification mistakes can disproportionately affect curvilinear topology and motivates targeted gap assessment.

**Transfer limit** · The abstracts establish neither contrast-dependent depth selection nor transfer of fluorescence filament geometry to lung TEM. Clean images cannot establish noise robustness. Incomplete drawings make unmarked continuations ambiguous (2611.06624v1). The nine reused drawings support an exploratory paired test of marked extent only. They cannot establish true connectivity, false-bridge rates across unmarked tissue, or independent efficacy.

[arxiv 1612.08036v2](../cycles/shared-readouts/representation/followup/search-2.json) · [Can local contrast guide depth selection where fixed mixing misses faint continuations? Test a single contrast-dependent gate between frozen depth predictions, calibrated exclusively on training drawings. Compare against constant late averaging on both grids using the existing drawings and signed masks. Require lower regional omission without sacrificing Dice or matched recall, especially in T28. Close this hypothesis if constant averaging matches or exceeds it.](agenda.md#after-five-split-depth)

<a id="representation-28144224"></a>

### Khuu, Sieu K et al. · 2017-01-17 · electronic publication

[The Effect of Local Orientation Change on the Detection of Contours Defined by Constant Curvature: Psychophysics and Image Statistics.](https://pubmed.ncbi.nlm.nih.gov/28144224/)

Screened for the unequal follow-up. Reported orientation benefits reverse with contour shape and depend on separation. The abstract is truncated.

**Transfer limit** · The 255 original and 320 overlap unequal contests are dependent observations. Distinct endpoint totals cannot establish independent pair counts. Shared endpoints, nearby drawing fragments, overlapping pixels and repeated grids can link otherwise different contests. Two single-field regions cannot demonstrate within-region replication. Human perception, natural images and light microscopy provide design rationale only. No outside effect size transfers. Incomplete drawings support conditional agreement testing only. Unmarked routes are not verified negatives.

[pubmed 28144224](../cycles/route-denominators/denominators/followup/search-1.json) · [Does native orientation improve blinded route preference over both intensity contrast and stratified shuffled orientations on identical supported contests? In a separately approved evaluation, exclude each held region from all training and geometry-producing heads, match pixel budgets, weight endpoint pairs equally and report field-level effects on both grids. Require independent anatomical validation before biological interpretation.](agenda.md#after-curved-route-denominators)

<a id="representation-1703-08493v2"></a>

### Wei Shen et al. · 2017-03-24 · preprint posted

[Multi-stage Multi-recursive-input Fully Convolutional Networks for Neuronal Boundary Detection](https://arxiv.org/abs/1703.08493v2)

Screened for the local follow-up. Multiple receptive fields provide a membrane-specific rationale for retaining complementary contextual evidence as the baseline.

**Transfer limit** · Volume retrieval, learned instance embeddings and recursive neuronal boundary networks establish neither the proposed mechanism nor its expected magnitude in lung TEM. Existing clean images and incomplete drawings support an exploratory paired recognition test on marked courses. They cannot establish native edge accuracy, specificity on unlabeled tissue, membrane width or independent generalization.

[arxiv 1703.08493v2](../cycles/training-references/references/followup/search-2.json) · [Does retrieval add native edge evidence beyond complementary depths? On independent acquisition regions, compare frozen depth averaging with and without aligned retrieval and a shifted retrieval control at identical predicted area. Prespecify lower native edge error and shorter omission against both controls, using blinded independent boundary annotations and retaining route preference as a recognition endpoint.](agenda.md#after-five-local-references) · [Can training-only normalization of each head’s logit scale preserve complementary edge information while preventing omission? Compare normalized and raw cross-depth averaging against identically normalized same-depth ensembles on independent tissue, holding supervision, schedules and calibration fixed. Require improved recognition and native edge retrieval without longer omissions or lower matched recall on either grid.](agenda.md#after-five-depth-pairing)

<a id="representation-29026194"></a>

### Baldwin, Alex S et al. · 2017-10-12 · electronic publication

[The equivalent internal orientation and position noise for contour integration.](https://pubmed.ncbi.nlm.nih.gov/29026194/)

Screened for the curved follow-up. Independent orientation and position perturbations motivate testing directional information while holding route positions fixed.

**Transfer limit** · The strongest local counterevidence is zero longest-omission improvement over intensity in every region on both grids, alongside recall failures and abstentions. Most bounded spans lacked differential coverage. Contrast alone may explain apparent alignment. Human detection survives contrast variability (9624429), yet relative contrast can generate compelling illusory contours (30876910). Neither perceptual result identifies native membrane evidence. Fluorescence junctions and natural-image completion supply mechanisms only. No external effect size transfers. Nine reused fields cannot establish generalization or anatomical correctness.

[pubmed 29026194](../cycles/route-opportunity/opportunity/followup/search-2.json) · [Does orientation improve held-out route preference beyond transverse contrast? After separate approval, freeze the matched library and compare contrast alone, contrast plus native orientation and contrast plus shuffled orientation under identical training, regional holdouts, budgets and abstention rules. Measure paired differences in P on common informative contests, retain ties and exclusions, and evaluate image error and longest omission at matched recall. Require independent native-image edge assessment and blinded anatomical adjudication of proposed connections. Leave unavailable common comparisons unresolved.](agenda.md#after-curved-route-opportunity)

<a id="representation-29683430"></a>

### Zhang, Jiong et al. · 2018-05 · journal issue

[Reconnection of Interrupted Curvilinear Structures via Cortically Inspired Completion for Ophthalmologic Images.](https://pubmed.ncbi.nlm.nih.gov/29683430/)

Screened for the residual follow-up. Orientation-aware reconnection motivates directional scoring. The truncated abstract lacks usable quantitative results.

**Transfer limit** · The strongest counterevidence is that integrated region and gradient methods reportedly outperform conventional gradient-only boundary finding. Higher-order curvature dependencies could also produce apparent preference despite endpoint matching. A single contributing field sustained the sparsest original-grid region, and both grids reuse acquisitions. Drawing conventions may favor conspicuous edges. Medical segmentation, ophthalmic skeletons, natural photographs and brain-map nulls provide methodological motivation only. No external effect size transfers. Marked-site recovery cannot establish anatomical correctness or performance on genuinely unmarked boundaries.

[pubmed 29683430](../cycles/route-dependence/dependence/followup/search-1.json) · [Does independent native edge evidence predict which geometry-matched, equal-area route recovers more marked sites? Seek separate admission for a blinded paired experiment with frozen edge measurements, exchangeable orientation blocks and region-level inference. Compare intact images with spatially shifted edge maps preserving local texture, using identical route pairs and common denominators. Require a reproducible preference advantage over the shifted control before considering segmentation changes.](agenda.md#after-curved-route-dependence)

<a id="representation-1810-09734v2"></a>

### Joris Roels et al. · 2018-10-23 · preprint posted

[Domain Adaptive Segmentation in Volume Electron Microscopy Imaging](https://arxiv.org/abs/1810.09734v2)

Screened for the block-6-overlap follow-up. Reports cross-modality EM segmentation improvements through encoder alignment, supporting representation shift as a competing explanation.

**Transfer limit** · Encoder alignment and structural adaptation improved other EM tasks (1810.09734v2, 2305.02569v1), making genuine feature degradation a credible alternative. Neither establishes frozen ranking preservation in lung TEM to serial block-face imaging. Tissue, acquisition direction, resolution, structures and training interventions differ. No external effect size transfers. Incomplete drawings leave unmarked positives unknown, biasing measured precision and average precision. The exposed face cannot provide independent confirmation.

[arxiv 1810.09734v2](../cycles/serial-recognition/recognition/followup/search-1.json) · [On independently marked serial faces, do frozen middle-block continuous scores retain comparable precision–recall area to final-block scores despite near-zero recall at the source cutoff? Preserved ranking would favor miscalibration, while consistently poorer ranking would support loss of discriminative information.](agenda.md#after-serial-frozen-depth)

<a id="representation-30483069"></a>

### Plaza, Stephen M et al. · 2018-11-13 · electronic publication

[Analyzing Image Segmentation for Connectomics.](https://pubmed.ncbi.nlm.nih.gov/30483069/)

Screened for the gate follow-up. Identifies structural failures concealed by aggregate EM segmentation metrics. The abstract is truncated.

**Transfer limit** · The strongest counterevidence is that shuffled gating consistently beat contrast gating, uniform fusion nearly tied it, and adjacent-depth fusion won Dice while losing profile fidelity. T44 consistently favored adjacent depth on Dice and T46 reversed. Increased recall also accompanied worse profile error against the middle block. Geometry could reinforce coherent unrelated texture or bridge genuine gaps. Neural EM results cannot establish lung-specific scales, acceptable displacement or effect sizes. Incomplete drawings cannot distinguish unmarked anatomy from false positives.

[pubmed 30483069](../cycles/model-investigations/refinements/encoder-depth-repeat/followup/search-2.json) · [After two draws · Would membrane orientation and continuity cues improve profile fidelity at comparable recall? The next experiment should compare geometry-guided weighting with contrast, uniform and shuffled controls, retain adjacent-depth fusion, and measure profile error and field-level reversals alongside Dice. Independent adjudication of additional predictions would distinguish misplaced boundaries from incomplete annotation and determine whether to prioritize spatial selection or annotation coverage.](agenda.md#method-fusion-encoder-depth) · [Also reviewed in morphology](#morphology-30483069)

<a id="representation-33859868"></a>

### Liu, Yi et al. · 2019 · journal issue

[Intersection To Overpass: Instance Segmentation On Filamentous Structures With An Orientation-Aware Neural Network And Terminus Pairing Algorithm.](https://pubmed.ncbi.nlm.nih.gov/33859868/)

Screened for the split follow-up. Orientation-specific filament detection and terminus pairing provide a concrete mechanism for testing continuation across gaps.

**Transfer limit** · The abstracts establish neither contrast-dependent depth selection nor transfer of fluorescence filament geometry to lung TEM. Clean images cannot establish noise robustness. Incomplete drawings make unmarked continuations ambiguous (2611.06624v1). The nine reused drawings support an exploratory paired test of marked extent only. They cannot establish true connectivity, false-bridge rates across unmarked tissue, or independent efficacy.

[pubmed 33859868](../cycles/shared-readouts/representation/followup/search-1.json) · [Can local contrast guide depth selection where fixed mixing misses faint continuations? Test a single contrast-dependent gate between frozen depth predictions, calibrated exclusively on training drawings. Compare against constant late averaging on both grids using the existing drawings and signed masks. Require lower regional omission without sacrificing Dice or matched recall, especially in T28. Close this hypothesis if constant averaging matches or exceeds it.](agenda.md#after-five-split-depth)

<a id="representation-30629496"></a>

### Ofir, Nati et al. · 2019-01-10 · electronic publication

[On Detection of Faint Edges in Noisy Images.](https://pubmed.ncbi.nlm.nih.gov/30629496/)

Screened for the unequal follow-up. Curve length and search complexity affect faint-edge detection, motivating fixed candidate sets and multiplicity controls.

**Transfer limit** · The 255 original and 320 overlap unequal contests are dependent observations. Distinct endpoint totals cannot establish independent pair counts. Shared endpoints, nearby drawing fragments, overlapping pixels and repeated grids can link otherwise different contests. Two single-field regions cannot demonstrate within-region replication. Human perception, natural images and light microscopy provide design rationale only. No outside effect size transfers. Incomplete drawings support conditional agreement testing only. Unmarked routes are not verified negatives.

[pubmed 30629496](../cycles/route-denominators/denominators/followup/search-1.json) · [Does native orientation improve blinded route preference over both intensity contrast and stratified shuffled orientations on identical supported contests? In a separately approved evaluation, exclude each held region from all training and geometry-producing heads, match pixel budgets, weight endpoint pairs equally and report field-level effects on both grids. Require independent anatomical validation before biological interpretation.](agenda.md#after-curved-route-denominators)

<a id="representation-1901-08001v1"></a>

### Jonathan Schwartz et al. · 2019-01-23 · preprint posted

[Removing Stripes, Scratches, and Curtaining with Non-Recoverable Compressed Sensing](https://arxiv.org/abs/1901.08001v1)

Screened for the aligned follow-up. Directional micrograph artifacts provide a concrete competing explanation for coherent flank orientations.

**Transfer limit** · These abstract-level reports establish methodological plausibility only. Neural TEM, tomograms and directional artifact restoration do not establish lung performance or transferable effect sizes. Previously exposed drawings permit retrospective recognition testing only. Missing marks cannot establish biological absence, and clean images cannot independently identify acquisition artifacts or anatomical continuity.

[arxiv 1901.08001v1](../cycles/flank-profiles/alignment/followup/search-2.json) · [Does alignment retain an advantage on independent acquisitions after controlling for spatially correlated background? Preregister four reviews per field and compare aligned, nonwrapping displaced and original final rankings on identical valid support. Match background texture and stain intensity, include artifact-rich negative controls, and obtain blinded native-edge annotations separately from recognition drawings. Require replication across regions and report paired gains and losses. Reserve anatomical continuity claims for independent serial-section verification.](agenda.md#after-visible-flank-profiles)

<a id="representation-30876910"></a>

### Anderson, Barton L et al. · 2019-03-25 · electronic publication

[Irrational contour synthesis.](https://pubmed.ncbi.nlm.nih.gov/30876910/)

Screened for the curved follow-up. Relative contrast predicts illusory contour strength and exposes response bias, providing a competing explanation and measurement warning.

**Transfer limit** · The strongest local counterevidence is zero longest-omission improvement over intensity in every region on both grids, alongside recall failures and abstentions. Most bounded spans lacked differential coverage. Contrast alone may explain apparent alignment. Human detection survives contrast variability (9624429), yet relative contrast can generate compelling illusory contours (30876910). Neither perceptual result identifies native membrane evidence. Fluorescence junctions and natural-image completion supply mechanisms only. No external effect size transfers. Nine reused fields cannot establish generalization or anatomical correctness.

[pubmed 30876910](../cycles/route-opportunity/opportunity/followup/search-2.json) · [Does orientation improve held-out route preference beyond transverse contrast? After separate approval, freeze the matched library and compare contrast alone, contrast plus native orientation and contrast plus shuffled orientation under identical training, regional holdouts, budgets and abstention rules. Measure paired differences in P on common informative contests, retain ties and exclusions, and evaluate image error and longest omission at matched recall. Require independent native-image edge assessment and blinded anatomical adjudication of proposed connections. Leave unavailable common comparisons unresolved.](agenda.md#after-curved-route-opportunity)

<a id="representation-31603817"></a>

### Bermudez-Chacon, Roger et al. · 2019-10-09 · electronic publication

[Visual Correspondences for Unsupervised Domain Adaptation on Electron Microscopy Images.](https://pubmed.ncbi.nlm.nih.gov/31603817/)

Screened for the block-6-overlap follow-up. Reports qualitative preservation of useful visual correspondences across acquisitions, supporting the possibility of transferable recognition cues. Abstract is truncated.

**Transfer limit** · Encoder alignment and structural adaptation improved other EM tasks (1810.09734v2, 2305.02569v1), making genuine feature degradation a credible alternative. Neither establishes frozen ranking preservation in lung TEM to serial block-face imaging. Tissue, acquisition direction, resolution, structures and training interventions differ. No external effect size transfers. Incomplete drawings leave unmarked positives unknown, biasing measured precision and average precision. The exposed face cannot provide independent confirmation.

[pubmed 31603817](../cycles/serial-recognition/recognition/followup/search-1.json) · [On independently marked serial faces, do frozen middle-block continuous scores retain comparable precision–recall area to final-block scores despite near-zero recall at the source cutoff? Preserved ranking would favor miscalibration, while consistently poorer ranking would support loss of discriminative information.](agenda.md#after-serial-frozen-depth)

<a id="representation-2002-01036v1"></a>

### Thanuja D. Ambegoda et al. · 2020-02-03 · preprint posted

[Efficient 2D neuron boundary segmentation with local topological constraints](https://arxiv.org/abs/2002.01036v1)

Screened for the late follow-up. Two-dimensional EM gap completion provides a specific continuity hypothesis and an alternative to independent pixel scoring.

**Transfer limit** · The abstracts report different tasks, tissues, masking conditions and endpoints. None supplies a transferable effect size. Nine reused drawn fields permit exploratory paired testing only, with a 25-hit ceiling. Incomplete drawings cannot establish anatomical absence, precise edge correspondence or continuity. The 64 undrawn opportunities have no recognition outcomes.

[arxiv 2002.01036v1](../cycles/context-ranking/selection/followup/search-1.json) · [Does spatial alignment between flanks improve hidden-mark recognition beyond visible mark density? On independently drawn acquisition groups, compare aligned bilateral ranking with a within-field permutation of opposite flanks matched for visible coverage and strength. Freeze candidates, censoring and review budget. Measure paired recognition gains and separately assess native edge localization against blinded edge annotations.](agenda.md#after-censored-tem-ranking) · [Does local contour orientation predict where averaging disrupts continuity? On independent tissue, compare a prespecified orientation-selective fusion rule with averaging, both single orientations and a spatially shuffled orientation gate at identical areas. Stratify missed lengths by independently measured native image-edge direction and strength. Require blinded anatomical tracing to assess boundary accuracy separately.](agenda.md#after-five-axis-budget) · [Also reviewed in morphology](#morphology-2002-01036v1)

<a id="representation-10-1101-2020-02-03-933127v1"></a>

### Khadangi, A. et al. · 2020-02-04 · preprint posted

[EM-net: Deep learning for electron microscopy image segmentation](https://doi.org/10.1101/2020.02.03.933127)

Screened for the overlap-middle follow-up. Low-contrast EM segmentation with limited drawings and classifier ensembles informs representation comparisons. No recall match reported.

**Transfer limit** · Matching training recall tests whether the advantage survives a common training operating point. It cannot fully separate calibration from ranking because validation recall may drift and one operating point cannot establish ranking dominance. Equal-area R, F and P remain invariant under threshold changes alone. These five regions provide no independent validation.

[biorxiv 10.1101/2020.02.03.933127v1](../cycles/model-investigations/continuations/five-encoder-depth/search-1.json)

<a id="representation-32193485"></a>

### Moshkov, Nikita et al. · 2020-03-19 · electronic publication

[Test-time augmentation for deep learning-based cell segmentation on microscopy images.](https://pubmed.ncbi.nlm.nih.gov/32193485/)

Screened for the mean follow-up. Microscopy segmentation supports geometric prediction merging as a credible control.

**Transfer limit** · The strongest counterevidence is the previous original-grid 100% result against transpose. Averaging gained 2.494 recall points while mean omission increased 30.46 nm and maximum missed length increased 201.96 nm. No comparison achieved distributed joint improvement. Directional disagreement may reflect noise or unrelated texture. Neuronal membrane topology and nuclei segmentation do not establish lung anatomy or transferable effect sizes. Abstract claims remain unverified.

[pubmed 32193485](../cycles/axis-budget/allocation/followup/search-1.json) · [Does local contour orientation predict where averaging disrupts continuity? On independent tissue, compare a prespecified orientation-selective fusion rule with averaging, both single orientations and a spatially shuffled orientation gate at identical areas. Stratify missed lengths by independently measured native image-edge direction and strength. Require blinded anatomical tracing to assess boundary accuracy separately.](agenda.md#after-five-axis-budget)

<a id="representation-10-1101-2020-07-15-203836v1"></a>

### Khadangi, A. et al. · 2020-07-15 · preprint posted

[EM-stellar: benchmarking deep learning for electron microscopy image segmentation](https://doi.org/10.1101/2020.07.15.203836)

Screened for the overlap-middle follow-up. Image-dependent performance and inconsistent metric winners support regional, multi-metric comparisons and caution against universal superiority.

**Transfer limit** · Matching training recall tests whether the advantage survives a common training operating point. It cannot fully separate calibration from ranking because validation recall may drift and one operating point cannot establish ranking dominance. Equal-area R, F and P remain invariant under threshold changes alone. These five regions provide no independent validation.

[biorxiv 10.1101/2020.07.15.203836v1](../cycles/model-investigations/continuations/five-encoder-depth/search-1.json)

<a id="representation-10-1101-2020-08-13-249797v2"></a>

### Markello, R. et al. · 2020-08-14 · preprint posted

[Comparing spatial null models for brain maps](https://doi.org/10.1101/2020.08.13.249797)

Screened for the residual follow-up. Spatial-null comparisons motivate autocorrelation diagnostics. Truncation prevents conclusions about preferred implementations.

**Transfer limit** · The strongest counterevidence is that integrated region and gradient methods reportedly outperform conventional gradient-only boundary finding. Higher-order curvature dependencies could also produce apparent preference despite endpoint matching. A single contributing field sustained the sparsest original-grid region, and both grids reuse acquisitions. Drawing conventions may favor conspicuous edges. Medical segmentation, ophthalmic skeletons, natural photographs and brain-map nulls provide methodological motivation only. No external effect size transfers. Marked-site recovery cannot establish anatomical correctness or performance on genuinely unmarked boundaries.

[biorxiv 10.1101/2020.08.13.249797v2](../cycles/route-dependence/dependence/followup/search-2.json) · [Does independent native edge evidence predict which geometry-matched, equal-area route recovers more marked sites? Seek separate admission for a blinded paired experiment with frozen edge measurements, exchangeable orientation blocks and region-level inference. Compare intact images with spatially shifted edge maps preserving local texture, using identical route pairs and common denominators. Require a reproducible preference advantage over the shifted control before considering segmentation changes.](agenda.md#after-curved-route-dependence)

<a id="representation-38978709"></a>

### Ma, Tianyu et al. · 2021-01 · journal issue

[Ensembling Low Precision Models for Binary Biomedical Image Segmentation.](https://pubmed.ncbi.nlm.nih.gov/38978709/)

Screened for the mean follow-up. Provides a testable rationale for ensemble gains through spatially different errors and shared detections.

**Transfer limit** · Channel asymmetry can persist without segmentation gains (2505.14105v3). Neither slice-channel attribution nor separately trained CT/MRI ensembles establishes spatial complementarity in frozen lung TEM views. Distance implementation matters (2509.05670v1), but surface-distance findings do not validate chain omissions. No external effect size transfers. Reused clean images and incomplete drawings support an exploratory ranking test only. Unmarked pixels cannot establish false positives, anatomical accuracy or boundary localization.

[pubmed 38978709](../cycles/axis-exchange/orientation/followup/search-2.json) · [Does orientation averaging improve spatial ranking at matched prediction area? On independent tissue, freeze both heads and compare the mean with each individual view at identical per-field selected pixel counts across a prespecified range. Require reproducible regional gains in marked-pixel recall and shorter chain omissions against both controls. Disappearance of gains would favor operating-point recalibration.](agenda.md#after-five-axis-exchange) · [Can training-only normalization of each head’s logit scale preserve complementary edge information while preventing omission? Compare normalized and raw cross-depth averaging against identically normalized same-depth ensembles on independent tissue, holding supervision, schedules and calibration fixed. Require improved recognition and native edge retrieval without longer omissions or lower matched recall on either grid.](agenda.md#after-five-depth-pairing)

<a id="representation-2101-02877v1"></a>

### Zhimin Yuan et al. · 2021-01-08 · preprint posted

[HIVE-Net: Centerline-Aware HIerarchical View-Ensemble Convolutional Network for Mitochondria Segmentation in EM Images](https://arxiv.org/abs/2101.02877v1)

Screened for the overlap-middle follow-up. Centerline multitask supervision addresses discontinuities and false positives under limited EM labels. Mitochondrial geometry differs.

**Transfer limit** · Matching training recall tests whether the advantage survives a common training operating point. It cannot fully separate calibration from ranking because validation recall may drift and one operating point cannot establish ranking dominance. Equal-area R, F and P remain invariant under threshold changes alone. These five regions provide no independent validation.

[arxiv 2101.02877v1](../cycles/model-investigations/continuations/five-encoder-depth/search-2.json) · [Training proposal · overlap-middle](agenda.md#method-five-encoder-depth)

<a id="representation-2109-12363v1"></a>

### Zhili Li et al. · 2021-09-25 · preprint posted

[Contrastive Learning for Mitochondria Segmentation](https://arxiv.org/abs/2109.12363v1)

Screened for the overlap-middle follow-up. Hard-pixel sampling supports targeted training. Comparable as well as superior outcomes temper expectations for transfer.

**Transfer limit** · Matching training recall tests whether the advantage survives a common training operating point. It cannot fully separate calibration from ranking because validation recall may drift and one operating point cannot establish ranking dominance. Equal-area R, F and P remain invariant under threshold changes alone. These five regions provide no independent validation.

[arxiv 2109.12363v1](../cycles/model-investigations/continuations/five-encoder-depth/search-2.json) · [Training proposal · overlap-middle](agenda.md#method-five-encoder-depth)

<a id="representation-2111-11322v1"></a>

### Morteza Rezanejad et al. · 2021-11-22 · preprint posted

[Contour-guided Image Completion with Perceptual Grouping](https://arxiv.org/abs/2111.11322v1)

Screened for the curved follow-up. Computational completion combines continuity, proximity and closure, motivating separation of competing grouping cues.

**Transfer limit** · The strongest local counterevidence is zero longest-omission improvement over intensity in every region on both grids, alongside recall failures and abstentions. Most bounded spans lacked differential coverage. Contrast alone may explain apparent alignment. Human detection survives contrast variability (9624429), yet relative contrast can generate compelling illusory contours (30876910). Neither perceptual result identifies native membrane evidence. Fluorescence junctions and natural-image completion supply mechanisms only. No external effect size transfers. Nine reused fields cannot establish generalization or anatomical correctness.

[arxiv 2111.11322v1](../cycles/route-opportunity/opportunity/followup/search-1.json) · [Does orientation improve held-out route preference beyond transverse contrast? After separate approval, freeze the matched library and compare contrast alone, contrast plus native orientation and contrast plus shuffled orientation under identical training, regional holdouts, budgets and abstention rules. Measure paired differences in P on common informative contests, retain ties and exclusions, and evaluate image error and longest omission at matched recall. Require independent native-image edge assessment and blinded anatomical adjudication of proposed connections. Leave unavailable common comparisons unresolved.](agenda.md#after-curved-route-opportunity)

<a id="representation-34855126"></a>

### Franco-Barranco, Daniel et al. · 2021-12-02 · electronic publication

[Stable Deep Neural Network Architectures for Mitochondria Segmentation on Electron Microscopy Volumes.](https://pubmed.ncbi.nlm.nih.gov/34855126/)

Screened for the overlap-middle follow-up. Controlled EM architecture comparisons and reproducibility practices inform fair evaluation. Mitochondria results are indirect.

**Transfer limit** · Matching training recall tests whether the advantage survives a common training operating point. It cannot fully separate calibration from ranking because validation recall may drift and one operating point cannot establish ranking dominance. Equal-area R, F and P remain invariant under threshold changes alone. These five regions provide no independent validation.

[pubmed 34855126](../cycles/model-investigations/continuations/five-encoder-depth/search-1.json)

<a id="representation-2202-03430v1"></a>

### Jiaqi Yang et al. · 2022-02-07 · preprint posted

[A Topology-Attention ConvLSTM Network and Its Application to EM Images](https://arxiv.org/abs/2202.03430v1)

Screened for the overlap-middle follow-up. Topology attention highlights structural errors in EM. Adjacent-slice recurrence requires information unavailable in isolated images.

**Transfer limit** · Matching training recall tests whether the advantage survives a common training operating point. It cannot fully separate calibration from ranking because validation recall may drift and one operating point cannot establish ranking dominance. Equal-area R, F and P remain invariant under threshold changes alone. These five regions provide no independent validation.

[arxiv 2202.03430v1](../cycles/model-investigations/continuations/five-encoder-depth/search-2.json)

<a id="representation-2209-09563v1"></a>

### Thomas Buddenkotte et al. · 2022-09-20 · preprint posted

[Calibrating Ensembles for Scalable Uncertainty Quantification in Deep Learning-based Medical Segmentation](https://arxiv.org/abs/2209.09563v1)

Screened for the mean follow-up. Reported calibration-dependent sensitivity and precision changes motivate separating spatial ranking from operating-point effects.

**Transfer limit** · Channel asymmetry can persist without segmentation gains (2505.14105v3). Neither slice-channel attribution nor separately trained CT/MRI ensembles establishes spatial complementarity in frozen lung TEM views. Distance implementation matters (2509.05670v1), but surface-distance findings do not validate chain omissions. No external effect size transfers. Reused clean images and incomplete drawings support an exploratory ranking test only. Unmarked pixels cannot establish false positives, anatomical accuracy or boundary localization.

[arxiv 2209.09563v1](../cycles/axis-exchange/orientation/followup/search-2.json) · [Does orientation averaging improve spatial ranking at matched prediction area? On independent tissue, freeze both heads and compare the mean with each individual view at identical per-field selected pixel counts across a prespecified range. Require reproducible regional gains in marked-pixel recall and shorter chain omissions against both controls. Disappearance of gains would favor operating-point recalibration.](agenda.md#after-five-axis-exchange) · [Can training-only normalization of each head’s logit scale preserve complementary edge information while preventing omission? Compare normalized and raw cross-depth averaging against identically normalized same-depth ensembles on independent tissue, holding supervision, schedules and calibration fixed. Require improved recognition and native edge retrieval without longer omissions or lower matched recall on either grid.](agenda.md#after-five-depth-pairing)

<a id="representation-36747649"></a>

### Duan, Bin et al. · 2023-01-25 · electronic publication

[CELL INSTANCE SEGMENTATION VIA MULTI-SCALE NON-LOCAL CORRELATION.](https://pubmed.ncbi.nlm.nih.gov/36747649/)

Screened for the local follow-up. Reported reductions in false splits and merges motivate testing spatial agreement between feature matches.

**Transfer limit** · Volume retrieval, learned instance embeddings and recursive neuronal boundary networks establish neither the proposed mechanism nor its expected magnitude in lung TEM. Existing clean images and incomplete drawings support an exploratory paired recognition test on marked courses. They cannot establish native edge accuracy, specificity on unlabeled tissue, membrane width or independent generalization.

[pubmed 36747649](../cycles/training-references/references/followup/search-2.json) · [Does retrieval add native edge evidence beyond complementary depths? On independent acquisition regions, compare frozen depth averaging with and without aligned retrieval and a shifted retrieval control at identical predicted area. Prespecify lower native edge error and shorter omission against both controls, using blinded independent boundary annotations and retaining route preference as a recognition endpoint.](agenda.md#after-five-local-references)

<a id="representation-2305-01279v1"></a>

### Fangjian Lin et al. · 2023-05-02 · preprint posted

[Exploring vision transformer layer choosing for semantic segmentation](https://arxiv.org/abs/2305.01279v1)

Lin and colleagues selected and fused transformer features for semantic segmentation through a learned module. They report improvements from adaptive selection and motivate it with variation in the useful layer across images.

**Transfer limit** · The decoder acquires extra parameters. An advantage of one block under fixed capacity remains unknown.

[arxiv 2305.01279v1](representation/searches/dense-layer-probes.json) · [Compare frozen blocks 6, 9 and 12 with a matched linear head](agenda.md#encoder-depth)

<a id="representation-2305-02569v1"></a>

### Yuxiang An et al. · 2023-05-04 · preprint posted

[Unsupervised Domain Adaptation for Neuron Membrane Segmentation based on Structural Features](https://arxiv.org/abs/2305.02569v1)

Screened for the block 6 and 9 follow-up. Structural feature weighting addresses neuronal EM membrane segmentation, providing indirect support for structure-sensitive weighting. Super-resolution and domain adaptation complicate attribution.

**Transfer limit** · At T32, gated 6 + 9 loses 0.0220 and 0.0413 Dice against gated 6 + 12 despite increased recall. T46 reverses direction between draws. The prior gate also retained structural advantages. Training-recall matching leaves validation recall differences. Reused images and uncertain unmarked anatomy limit generalization.

[arxiv 2305.02569v1](../cycles/model-investigations/fusion-controls/encoder-depth-repeat/search-1.json) · [On independently marked serial faces, do frozen middle-block continuous scores retain comparable precision–recall area to final-block scores despite near-zero recall at the source cutoff? Preserved ranking would favor miscalibration, while consistently poorer ranking would support loss of discriminative information.](agenda.md#after-serial-frozen-depth) · [Also reviewed in prompting](#prompting-2305-02569v1) · [Also reviewed in robustness](#robustness-2305-02569v1)

<a id="representation-37505461"></a>

### Shi, Ruohua et al. · 2023-08-01 · journal issue

[PS-Net: human perception-guided segmentation network for EM cell membrane.](https://pubmed.ncbi.nlm.nih.gov/37505461/)

Screened for the gate follow-up. Observer experiments distinguish membrane structure from positional accuracy. The abstract is truncated.

**Transfer limit** · The strongest counterevidence is that shuffled gating consistently beat contrast gating, uniform fusion nearly tied it, and adjacent-depth fusion won Dice while losing profile fidelity. T44 consistently favored adjacent depth on Dice and T46 reversed. Increased recall also accompanied worse profile error against the middle block. Geometry could reinforce coherent unrelated texture or bridge genuine gaps. Neural EM results cannot establish lung-specific scales, acceptable displacement or effect sizes. Incomplete drawings cannot distinguish unmarked anatomy from false positives.

[pubmed 37505461](../cycles/model-investigations/refinements/encoder-depth-repeat/followup/search-1.json) · [After two draws · Would membrane orientation and continuity cues improve profile fidelity at comparable recall? The next experiment should compare geometry-guided weighting with contrast, uniform and shuffled controls, retain adjacent-depth fusion, and measure profile error and field-level reversals alongside Dice. Independent adjudication of additional predictions would distinguish misplaced boundaries from incomplete annotation and determine whether to prioritize spatial selection or annotation coverage.](agenda.md#method-fusion-encoder-depth) · [Also reviewed in classifier](#classifier-37505461) · [Also reviewed in context](#context-37505461)

<a id="representation-36852576"></a>

### Maeda, Gen et al. · 2023-10-09 · journal issue

[Semiautomatic contour tracking method for biological object segmentation in thin-section electron microscope images with modified zero DC component-type Gabor wavelets.](https://pubmed.ncbi.nlm.nih.gov/36852576/)

Screened for the spatial follow-up. The available fragment identifies ridge and step-edge detection in thin-section TEM. Its truncated comparison cannot establish efficacy.

**Transfer limit** · Tomographic geometry, neuronal tissue, preparation, contrast and supervision differ from lung TEM. No included abstract establishes the required matched comparison or resolves incomplete annotations. Directional coherence can connect unrelated edges. The nine reused clean fields permit an exploratory test of drawing agreement and image dependence, but cannot establish anatomical completion or provide independent confirmation. No external effect size transfers.

[pubmed 36852576](../cycles/spatial-readout/neighborhood/followup/search-1.json) · [Does independent native intensity-gradient evidence distinguish genuine membrane interruptions from contextual response expansion? On independent fields, compare a gradient-conditioned readout with an equal-capacity pointwise control and spatially shuffled gradients at training-matched recall. Prespecify held-region Dice, longest omission and blinded anatomical adjudication of changed segments.](agenda.md#after-five-spatial-head) · [Also reviewed in classifier](#classifier-36852576)

<a id="representation-38162122"></a>

### Pagano, Lucas et al. · 2023-12-15 · electronic publication

[Efficient semi-supervised semantic segmentation of electron microscopy cancer images with sparse annotations.](https://pubmed.ncbi.nlm.nih.gov/38162122/)

Screened for the overlap-middle follow-up. Sparse-label EM model comparisons inform supervision controls. Tumor nuclei and nucleoli differ from lung boundaries.

**Transfer limit** · Matching training recall tests whether the advantage survives a common training operating point. It cannot fully separate calibration from ranking because validation recall may drift and one operating point cannot establish ranking dominance. Equal-area R, F and P remain invariant under threshold changes alone. These five regions provide no independent validation.

[pubmed 38162122](../cycles/model-investigations/continuations/five-encoder-depth/search-1.json)

<a id="representation-2401-00463v2"></a>

### Ani Vanyan et al. · 2023-12-31 · preprint posted

[Analyzing Local Representations of Self-supervised Vision Transformers](https://arxiv.org/abs/2401.00463v2)

Vanyan and colleagues compared patch representations for few-shot segmentation, retrieval, identification and tracking. They found a retrieval setting where DINO surpassed DINOv2. Task choice mattered even for strong local descriptors.

**Transfer limit** · A different encoder and retrieval task cannot determine layer choice for the shared mask objective.

[arxiv 2401.00463v2](representation/searches/late-layer-locality.json) · [Compare frozen blocks 6, 9 and 12 with a matched linear head](agenda.md#encoder-depth)

<a id="representation-2404-18539v2"></a>

### Chuni Liu et al. · 2024-04-29 · preprint posted

[Enhancing Boundary Segmentation for Topological Accuracy with Skeleton-based Methods](https://arxiv.org/abs/2404.18539v2)

Screened for the overlap-middle follow-up. Foreground and background skeleton errors guide trainable boundary supervision, including neuron EM. Relevant to discontinuities.

**Transfer limit** · Matching training recall tests whether the advantage survives a common training operating point. It cannot fully separate calibration from ranking because validation recall may drift and one operating point cannot establish ranking dominance. Equal-area R, F and P remain invariant under threshold changes alone. These five regions provide no independent validation.

[arxiv 2404.18539v2](../cycles/model-investigations/continuations/five-encoder-depth/search-2.json) · [Training proposal · overlap-middle](agenda.md#method-five-encoder-depth) · [Does local contour orientation predict where averaging disrupts continuity? On independent tissue, compare a prespecified orientation-selective fusion rule with averaging, both single orientations and a spatially shuffled orientation gate at identical areas. Stratify missed lengths by independently measured native image-edge direction and strength. Require blinded anatomical tracing to assess boundary accuracy separately.](agenda.md#after-five-axis-budget) · [Also reviewed in classifier](#classifier-2404-18539v2) · [Also reviewed in morphology](#morphology-2404-18539v2)

<a id="representation-38796882"></a>

### Jiménez, Laura Gálvez et al. · 2024-05-14 · electronic publication

[Impact of imperfect annotations on CNN training and performance for instance segmentation and classification in digital pathology.](https://pubmed.ncbi.nlm.nih.gov/38796882/)

Screened for the late follow-up. Annotation-noise experiments motivate independent, carefully checked validation while leaving selective drawing omissions unresolved.

**Transfer limit** · The abstracts report different tasks, tissues, masking conditions and endpoints. None supplies a transferable effect size. Nine reused drawn fields permit exploratory paired testing only, with a 25-hit ceiling. Incomplete drawings cannot establish anatomical absence, precise edge correspondence or continuity. The 64 undrawn opportunities have no recognition outcomes.

[pubmed 38796882](../cycles/context-ranking/selection/followup/search-2.json) · [Does spatial alignment between flanks improve hidden-mark recognition beyond visible mark density? On independently drawn acquisition groups, compare aligned bilateral ranking with a within-field permutation of opposite flanks matched for visible coverage and strength. Freeze candidates, censoring and review budget. Measure paired recognition gains and separately assess native edge localization against blinded edge annotations.](agenda.md#after-censored-tem-ranking)

<a id="representation-2503-19545v1"></a>

### Elena Buglakova et al. · 2025-03-25 · preprint posted

[Tiling artifacts and trade-offs of feature normalization in the segmentation of large biological images](https://arxiv.org/abs/2503.19545v1)

Screened for the late follow-up. Normalization-induced tiling artifacts identify a potential source of artificial flank agreement and motivate fixed inference geometry.

**Transfer limit** · The abstracts report different tasks, tissues, masking conditions and endpoints. None supplies a transferable effect size. Nine reused drawn fields permit exploratory paired testing only, with a 25-hit ceiling. Incomplete drawings cannot establish anatomical absence, precise edge correspondence or continuity. The 64 undrawn opportunities have no recognition outcomes.

[arxiv 2503.19545v1](../cycles/context-ranking/selection/followup/search-2.json) · [Does spatial alignment between flanks improve hidden-mark recognition beyond visible mark density? On independently drawn acquisition groups, compare aligned bilateral ranking with a within-field permutation of opposite flanks matched for visible coverage and strength. Freeze candidates, censoring and review budget. Measure paired recognition gains and separately assess native edge localization against blinded edge annotations.](agenda.md#after-censored-tem-ranking) · [Also reviewed in context](#context-2503-19545v1)

<a id="representation-2505-14105v3"></a>

### Zs'ofia Moln'ar et al. · 2025-05-20 · preprint posted

[Mitigating Pretraining-Induced Attention Asymmetry in 2D+ Electron Microscopy Image Segmentation](https://arxiv.org/abs/2505.14105v3)

Screened for the mean follow-up. Reports persistent EM input asymmetry despite unchanged segmentation performance. Useful mechanistic caution, although channel exchange differs from spatial transpose and the abstract is truncated.

**Transfer limit** · Channel asymmetry can persist without segmentation gains (2505.14105v3). Neither slice-channel attribution nor separately trained CT/MRI ensembles establishes spatial complementarity in frozen lung TEM views. Distance implementation matters (2509.05670v1), but surface-distance findings do not validate chain omissions. No external effect size transfers. Reused clean images and incomplete drawings support an exploratory ranking test only. Unmarked pixels cannot establish false positives, anatomical accuracy or boundary localization.

[arxiv 2505.14105v3](../cycles/axis-exchange/orientation/followup/search-1.json) · [Does orientation averaging improve spatial ranking at matched prediction area? On independent tissue, freeze both heads and compare the mean with each individual view at identical per-field selected pixel counts across a prespecified range. Require reproducible regional gains in marked-pixel recall and shorter chain omissions against both controls. Disappearance of gains would favor operating-point recalibration.](agenda.md#after-five-axis-exchange)

<a id="representation-2509-05670v1"></a>

### Gasper Podobnik et al. · 2025-09-06 · preprint posted

[MeshMetrics: A Precise Implementation of Distance-Based Image Segmentation Metrics](https://arxiv.org/abs/2509.05670v1)

Screened for the mean follow-up. Documents discretization sensitivity of distance measurements, motivating fixed geometry and omission implementation.

**Transfer limit** · Channel asymmetry can persist without segmentation gains (2505.14105v3). Neither slice-channel attribution nor separately trained CT/MRI ensembles establishes spatial complementarity in frozen lung TEM views. Distance implementation matters (2509.05670v1), but surface-distance findings do not validate chain omissions. No external effect size transfers. Reused clean images and incomplete drawings support an exploratory ranking test only. Unmarked pixels cannot establish false positives, anatomical accuracy or boundary localization.

[arxiv 2509.05670v1](../cycles/axis-exchange/orientation/followup/search-2.json) · [Does orientation averaging improve spatial ranking at matched prediction area? On independent tissue, freeze both heads and compare the mean with each individual view at identical per-field selected pixel counts across a prespecified range. Require reproducible regional gains in marked-pixel recall and shorter chain omissions against both controls. Disappearance of gains would favor operating-point recalibration.](agenda.md#after-five-axis-exchange)

<a id="representation-2509-20280v2"></a>

### Dayu Tan et al. · 2025-09-24 · preprint posted

[HiPerformer: A High-Performance Global-Local Segmentation Model with Modular Hierarchical Fusion Strategy](https://arxiv.org/abs/2509.20280v2)

Screened for the block 6 and 9 follow-up. The excerpt explicitly motivates dynamic layer-wise fusion against simple addition and concatenation. It provides an indirect architectural rationale without a reported matched spatial ablation.

**Transfer limit** · At T32, gated 6 + 9 loses 0.0220 and 0.0413 Dice against gated 6 + 12 despite increased recall. T46 reverses direction between draws. The prior gate also retained structural advantages. Training-recall matching leaves validation recall differences. Reused images and uncertain unmarked anatomy limit generalization.

[arxiv 2509.20280v2](../cycles/model-investigations/fusion-controls/encoder-depth-repeat/search-2.json)

<a id="representation-2602-08505v2"></a>

### Caterina Fuster-Barcel'o et al. · 2026-02-09 · preprint posted

[Are Vision Foundation Models Foundational for Electron Microscopy Image Segmentation?](https://arxiv.org/abs/2602.08505v2)

Screened for encoder-depth-repeat. Directly evaluates frozen foundation models with lightweight segmentation heads in EM and identifies domain-dependent transfer limitations.

**Transfer limit** · Neither abstract establishes complementary information between frozen blocks 6 and 12 in lung TEM. SAFViT uses learned encoder-decoder gates and its reported benefit is class-specific. The EM study concerns mitochondria. The existing replication changes training pixels within the same images, leaving image-level generalization unresolved.

[arxiv 2602.08505v2](../cycles/model-investigations/searches/encoder-depth-repeat.json) · [Development proposal · encoder-depth-repeat](agenda.md#method-encoder-depth-repeat) · [Also reviewed in prompting](#prompting-2602-08505v2) · [Also reviewed in robustness](#robustness-2602-08505v2)

<a id="representation-2604-23452v1"></a>

### Jainum Sanghavi · 2026-04-25 · preprint posted

[From Edges to Depth: Probing the Spatial Hierarchy in Vision Transformers](https://arxiv.org/abs/2604.23452v1)

Sanghavi probed a frozen ViT-B/16 for local boundaries and depth at successive layers, including random-weight controls. The preprint reports boundary decoding at blocks 5–6 and a later peak for depth at block 8. Both weakened at the final classification layer.

**Transfer limit** · Classification pretraining, a different ViT and natural images. The timing motivates sampling separated depths, without predicting a numerical gain here.

[arxiv 2604.23452v1](representation/searches/dense-layer-probes.json) · [Compare frozen blocks 6, 9 and 12 with a matched linear head](agenda.md#encoder-depth)

<a id="representation-42341831"></a>

### Sun, Yiwen et al. · 2026-07-08 · electronic publication

[Topology-aware segmentation for tubular structure in 3D microscopy.](https://pubmed.ncbi.nlm.nih.gov/42341831/)

Screened for the overlap-middle follow-up. Joint connectivity and voxel accuracy evaluation informs omission assessment. Three-dimensional tubular geometry differs.

**Transfer limit** · Matching training recall tests whether the advantage survives a common training operating point. It cannot fully separate calibration from ranking because validation recall may drift and one operating point cannot establish ranking dominance. Equal-area R, F and P remain invariant under threshold changes alone. These five regions provide no independent validation.

[pubmed 42341831](../cycles/model-investigations/continuations/five-encoder-depth/search-2.json)

<a id="representation-2607-27835v1"></a>

### Harshit Mittal et al. · 2026-07-30 · preprint posted

[SAFViT: Spatial Attention Fusion Gating for Vision Transformer-Based Nucleus Segmentation and Classification](https://arxiv.org/abs/2607.27835v1)

Screened for encoder-depth-repeat. Directly compares spatially selective feature fusion with ungated and alternative fusion mechanisms in microscopy segmentation.

**Transfer limit** · Neither abstract establishes complementary information between frozen blocks 6 and 12 in lung TEM. SAFViT uses learned encoder-decoder gates and its reported benefit is class-specific. The EM study concerns mitochondria. The existing replication changes training pixels within the same images, leaving image-level generalization unresolved.

[arxiv 2607.27835v1](../cycles/model-investigations/searches/encoder-depth-repeat.json) · [Development proposal · encoder-depth-repeat](agenda.md#method-encoder-depth-repeat)

<a id="representation-2609-29717v1"></a>

### Rohit Kumar Salla et al. · 2026-08-31 · preprint posted

[TopoFuse: Topology-Aware Tri-Planar Fusion for 3D Cryo-Electron Tomography Segmentation](https://arxiv.org/abs/2609.29717v1)

Screened for the overlap-middle follow-up. Topology projection addresses membrane fragmentation and identifies limitations of soft penalties. Volumetric cryo-ET evidence is indirect.

**Transfer limit** · Matching training recall tests whether the advantage survives a common training operating point. It cannot fully separate calibration from ranking because validation recall may drift and one operating point cannot establish ranking dominance. Equal-area R, F and P remain invariant under threshold changes alone. These five regions provide no independent validation.

[arxiv 2609.29717v1](../cycles/model-investigations/continuations/five-encoder-depth/search-2.json)

<a id="representation-41880259"></a>

### Yu, Chunlin et al. · 2026-10 · journal issue

[Rethinking Feature Interactions for Medical Image Segmentation: A Unified Hierarchical Aggregation Framework With Boundary Guidance.](https://pubmed.ncbi.nlm.nih.gov/41880259/)

Screened for the block 6 and 9 follow-up. Dynamic fusion across adjacent encoder stages with boundary guidance directly informs the proposed mechanism and structural concern. Explicit edge supervision limits transfer.

**Transfer limit** · At T32, gated 6 + 9 loses 0.0220 and 0.0413 Dice against gated 6 + 12 despite increased recall. T46 reverses direction between draws. The prior gate also retained structural advantages. Training-recall matching leaves validation recall differences. Reused images and uncertain unmarked anatomy limit generalization.

[pubmed 41880259](../cycles/model-investigations/fusion-controls/encoder-depth-repeat/search-2.json)

<a id="representation-42863279"></a>

### Vyncke, Niels et al. · 2026-10-12 · electronic publication

[Patch-based querying identifies structures of interest in electron microscopy.](https://pubmed.ncbi.nlm.nih.gov/42863279/)

Screened for the local follow-up. Patch retrieval supports locating candidate structures with sparse exemplars and clarifies the distinction between search and contour recognition.

**Transfer limit** · Volume retrieval, learned instance embeddings and recursive neuronal boundary networks establish neither the proposed mechanism nor its expected magnitude in lung TEM. Existing clean images and incomplete drawings support an exploratory paired recognition test on marked courses. They cannot establish native edge accuracy, specificity on unlabeled tissue, membrane width or independent generalization.

[pubmed 42863279](../cycles/training-references/references/followup/search-1.json) · [Does retrieval add native edge evidence beyond complementary depths? On independent acquisition regions, compare frozen depth averaging with and without aligned retrieval and a shifted retrieval control at identical predicted area. Prespecify lower native edge error and shorter omission against both controls, using blinded independent boundary annotations and retaining route preference as a recognition endpoint.](agenda.md#after-five-local-references)

<a id="representation-2611-06624v1"></a>

### Yusuke Uchida · 2026-11-04 · preprint posted

[Learning to Track Cells from Sparse Annotations in 3D Time-Lapse Microscopy](https://arxiv.org/abs/2611.06624v1)

Screened for the split follow-up. Explicitly identifies erroneous background supervision under sparse annotation. Its tracking results cannot establish TEM segmentation performance.

**Transfer limit** · The abstracts establish neither contrast-dependent depth selection nor transfer of fluorescence filament geometry to lung TEM. Clean images cannot establish noise robustness. Incomplete drawings make unmarked continuations ambiguous (2611.06624v1). The nine reused drawings support an exploratory paired test of marked extent only. They cannot establish true connectivity, false-bridge rates across unmarked tissue, or independent efficacy.

[arxiv 2611.06624v1](../cycles/shared-readouts/representation/followup/search-2.json) · [Can local contrast guide depth selection where fixed mixing misses faint continuations? Test a single contrast-dependent gate between frozen depth predictions, calibrated exclusively on training drawings. Compare against constant late averaging on both grids using the existing drawings and signed masks. Require lower regional omission without sacrificing Dice or matched recall, especially in T28. Close this hypothesis if constant averaging matches or exceeds it.](agenda.md#after-five-split-depth)

<a id="representation-2611-09133v1"></a>

### Mohammad Sarhangzadeh et al. · 2026-11-06 · preprint posted

[DINO-Nucleus: Multi-Level Self-Supervised Features for Nucleus Instance Segmentation](https://arxiv.org/abs/2611.09133v1)

Sarhangzadeh and colleagues used multilevel DINOv2 features for microscopy nuclei, adapting the model with low-rank updates. They report successful segmentation and counting with several output targets.

**Transfer limit** · Nucleus labels, fine-tuning and predictions of centers and flows prevent isolation of block choice.

[arxiv 2611.09133v1](representation/searches/biomedical-feature-depth.json) · [Compare frozen blocks 6, 9 and 12 with a matched linear head](agenda.md#encoder-depth)

<a id="representation-2611-32290v1"></a>

### Edoardo Giacomello et al. · 2026-11-24 · preprint posted

[$\epsilon$-Seg++: Ensembling Across Hierarchy and Training Time for Label-Efficient EM Segmentation](https://arxiv.org/abs/2611.32290v1)

Screened for the overlap-middle follow-up. Hierarchical experts directly motivate comparing feature depths. Checkpoint ensembling showed no average selection advantage. Sparse volumetric supervision differs.

**Transfer limit** · Matching training recall tests whether the advantage survives a common training operating point. It cannot fully separate calibration from ranking because validation recall may drift and one operating point cannot establish ranking dominance. Equal-area R, F and P remain invariant under threshold changes alone. These five regions provide no independent validation.

[arxiv 2611.32290v1](../cycles/model-investigations/continuations/five-encoder-depth/search-1.json)

<a id="representation-15458626"></a>

### Ress, David B et al. · Undated · date basis unavailable

[Methods for generating high-resolution structural models from electron microscope tomography data.](https://pubmed.ncbi.nlm.nih.gov/15458626/)

Screened for the aligned follow-up. Gradient-based spatial uncertainty and synthetic validation inform localization controls.

**Transfer limit** · The included abstracts concern predominantly three-dimensional EM or tomography. Their acquisition geometry, profile assumptions and validation targets differ from two-dimensional lung TEM. No reported effect size transfers. Existing clean images support controlled perturbations with known reference intensities and displacements. Incomplete drawings support sampling annotated stretches only. They cannot establish whole-field specificity, independent anatomical accuracy or performance at unmarked boundaries.

[pubmed 15458626](../cycles/profile-localization/followup/search-2.json)

<a id="representation-19216819"></a>

### Geisler, Wilson S et al. · Undated · date basis unavailable

[Contour statistics in natural images: grouping across occlusions.](https://pubmed.ncbi.nlm.nih.gov/19216819/)

Screened for the residual follow-up. Geometry and contrast polarity jointly inform grouping, motivating orientation and polarity controls.

**Transfer limit** · The strongest counterevidence is that integrated region and gradient methods reportedly outperform conventional gradient-only boundary finding. Higher-order curvature dependencies could also produce apparent preference despite endpoint matching. A single contributing field sustained the sparsest original-grid region, and both grids reuse acquisitions. Drawing conventions may favor conspicuous edges. Medical segmentation, ophthalmic skeletons, natural photographs and brain-map nulls provide methodological motivation only. No external effect size transfers. Marked-site recovery cannot establish anatomical correctness or performance on genuinely unmarked boundaries.

[pubmed 19216819](../cycles/route-dependence/dependence/followup/search-2.json) · [Does independent native edge evidence predict which geometry-matched, equal-area route recovers more marked sites? Seek separate admission for a blinded paired experiment with frozen edge measurements, exchangeable orientation blocks and region-level inference. Compare intact images with spatially shifted edge maps preserving local texture, using identical route pairs and common denominators. Require a reproducible preference advantage over the shifted control before considering segmentation changes.](agenda.md#after-curved-route-dependence)

<a id="representation-39365717"></a>

### Zhou, Yanfeng et al. · Undated · date basis unavailable

[GobletNet: Wavelet-Based High-Frequency Fusion Network for Semantic Segmentation of Electron Microscopy Images.](https://pubmed.ncbi.nlm.nih.gov/39365717/)

Screened for the block 6 and 9 follow-up. GobletNet uses attention to fuse raw and wavelet-derived features across seven EM datasets. This indirectly supports adaptive fusion, although the branches differ from adjacent encoder blocks.

**Transfer limit** · At T32, gated 6 + 9 loses 0.0220 and 0.0413 Dice against gated 6 + 12 despite increased recall. T46 reverses direction between draws. The prior gate also retained structural advantages. Training-recall matching leaves validation recall differences. Reused images and uncertain unmarked anatomy limit generalization.

[pubmed 39365717](../cycles/model-investigations/fusion-controls/encoder-depth-repeat/search-1.json)

<a id="representation-42959760"></a>

### Karani, Neerav et al. · Undated · date basis unavailable

[Boundary-weighted logit consistency improves calibration of segmentation networks.](https://pubmed.ncbi.nlm.nih.gov/42959760/)

Screened for the c-minus-balanced follow-up. Connects ambiguous boundaries with logit miscalibration through MRI consistency experiments.

**Transfer limit** · The strongest counterevidence is the previous simultaneous improvement in fixed-area retrieval and deterioration in matched coverage. Against middle ensembles, held recall fell 0.05593/0.04231 and mean omission grew 134.06/110.18 nm, reaching 405.82/155.87 nm in the vulnerable region. Genuine disagreement about segment presence could survive normalization. Shared schedules reproduced recognition gains, weakening a schedule-diversity explanation. Recursive EM networks, MRI regularization and deliberately high-recall ensembles establish neither scale imbalance nor transferable effect sizes here. Incomplete drawings cannot establish true background, anatomical continuity or calibrated probabilities.

[pubmed 42959760](../cycles/depth-pairing/pairing/followup/search-2.json) · [Can training-only normalization of each head’s logit scale preserve complementary edge information while preventing omission? Compare normalized and raw cross-depth averaging against identically normalized same-depth ensembles on independent tissue, holding supervision, schedules and calibration fixed. Require improved recognition and native edge retrieval without longer omissions or lower matched recall on either grid.](agenda.md#after-five-depth-pairing)

## Classifier and optimization

Does nonlinear mixing of frozen encoder and native features improve segmentation?

The connectivity study used 3D fluorescence microscopy, different losses and discontinuity counts. The seed study used multiclass 3D medical segmentation and Dice. Neither establishes the expected magnitude, variance or power for lung TEM longest omissions. The local evidence comes from one draw. T40 reversed from −27.774 nm on the original grid to +13.919 nm on overlap despite improved overlap Dice. Reused fields, grids and omitted-region analyses provide sensitivity checks. Five draws give limited precision and assume independent, approximately normal draw effects for the t interval. These runs cannot establish generalization across tissue sources, specimens or imaging conditions, or prove a biological mechanism.

[Review](classifier/README.md) · [Queries](classifier/queries.json) · [All screening decisions](classifier/screening.json)

<a id="classifier-19169423"></a>

### Tasdizen, Tolga et al. · 2005 · journal issue

[ENHANCEMENT OF CELL BOUNDARIES IN TRANSMISSION ELECTRON MICROSCOPY IMAGES.](https://pubmed.ncbi.nlm.nih.gov/19169423/)

Screened for the contour-tanh follow-up. Direct TEM precedent for enhancing membrane continuity under low signal-to-noise conditions. No comparative outcome is supplied.

**Transfer limit** · The abstracts establish plausible methods and evaluation concerns without demonstrating benefit in lung TEM. Neural membranes, fixation differences, tomographic context and correction costs limit transfer. No external effect size is adopted. Incomplete drawings cannot distinguish genuine missed continuations from correct gaps or unmarked structures. Repeated training on the same fields supplies no independent replication.

[pubmed 19169423](../cycles/model-investigations/refinements/nonlinear-head-repeat/followup/search-1.json) · [After two draws · Would explicitly preserving weak structural continuity improve profile fidelity and review yield at matched recall? The next experiment should compare continuity-aware recovery with global calibration and shuffled spatial controls, using independently adjudicated faint structures and prespecified structural outcomes. Recovery under matched conditions would support a continuity mechanism. Disappearance of the deficit under fuller annotation would favor coverage bias.](agenda.md#method-contour-nonlinear-head) · [Also reviewed in representation](#representation-19169423)

<a id="classifier-17116405"></a>

### Sandberg, Kristian et al. · 2006-10-11 · electronic publication

[Segmentation of thin structures in electron micrographs using orientation fields.](https://pubmed.ncbi.nlm.nih.gov/17116405/)

Screened for the contour-tanh follow-up. Provides a concrete 2D orientation-correlation mechanism for recovering thin structures under uneven contrast.

**Transfer limit** · The abstracts establish plausible methods and evaluation concerns without demonstrating benefit in lung TEM. Neural membranes, fixation differences, tomographic context and correction costs limit transfer. No external effect size is adopted. Incomplete drawings cannot distinguish genuine missed continuations from correct gaps or unmarked structures. Repeated training on the same fields supplies no independent replication.

[pubmed 17116405](../cycles/model-investigations/refinements/nonlinear-head-repeat/followup/search-1.json) · [After two draws · Would explicitly preserving weak structural continuity improve profile fidelity and review yield at matched recall? The next experiment should compare continuity-aware recovery with global calibration and shuffled spatial controls, using independently adjudicated faint structures and prespecified structural outcomes. Recovery under matched conditions would support a continuity mechanism. Disappearance of the deficit under fuller annotation would favor coverage bias.](agenda.md#method-contour-nonlinear-head) · [Also reviewed in representation](#representation-17116405)

<a id="classifier-23285599"></a>

### Becker, Carlos et al. · 2012 · journal issue

[Learning context cues for synapse segmentation in EM volumes.](https://pubmed.ncbi.nlm.nih.gov/23285599/)

Screened for the overlap-tanh follow-up. Spatial context distinguishes locally similar EM structures. Indirect evidence for genuine ranking improvements.

**Transfer limit** · Training recall matching tests whether an operating-point difference explains the advantage. It cannot uniquely separate calibration from ranking because validation recall can drift and one matched point cannot establish global ranking or probability calibration. Equal-area R, F and P are invariant to threshold changes alone. All twelve supplied records describe distinct studies with substantive abstracts. No duplicate was apparent. None establishes the result in these five reused regions.

[pubmed 23285599](../cycles/model-investigations/continuations/five-nonlinear-head/search-1.json)

<a id="classifier-1503-05430v3"></a>

### Toufiq Parag · 2015-03-18 · preprint posted

[What Properties are Desirable from an Electron Microscopy Segmentation Algorithm](https://arxiv.org/abs/1503.05430v3)

Screened for the overlap-tanh follow-up. EM classifier training prioritizes false merges over splits. Demonstrates error tradeoffs, indirectly relevant to selectivity.

**Transfer limit** · Training recall matching tests whether an operating-point difference explains the advantage. It cannot uniquely separate calibration from ranking because validation recall can drift and one matched point cannot establish global ranking or probability calibration. Equal-area R, F and P are invariant to threshold changes alone. All twelve supplied records describe distinct studies with substantive abstracts. No duplicate was apparent. None establishes the result in these five reused regions.

[arxiv 1503.05430v3](../cycles/model-investigations/continuations/five-nonlinear-head/search-1.json) · [After two draws · Would explicitly preserving weak structural continuity improve profile fidelity and review yield at matched recall? The next experiment should compare continuity-aware recovery with global calibration and shuffled spatial controls, using independently adjudicated faint structures and prespecified structural outcomes. Recovery under matched conditions would support a continuity mechanism. Disappearance of the deficit under fuller annotation would favor coverage bias.](agenda.md#method-contour-nonlinear-head) · [Also reviewed in morphology](#morphology-1503-05430v3)

<a id="classifier-30092759"></a>

### Cetina, Kendrick et al. · 2018-08-09 · electronic publication

[Multi-class segmentation of neuronal structures in electron microscopy images.](https://pubmed.ncbi.nlm.nih.gov/30092759/)

Screened for the overlap-tanh follow-up. Multiscale joint EM classification improves discrimination. Supports a competing feature explanation, without matched recall.

**Transfer limit** · Training recall matching tests whether an operating-point difference explains the advantage. It cannot uniquely separate calibration from ranking because validation recall can drift and one matched point cannot establish global ranking or probability calibration. Equal-area R, F and P are invariant to threshold changes alone. All twelve supplied records describe distinct studies with substantive abstracts. No duplicate was apparent. None establishes the result in these five reused regions.

[pubmed 30092759](../cycles/model-investigations/continuations/five-nonlinear-head/search-1.json)

<a id="classifier-32863491"></a>

### Dietlmeier, Julia et al. · 2019-10-31 · electronic publication

[Few-shot hypercolumn-based mitochondria segmentation in cardiac and outer hair cells in focused ion beam-scanning electron microscopy (FIB-SEM) data.](https://doi.org/10.1016/j.patrec.2019.10.031)

Dietlmeier and colleagues interpolated VGG features for each FIB-SEM pixel, selected features using L1 logistic regression and applied gradient boosting. The method segmented mitochondria with few annotated examples.

**Transfer limit** · Feature selection and boosting changed together. The classifiers, organelles and image formation differ from this trial.

[pubmed 32863491](classifier/searches/microscopy-pixel-classifiers.json) · [Can a shallow nonlinear classifier recover more membrane from the same features?](agenda.md#nonlinear-head) · [Also reviewed in prompting](#prompting-32863491)

<a id="classifier-2101-08910v1"></a>

### Heng Wang et al. · 2021-01-22 · preprint posted

[Single Neuron Segmentation using Graph-based Global Reasoning with Auxiliary Skeleton Loss from 3D Optical Microscope Images](https://arxiv.org/abs/2101.08910v1)

Screened for the centerline-course-depth-examples-head follow-up. Reports improved optical neuron segmentation using graph reasoning and auxiliary skeleton loss together. The skeleton contribution is confounded with graph reasoning.

**Transfer limit** · No included abstract establishes this factorial interaction in lung EM. Optical neurons, coronary vessels and other tubular benchmarks differ in anatomy, imaging, topology and annotation. Their effect sizes cannot be transferred directly. Reusing nine drawings permits exploratory within-study comparison only. Independent precision-matched transfer requires new tissue.

[arxiv 2101.08910v1](../cycles/model-investigations/objective-matrix/centerline-joint-t28-0/search-1.json)

<a id="classifier-10-1101-2022-06-01-494316v1"></a>

### Karabag, C. et al. · 2022-06-02 · preprint posted

[Evaluation of training data, ground truth and shape variability in the semantic segmentation of HeLa cells observed with electron microscopy](https://doi.org/10.1101/2022.06.01.494316)

Screened for the overlap-tanh follow-up. Improved within-ROI segmentation transferred poorly beyond it. Relevant negative evidence for training-rate transfer.

**Transfer limit** · Training recall matching tests whether an operating-point difference explains the advantage. It cannot uniquely separate calibration from ranking because validation recall can drift and one matched point cannot establish global ranking or probability calibration. Equal-area R, F and P are invariant to threshold changes alone. All twelve supplied records describe distinct studies with substantive abstracts. No duplicate was apparent. None establishes the result in these five reused regions.

[biorxiv 10.1101/2022.06.01.494316v1](../cycles/model-investigations/continuations/five-nonlinear-head/search-1.json)

<a id="classifier-37302375"></a>

### Buddenkotte, Thomas et al. · 2023-06-01 · electronic publication

[Calibrating ensembles for scalable uncertainty quantification in deep learning-based medical image segmentation.](https://pubmed.ncbi.nlm.nih.gov/37302375/)

Screened for nonlinear-head-repeat. Supports cross-validation for medical segmentation calibration when dedicated calibration data are scarce.

**Transfer limit** · No included abstract establishes that spatial threshold adaptation improves sparsely annotated lung TEM membranes. Boundary-weighted training, ensemble calibration and learned microscopy refinement differ from frozen classifier probes. Repeated draws from the same images establish limited replication. The existing results cannot distinguish threshold effects from discrimination changes.

[pubmed 37302375](../cycles/model-investigations/searches/nonlinear-head-repeat.json) · [Development proposal · nonlinear-head-repeat](agenda.md#method-nonlinear-head-repeat)

<a id="classifier-2307-08163v1"></a>

### Neerav Karani et al. · 2023-07-16 · preprint posted

[Boundary-weighted logit consistency improves calibration of segmentation networks](https://arxiv.org/abs/2307.08163v1)

Screened for nonlinear-head-repeat. Identifies spatially heterogeneous overconfidence at ambiguous boundaries and evaluates boundary-weighted calibration in MRI.

**Transfer limit** · No included abstract establishes that spatial threshold adaptation improves sparsely annotated lung TEM membranes. Boundary-weighted training, ensemble calibration and learned microscopy refinement differ from frozen classifier probes. Repeated draws from the same images establish limited replication. The existing results cannot distinguish threshold effects from discrimination changes.

[arxiv 2307.08163v1](../cycles/model-investigations/searches/nonlinear-head-repeat.json) · [Development proposal · nonlinear-head-repeat](agenda.md#method-nonlinear-head-repeat)

<a id="classifier-37505461"></a>

### Shi, Ruohua et al. · 2023-08-01 · journal issue

[PS-Net: human perception-guided segmentation network for EM cell membrane.](https://pubmed.ncbi.nlm.nih.gov/37505461/)

Screened for the contour-tanh follow-up. Reports perceptual evidence that structural fidelity and positional agreement differ. Truncation limits performance interpretation.

**Transfer limit** · The abstracts establish plausible methods and evaluation concerns without demonstrating benefit in lung TEM. Neural membranes, fixation differences, tomographic context and correction costs limit transfer. No external effect size is adopted. Incomplete drawings cannot distinguish genuine missed continuations from correct gaps or unmarked structures. Repeated training on the same fields supplies no independent replication.

[pubmed 37505461](../cycles/model-investigations/refinements/nonlinear-head-repeat/followup/search-1.json) · [After two draws · Would explicitly preserving weak structural continuity improve profile fidelity and review yield at matched recall? The next experiment should compare continuity-aware recovery with global calibration and shuffled spatial controls, using independently adjudicated faint structures and prespecified structural outcomes. Recovery under matched conditions would support a continuity mechanism. Disappearance of the deficit under fuller annotation would favor coverage bias.](agenda.md#method-contour-nonlinear-head) · [Also reviewed in representation](#representation-37505461) · [Also reviewed in context](#context-37505461)

<a id="classifier-36852576"></a>

### Maeda, Gen et al. · 2023-10-09 · journal issue

[Semiautomatic contour tracking method for biological object segmentation in thin-section electron microscope images with modified zero DC component-type Gabor wavelets.](https://pubmed.ncbi.nlm.nih.gov/36852576/)

Screened for the contour-tanh follow-up. Thin-section TEM contour tracking distinguishes ridges from step edges. The truncated abstract supports method selection only.

**Transfer limit** · The abstracts establish plausible methods and evaluation concerns without demonstrating benefit in lung TEM. Neural membranes, fixation differences, tomographic context and correction costs limit transfer. No external effect size is adopted. Incomplete drawings cannot distinguish genuine missed continuations from correct gaps or unmarked structures. Repeated training on the same fields supplies no independent replication.

[pubmed 36852576](../cycles/model-investigations/refinements/nonlinear-head-repeat/followup/search-1.json) · [After two draws · Would explicitly preserving weak structural continuity improve profile fidelity and review yield at matched recall? The next experiment should compare continuity-aware recovery with global calibration and shuffled spatial controls, using independently adjudicated faint structures and prespecified structural outcomes. Recovery under matched conditions would support a continuity mechanism. Disappearance of the deficit under fuller annotation would favor coverage bias.](agenda.md#method-contour-nonlinear-head) · [Also reviewed in representation](#representation-36852576)

<a id="classifier-2404-03010v2"></a>

### Yannick Kirchhoff et al. · 2024-04-03 · preprint posted

[Skeleton Recall Loss for Connectivity Conserving and Resource Efficient Segmentation of Thin Tubular Structures](https://arxiv.org/abs/2404.03010v2)

Screened for the overlap-tanh follow-up. Skeleton recall provides an efficient trainable connectivity objective. Tubular applications are indirect.

**Transfer limit** · Training recall matching tests whether an operating-point difference explains the advantage. It cannot uniquely separate calibration from ranking because validation recall can drift and one matched point cannot establish global ranking or probability calibration. Equal-area R, F and P are invariant to threshold changes alone. All twelve supplied records describe distinct studies with substantive abstracts. No duplicate was apparent. None establishes the result in these five reused regions.

[arxiv 2404.03010v2](../cycles/model-investigations/continuations/five-nonlinear-head/search-2.json) · [Training proposal · overlap-tanh](agenda.md#method-five-nonlinear-head) · [Also reviewed in morphology](#morphology-2404-03010v2)

<a id="classifier-2404-12172v2"></a>

### Tommie Kerssies et al. · 2024-04-18 · preprint posted

[How to Benchmark Vision Foundation Models for Semantic Segmentation?](https://arxiv.org/abs/2404.12172v2)

Kerssies and colleagues benchmarked semantic segmentation under varying decoder, backbone and training choices. They found a linear decoder representative of more expensive settings in their fine-tuning benchmark. Frozen linear probing gave a different picture.

**Transfer limit** · Fine-tuning changes the representation. The fixed-encoder trial has a narrower interpretation.

[arxiv 2404.12172v2](classifier/searches/frozen-dense-probes.json) · [Can a shallow nonlinear classifier recover more membrane from the same features?](agenda.md#nonlinear-head)

<a id="classifier-2404-18539v2"></a>

### Chuni Liu et al. · 2024-04-29 · preprint posted

[Enhancing Boundary Segmentation for Topological Accuracy with Skeleton-based Methods](https://arxiv.org/abs/2404.18539v2)

Screened for the overlap-tanh follow-up. Foreground and background skeleton supervision targets membrane topology errors directly.

**Transfer limit** · Training recall matching tests whether an operating-point difference explains the advantage. It cannot uniquely separate calibration from ranking because validation recall can drift and one matched point cannot establish global ranking or probability calibration. Equal-area R, F and P are invariant to threshold changes alone. All twelve supplied records describe distinct studies with substantive abstracts. No duplicate was apparent. None establishes the result in these five reused regions.

[arxiv 2404.18539v2](../cycles/model-investigations/continuations/five-nonlinear-head/search-2.json) · [Training proposal · overlap-tanh](agenda.md#method-five-nonlinear-head) · [Also reviewed in representation](#representation-2404-18539v2) · [Also reviewed in morphology](#morphology-2404-18539v2)

<a id="classifier-39096609"></a>

### Åkesson, Julius et al. · 2024-08-02 · electronic publication

[Random effects during training: Implications for deep learning-based medical image segmentation.](https://pubmed.ncbi.nlm.nih.gov/39096609/)

Screened for the centerline support follow-up. The substantive excerpt reports experiments with 50 seeds across three segmentation tasks and substantial variation in apparent Dice superiority. It directly motivates repeated training draws.

**Transfer limit** · The connectivity study used 3D fluorescence microscopy, different losses and discontinuity counts. The seed study used multiclass 3D medical segmentation and Dice. Neither establishes the expected magnitude, variance or power for lung TEM longest omissions. The local evidence comes from one draw. T40 reversed from −27.774 nm on the original grid to +13.919 nm on overlap despite improved overlap Dice. Reused fields, grids and omitted-region analyses provide sensitivity checks. Five draws give limited precision and assume independent, approximately normal draw effects for the t interval. These runs cannot establish generalization across tissue sources, specimens or imaging conditions, or prove a biological mechanism.

[pubmed 39096609](../cycles/paired-draws/review/search-2.json)

<a id="classifier-2501-01022v3"></a>

### Anna Grim et al. · 2025-01-02 · preprint posted

[Efficient Connectivity-Preserving Instance Segmentation with Supervoxel-Based Loss Function](https://arxiv.org/abs/2501.01022v3)

Screened for the overlap-tanh follow-up. Supervoxel topology loss offers distinct connectivity supervision with EM benchmark coverage. Instance segmentation differs from this task.

**Transfer limit** · Training recall matching tests whether an operating-point difference explains the advantage. It cannot uniquely separate calibration from ranking because validation recall can drift and one matched point cannot establish global ranking or probability calibration. Equal-area R, F and P are invariant to threshold changes alone. All twelve supplied records describe distinct studies with substantive abstracts. No duplicate was apparent. None establishes the result in these five reused regions.

[arxiv 2501.01022v3](../cycles/model-investigations/continuations/five-nonlinear-head/search-2.json) · [Also reviewed in morphology](#morphology-2501-01022v3)

<a id="classifier-2506-11134v1"></a>

### Benedict Schacht et al. · 2025-06-10 · preprint posted

[ContextLoss: Context Information for Topology-Preserving Segmentation](https://arxiv.org/abs/2506.11134v1)

Screened for the overlap-tanh follow-up. Contextual critical-pixel supervision targets missed connections across segmentation datasets.

**Transfer limit** · Training recall matching tests whether an operating-point difference explains the advantage. It cannot uniquely separate calibration from ranking because validation recall can drift and one matched point cannot establish global ranking or probability calibration. Equal-area R, F and P are invariant to threshold changes alone. All twelve supplied records describe distinct studies with substantive abstracts. No duplicate was apparent. None establishes the result in these five reused regions.

[arxiv 2506.11134v1](../cycles/model-investigations/continuations/five-nonlinear-head/search-2.json)

<a id="classifier-2508-11374v2"></a>

### Devansh Arora et al. · 2025-08-15 · preprint posted

[Does the Skeleton-Recall Loss Really Work?](https://arxiv.org/abs/2508.11374v2)

Screened for the foreground follow-up. Directly examines skeleton recall gradients and finds limited advantages over conventional baselines, motivating scrutiny of the mechanism without isolating pixel selection.

**Transfer limit** · The prior 158.48 nm reduction used equal field weighting. T39 contributed disproportionately, while T11, T44 and T46 worsened. T40 lost 0.00719 Dice and omissions lengthened 37.85 nm. Q10 fell 0.02222 overall. Several abstracts are truncated. The reused fields provide exploratory evidence only, without independent validation. A positive result would establish an advantage over this particular cached foreground sample within this implementation.

[arxiv 2508.11374v2](../cycles/model-investigations/specificity/five-nonlinear-head/search-1.json)

<a id="classifier-2509-03154v1"></a>

### Karol Szustakowski et al. · 2025-09-03 · preprint posted

[Preserving instance continuity and length in segmentation through connectivity-aware loss computation](https://arxiv.org/abs/2509.03154v1)

Screened for the overlap-tanh follow-up. Connectivity losses reduce discontinuities under missing signal. Fluorescence axons provide indirect evidence for faint omissions.

**Transfer limit** · Training recall matching tests whether an operating-point difference explains the advantage. It cannot uniquely separate calibration from ranking because validation recall can drift and one matched point cannot establish global ranking or probability calibration. Equal-area R, F and P are invariant to threshold changes alone. All twelve supplied records describe distinct studies with substantive abstracts. No duplicate was apparent. None establishes the result in these five reused regions.

[arxiv 2509.03154v1](../cycles/model-investigations/continuations/five-nonlinear-head/search-2.json) · [Training proposal · overlap-tanh](agenda.md#method-five-nonlinear-head) · [Also reviewed in morphology](#morphology-2509-03154v1)

<a id="classifier-41550775"></a>

### Zhang, Yanchao et al. · 2025-12-19 · electronic publication

[A distribution-aware semi-supervised pipeline for cost-effective neuron segmentation.](https://pubmed.ncbi.nlm.nih.gov/41550775/)

Screened for the overlap-tanh follow-up. EM distribution mismatch motivates checking achieved recall. Semi-supervised intervention requires additional data.

**Transfer limit** · Training recall matching tests whether an operating-point difference explains the advantage. It cannot uniquely separate calibration from ranking because validation recall can drift and one matched point cannot establish global ranking or probability calibration. Equal-area R, F and P are invariant to threshold changes alone. All twelve supplied records describe distinct studies with substantive abstracts. No duplicate was apparent. None establishes the result in these five reused regions.

[pubmed 41550775](../cycles/model-investigations/continuations/five-nonlinear-head/search-1.json)

<a id="classifier-2603-02293v3"></a>

### Zice Wang et al. · 2026-03-02 · preprint posted

[Spectral Overfitting in Noisy Linear Probing of Pretrained Representations](https://arxiv.org/abs/2603.02293v3)

Wang and colleagues varied feature rank for linear classifiers with noisy labels on fixed pretrained representations. Intermediate ranks could help, but tuned full-rank classifiers beat selected PCA probes.

**Transfer limit** · This classification preprint motivates a matched fitting control. It cannot establish annotation noise or segmentation effects in these images.

[arxiv 2603.02293v3](classifier/searches/nonlinear-probe-controls.json) · [Can a shallow nonlinear classifier recover more membrane from the same features?](agenda.md#nonlinear-head)

<a id="classifier-2605-07221v1"></a>

### Wei Jiang et al. · 2026-05-08 · preprint posted

[DINO-MVR: Multi-View Readout of Frozen DINOv3 for Annotation-Efficient Medical Segmentation](https://arxiv.org/abs/2605.07221v1)

Jiang and colleagues fitted lightweight MLP probes on three frozen DINOv3 blocks, with multiple resolutions, augmentations, fusion and smoothing. The preprint reports strong results on endoscopy, dermoscopy and MRI with limited annotations.

**Transfer limit** · The abstract bundles readout and inference changes. It gives no isolated nonlinear benefit in TEM.

[arxiv 2605.07221v1](classifier/searches/frozen-dense-probes.json) · [Can a shallow nonlinear classifier recover more membrane from the same features?](agenda.md#nonlinear-head)

<a id="classifier-2609-12892v2"></a>

### Anima Kujur · 2026-09-11 · preprint posted

[Beyond Accuracy: Uncertainty-Guided Boundary Refinement for Reliable Biomedical Image Segmentation](https://arxiv.org/abs/2609.12892v2)

Screened for nonlinear-head-repeat. Proposes selective boundary correction using uncertainty and spatial probability cues in microscopy. The abstract reports no comparative outcome.

**Transfer limit** · No included abstract establishes that spatial threshold adaptation improves sparsely annotated lung TEM membranes. Boundary-weighted training, ensemble calibration and learned microscopy refinement differ from frozen classifier probes. Repeated draws from the same images establish limited replication. The existing results cannot distinguish threshold effects from discrimination changes.

[arxiv 2609.12892v2](../cycles/model-investigations/searches/nonlinear-head-repeat.json) · [Development proposal · nonlinear-head-repeat](agenda.md#method-nonlinear-head-repeat)

<a id="classifier-2609-31740v1"></a>

### Rafael Velasquez et al. · 2026-09-22 · preprint posted

[Beyond Volume Overlap: Surface Matching for Topology-Aware Coronary Artery Segmentation](https://arxiv.org/abs/2609.31740v1)

Screened for the centerline-course-depth-examples-head follow-up. Reports greater distal coronary surface recovery at comparable Dice against a matched-epoch control. Supports measuring omissions independently of overlap.

**Transfer limit** · No included abstract establishes this factorial interaction in lung EM. Optical neurons, coronary vessels and other tubular benchmarks differ in anatomy, imaging, topology and annotation. Their effect sizes cannot be transferred directly. Reusing nine drawings permits exploratory within-study comparison only. Independent precision-matched transfer requires new tissue.

[arxiv 2609.31740v1](../cycles/model-investigations/objective-matrix/centerline-joint-t28-0/search-2.json)

<a id="classifier-2610-22210v1"></a>

### Junho Moon et al. · 2026-10-15 · preprint posted

[TRACE: Topology-Aware Reconnection via Prediction-Adaptive Connectivity Enforcement for Thin-Structure Segmentation](https://arxiv.org/abs/2610.22210v1)

Screened for the overlap-tanh follow-up. Prediction-adaptive bottleneck supervision addresses alternative reconnection routes and limitations of fixed centerlines.

**Transfer limit** · Training recall matching tests whether an operating-point difference explains the advantage. It cannot uniquely separate calibration from ranking because validation recall can drift and one matched point cannot establish global ranking or probability calibration. Equal-area R, F and P are invariant to threshold changes alone. All twelve supplied records describe distinct studies with substantive abstracts. No duplicate was apparent. None establishes the result in these five reused regions.

[arxiv 2610.22210v1](../cycles/model-investigations/continuations/five-nonlinear-head/search-2.json) · [Training proposal · overlap-tanh](agenda.md#method-five-nonlinear-head)

<a id="classifier-2611-27796v1"></a>

### Erfan Amidi et al. · 2026-11-20 · preprint posted

[$\varepsilon$-SegFormer: Multi-Resolution Vision Transformers for Sparsely Supervised Segmentation in Electron Microscopy](https://arxiv.org/abs/2611.27796v1)

Amidi and colleagues compared readouts in a multiresolution transformer trained on sparse organelle labels in FIB-SEM. The preprint reports its compact head on local tokens performed best.

**Transfer limit** · The encoder learned its context from multiple views, with a cell mask at evaluation. This supports a bounded head comparison only.

[arxiv 2611.27796v1](classifier/searches/microscopy-pixel-classifiers.json) · [Can a shallow nonlinear classifier recover more membrane from the same features?](agenda.md#nonlinear-head)

<a id="classifier-2611-38115v1"></a>

### Yihao Chen et al. · 2026-11-27 · preprint posted

[Seen but Not Connected: Recovering Vessel Trees Below the Threshold](https://arxiv.org/abs/2611.38115v1)

Screened for the centerline-course-depth-examples-head follow-up. Reports coronary distal reaching rate increasing from 77% to 91% through probability-map postprocessing. Supports threshold-related explanations for apparent recovery.

**Transfer limit** · No included abstract establishes this factorial interaction in lung EM. Optical neurons, coronary vessels and other tubular benchmarks differ in anatomy, imaging, topology and annotation. Their effect sizes cannot be transferred directly. Reusing nine drawings permits exploratory within-study comparison only. Independent precision-matched transfer requires new tissue.

[arxiv 2611.38115v1](../cycles/model-investigations/objective-matrix/centerline-joint-t28-0/search-2.json)

<a id="classifier-10-64898-2026-11-27-769664v1"></a>

### Freckmann, L. et al. · 2026-12-03 · preprint posted

[Where Pretrained Models Fall Short: Domain-specific Deep Learning for Mitochondria and Cristae Segmentation in Volume EM](https://doi.org/10.64898/2026.11.27.769664)

Screened for the overlap-tanh follow-up. Rare-condition EM exposes pretrained failures and morphometric bias despite strong aggregate scores. Indirect transfer warning.

**Transfer limit** · Training recall matching tests whether an operating-point difference explains the advantage. It cannot uniquely separate calibration from ranking because validation recall can drift and one matched point cannot establish global ranking or probability calibration. Equal-area R, F and P are invariant to threshold changes alone. All twelve supplied records describe distinct studies with substantive abstracts. No duplicate was apparent. None establishes the result in these five reused regions.

[biorxiv 10.64898/2026.11.27.769664v1](../cycles/model-investigations/continuations/five-nonlinear-head/search-1.json) · [Also reviewed in morphology](#morphology-10-64898-2026-11-27-769664v1)

## Supervision and example selection

Can high-scoring unmarked training rows reduce predictions outside paint without reducing Dice?

The strongest contrary evidence is local. Ordered regrouping beat dispersion on all three overlap measures. Both T40 drawings lost Dice despite shorter regional omissions, and recall matching left a 0.00912 precision deficit against the incumbent. T28 alone drove much of the apparent omission benefit. Published mining successes also challenge any assumption that difficult negatives inherently damage performance. Their anatomy, labels, endpoints and bundled interventions preclude effect-size transfer. Teacher logits proxy difficulty imperfectly. Undrawn structures can be genuine positives, so measured precision cannot establish biological false-positive rates. Nine reused drawings support exploratory paired comparisons only.

[Review](examples/README.md) · [Queries](examples/queries.json) · [All screening decisions](examples/screening.json)

<a id="examples-1709-02764v4"></a>

### Lorenz Berger et al. · 2017-09-08 · preprint posted

[An Adaptive Sampling Scheme to Efficiently Train Fully Convolutional Networks for Semantic Segmentation](https://arxiv.org/abs/1709.02764v4)

Screened for the spatial follow-up. Error-guided sampling in dense medical segmentation directly motivates controlling difficulty when changing sampling.

**Transfer limit** · The strongest contrary evidence is local. Ordered regrouping beat dispersion on all three overlap measures. Both T40 drawings lost Dice despite shorter regional omissions, and recall matching left a 0.00912 precision deficit against the incumbent. T28 alone drove much of the apparent omission benefit. Published mining successes also challenge any assumption that difficult negatives inherently damage performance. Their anatomy, labels, endpoints and bundled interventions preclude effect-size transfer. Teacher logits proxy difficulty imperfectly. Undrawn structures can be genuine positives, so measured precision cannot establish biological false-positive rates. Nine reused drawings support exploratory paired comparisons only.

[arxiv 1709.02764v4](../cycles/shared-readouts/sampling/followup/search-1.json) · [Does spatial dispersion preserve precision when negative difficulty is held fixed? Reassign existing weights within narrow training-only teacher-logit strata, compare spatial allocation with repeated randomized partitions preserving group sizes, and require verified dispersion, matched difficulty and T40 protection before interpreting recovery.](agenda.md#after-five-local-ranking)

<a id="examples-2107-08394v1"></a>

### Laurent Lejeune et al. · 2021-07-18 · preprint posted

[A Positive/Unlabeled Approach for the Segmentation of Medical Sequences using Point-Wise Supervision](https://arxiv.org/abs/2107.08394v1)

Screened for example-selection-repeat. Directly relevant PU segmentation with sparse positives and iterative Bayesian class-prior estimation. Sequence tracking limits transfer to individual TEM fields.

**Transfer limit** · None establishes that the observed disagreements are genuine missing membrane or validates nonnegative PU risk in lung TEM. Preferential painting of visible membrane may violate representative-positive assumptions. The two pixel draws share images and cannot establish independent generalization.

[arxiv 2107.08394v1](../cycles/model-investigations/searches/example-selection-repeat.json) · [Development proposal · example-selection-repeat](agenda.md#method-example-selection-repeat)

<a id="examples-2206-06665v3"></a>

### Yi Li et al. · 2022-06-14 · preprint posted

[Online Easy Example Mining for Weakly-supervised Gland Segmentation from Histology Images](https://arxiv.org/abs/2206.06665)

Li and colleagues emphasized credible examples in gland segmentation from weak supervision. The preprint reports gains with a method that reduces the contribution of unreliable pseudo-mask regions in low-contrast histology.

**Transfer limit** · This is a competing explanation. Emphasizing difficult disagreements may amplify annotation errors. Many framework components changed.

[arxiv 2206.06665v3](examples/searches/hard-mining.json) · [Emphasize high-scoring unmarked training pixels](agenda.md#example-selection)

<a id="examples-2301-01079v1"></a>

### Maxime W. Lafarge et al. · 2023-01-03 · preprint posted

[Fine-Grained Hard Negative Mining: Generalizing Mitosis Detection with a Fifth of the MIDOG 2022 Dataset](https://arxiv.org/abs/2301.01079v1)

Screened for the spatial follow-up. Histology detection illustrates mining-regime selection and the confounding effects of augmentation and ensembling.

**Transfer limit** · The strongest contrary evidence is local. Ordered regrouping beat dispersion on all three overlap measures. Both T40 drawings lost Dice despite shorter regional omissions, and recall matching left a 0.00912 precision deficit against the incumbent. T28 alone drove much of the apparent omission benefit. Published mining successes also challenge any assumption that difficult negatives inherently damage performance. Their anatomy, labels, endpoints and bundled interventions preclude effect-size transfer. Teacher logits proxy difficulty imperfectly. Undrawn structures can be genuine positives, so measured precision cannot establish biological false-positive rates. Nine reused drawings support exploratory paired comparisons only.

[arxiv 2301.01079v1](../cycles/shared-readouts/sampling/followup/search-2.json) · [Does spatial dispersion preserve precision when negative difficulty is held fixed? Reassign existing weights within narrow training-only teacher-logit strata, compare spatial allocation with repeated randomized partitions preserving group sizes, and require verified dispersion, matched difficulty and T40 protection before interpreting recovery.](agenda.md#after-five-local-ranking)

<a id="examples-2302-08050v1"></a>

### Zipei Zhao et al. · 2023-02-16 · preprint posted

[Positive-unlabeled learning for binary and multi-class cell detection in histopathology images with incomplete annotations](https://arxiv.org/abs/2302.08050)

Zhao and colleagues treated unannotated cells as unknown when estimating the classification loss for binary and multiclass detection. Their preprint reports improved detection under incomplete annotations on four public datasets.

**Transfer limit** · The amount of missing membrane paint is unknown. A high logit outside a drawing cannot establish that the tissue is clear background.

[arxiv 2302.08050v1](examples/searches/incomplete-labels.json) · [Emphasize high-scoring unmarked training pixels](agenda.md#example-selection)

<a id="examples-2305-08462v1"></a>

### Xin Xiao et al. · 2023-05-15 · preprint posted

[Not All Pixels Are Equal: Learning Pixel Hardness for Semantic Segmentation](https://arxiv.org/abs/2305.08462)

Xiao and colleagues learned spatial difficulty weights from global and historical loss in a separate segmentation branch. The preprint reports a 1.37% average mIoU improvement and notes that loss changes during fitting.

**Transfer limit** · Our scores are fixed after one existing fit. They indicate residual disagreement and may fail to locate stable hard examples.

[arxiv 2305.08462v1](examples/searches/hard-mining.json) · [Emphasize high-scoring unmarked training pixels](agenda.md#example-selection)

<a id="examples-38116763"></a>

### Lee, Jonghyun et al. · 2023-12-20 · electronic publication

[A robust model training strategy using hard negative mining in a weakly labeled dataset for lymphatic invasion in gastric cancer.](https://pubmed.ncbi.nlm.nih.gov/38116763/)

Lee and colleagues trained a first classifier, identified false positives and trained a stronger histopathology classifier with hard negatives. They report improved classification in weakly labelled data, including small and imbalanced training settings.

**Transfer limit** · This is a staged classification study. It cannot quantify gains from reweighting pixels in an unchanged representation.

[pubmed 38116763](examples/searches/hard-mining.json) · [Emphasize high-scoring unmarked training pixels](agenda.md#example-selection) · [Does spatial dispersion preserve precision when negative difficulty is held fixed? Reassign existing weights within narrow training-only teacher-logit strata, compare spatial allocation with repeated randomized partitions preserving group sizes, and require verified dispersion, matched difficulty and T40 protection before interpreting recovery.](agenda.md#after-five-local-ranking)

<a id="examples-2411-09553v4"></a>

### Junwen Wang et al. · 2024-11-14 · preprint posted

[OOD-SEG: Exploiting out-of-distribution detection techniques for learning image segmentation from sparse multi-class positive-only annotations](https://arxiv.org/abs/2411.09553v4)

Screened for example-selection-repeat. Directly addresses pixel-wise positive-only supervision and mixed unlabeled pixels through out-of-distribution detection. Multiclass surgical imaging differs from binary membrane segmentation.

**Transfer limit** · None establishes that the observed disagreements are genuine missing membrane or validates nonnegative PU risk in lung TEM. Preferential painting of visible membrane may violate representative-positive assumptions. The two pixel draws share images and cannot establish independent generalization.

[arxiv 2411.09553v4](../cycles/model-investigations/searches/example-selection-repeat.json) · [Development proposal · example-selection-repeat](agenda.md#method-example-selection-repeat)

<a id="examples-40779832"></a>

### Yi, Le et al. · 2025-08-05 · electronic publication

[Learning from certain regions of interest in medical images via probabilistic positive-unlabeled networks.](https://pubmed.ncbi.nlm.nih.gov/40779832/)

Screened for example-selection-repeat. Directly models incomplete annotation of confidently discernible regions through probabilistic PU segmentation, expectation-maximization and latent mask uncertainty.

**Transfer limit** · None establishes that the observed disagreements are genuine missing membrane or validates nonnegative PU risk in lung TEM. Preferential painting of visible membrane may violate representative-positive assumptions. The two pixel draws share images and cannot establish independent generalization.

[pubmed 40779832](../cycles/model-investigations/searches/example-selection-repeat.json) · [Development proposal · example-selection-repeat](agenda.md#method-example-selection-repeat)

<a id="examples-41868213"></a>

### Li, Huazhang et al. · 2026-03-06 · electronic publication

[Few-shot annotation correction for lightweight retinal vessel image segmentation.](https://pubmed.ncbi.nlm.nih.gov/41868213/)

Li and colleagues studied annotation displacement in retinal vessel segmentation on DRIVE. Performance deteriorated with increasing positional label noise.

**Transfer limit** · Vessels and lung drawings differ. A model predicting a shifted thin feature can receive a high penalty at a biologically uncertain location.

[pubmed 41868213](examples/searches/incomplete-labels.json) · [Emphasize high-scoring unmarked training pixels](agenda.md#example-selection)

## Few-shot segmentation and automatic prompts

The nonlinear head increased the longest missed length relative to identity in all four affected groups. A CoFi-style component filter could aggravate this loss by deleting fragmented foreground proposals and making their pixels eligible for negative prompts. On identical coarse predictions, compare the original filter, bypassed filtering and filtering with rejected pixels excluded from negative sampling. Hold the decoder and sampling seeds fixed. Predict shorter omissions when rejected foreground is protected, particularly where negative prompts previously occupied missed intervals.

The abstracts establish neither a lung benefit nor scale mismatch as the cause of failure. One previous support draw cannot distinguish unstable sampling from systematic recognition failure. Partial drawings cannot establish whole-field precision or true membrane thickness.

[Review](prompting/README.md) · [Queries](../cycles/model-investigations/references/cofi/queries.json) · [All screening decisions](../cycles/model-investigations/references/cofi/review.json)

<a id="prompting-32863491"></a>

### Dietlmeier, Julia et al. · 2019-10-31 · electronic publication

[Few-shot hypercolumn-based mitochondria segmentation in cardiac and outer hair cells in focused ion beam-scanning electron microscopy (FIB-SEM) data.](https://pubmed.ncbi.nlm.nih.gov/32863491/)

Screened for the cofi-lung follow-up. Provides a concrete few-shot EM method combining spatially aligned features from multiple network depths.

**Transfer limit** · The abstracts establish neither a lung benefit nor scale mismatch as the cause of failure. One previous support draw cannot distinguish unstable sampling from systematic recognition failure. Partial drawings cannot establish whole-field precision or true membrane thickness.

[pubmed 32863491](../cycles/model-investigations/references/cofi/followup/search-1.json) · [Prompting · recognition](agenda.md#method-cofi-lung) · [Also reviewed in classifier](#classifier-32863491)

<a id="prompting-2305-02569v1"></a>

### Yuxiang An et al. · 2023-05-04 · preprint posted

[Unsupervised Domain Adaptation for Neuron Membrane Segmentation based on Structural Features](https://arxiv.org/abs/2305.02569v1)

Screened for the cofi-lung follow-up. Connects resolution mismatch with cross-domain EM membrane segmentation, although several adaptation components are combined.

**Transfer limit** · The abstracts establish neither a lung benefit nor scale mismatch as the cause of failure. One previous support draw cannot distinguish unstable sampling from systematic recognition failure. Partial drawings cannot establish whole-field precision or true membrane thickness.

[arxiv 2305.02569v1](../cycles/model-investigations/references/cofi/followup/search-2.json) · [Prompting · recognition](agenda.md#method-cofi-lung) · [Also reviewed in representation](#representation-2305-02569v1) · [Also reviewed in robustness](#robustness-2305-02569v1)

<a id="prompting-2308-09917v3"></a>

### Yinda Chen et al. · 2023-08-19 · preprint posted

[Learning Multiscale Consistency for Self-supervised Electron Microscopy Instance Segmentation](https://arxiv.org/abs/2308.09917v3)

Screened for the cofi-lung follow-up. Describes multiscale feature consistency under limited EM supervision, motivating a recognition-stage test.

**Transfer limit** · The abstracts establish neither a lung benefit nor scale mismatch as the cause of failure. One previous support draw cannot distinguish unstable sampling from systematic recognition failure. Partial drawings cannot establish whole-field precision or true membrane thickness.

[arxiv 2308.09917v3](../cycles/model-investigations/references/cofi/followup/search-1.json) · [Prompting · recognition](agenda.md#method-cofi-lung)

<a id="prompting-2406-16271v1"></a>

### Xueyu Liu et al. · 2024-06-24 · preprint posted

[Feature-prompting GBMSeg: One-Shot Reference Guided Training-Free Prompt Engineering for Glomerular Basement Membrane Segmentation](https://arxiv.org/abs/2406.16271v1)

Screened for the cofi follow-up. Automatic renal TEM prompting supports stagewise examination of prompt selection and decoding.

**Transfer limit** · Actual proposal fragmentation remains unknown. The drawing audit cannot establish model behavior. Missing renal weights and support selections preclude reproduction. Reusing five studied groups provides exploratory transfer evidence only, with no independent confirmation.

[arxiv 2406.16271v1](../cycles/model-investigations/references/cofi/search-2.json)

<a id="prompting-2508-11469v1"></a>

### Hongjin Fang et al. · 2025-08-15 · preprint posted

[CoFi: A Fast Coarse-to-Fine Few-Shot Pipeline for Glomerular Basement Membrane Segmentation](https://arxiv.org/abs/2508.11469v1)

Screened for the cofi follow-up. Direct three-image coarse-to-fine renal EM precedent with released implementation.

**Transfer limit** · Actual proposal fragmentation remains unknown. The drawing audit cannot establish model behavior. Missing renal weights and support selections preclude reproduction. Reusing five studied groups provides exploratory transfer evidence only, with no independent confirmation.

[arxiv 2508.11469v1](../cycles/model-investigations/references/cofi/search-2.json)

<a id="prompting-2602-08505v2"></a>

### Caterina Fuster-Barcel'o et al. · 2026-02-09 · preprint posted

[Are Vision Foundation Models Foundational for Electron Microscopy Image Segmentation?](https://arxiv.org/abs/2602.08505v2)

Screened for the cofi follow-up. Contrary EM evidence shows poor cross-dataset generalization despite visual similarity. Different backbones limit direct inference.

**Transfer limit** · Actual proposal fragmentation remains unknown. The drawing audit cannot establish model behavior. Missing renal weights and support selections preclude reproduction. Reusing five studied groups provides exploratory transfer evidence only, with no independent confirmation.

[arxiv 2602.08505v2](../cycles/model-investigations/references/cofi/search-2.json) · [Also reviewed in representation](#representation-2602-08505v2) · [Also reviewed in robustness](#robustness-2602-08505v2)

## Image context and tiling

Does overlap reduce discontinuities at tile edges, and would trusting the central part of each core preserve more of the drawn route?

Valency returned abstracts and metadata. None of these comparisons measured lung TEM segmentation with the current frozen encoder, token crop and halo. All eight papers below are new to these reviews. The proposed paired measurement has no observed result.

[Review](context/README.md) · [Queries](context/queries.json) · [All screening decisions](context/screening.json)

<a id="context-22003676"></a>

### Seyedhosseini, Mojtaba et al. · 2011 · journal issue

[Detection of neuron membranes in electron microscopy images using multi-scale context and radon-like features.](https://pubmed.ncbi.nlm.nih.gov/22003676/)

Seyedhosseini and colleagues combined Radon-like features and a multiscale representation of predictions from earlier neuron membrane classifiers. The EM study reports improved membrane detection with the full pipeline and describes how a larger neighborhood informs later classifiers.

**Transfer limit** · A staged neuron detector does not isolate the effect of overlap, the size of its contribution or a gain in lung tissue.

[pubmed 22003676](context/searches/em-context.json) · [Test the reliability of central versus peripheral core predictions](agenda.md#core-weighting) · [Also reviewed in representation](#representation-22003676)

<a id="context-1805-12219v3"></a>

### Bohao Huang et al. · 2018-05-30 · preprint posted

[Tiling and Stitching Segmentation Output for Remote Sensing: Basic Challenges and Recommendations](https://arxiv.org/abs/1805.12219v3)

Huang and colleagues increased input extent at inference and compared with conventional stitching on two remote sensing datasets using two segmentation CNNs. They reported substantially lower inference time and modest gains in label accuracy.

**Transfer limit** · Input extent and number of joins both changed. This result does not rank two contributors to one location in a microscopy image.

[arxiv 1805.12219v3](context/rounds/edge-reliability/searches/tiling-adverse-effects.json)

<a id="context-31595105"></a>

### Wang, Guotai et al. · 2019-02-07 · electronic publication

[Aleatoric uncertainty estimation with test-time augmentation for medical image segmentation with convolutional neural networks.](https://pubmed.ncbi.nlm.nih.gov/31595105/)

Wang and colleagues compared test-time image transformations with a single prediction and repeated dropout for MRI segmentation at pixel and structure scales. The authors found fewer overconfident errors and better segmentation with the multiple transformed views, providing a plausible advantage of repeated views without privileging a tile center.

**Transfer limit** · The study samples transformations and noise under an acquisition model. Deterministic, overlapping crops do not supply the same uncertainty estimate.

[pubmed 31595105](context/rounds/edge-reliability/searches/boundary-attenuation.json) · [Compare central and peripheral predictions before blending](agenda.md#unblended-core-errors)

<a id="context-32116512"></a>

### Reina, G Anthony et al. · 2020-02-07 · electronic publication

[Systematic Evaluation of Image Tiling Adverse Effects on Deep Learning Semantic Segmentation.](https://pubmed.ncbi.nlm.nih.gov/32116512/)

Reina and colleagues examined tiling effects on brain tumor and satellite segmentation and compared two- and three-dimensional CNN approaches. The authors observed task-relevant changes under tiling and reported a benefit from whole-image training for a 2D U-Net.

**Transfer limit** · Training context and model dimensionality also varied. The abstract gives no center-versus-edge error estimate for a shared set of pixels.

[pubmed 32116512](context/rounds/edge-reliability/searches/tiling-adverse-effects.json) · [Compare central and peripheral predictions before blending](agenda.md#unblended-core-errors)

<a id="context-32163435"></a>

### Pielawski, Nicolas et al. · 2020-03-12 · electronic publication

[Introducing Hann windows for reducing edge-effects in patch-based image segmentation.](https://pubmed.ncbi.nlm.nih.gov/32163435/)

Pielawski and Wählby compared uniform patch averaging with four two-dimensional weighting windows for CNN predictions. Hann gave the largest structural similarity improvement. The authors also reported fewer classification errors near patch boundaries using Dice.

**Transfer limit** · The abstract does not rank the windows by whole-field Dice or measure route choice. A cropped encoder core already has surrounding context.

[pubmed 32163435](context/searches/patch-blending.json) · [Test the reliability of central versus peripheral core predictions](agenda.md#core-weighting)

<a id="context-39015626"></a>

### Possolo, Michael et al. · 2021-06-03 · electronic publication

[Exact Tile-Based Segmentation Inference for Images Larger than GPU Memory.](https://pubmed.ncbi.nlm.nih.gov/39015626/)

Possolo and Bajcsy validated an input halo set from the receptive field and an output stride that discards the halo, using U-Net and FC-DenseNet. Their architecture-specific conditions allowed tiled inference to reproduce whole-image output. They quantified errors when the tiling constraints were violated.

**Transfer limit** · The abstract supplies no numerical error for this setup. Crop-wide attention and positional embeddings invalidate any automatic transfer of the convolutional guarantee.

[pubmed 39015626](context/rounds/edge-reliability/searches/halo-equivalence.json) · [Compare central and peripheral predictions before blending](agenda.md#unblended-core-errors)

<a id="context-2306-00823v2"></a>

### Sebastian Bullinger et al. · 2023-06-01 · preprint posted

[Geo-Tiles for Semantic Segmentation of Earth Observation Imagery](https://arxiv.org/abs/2306.00823v2)

Bullinger and colleagues describe replacing predictions with limited context by predictions from overlapping views, with explicit control of extent, stride and image boundary alignment. The overall geospatial tiling system improved segmentation. Choosing a contributor directly is a precedent for studying position independently of a weighted average.

**Transfer limit** · The pipeline also changes training augmentation and spatial extent. Its abstract does not isolate the contributor choice. The paired error test proposed here is new.

[arxiv 2306.00823v2](context/rounds/edge-reliability/searches/tiling-adverse-effects.json) · [Compare central and peripheral predictions before blending](agenda.md#unblended-core-errors)

<a id="context-37505461"></a>

### Shi, Ruohua et al. · 2023-08-01 · journal issue

[PS-Net: human perception-guided segmentation network for EM cell membrane.](https://pubmed.ncbi.nlm.nih.gov/37505461/)

Shi and colleagues compared human judgments of EM membrane structure with automated criteria and combined a multiscale model with a perceptual loss. Observers were sensitive to structural changes while tolerating some misalignment. This motivates keeping localization and course measurements separate.

**Transfer limit** · Changes to loss and architecture were bundled. Clinical adjudication of the present drawings and the cause of the route errors are still unknown.

[pubmed 37505461](context/searches/em-context.json) · [Check whether the seam moves when cores overlap](agenda.md#moving-seam) · [Test the reliability of central versus peripheral core predictions](agenda.md#core-weighting) · [Also reviewed in representation](#representation-37505461) · [Also reviewed in classifier](#classifier-37505461)

<a id="context-2401-02957v2"></a>

### Jiawei Yang et al. · 2024-01-05 · preprint posted

[Denoising Vision Transformers](https://arxiv.org/abs/2401.02957v2)

Yang and colleagues studied grid artifacts in dense transformer features, including DINOv2, and estimated consistent features across views with a two-stage method. They traced artifacts to positional embeddings and reported improved semantic and geometric prediction after denoising.

**Transfer limit** · Their procedure uses further optimization and a learned block. A positional effect here can coexist with a context effect even at constant token phase.

[arxiv 2401.02957v2](context/rounds/edge-reliability/searches/transformer-crop-position.json) · [Compare central and peripheral predictions before blending](agenda.md#unblended-core-errors)

<a id="context-2412-14619v1"></a>

### Alexander H. Berger et al. · 2024-12-19 · preprint posted

[Pitfalls of topology-aware image segmentation](https://arxiv.org/abs/2412.14619v1)

Berger and colleagues examined choices of connectivity, reference artifacts and evaluation metrics in topology-aware segmentation. The preprint reports that these choices can change model rankings.

**Transfer limit** · It does not establish that any particular route in the present dataset is wrongly annotated. A continuous predicted path might still follow the wrong interface.

[arxiv 2412.14619v1](context/searches/thin-routes.json) · [Test the reliability of central versus peripheral core predictions](agenda.md#core-weighting) · [Also reviewed in morphology](#morphology-2412-14619v1)

<a id="context-2503-19545v1"></a>

### Elena Buglakova et al. · 2025-03-25 · preprint posted

[Tiling artifacts and trade-offs of feature normalization in the segmentation of large biological images](https://arxiv.org/abs/2503.19545v1)

Buglakova and colleagues examined the influence of feature normalization on sliding-window segmentation in three microscopy datasets. The preprint attributes artifacts in the investigated pipelines to normalization and reports encouraging results for BatchRenorm.

**Transfer limit** · The frozen ViT uses LayerNorm. The abstract does not implicate its normalization or justify replacing it.

[arxiv 2503.19545v1](context/searches/patch-blending.json) · [Check whether the seam moves when cores overlap](agenda.md#moving-seam) · [Also reviewed in representation](#representation-2503-19545v1)

<a id="context-2606-00124v1"></a>

### Mahmoud Mannes · 2026-05-28 · preprint posted

[Positional Encodings Anchor Spatial Structure in Vision Transformers: A Geometric Perspective on Robustness](https://arxiv.org/abs/2606.00124v1)

Mannes compared spatial organization in transformers with and without several positional encodings under disruptive shifts. The preprint reports that positional references stabilized representations during content disruption.

**Transfer limit** · Representation stability during perturbation is distinct from accuracy at a membrane. This cautions against inferring that all positional structure is detrimental.

[arxiv 2606.00124v1](context/rounds/edge-reliability/searches/transformer-crop-position.json)

<a id="context-2606-08132v1"></a>

### Oguzhan Ercan · 2026-06-06 · preprint posted

[Phase Marginalization for Patch-Grid Instability in Vision Transformers](https://arxiv.org/abs/2606.08132v1)

Ercan compared four aligned patch-grid phases against four generic shifts under matched inference cost in Cityscapes. The preprint reports +0.31 mean IoU over its strongest generic comparator in the authors' units. Eight phases gave little additional change over four.

**Transfer limit** · The present 112-pixel step equals eight complete 14-pixel tokens. It does not vary the patch phase. The reported magnitude is not a projected gain here.

[arxiv 2606.08132v1](context/rounds/edge-reliability/searches/transformer-crop-position.json) · [Compare central and peripheral predictions before blending](agenda.md#unblended-core-errors)

<a id="context-2607-18990v1"></a>

### Federico Carrara et al. · 2026-07-21 · preprint posted

[SWITi: Quantifying and Reducing Tiling Artifacts with Sliding Window Inner Tiling](https://arxiv.org/abs/2607.18990v1)

Carrara and colleagues used shifted overlap and compared gradient distributions at tile seams against surrounding content using permutation tests. The preprint reports weaker seams and improved reconstruction on fluorescence image splitting datasets.

**Transfer limit** · The applications include posterior samples. A deterministic TEM segmentation score is a different quantity. A seam-gradient check here would be an adaptation.

[arxiv 2607.18990v1](context/searches/patch-blending.json) · [Check whether the seam moves when cores overlap](agenda.md#moving-seam)

## Contrast and physical scale

Why does local brightness scaling help native statistics but fail to add value beside a frozen encoder? Can the effects of acquisition appearance and digital sampling be separated?

The strongest counterevidence is that midrank beat centering on both grids and substantially recovered the deficient field. Equal-area recovery was identical across transformations, leaving weak local ranking plausible. The earlier aggregate gain reversed after removing one region. Joint prediction also lacked clear superiority over direct utility in the reported reference comparison. Outside tasks supply no transferable effect size. Existing drawings support a controlled sensitivity experiment only. Undrawn pixels have unknown class, and the two grids share acquisitions.

[Review](robustness/README.md) · [Queries](robustness/queries.json) · [All screening decisions](robustness/screening.json)

<a id="robustness-21077885"></a>

### Sintorn, I-M et al. · 2010-12 · journal issue

[Gradient based intensity normalization.](https://doi.org/10.1111/j.1365-2818.2010.03415.x)

Sintorn and colleagues compared ordinary histogram matching with normalization using gray values and gradients across images with varying object densities. The gradient-informed method was more robust when the number or size of objects changed.

**Transfer limit** · Object density in cellular screening is only an analogy for tissue coverage. The abstract supplies no membrane segmentation effect. This previously screened paper motivates a separate test of spatial weighting.

[pubmed 21077885](robustness/rounds/encoder-intensities/searches/microscopy-density.json) · [Does weighting gray levels by local gradient reduce sensitivity to tissue coverage?](agenda.md#gradient-histogram)

<a id="robustness-21674772"></a>

### Dima, Alden A et al. · 2011-06-14 · electronic publication

[Comparison of segmentation algorithms for fluorescence microscopy images of cells.](https://doi.org/10.1002/cyto.a.21079)

Dima and colleagues compared nine fluorescence cell segmentation algorithms across two cell lines and five imaging conditions. Segmentation accuracy varied with edge sharpness and cell geometry.

**Transfer limit** · Sharp edges can be unrelated to a faint membrane. Gradient weighting could favor competing boundaries, so any test needs a control for spatial correspondence and a faint-site endpoint.

[pubmed 21674772](robustness/rounds/encoder-intensities/searches/clipping-quantization.json) · [Does weighting gray levels by local gradient reduce sensitivity to tissue coverage?](agenda.md#gradient-histogram)

<a id="robustness-30579766"></a>

### Jacobsen, Nina et al. · 2018-12-20 · electronic publication

[Analysis of intensity normalization for optimal segmentation performance of a fully convolutional neural network.](https://doi.org/10.1016/j.zemedi.2018.11.004)

Jacobsen and colleagues trained a 3D convolutional network separately with four intensity preparations for cerebellum segmentation in MRI. The methods had similar Dice on known data. Histogram equalization outperformed unit-distribution methods on unseen data. The optimal linear adjustment varied by input.

**Transfer limit** · Equalization differs from matching a training histogram. Per-image optimization against validation outcomes is unavailable in a prospective comparison. These models also learned their encoders.

[pubmed 30579766](robustness/rounds/encoder-intensities/searches/histogram-versus-linear.json)

<a id="robustness-31019546"></a>

### Cao, Lei et al. · 2019-03-25 · electronic publication

[Automatic Segmentation of Pathological Glomerular Basement Membrane in Transmission Electron Microscopy Images with Random Forest Stacks.](https://doi.org/10.1155/2019/1684218)

Cao and colleagues pooled renal TEM examples from different gray ranges and combined predictions from intensity-specific forests. The authors report segmentation across varied membrane appearances. The two approaches change how training examples and specialist predictions are combined.

**Transfer limit** · The abstract gives no effect of changing a frozen encoder input. Phase 2 already covers this work and the expert choice between candidate masks.

[pubmed 31019546](robustness/searches/tem-basement.json) · [Test brightness alignment at the encoder input](agenda.md#encoder-alignment)

<a id="robustness-2009-12570v1"></a>

### Enrico Pomarico et al. · 2020-09-26 · preprint posted

[Quantifying the effect of image compression on supervised learning applications in optical microscopy](https://arxiv.org/abs/2009.12570v1)

Pomarico and colleagues compared cell segmentation measurements under bit reduction and compression with variability estimated from calibrated optical sensor noise. Some object and image measurements changed by up to 15% after 16-to-8-bit conversion or JPEG compression. Lossless compression preserved the expected spread.

**Transfer limit** · The preprint's endpoints differ from mean Dice. Its optical sensor calibration and conversion settings cannot estimate our gray-level mapping loss. Report local outcomes alongside field scores.

[arxiv 2009.12570v1](robustness/rounds/encoder-intensities/searches/clipping-quantization.json)

<a id="robustness-34072131"></a>

### Mahbod, Amirreza et al. · 2021-05-27 · electronic publication

[Investigating the Impact of the Bit Depth of Fluorescence-Stained Images on the Performance of Deep Learning-Based Nuclei Instance Segmentation.](https://doi.org/10.3390/diagnostics11060967)

Mahbod and colleagues compared 8-bit and 16-bit fluorescence images for learned nuclei segmentation in mouse tissues and another public dataset. The authors obtained similar segmentation performance at the two bit depths.

**Transfer limit** · This is evidence against assuming every loss of intensity resolution impairs segmentation. A nonuniform mapping of already 8-bit images can still suppress a faint local feature.

[pubmed 34072131](robustness/rounds/encoder-intensities/searches/clipping-quantization.json)

<a id="robustness-2111-13410v3"></a>

### Zehui Liao et al. · 2021-11-26 · preprint posted

[Modeling Annotator Preference and Stochastic Annotation Error for Medical Image Segmentation](https://arxiv.org/abs/2111.13410v3)

Screened for the centered follow-up. Distinguishes systematic annotation preferences from stochastic errors, informing interpretation of incomplete drawings.

**Transfer limit** · The strongest counterevidence is that midrank beat centering on both grids and substantially recovered the deficient field. Equal-area recovery was identical across transformations, leaving weak local ranking plausible. The earlier aggregate gain reversed after removing one region. Joint prediction also lacked clear superiority over direct utility in the reported reference comparison. Outside tasks supply no transferable effect size. Existing drawings support a controlled sensitivity experiment only. Undrawn pixels have unknown class, and the two grids share acquisitions.

[arxiv 2111.13410v3](../cycles/verified-field-calibration/centering/followup/search-2.json) · [Does detector displacement persist conditional on tissue class? In independent regions, obtain blinded exhaustive annotations and repeat acquisitions of identical tissue under randomized imaging conditions. Compare frozen baseline, median subtraction and midrank at training-only cutoffs. Test whether foreground and background distributions shift together within paired acquisitions while independently varying tissue prevalence across fields. Require improved held-region Dice without recall or omission deterioration.](agenda.md#after-five-verified-centering)

<a id="robustness-35753105"></a>

### Franco-Barranco, Daniel et al. · 2022-06-14 · electronic publication

[Deep learning based domain adaptation for mitochondria segmentation on EM volumes.](https://doi.org/10.1016/j.cmpb.2022.106949)

Franco-Barranco and colleagues tested image style transfer, self-supervised pretraining and multitask learning across three mitochondrial EM datasets. The authors report better cross-dataset segmentation than baseline approaches and study a stopping rule based on source morphology.

**Transfer limit** · The methods can use unlabelled target data. Fitting on a held-out acquisition is outside the lung protocol. The abstract does not rank simple input mappings.

[pubmed 35753105](robustness/searches/em-transfer.json)

<a id="robustness-35877646"></a>

### Gutiérrez Pérez, José Carlos et al. · 2022-07-20 · electronic publication

[StainCUT: Stain Normalization with Contrastive Learning.](https://doi.org/10.3390/jimaging8070202)

StainCUT trains a contrastive style mapping. The authors tested laboratory transfer for lymph-node metastasis segmentation and examined normalization at training and inference. Normalization helped segmentation in the reported cross-laboratory comparison.

**Transfer limit** · The learned color transformation and histology target differ from a deterministic gray-level transformation. The abstract does not identify the better application stage.

[pubmed 35877646](robustness/searches/microscopy-intensity.json) · [Test brightness alignment at the encoder input](agenda.md#encoder-alignment)

<a id="robustness-2305-02569v1"></a>

### Yuxiang An et al. · 2023-05-04 · preprint posted

[Unsupervised Domain Adaptation for Neuron Membrane Segmentation based on Structural Features](https://arxiv.org/abs/2305.02569v1)

An and colleagues combined structural feature weighting, resolution adjustment by super-resolution and feature decomposition for neuron membrane transfer. The preprint reports effective adaptation in two neuronal membrane applications.

**Transfer limit** · Three changes make a resolution-only effect unidentified from the abstract. Neuronal boundaries differ from lung basal lamina. Generating high-frequency structure would compromise the interpretation of a tissue profile.

[arxiv 2305.02569v1](robustness/searches/tem-contrast.json) · [Separate encoder working pitch from loss of fine detail](agenda.md#encoder-pitch) · [Also reviewed in representation](#representation-2305-02569v1) · [Also reviewed in prompting](#prompting-2305-02569v1)

<a id="robustness-2307-03827v1"></a>

### Abdollah Ghazvanchahi et al. · 2023-07-07 · preprint posted

[Effect of Intensity Standardization on Deep Learning for WML Segmentation in Multi-Centre FLAIR MRI](https://arxiv.org/abs/2307.03827v1)

Ghazvanchahi and colleagues trained on 60 FLAIR MRI volumes and compared raw images, four standardizations and an ensemble on 128 volumes from three other cohorts. A sequence-specific method and the ensemble led. The advantage of the sequence-specific method over raw images was smaller at low lesion burden.

**Transfer limit** · The preprint provides a counterexample to a universally best histogram method. Lesion burden differs from membrane contrast and cannot supply a TEM effect size.

[arxiv 2307.03827v1](robustness/rounds/encoder-intensities/searches/histogram-versus-linear.json)

<a id="robustness-2311-06552v1"></a>

### Michael Yeung et al. · 2023-11-11 · preprint posted

[Stain Consistency Learning: Handling Stain Variation for Automatic Digital Pathology Segmentation](https://arxiv.org/abs/2311.06552v1)

Yeung and colleagues compared ten strategies for stain variation across two cell and nuclei segmentation tasks. Conventional normalization performed similarly or worse, whereas the authors reported gains under augmentation or adversarial approaches.

**Transfer limit** · This is conflicting evidence in stained light microscopy. It supports retaining an unchanged comparator and supplies no expected TEM effect size.

[arxiv 2311.06552v1](robustness/searches/microscopy-intensity.json) · [Test brightness alignment at the encoder input](agenda.md#encoder-alignment)

<a id="robustness-2406-02077v3"></a>

### Desislav Ivanov et al. · 2024-06-04 · preprint posted

[Multi-target stain normalization for histology slides](https://arxiv.org/abs/2406.02077v3)

Ivanov and colleagues used multiple reference images for stain normalization before colorectal nuclei segmentation. The preprint reports better generalization on external data when multiple references represent different appearances.

**Transfer limit** · The experiment concerns color histology. An equal-region gray-level reference for TEM would be a new adaptation.

[arxiv 2406.02077v3](robustness/searches/microscopy-intensity.json) · [Test brightness alignment at the encoder input](agenda.md#encoder-alignment)

<a id="robustness-39423020"></a>

### Kreinin, Yuri et al. · 2024-11-04 · journal issue

[High-fidelity Image Restoration of Large 3D Electron Microscopy Volume.](https://doi.org/10.1093/mam/ozae098)

Kreinin and colleagues restored artifacts in volume electron microscopy of a microwasp head and assessed preservation of relative contrast. The authors describe distortion of biological contrast by adaptive equalization and report preserving it with their restoration pipeline.

**Transfer limit** · The endpoint was restoration. A field-wide monotone map differs from adaptive equalization. This previously screened study motivates checking local contrast and retaining the original pixels for scoring.

[pubmed 39423020](robustness/rounds/encoder-intensities/searches/em-contrast-correction.json)

<a id="robustness-2602-08505v2"></a>

### Caterina Fuster-Barcel'o et al. · 2026-02-09 · preprint posted

[Are Vision Foundation Models Foundational for Electron Microscopy Image Segmentation?](https://arxiv.org/abs/2602.08505v2)

Fuster-Barceló and Uhlmann compared frozen and low-rank-adapted backbones under separate and joint training on two EM mitochondria datasets. Low-rank updates helped within datasets, yet joint training substantially degraded segmentation across the evaluated backbones. The authors observed a persistent feature mismatch.

**Transfer limit** · This preprint does not assign the mismatch to brightness. Dataset identity can also capture tissue, preparation and sampling. Phase 2 cites the earlier version.

[arxiv 2602.08505v2](robustness/searches/em-encoder.json) · [Test brightness alignment at the encoder input](agenda.md#encoder-alignment) · [Also reviewed in representation](#representation-2602-08505v2) · [Also reviewed in prompting](#prompting-2602-08505v2)

<a id="robustness-42039458"></a>

### Zou, Anqi et al. · 2026-04-17 · electronic publication

[Deep Learning Enables Automated Segmentation and Quantification of Ultrastructure from Transmission Electron Microscopy Images.](https://doi.org/10.1101/2025.11.05.686793)

The TEAMKidney preprint combines self-training with panoptic segmentation across species, instruments and magnifications in a collection of 12,991 renal TEM images. The authors report improved segmentation and agreement with expert measurements for glomerular structures.

**Transfer limit** · The dataset, supervision and model all differ from the small lung collection. The listed DOI identifies a preprint. Its PubMed and bioRxiv records describe the same work.

[pubmed 42039458](robustness/searches/tem-basement.json) · [Separate encoder working pitch from loss of fine detail](agenda.md#encoder-pitch)

<a id="robustness-2607-20028v2"></a>

### Oliver Mills et al. · 2026-07-22 · preprint posted

[A Systematic Benchmark of Intensity Normalisation Methods for 3D Knee MRI Segmentation and Cross-Domain Generalisability](https://arxiv.org/abs/2607.20028v2)

Mills and colleagues compared seven intensity preparations for 3D U-Net segmentation of knee MRI, training on IWOAI and testing internally and on SKM-TEA. Z-score scaling, Nyúl matching and adaptive equalization were among the more robust methods. Their differences were small relative to the loss between datasets.

**Transfer limit** · This MRI preprint gives no unique advantage to nonlinear mapping. Keep an affine comparator with the same training reference.

[arxiv 2607.20028v2](robustness/rounds/encoder-intensities/searches/histogram-versus-linear.json)

<a id="robustness-42897196"></a>

### Ferreira, Mariana G et al. · 2026-09-18 · electronic publication

[ReScale4DL: balancing pixel and contextual information for enhanced bioimage segmentation.](https://doi.org/10.1038/s41467-026-77930-1)

Ferreira and colleagues trained segmentation architectures on microscopy datasets resampled to different resolutions and compared them with training at native resolution. Some lower-resolution settings improved segmentation while others lost accuracy. Training resolution and context both matter to the comparison.

**Transfer limit** · The endpoint is mean IoU on other microscopy tasks. A benefit after retraining does not predict a benefit from changing only inference resolution in lung TEM.

[pubmed 42897196](robustness/searches/em-pitch.json) · [Separate encoder working pitch from loss of fine detail](agenda.md#encoder-pitch)

<a id="robustness-2611-14279v1"></a>

### Shaokai Wu et al. · 2026-11-10 · preprint posted

[AutoThreshold: Joint Confusion-Profile Learning for Adaptive Mask Binarization](https://arxiv.org/abs/2611.14279v1)

Screened for the centered follow-up. Explicitly connects foreground and background score mass to threshold-dependent confusion counts and competing decision policies.

**Transfer limit** · The strongest counterevidence is that midrank beat centering on both grids and substantially recovered the deficient field. Equal-area recovery was identical across transformations, leaving weak local ranking plausible. The earlier aggregate gain reversed after removing one region. Joint prediction also lacked clear superiority over direct utility in the reported reference comparison. Outside tasks supply no transferable effect size. Existing drawings support a controlled sensitivity experiment only. Undrawn pixels have unknown class, and the two grids share acquisitions.

[arxiv 2611.14279v1](../cycles/verified-field-calibration/centering/followup/search-2.json) · [Does detector displacement persist conditional on tissue class? In independent regions, obtain blinded exhaustive annotations and repeat acquisitions of identical tissue under randomized imaging conditions. Compare frozen baseline, median subtraction and midrank at training-only cutoffs. Test whether foreground and background distributions shift together within paired acquisitions while independently varying tissue prevalence across fields. Require improved held-region Dice without recall or omission deterioration.](agenda.md#after-five-verified-centering)

<a id="robustness-40233733"></a>

### Curti, Nico et al. · Undated · date basis unavailable

[Glomerular Basement Membrane Thickness Estimation and Stratification via Active Semi-Supervised Learning Model.](https://doi.org/10.1159/000542658)

Curti and colleagues applied active semi-supervised segmentation and a separate thickness measurement pipeline to renal TEM. The study evaluated 42 biopsies. It reports robustness across contrast and magnification and an R² of 0.85 for thickness against manual measurements.

**Transfer limit** · A thickness association cannot quantify segmentation performance at low contrast. The abstract gives no controlled per-magnification Dice effect.

[pubmed 40233733](robustness/searches/tem-basement.json)

## Continuity and measurement

Can a change that improves membrane overlap also preserve the drawn course and the original image evidence used for measurement?

The strongest local counterevidence is that better intensity prediction coincided with worse transition support, and the reverse also occurred. Only 18 of 52 windows supported the previous common comparison. Continuity may genuinely recover obscured structure. Beam orientation changes fine-structure visibility, and serial sectioning can lose material (13242595), so even serial continuity is an imperfect anatomical reference. Neural reconstruction results supply neither lung-specific accuracy nor transferable effect sizes. Existing drawings cannot establish neighbour identity or label undrawn tissue as negative.

[Review](morphology/README.md) · [Queries](morphology/queries.json) · [All screening decisions](morphology/screening.json)

<a id="morphology-13242595"></a>

### WILLIAMS, R C et al. · 1955-07-25 · journal issue

[Interpretation of electron micrographs of single and serial sections.](https://pubmed.ncbi.nlm.nih.gov/13242595/)

Screened for the sloping follow-up. Truncated abstract explicitly reports orientation-dependent fine structure visibility and evidence of material loss between sections.

**Transfer limit** · The strongest local counterevidence is that better intensity prediction coincided with worse transition support, and the reverse also occurred. Only 18 of 52 windows supported the previous common comparison. Continuity may genuinely recover obscured structure. Beam orientation changes fine-structure visibility, and serial sectioning can lose material (13242595), so even serial continuity is an imperfect anatomical reference. Neural reconstruction results supply neither lung-specific accuracy nor transferable effect sizes. Existing drawings cannot establish neighbour identity or label undrawn tissue as negative.

[pubmed 13242595](../cycles/flank-boundaries/boundaries/followup/search-2.json) · [Does slope-based selection preferentially recover the intended structure when adjacent dark tissue competes for the same boundaries? Prospectively sample independent fields with blinded anatomical tracing from serial sections. Freeze recognition, flank distances, search bounds and readout. Compare all four estimators on reserved profiles and independently assess whether predicted pairs bracket the traced structure or a neighbour. Prespecify field coverage, retain abstentions and require common comparisons in every field. A selective gain in target localization under background asymmetry would support the mechanism. Gains confined to neighbouring structures would favor the alternative.](agenda.md#after-native-flank-boundaries)

<a id="morphology-7103257"></a>

### Takaro, T et al. · 1982-08 · journal issue

[Thin alveolar epithelial partitions across connective tissue gaps in the alveolar wall of the human lung: ultrastructural observations.](https://pubmed.ncbi.nlm.nih.gov/7103257/)

Takaro and colleagues examined human alveolar walls by serial electron microscopy. In 17 of 25 specimens, some localized partitions lacked basal lamina even though an epithelial layer continued across the gap.

**Transfer limit** · These observations caution against forced reconnection. They supply no event labels for the current fields.

[pubmed 7103257](morphology/searches/lung-width.json) · [Give represented centreline locations equal training weight](agenda.md#course-weighting)

<a id="morphology-8672019"></a>

### Das, A K et al. · 1996-07 · journal issue

[Glomerular basement membrane thickness - a comparison of two methods of measurement in patients with unexplained haematuria.](https://pubmed.ncbi.nlm.nih.gov/8672019/)

Das and colleagues compared 16 selected measurements on one glomerulus with orthogonal intercepts on the same ultrathin sections in 31 biopsies. Means were 202 nm versus 282 nm, with agreement limits of −131 to −30 nm. Measuring two glomeruli improved repeatability while bias persisted.

**Transfer limit** · Sampling and estimator changed together. The magnitude of the bias cannot be transferred to a lung band.

[pubmed 8672019](morphology/searches/intercept-bias.json) · [Measure how normal direction affects apparent edge spacing](agenda.md#profile-direction)

<a id="morphology-18834903"></a>

### Mishchenko, Yuriy · 2008-09-12 · electronic publication

[Automation of 3D reconstruction of neural tissue from large volume of conventional serial section transmission electron micrographs.](https://pubmed.ncbi.nlm.nih.gov/18834903/)

Screened for the sloping follow-up. Describes contour completion, cross-section linking and human proofreading in densely packed biological TEM tissue, directly informing continuity ambiguity.

**Transfer limit** · The strongest local counterevidence is that better intensity prediction coincided with worse transition support, and the reverse also occurred. Only 18 of 52 windows supported the previous common comparison. Continuity may genuinely recover obscured structure. Beam orientation changes fine-structure visibility, and serial sectioning can lose material (13242595), so even serial continuity is an imperfect anatomical reference. Neural reconstruction results supply neither lung-specific accuracy nor transferable effect sizes. Existing drawings cannot establish neighbour identity or label undrawn tissue as negative.

[pubmed 18834903](../cycles/flank-boundaries/boundaries/followup/search-2.json) · [Does slope-based selection preferentially recover the intended structure when adjacent dark tissue competes for the same boundaries? Prospectively sample independent fields with blinded anatomical tracing from serial sections. Freeze recognition, flank distances, search bounds and readout. Compare all four estimators on reserved profiles and independently assess whether predicted pairs bracket the traced structure or a neighbour. Prespecify field coverage, retain abstentions and require common comparisons in every field. A selective gain in target localization under background asymmetry would support the mechanism. Gains confined to neighbouring structures would favor the alternative.](agenda.md#after-native-flank-boundaries) · [Also reviewed in representation](#representation-18834903)

<a id="morphology-19225841"></a>

### Rangayyan, Rangaraj M et al. · 2009-02-19 · electronic publication

[Segmentation and analysis of the glomerular basement membrane in renal biopsy samples using active contours: a pilot study.](https://pubmed.ncbi.nlm.nih.gov/19225841/)

Rangayyan and colleagues combined edge processing, active contours and skeleton-based width analysis on 34 renal TEM images from six patients. The pilot reports a width error of 36 ± 11 nm against pathologist measurements.

**Transfer limit** · The abstract does not describe an independent held-out split or isolate the active contour contribution.

[pubmed 19225841](morphology/searches/basement-segmentation.json)

<a id="morphology-19646774"></a>

### Wu, Hai-Shan et al. · 2009-07-30 · electronic publication

[A semi-automatic algorithm for measurement of basement membrane thickness in kidneys in electron microscopy images.](https://pubmed.ncbi.nlm.nih.gov/19646774/)

Wu and colleagues straightened a manually indicated renal membrane centreline and fitted separate edge envelopes on its two sides. The method estimated mean width from enclosed area divided by centreline length.

**Transfer limit** · Reference points are human supplied. The abstract reports no numeric comparison or automatic localization performance.

[pubmed 19646774](morphology/searches/renal-agreement.json) · [Measure how normal direction affects apparent edge spacing](agenda.md#profile-direction)

<a id="morphology-19760293"></a>

### Kamenetsky, Ilya et al. · 2009-09-04 · electronic publication

[Analysis of the glomerular basement membrane in images of renal biopsies using the split-and-merge method: a pilot study.](https://pubmed.ncbi.nlm.nih.gov/19760293/)

Kamenetsky and colleagues combined semiautomatic split-and-merge segmentation, morphology and skeleton width analysis on 34 renal TEM images from six patients. The reported error against a pathologist was 12 ± 9 nm.

**Transfer limit** · The authors and sample sizes overlap the active contour study. A paired head-to-head comparison cannot be inferred. The conference version has the same results.

[pubmed 19760293](morphology/searches/renal-agreement.json)

<a id="morphology-1503-05430v3"></a>

### Toufiq Parag · 2015-03-18 · preprint posted

[What Properties are Desirable from an Electron Microscopy Segmentation Algorithm](https://arxiv.org/abs/1503.05430v3)

Screened for the overlap-course follow-up. Asymmetric training costs for EM merges and splits illustrate competing structural errors. Neuronal correction priorities may differ.

**Transfer limit** · Training precision matching tests sensitivity to operating point. It cannot cleanly separate calibration from ranking because validation precision may drift and a single precision target does not characterize the ranking. Thresholds alone cannot alter equal-area R, F or P. These five reused regions provide no independent validation.

[arxiv 1503.05430v3](../cycles/model-investigations/continuations/five-course-weighting/search-1.json) · [Also reviewed in classifier](#classifier-1503-05430v3)

<a id="morphology-1709-02974v4"></a>

### Jan Funke et al. · 2017-09-09 · preprint posted

[Large Scale Image Segmentation with Structured Loss based Deep Learning for Connectome Reconstruction](https://arxiv.org/abs/1709.02974v4)

Screened for the overlap-course follow-up. Structured MALIS affinity training targets EM connectivity errors. Agglomeration complicates attribution to training alone.

**Transfer limit** · Training precision matching tests sensitivity to operating point. It cannot cleanly separate calibration from ranking because validation precision may drift and a single precision target does not characterize the ranking. Thresholds alone cannot alter equal-area R, F or P. These five reused regions provide no independent validation.

[arxiv 1709.02974v4](../cycles/model-investigations/continuations/five-course-weighting/search-2.json) · [Training proposal · overlap-course](agenda.md#method-five-course-weighting)

<a id="morphology-29993396"></a>

### Yan, Zengqiang et al. · 2018-04-19 · electronic publication

[Joint Segment-Level and Pixel-Wise Losses for Deep Learning Based Retinal Vessel Segmentation.](https://pubmed.ncbi.nlm.nih.gov/29993396/)

Yan and colleagues added segment-level supervision of thin retinal vessel thickness to the usual pixel loss. They report gains over pixel loss alone with both shallow and deep networks. The abstract provides no magnitude for this contrast.

**Transfer limit** · The networks learned new features and used vessel thickness supervision. A painted lung course provides location information without reliable anatomical thickness.

[pubmed 29993396](morphology/rounds/missed-course/searches/pixel-weighting.json)

<a id="morphology-30483069"></a>

### Plaza, Stephen M et al. · 2018-11-13 · electronic publication

[Analyzing Image Segmentation for Connectomics.](https://pubmed.ncbi.nlm.nih.gov/30483069/)

Screened for the overlap-course follow-up. EM evaluation shows conventional metrics can obscure downstream errors and supports complementary structural diagnostics.

**Transfer limit** · Training precision matching tests sensitivity to operating point. It cannot cleanly separate calibration from ranking because validation precision may drift and a single precision target does not characterize the ranking. Thresholds alone cannot alter equal-area R, F or P. These five reused regions provide no independent validation.

[pubmed 30483069](../cycles/model-investigations/continuations/five-course-weighting/search-1.json) · [Also reviewed in representation](#representation-30483069)

<a id="morphology-1905-10535v2"></a>

### Constantin Pape et al. · 2019-05-25 · preprint posted

[Leveraging Domain Knowledge to Improve Microscopy Image Segmentation with Lifted Multicuts](https://arxiv.org/abs/1905.10535v2)

Screened for the overlap-course follow-up. Long-range graph constraints improved EM instance segmentation. This indirectly supports route context through inference rather than loss design.

**Transfer limit** · Training precision matching tests sensitivity to operating point. It cannot cleanly separate calibration from ranking because validation precision may drift and a single precision target does not characterize the ranking. Thresholds alone cannot alter equal-area R, F or P. These five reused regions provide no independent validation.

[arxiv 1905.10535v2](../cycles/model-investigations/continuations/five-course-weighting/search-2.json)

<a id="morphology-1909-09872v2"></a>

### Kisuk Lee et al. · 2019-09-21 · preprint posted

[Learning and Segmenting Dense Voxel Embeddings for 3D Neuron Reconstruction](https://arxiv.org/abs/1909.09872v2)

Screened for the overlap-course follow-up. EM metric embeddings and repulsive edges improved thin-object segmentation, yet systematic self-contact splits required agglomeration.

**Transfer limit** · Training precision matching tests sensitivity to operating point. It cannot cleanly separate calibration from ranking because validation precision may drift and a single precision target does not characterize the ranking. Thresholds alone cannot alter equal-area R, F or P. These five reused regions provide no independent validation.

[arxiv 1909.09872v2](../cycles/model-investigations/continuations/five-course-weighting/search-2.json) · [Training proposal · overlap-course](agenda.md#method-five-course-weighting)

<a id="morphology-2002-01036v1"></a>

### Thanuja D. Ambegoda et al. · 2020-02-03 · preprint posted

[Efficient 2D neuron boundary segmentation with local topological constraints](https://arxiv.org/abs/2002.01036)

Ambegoda and Cook constrained neuronal boundaries to be continuous when refining probability maps from 2D electron microscopy. The authors report fewer topology errors by completing gaps.

**Transfer limit** · The intended neuronal boundary has an explicit continuity assumption. Real lung apertures make that assumption unsafe here.

[arxiv 2002.01036v1](morphology/searches/em-continuity.json) · [Also reviewed in representation](#representation-2002-01036v1)

<a id="morphology-2003-07311v7"></a>

### Suprosanna Shit et al. · 2020-03-16 · preprint posted

[clDice -- A Novel Topology-Preserving Loss Function for Tubular Structure Segmentation](https://arxiv.org/abs/2003.07311)

Shit and colleagues evaluated a skeleton and mask overlap objective on five public thin-structure datasets. They report improvements in graph similarity, connectivity and volumetric scores when training with soft-clDice.

**Transfer limit** · The results concern neural networks and tubular targets. A high score alone cannot certify a particular course in these fields.

[arxiv 2003.07311v7](morphology/searches/thin-paths.json)

<a id="morphology-2007-10033v1"></a>

### Boris Shirokikh et al. · 2020-07-20 · preprint posted

[Universal Loss Reweighting to Balance Lesion Size Inequality in 3D Medical Image Segmentation](https://arxiv.org/abs/2007.10033)

Shirokikh and colleagues weighted voxels inversely to lesion volume on CT and MR images and compared several losses and weighting schemes. The preprint reports improved lesion detection with retained delineation quality. The abstract supplies no magnitude for the benefit.

**Transfer limit** · Here the unit is a represented skeleton site within a drawing. A long connected course can retain more total weight than a short one.

[arxiv 2007.10033v1](morphology/rounds/missed-course/searches/size-bias.json)

<a id="morphology-33969487"></a>

### Chen, Yibing et al. · 2021-05-31 · electronic publication

[Vessel segmentation from volumetric images: a multi-scale double-pathway network with class-balanced loss at the voxel level.](https://pubmed.ncbi.nlm.nih.gov/33969487/)

Chen and colleagues compared voxel class balancing with conventional losses for vessel segmentation on cardiac CTA and cerebral MRA. The abstract reports higher sensitivity and Dice under class-balanced versions of focal and Dice losses on both datasets.

**Transfer limit** · Class rebalancing can produce the same apparent gain. Preserve positive and unmarked mass separately within every training field.

[pubmed 33969487](morphology/rounds/missed-course/searches/width-weighting.json)

<a id="morphology-2107-12978v2"></a>

### Brennan Nichyporuk et al. · 2021-07-27 · preprint posted

[Optimizing Operating Points for High Performance Lesion Detection and Segmentation Using Lesion Size Reweighting](https://arxiv.org/abs/2107.12978)

Nichyporuk and colleagues investigated lesion-size reweighting and the detection operating point on multiple sclerosis images from multiple centres. The preprint reports that changing a cutoff to recover more lesions tends to oversegment larger ones and that size reweighting improves the trade-off.

**Transfer limit** · The abstract provides no controlled effect size. Check precision and whole-mask Dice alongside the length omitted on the reference.

[arxiv 2107.12978v2](morphology/rounds/missed-course/searches/class-calibration.json)

<a id="morphology-34387014"></a>

### Uner, Meral et al. · 2021-08-12 · electronic publication

[Quality assurance: Evaluation and comparison of methods for electron microscopic measurement of GBM width and the effect of in-lab calibration in diagnostic renal pathology.](https://pubmed.ncbi.nlm.nih.gov/34387014/)

Uner and colleagues compared five microscope and software measurement approaches on 14 human renal biopsies. Three paired comparisons showed significant differences in measured width.

**Transfer limit** · The abstract does not isolate a particular segmentation method or a transferable correction.

[pubmed 34387014](morphology/searches/renal-agreement.json) · [Measure how normal direction affects apparent edge spacing](agenda.md#profile-direction)

<a id="morphology-35012461"></a>

### Viana, Débora Leal et al. · 2022-01-10 · electronic publication

[A comparative study of human glomerular basement membrane thickness using direct measurement and orthogonal intercept methods.](https://pubmed.ncbi.nlm.nih.gov/35012461/)

Viana and colleagues compared direct and orthogonal-intercept width estimates in 38 kidney biopsy patients. Direct estimates were higher before correction. Correcting for non-perpendicular sectioning gave mean values of 289 nm versus 287 nm by orthogonal intercepts.

**Transfer limit** · A two-dimensional image-plane normal does not recover the section angle. The renal correction factor is not established for lung.

[pubmed 35012461](morphology/searches/renal-agreement.json) · [Measure how normal direction affects apparent edge spacing](agenda.md#profile-direction)

<a id="morphology-36474089"></a>

### Yeung, Michael et al. · 2022-12-06 · electronic publication

[Calibrating the Dice Loss to Handle Neural Network Overconfidence for Biomedical Image Segmentation.](https://pubmed.ncbi.nlm.nih.gov/36474089/)

Yeung and colleagues compared Dice and DSC++ losses on six datasets and varied softmax cutoffs. They report improved probability calibration with DSC++ and demonstrate how threshold choice shifts precision and recall.

**Transfer limit** · Training-set Dice maximization selects an operating point. It provides no evidence of probability calibration or of an improvement from weighting locations.

[pubmed 36474089](morphology/rounds/missed-course/searches/class-calibration.json)

<a id="morphology-38544244"></a>

### Cabezas, Mariano et al. · 2024-03-20 · electronic publication

[An Analysis of Loss Functions for Heavily Imbalanced Lesion Segmentation.](https://pubmed.ncbi.nlm.nih.gov/38544244/)

Cabezas and colleagues held a 3D U-Net architecture fixed while comparing losses on two public brain lesion datasets. Weighted losses performed similarly on average even though emphasizing foreground gradients improved true positive segmentation.

**Transfer limit** · Foreground weighting and within-foreground location weighting answer different questions. Foreground recovery alone does not establish an overall segmentation gain.

[pubmed 38544244](morphology/rounds/missed-course/searches/size-bias.json)

<a id="morphology-2404-03010v2"></a>

### Yannick Kirchhoff et al. · 2024-04-03 · preprint posted

[Skeleton Recall Loss for Connectivity Conserving and Resource Efficient Segmentation of Thin Tubular Structures](https://arxiv.org/abs/2404.03010)

Kirchhoff and colleagues targeted skeleton recall in thin-structure training on five public datasets. The authors report improved topology preservation at lower computational cost than other topology losses.

**Transfer limit** · This is a motivation for testing training emphasis. It does not establish the proposed weighting effect with a linear classifier.

[arxiv 2404.03010v2](morphology/searches/thin-paths.json) · [Give represented centreline locations equal training weight](agenda.md#course-weighting) · [Also reviewed in classifier](#classifier-2404-03010v2)

<a id="morphology-2404-18539v2"></a>

### Chuni Liu et al. · 2024-04-29 · preprint posted

[Enhancing Boundary Segmentation for Topological Accuracy with Skeleton-based Methods](https://arxiv.org/abs/2404.18539)

Liu and colleagues combined skeleton-derived weighting and a boundary correction term for reticular segmentations including neuronal electron microscopy. They report improved topological consistency across three datasets against 13 methods.

**Transfer limit** · The abstract cannot attribute the improvement to weighting alone and does not establish a lung Dice effect.

[arxiv 2404.18539v2](morphology/searches/em-continuity.json) · [Give represented centreline locations equal training weight](agenda.md#course-weighting) · [Also reviewed in representation](#representation-2404-18539v2) · [Also reviewed in classifier](#classifier-2404-18539v2)

<a id="morphology-2406-13128v2"></a>

### Joao Pedro Parella et al. · 2024-06-19 · preprint posted

[Evaluation of Blood Vessel Segmentation Methods on Hard-to-Detect Vascular Structures](https://arxiv.org/abs/2406.13128)

Parella and colleagues measured the contrast of each vessel relative to its surroundings across 16 methods and six 2D datasets. In this preprint, recall at low-salience sites was typically about 20 percentage points below overall recall.

**Transfer limit** · A faint site can still have many painted pixels. Reweighting by how many samples represent each site may leave low-contrast errors unchanged.

[arxiv 2406.13128v2](morphology/rounds/missed-course/searches/width-weighting.json)

<a id="morphology-2410-18684v1"></a>

### Alexander Jaus et al. · 2024-10-24 · preprint posted

[Every Component Counts: Rethinking the Measure of Success for Medical Semantic Segmentation in Multi-Instance Segmentation Tasks](https://arxiv.org/abs/2410.18684)

Jaus and colleagues evaluated predictions locally around matched connected components in multi-instance segmentation. The preprint shows how large components can dominate overlap scores and uses equal weight per component to reveal local failures.

**Transfer limit** · This is an evaluation method. A reference chain can split at a branch, so averaging chain maxima differs from an equal-component or length-weighted measure.

[arxiv 2410.18684v1](morphology/rounds/missed-course/searches/size-bias.json)

<a id="morphology-2412-14619v1"></a>

### Alexander H. Berger et al. · 2024-12-19 · preprint posted

[Pitfalls of topology-aware image segmentation](https://arxiv.org/abs/2412.14619)

Berger and colleagues examined the effect of connectivity conventions, annotated topology and metrics on evaluation. The authors report changes to method rankings from these choices.

**Transfer limit** · The abstract supplies no numerical correction and does not establish which gaps in a particular drawing are anatomical.

[arxiv 2412.14619v1](morphology/searches/topology-failures.json) · [Also reviewed in context](#context-2412-14619v1)

<a id="morphology-2501-01022v3"></a>

### Anna Grim et al. · 2025-01-02 · preprint posted

[Efficient Connectivity-Preserving Instance Segmentation with Supervoxel-Based Loss Function](https://arxiv.org/abs/2501.01022v3)

Screened for the overlap-course follow-up. Supervoxel topology loss offers a trainable connectivity precedent across curvilinear segmentation benchmarks. Lung transfer remains uncertain.

**Transfer limit** · Training precision matching tests sensitivity to operating point. It cannot cleanly separate calibration from ranking because validation precision may drift and a single precision target does not characterize the ranking. Thresholds alone cannot alter equal-area R, F or P. These five reused regions provide no independent validation.

[arxiv 2501.01022v3](../cycles/model-investigations/continuations/five-course-weighting/search-2.json) · [Training proposal · overlap-course](agenda.md#method-five-course-weighting) · [Also reviewed in classifier](#classifier-2501-01022v3)

<a id="morphology-40223818"></a>

### Laudon, Aksel et al. · 2025-03-28 · electronic publication

[Digital pathology assessment of kidney glomerular filtration barrier ultrastructure in an animal model of podocytopathy.](https://pubmed.ncbi.nlm.nih.gov/40223818/)

Laudon and colleagues compared segmentation and downstream measurements in four-fold cross-validation of paired mouse kidney TEM data. Mean membrane Jaccard was 0.73 in controls and 0.85 in knockout specimens. In the latter group automated and manual foot process widths differed despite higher membrane overlap.

**Transfer limit** · Different tissues and targets limit transfer. A non-significant group difference does not prove individual agreement.

[pubmed 40223818](morphology/searches/renal-agreement.json)

<a id="morphology-40424440"></a>

### Viana da Silva, Matheus et al. · 2025-05-27 · electronic publication

[A new dataset for measuring the performance of blood vessel segmentation methods under distribution shifts.](https://pubmed.ncbi.nlm.nih.gov/40424440/)

Viana da Silva and colleagues varied the training images in VessMAP, a fluorescence microscopy vessel dataset with substantial variation in contrast, density and noise. Dice ranged from 0.59 to 0.85 across training image selections. Training on high-contrast images alone gave poor results.

**Transfer limit** · This comparison changes which images train the model. It motivates fixing images and coordinates across arms and gives no estimate for a change in row weights.

[pubmed 40424440](morphology/rounds/missed-course/searches/pixel-weighting.json)

<a id="morphology-2509-03154v1"></a>

### Karol Szustakowski et al. · 2025-09-03 · preprint posted

[Preserving instance continuity and length in segmentation through connectivity-aware loss computation](https://arxiv.org/abs/2509.03154v1)

Screened for the overlap-course follow-up. Connectivity losses reduced discontinuities under missing signal. Fluorescence axons provide indirect evidence for faint trajectories.

**Transfer limit** · Training precision matching tests sensitivity to operating point. It cannot cleanly separate calibration from ranking because validation precision may drift and a single precision target does not characterize the ranking. Thresholds alone cannot alter equal-area R, F or P. These five reused regions provide no independent validation.

[arxiv 2509.03154v1](../cycles/model-investigations/continuations/five-course-weighting/search-2.json) · [Training proposal · overlap-course](agenda.md#method-five-course-weighting) · [Also reviewed in classifier](#classifier-2509-03154v1)

<a id="morphology-2511-17146v3"></a>

### Luc Bouteille et al. · 2025-11-21 · preprint posted

[Learning to Look Closer: A New Instance-Wise Loss for Small Cerebral Lesion Segmentation](https://arxiv.org/abs/2511.17146)

Bouteille and colleagues compared component-wise losses and a baseline Dice plus cross entropy loss within the same nnU-Net framework. The preprint reports better lesion recall with little change in segmentation performance and a precision trade-off that depended on the dataset.

**Transfer limit** · Cerebral lesions are discrete objects. A gain in course recovery should still be checked against precision in every development region.

[arxiv 2511.17146v3](morphology/rounds/missed-course/searches/size-bias.json)

<a id="morphology-41742043"></a>

### Hosseini, Seyed Mohsen et al. · 2026-02-25 · electronic publication

[Dilated Balanced cross entropy loss for medical image segmentation.](https://pubmed.ncbi.nlm.nih.gov/41742043/)

Hosseini and colleagues weighted cross entropy using the size and neighborhood of dilated class masks and compared ordinary and inverse-frequency cross entropy. Their spatial loss outperformed both comparators across datasets. The abstract gives no paired effect size.

**Transfer limit** · Dilation also reweights surrounding pixels. Only sampled positives change here, and a permutation separates location from the distribution of weights.

[pubmed 41742043](morphology/rounds/missed-course/searches/class-calibration.json)

<a id="morphology-2604-24276v1"></a>

### Soumya Snigdha Kundu et al. · 2026-04-27 · preprint posted

[Instance Awareness of Multi-class Semantic Segmentation Loss Functions](https://arxiv.org/abs/2604.24276)

Kundu and colleagues compared global and component-local inverse-size weighting in a multiclass brain metastasis segmentation task. The preprint reports unstable training with global inverse weights. With local weighting, rare-class Dice rose to 0.44 ± 0.36 while detection quality fell.

**Transfer limit** · This concerns class and lesion imbalance. Equal total mass across the two arms still permits a handful of sampled sites to receive large individual weights.

[arxiv 2604.24276v1](morphology/rounds/missed-course/searches/class-calibration.json)

<a id="morphology-2605-20405v1"></a>

### Iason Skylitsis et al. · 2026-05-19 · preprint posted

[Disentangling Sampling from Training Budget in Class-Imbalanced CT Body Composition Segmentation](https://arxiv.org/abs/2605.20405)

Skylitsis and colleagues compared episodic, random and weighted sampling on 210 CT scans with additional iteration-matched comparisons. The preprint reports similar full-data Dice of 0.882, 0.878 and 0.878. A low-data advantage coincided with 12 times as many iterations. Under matched budgets, overfitting times differed.

**Transfer limit** · The study changes batches and optimizes networks. Keep the logistic solver and iteration ceiling fixed and check convergence for every fit.

[arxiv 2605.20405v1](morphology/rounds/missed-course/searches/class-calibration.json)

<a id="morphology-42469489"></a>

### R, Amarnath · 2026-07-17 · electronic publication

[Effect of Input Resolution on Retinal Vessel Segmentation Performance: An Empirical Study Across Five Datasets.](https://pubmed.ncbi.nlm.nih.gov/42469489/)

Amarnath varied input resolution for the same retinal U-Net on five datasets, tracking sensitivity by vessel width. Aggressive downsampling lowered sensitivity to thin vessels by up to 15.8 percentage points on DRIVE with relatively stable Dice. The best resolution differed by dataset.

**Transfer limit** · This comparison changes resolution. It supports paired local and whole-image evaluation without equating retinal vessel width with lung brush width.

[pubmed 42469489](morphology/rounds/missed-course/searches/width-weighting.json)

<a id="morphology-2609-04454v1"></a>

### Joselyn Romero Avila et al. · 2026-09-03 · preprint posted

[Topology-Aware Training and Spatial Diagnostics for Fiber Bundle Segmentation in Tracer Histology](https://arxiv.org/abs/2609.04454)

Romero Avila and Bintsi compared four segmentation objectives with a frozen DINOv3 encoder in macaque tracer histology. BCE-Dice led on Dice and clDice training led on bundle recall. In a separate validation comparison, combining two topology models raised sparse-bundle sensitivity from 0.818 to 0.933 and false discovery rate from 0.296 to 0.509.

**Transfer limit** · This preprint concerns axon bundles, a different encoder and different labels. The union comparison cannot be attributed to clDice alone.

[arxiv 2609.04454v1](morphology/searches/topology-failures.json) · [Give represented centreline locations equal training weight](agenda.md#course-weighting)

<a id="morphology-43083645"></a>

### Adhikary, Souraj et al. · 2026-10-27 · electronic publication

[Limitations of clDice for Evaluating Pancreatic Duct Segmentation in CT.](https://pubmed.ncbi.nlm.nih.gov/43083645/)

Adhikary and colleagues compared Dice, clDice and connected components on 235 held-out pancreatic duct CT model predictions. Of 81 masks with both overlap scores above 0.85, 51 still disagreed with the reference component count. Cleanup conventions changed the disagreement frequency.

**Transfer limit** · The reference masks were generated algorithmically. This measures disagreement in CT, with no independent anatomical adjudication.

[pubmed 43083645](morphology/searches/topology-failures.json) · [Give represented centreline locations equal training weight](agenda.md#course-weighting)

<a id="morphology-10-64898-2026-11-27-769664v1"></a>

### Freckmann, L. et al. · 2026-12-03 · preprint posted

[Where Pretrained Models Fall Short: Domain-specific Deep Learning for Mitochondria and Cristae Segmentation in Volume EM](https://doi.org/10.64898/2026.11.27.769664)

Screened for the overlap-course follow-up. EM morphometric bias persisted despite high segmentation performance. Different organelles and imaging conditions limit transfer.

**Transfer limit** · Training precision matching tests sensitivity to operating point. It cannot cleanly separate calibration from ranking because validation precision may drift and a single precision target does not characterize the ranking. Thresholds alone cannot alter equal-area R, F or P. These five reused regions provide no independent validation.

[biorxiv 10.64898/2026.11.27.769664v1](../cycles/model-investigations/continuations/five-course-weighting/search-1.json) · [Also reviewed in classifier](#classifier-10-64898-2026-11-27-769664v1)

<a id="morphology-20675608"></a>

### Wu, Hai-Shan et al. · Undated · date basis unavailable

[Segmentation and thickness measurement of glomerular basement membranes from electron microscopy images.](https://pubmed.ncbi.nlm.nih.gov/20675608/)

Wu and colleagues constrained local circles by image edges, extracted a centreline from radius peaks and averaged diameters in renal electron micrographs. The authors compared widths with manual tracing and examined boundaries visually.

**Transfer limit** · The abstract provides no paired numerical error. Kidney-specific exclusion rules cannot be assumed to identify lung edges.

[pubmed 20675608](morphology/searches/membrane-edges.json) · [Measure how normal direction affects apparent edge spacing](agenda.md#profile-direction)
