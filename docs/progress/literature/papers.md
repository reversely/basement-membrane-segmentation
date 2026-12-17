# Reviewed papers by area

26 Valency searches returned 273 records and 208 distinct source IDs. The workers retained 39 distinct IDs for 40 readings across areas. These counts use source IDs, so two versions of a study need separate screening.

Dates refer to the first availability reported by Valency. Month and year precision are preserved. These readings cover the abstracts. Follow the linked titles for the primary sources.

[Experiment proposals](agenda.md) · [Screening protocol](README.md) · [Research map](../research-map.md)

## Image context and tiling

Does overlap reduce discontinuities at tile edges, and would trusting the central part of each core preserve more of the drawn route?

Valency returned abstracts and metadata. None of these comparisons measured lung TEM segmentation with the current frozen encoder, token crop and halo. All eight papers below are new to these reviews. The proposed paired measurement has no observed result.

[Review](context/README.md) · [Queries](context/queries.json) · [All screening decisions](context/screening.json)

<a id="context-22003676"></a>

### Seyedhosseini, Mojtaba et al. · 2011 · journal issue

[Detection of neuron membranes in electron microscopy images using multi-scale context and radon-like features.](https://pubmed.ncbi.nlm.nih.gov/22003676/)

Seyedhosseini and colleagues combined Radon-like features and a multiscale representation of predictions from earlier neuron membrane classifiers. The EM study reports improved membrane detection with the full pipeline and describes how a larger neighborhood informs later classifiers.

**Transfer limit** · A staged neuron detector does not isolate the effect of overlap, the size of its contribution or a gain in lung tissue.

[pubmed 22003676](context/searches/em-context.json) · [Test the reliability of central versus peripheral core predictions](agenda.md#core-weighting)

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

[pubmed 37505461](context/searches/em-context.json) · [Check whether the seam moves when cores overlap](agenda.md#moving-seam) · [Test the reliability of central versus peripheral core predictions](agenda.md#core-weighting)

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

[arxiv 2503.19545v1](context/searches/patch-blending.json) · [Check whether the seam moves when cores overlap](agenda.md#moving-seam)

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

All Valency evidence comes from abstracts. The three directly relevant studies concern kidney TEM. Other targets, modalities, supervision and metrics differ. Only one development search tested brightness alongside the frozen encoder. Both proposals require a new scientific decision before training.

[Review](robustness/README.md) · [Queries](robustness/queries.json) · [All screening decisions](robustness/screening.json)

<a id="robustness-31019546"></a>

### Cao, Lei et al. · 2019-03-25 · electronic publication

[Automatic Segmentation of Pathological Glomerular Basement Membrane in Transmission Electron Microscopy Images with Random Forest Stacks.](https://doi.org/10.1155/2019/1684218)

Cao and colleagues pooled renal TEM examples from different gray ranges and combined predictions from intensity-specific forests. The authors report segmentation across varied membrane appearances. The two approaches change how training examples and specialist predictions are combined.

**Transfer limit** · The abstract gives no effect of changing a frozen encoder input. Phase 2 already covers this work and the expert choice between candidate masks.

[pubmed 31019546](robustness/searches/tem-basement.json) · [Test brightness alignment at the encoder input](agenda.md#encoder-alignment)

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

[arxiv 2305.02569v1](robustness/searches/tem-contrast.json) · [Separate encoder working pitch from loss of fine detail](agenda.md#encoder-pitch)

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

<a id="robustness-2602-08505v2"></a>

### Caterina Fuster-Barcel'o et al. · 2026-02-09 · preprint posted

[Are Vision Foundation Models Foundational for Electron Microscopy Image Segmentation?](https://arxiv.org/abs/2602.08505v2)

Fuster-Barceló and Uhlmann compared frozen and low-rank-adapted backbones under separate and joint training on two EM mitochondria datasets. Low-rank updates helped within datasets, yet joint training substantially degraded segmentation across the evaluated backbones. The authors observed a persistent feature mismatch.

**Transfer limit** · This preprint does not assign the mismatch to brightness. Dataset identity can also capture tissue, preparation and sampling. Phase 2 cites the earlier version.

[arxiv 2602.08505v2](robustness/searches/em-encoder.json) · [Test brightness alignment at the encoder input](agenda.md#encoder-alignment)

<a id="robustness-42039458"></a>

### Zou, Anqi et al. · 2026-04-17 · electronic publication

[Deep Learning Enables Automated Segmentation and Quantification of Ultrastructure from Transmission Electron Microscopy Images.](https://doi.org/10.1101/2025.11.05.686793)

The TEAMKidney preprint combines self-training with panoptic segmentation across species, instruments and magnifications in a collection of 12,991 renal TEM images. The authors report improved segmentation and agreement with expert measurements for glomerular structures.

**Transfer limit** · The dataset, supervision and model all differ from the small lung collection. The listed DOI identifies a preprint. Its PubMed and bioRxiv records describe the same work.

[pubmed 42039458](robustness/searches/tem-basement.json) · [Separate encoder working pitch from loss of fine detail](agenda.md#encoder-pitch)

<a id="robustness-42897196"></a>

### Ferreira, Mariana G et al. · 2026-09-18 · electronic publication

[ReScale4DL: balancing pixel and contextual information for enhanced bioimage segmentation.](https://doi.org/10.1038/s41467-026-77930-1)

Ferreira and colleagues trained segmentation architectures on microscopy datasets resampled to different resolutions and compared them with training at native resolution. Some lower-resolution settings improved segmentation while others lost accuracy. Training resolution and context both matter to the comparison.

**Transfer limit** · The endpoint is mean IoU on other microscopy tasks. A benefit after retraining does not predict a benefit from changing only inference resolution in lung TEM.

[pubmed 42897196](robustness/searches/em-pitch.json) · [Separate encoder working pitch from loss of fine detail](agenda.md#encoder-pitch)

<a id="robustness-40233733"></a>

### Curti, Nico et al. · Undated · date basis unavailable

[Glomerular Basement Membrane Thickness Estimation and Stratification via Active Semi-Supervised Learning Model.](https://doi.org/10.1159/000542658)

Curti and colleagues applied active semi-supervised segmentation and a separate thickness measurement pipeline to renal TEM. The study evaluated 42 biopsies. It reports robustness across contrast and magnification and an R² of 0.85 for thickness against manual measurements.

**Transfer limit** · A thickness association cannot quantify segmentation performance at low contrast. The abstract gives no controlled per-magnification Dice effect.

[pubmed 40233733](robustness/searches/tem-basement.json)

## Continuity and measurement

Can a change that improves membrane overlap also preserve the drawn course and the original image evidence used for measurement?

Eight Valency searches provided 96 hits and 83 unique IDs. The synthesis uses 16 abstracts. No retrieved record demonstrated automated human alveolar width or interruption accuracy transferable to these fields. The drawings localize the course and lack independent anatomical edge or interruption labels.

[Review](morphology/README.md) · [Queries](morphology/queries.json) · [All screening decisions](morphology/screening.json)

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

<a id="morphology-2002-01036v1"></a>

### Thanuja D. Ambegoda et al. · 2020-02-03 · preprint posted

[Efficient 2D neuron boundary segmentation with local topological constraints](https://arxiv.org/abs/2002.01036)

Ambegoda and Cook constrained neuronal boundaries to be continuous when refining probability maps from 2D electron microscopy. The authors report fewer topology errors by completing gaps.

**Transfer limit** · The intended neuronal boundary has an explicit continuity assumption. Real lung apertures make that assumption unsafe here.

[arxiv 2002.01036v1](morphology/searches/em-continuity.json)

<a id="morphology-2003-07311v7"></a>

### Suprosanna Shit et al. · 2020-03-16 · preprint posted

[clDice -- A Novel Topology-Preserving Loss Function for Tubular Structure Segmentation](https://arxiv.org/abs/2003.07311)

Shit and colleagues evaluated a skeleton and mask overlap objective on five public thin-structure datasets. They report improvements in graph similarity, connectivity and volumetric scores when training with soft-clDice.

**Transfer limit** · The results concern neural networks and tubular targets. A high score alone cannot certify a particular course in these fields.

[arxiv 2003.07311v7](morphology/searches/thin-paths.json)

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

<a id="morphology-2404-03010v2"></a>

### Yannick Kirchhoff et al. · 2024-04-03 · preprint posted

[Skeleton Recall Loss for Connectivity Conserving and Resource Efficient Segmentation of Thin Tubular Structures](https://arxiv.org/abs/2404.03010)

Kirchhoff and colleagues targeted skeleton recall in thin-structure training on five public datasets. The authors report improved topology preservation at lower computational cost than other topology losses.

**Transfer limit** · This is a motivation for testing training emphasis. It does not establish the proposed weighting effect with a linear classifier.

[arxiv 2404.03010v2](morphology/searches/thin-paths.json) · [Give represented centreline locations equal training weight](agenda.md#course-weighting)

<a id="morphology-2404-18539v2"></a>

### Chuni Liu et al. · 2024-04-29 · preprint posted

[Enhancing Boundary Segmentation for Topological Accuracy with Skeleton-based Methods](https://arxiv.org/abs/2404.18539)

Liu and colleagues combined skeleton-derived weighting and a boundary correction term for reticular segmentations including neuronal electron microscopy. They report improved topological consistency across three datasets against 13 methods.

**Transfer limit** · The abstract cannot attribute the improvement to weighting alone and does not establish a lung Dice effect.

[arxiv 2404.18539v2](morphology/searches/em-continuity.json) · [Give represented centreline locations equal training weight](agenda.md#course-weighting)

<a id="morphology-2412-14619v1"></a>

### Alexander H. Berger et al. · 2024-12-19 · preprint posted

[Pitfalls of topology-aware image segmentation](https://arxiv.org/abs/2412.14619)

Berger and colleagues examined the effect of connectivity conventions, annotated topology and metrics on evaluation. The authors report changes to method rankings from these choices.

**Transfer limit** · The abstract supplies no numerical correction and does not establish which gaps in a particular drawing are anatomical.

[arxiv 2412.14619v1](morphology/searches/topology-failures.json) · [Also reviewed in context](#context-2412-14619v1)

<a id="morphology-40223818"></a>

### Laudon, Aksel et al. · 2025-03-28 · electronic publication

[Digital pathology assessment of kidney glomerular filtration barrier ultrastructure in an animal model of podocytopathy.](https://pubmed.ncbi.nlm.nih.gov/40223818/)

Laudon and colleagues compared segmentation and downstream measurements in four-fold cross-validation of paired mouse kidney TEM data. Mean membrane Jaccard was 0.73 in controls and 0.85 in knockout specimens. In the latter group automated and manual foot process widths differed despite higher membrane overlap.

**Transfer limit** · Different tissues and targets limit transfer. A non-significant group difference does not prove individual agreement.

[pubmed 40223818](morphology/searches/renal-agreement.json)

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

<a id="morphology-20675608"></a>

### Wu, Hai-Shan et al. · Undated · date basis unavailable

[Segmentation and thickness measurement of glomerular basement membranes from electron microscopy images.](https://pubmed.ncbi.nlm.nih.gov/20675608/)

Wu and colleagues constrained local circles by image edges, extracted a centreline from radius peaks and averaged diameters in renal electron micrographs. The authors compared widths with manual tracing and examined boundaries visually.

**Transfer limit** · The abstract provides no paired numerical error. Kidney-specific exclusion rules cannot be assumed to identify lung edges.

[pubmed 20675608](morphology/searches/membrane-edges.json) · [Measure how normal direction affects apparent edge spacing](agenda.md#profile-direction)
