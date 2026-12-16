# What must a segmentation preserve for a pathologist to use it?

**Phase 2 · Literature and experimental rationale · NOMAD 1.12 · 16 December 2026**  
[Phase 1 — Data and testable questions](NOMAD_Phase_1.md) · [Phase 4 — Experimental protocol](NOMAD_Phase_4.md)

**The study question.** When two methods disagree about a lung basal lamina, does either recover more of the correct interface while preserving the local distinctions a reader would use to characterize it? Two methods can locate the same fraction of a drawing and fail on completely different stretches. Which stretches they lose determines what a reader can infer.

This review connects three things for each proposed finding. What evidence does a pathologist use? What computational error would change that interpretation? What independent comparison can we actually make in [NOMAD](https://nomad.physik.hu-berlin.de/projects/NE1mfyAZTMGXYMzBg_bhCQ/files/README.md)? The proposed protocol in Phase 4 follows from those comparisons. Section 2 follows the image through each segmentation method. Section 3 follows the mask into a measurement or classifier. Section 4 draws out the study design. The appendices separate exploratory work on this export from the published evidence.

## 1. Start with a distinction that can be lost

### Which interface did the system follow?

[Ochs et al., *Collapse induration of alveoli is an ultrastructural finding in a COVID-19 patient*, Figure 1b–c](https://pmc.ncbi.nlm.nih.gov/articles/PMC7815985/) provides an unusually instructive example. In the high-magnification view the epithelial and capillary basal laminae follow each other for part of their course. One continues around the endothelium. The other turns back around a collapsed air space. Tracing the smooth continuation could place a measurement on the other structure. The authors used the relationship of the laminae to cells and lumen to interpret the fold. This is a single-case observation.

Two capabilities matter simultaneously. The model has to distinguish adjacent trajectories and preserve a departure from a smooth route. The first requires evidence of compartment identity. The second has an observable counterpart in existing NOMAD drawings. We can test whether a model preferentially scores a drawn turn over a geometrically similar alternative in the same unmodified field. A turn by itself carries no label of collapse or disease.

### An apparent interruption has more than one interpretation

[Sirianni et al. (2003)](https://pubmed.ncbi.nlm.nih.gov/14551162/) reconstructed openings through which cells make contact in human alveolar walls. Their [2006 study of emphysema](https://pmc.ncbi.nlm.nih.gov/articles/PMC2662946/) combined serial reconstruction with counts beneath 403 type II cell profiles from five patients. The frequency of gaps fell from 0.54 to 0.13 per profile in the comparison with previously studied nonemphysematous regions. Mean gap width stayed near 1 µm. An opening can be physiological, and loss of openings can itself be informative.

[Lang et al. (2025), ERS abstract PA847](https://publications.ersnet.org/content/erj/66/suppl69/pa847), used a different criterion in lung capillaries. Their description combined local attenuation of the dense layer with visible fine collagen meshwork. They recorded thickening around part or all of a capillary as a separate finding. The two findings overlapped in their series. A binary mask can represent a gap while discarding the residual texture that contributed to the observation.

The consequence for NOMAD is precise. To investigate an interruption, retain the location along the course, the flanking evidence, local texture, degree of visibility and length assessed. Report frequency and extent separately. The drawings allow a denominator of marked course length for algorithmic failures. A reader would need to establish the assessable length for biological event counts. A count per type II cell or per patient would require a different data key.

### Which conclusions need which evidence?

| Reader’s distinction | The error that would change the interpretation | Evidence available to us | Decisive missing observation |
|---|---|---|---|
| Same interface versus a neighbouring line | A switch leaves a continuous, convincing trace | Recovery of individual marked courses, preference over alternative routes and displacement after a change of view | A reader identifies the competing line and compartment |
| Curved course versus a straight shortcut | A regularizer rounds off an excursion | The actual shape of a withheld drawing, with several physical lengths and alternative placements of the interval | An independent interpretation of the fold and its surroundings |
| Focal loss of definition versus poor visibility | Context restores the path while erasing local evidence | Contrast at corresponding locations in actual acquisitions, before and after localization. Record the fraction of sites lost | A blinded local finding and assessment of visibility |
| Interruption versus normal aperture or departure from the plane | Filling every gap or treating every trace ending as abnormal | Intervals joined or dropped by processing and descriptive persistence in serial planes | Reviewed intact and interrupted intervals, cellular context and serial correspondence |
| Widening versus oblique placement | Apparent width changes because the sampled normal moves | Recompute the same profile on a reference path and on the automated path. Compare shifts with known transverse displacements | Separate labels for the two anatomical edges and their repeatability |
| Assessable versus uncertain | The system reports only high-contrast regions | Coverage at fixed selected area, failures by reference geometry and contrast, and retained length on repeated views | Independent assessment of which sites permit the particular judgment |

**How this selects experiments.** Localization, following a course through a turn and preserving evidence on repeated views have references that exist independently of an algorithm’s predictions. Measuring a detected signal and classifying a pathological finding are separate endpoints. The latter needs an independent reader’s judgment on that location. A disease label attached to an entire biopsy would still leave the location unresolved. The most useful addition to this particular collection would be a second reading of selected original fields, including intact stretches, plausible alternatives and uncertain areas. The current run queue has no dependency on obtaining it.

## 2. How researchers turn a micrograph into a segmentation

A dark line in a lung TEM field could belong to several structures. Consider a stretch that runs close to another line, becomes faint and then turns away. **Where does the algorithm get the information that lets it stay on the right course?** A pixel classifier can use surrounding texture, a network can combine responses along an extended strip, and a reference-based system can search for patches resembling a marked example. Each leaves different evidence when it fails.

The renal studies below address the same technical task of locating a basement membrane in electron micrographs. They use glomerular basement membrane (GBM) annotations. Their anatomical definitions, performance levels and clinical classes belong to their own cohorts. The relevant comparisons for lung are the changes researchers made within each study and how they measured the consequences.

| Method | Where the target definition enters | What actually predicts the mask | Intermediate result that explains a miss |
|---|---|---|---|
| Cao, random forest stacks | Marked pixels from images grouped by membrane brightness | Votes from classifiers trained on pixel features, followed by expert selection | Which brightness groups found the stretch before voting |
| SSPNet | Masks used to train a multiscale convolutional network | A coarse location estimate refined using boundary information | The change from coarse to refined prediction, especially at turns |
| GBMSeg | One marked reference supplies examples of target and background | A frozen segmentation model conditioned on automatically placed points | Whether a target patch was matched, retained and represented by a prompt |
| CoFi | Three annotated images train a coarse segmentation network | A second model redraws the mask from points selected from the first model’s output | Whether the coarse region survived filtering and received points |
| Phase 4 comparator | Sampled training pixels in the other lung regions | A linear classifier fitted to native statistics, frozen features or both | The separate score contributions at each position before any smoothing |

### 2.1. Can local texture distinguish the membrane from another dark structure?

**[Cao et al., 2019 · methods §§2.2–2.3, Figures 5–10](https://onlinelibrary.wiley.com/doi/10.1155/2019/1684218)**

The authors had 351 renal TEM images. They reserved 21 for testing and divided the other 330 into 37 groups according to the mean intensity **inside the annotated membrane**. That last detail matters. Group membership was available while constructing the training set. At inference, the system had to work out which specialists to trust without a target mask.

For a pixel, the input to the trees included local intensity summaries, Sobel and Hessian responses, differences of Gaussians, entropy and membrane projections. These describe, among other things, whether the pixel lies on an edge, in a locally uniform region or in an elongated pattern. The authors used 2,000 sampled pixels per selected image, 100 trees and depth nine.

They built two candidate masks. One forest pooled examples from all brightness groups. The second route applied 37 specialists separately to the same target. It aggregated their masks, calculated each candidate’s Jaccard overlap with the provisional consensus, dropped poor matches and rebuilt the consensus iteratively. An expert chose between the pooled and refined candidates.

**How to read the evaluation.** In Figures 9–10, hold the test field fixed and look across training intensities. A narrow range of successful specialists suggests an appearance mismatch. Failure across almost the entire range points to a limitation of the features or a particularly difficult field. The distinction influences what to try next. More brightness diversity addresses the first explanation. The second warrants examining what the features actually describe. The expert’s final choice is also part of the reported system.

**What transfers.** For NOMAD, the corresponding question is whether a wider neighbourhood helps on a faint stretch after accounting for differences between fields. Within-field reference contrast and whole-field brightness answer different questions. Pooling all faint samples across fields risks turning a single unusually pale image into the apparent explanation for a model’s behaviour.

### 2.2. How does a network use the fact that a membrane is long and narrow?

**[SSPNet, 2025 · Figures 2–3, Tables 1–4](https://pmc.ncbi.nlm.nih.gov/articles/PMC11945525/)**

The network begins with a Res2Net encoder. Its feature maps contain responses at multiple resolutions. Ordinary pooling summarizes a local block. Strip pooling can average along a row or column, giving a position information from much farther away along one axis. SSPNet combines those directional summaries with ordinary pooled features at three deeper stages. A coarse map estimates location. Reverse attention emphasizes areas the coarse estimate has left out, bringing boundary information into successive refinements.

The team used 500 training, 100 validation and 100 test images, with training scales of 0.75, 1 and 1.25. The paper describes a random image split. The unit of allocation matters when several views come from the same specimen. For NOMAD the comparable split keeps known overlapping fields together.

**Which part helped?** Table 2 permits more precise attribution than the comparison between complete networks. The differences below are calculated from the reported mean Dice values.

| Change with other listed modules held fixed | Mean Dice before → after | Difference |
|---|---:|---:|
| Add strip pooling to the base network | 0.746 → 0.756 | +0.010 |
| Add dilated convolutions to the base network | 0.746 → 0.773 | +0.027 |
| Add strip pooling once dilation is present | 0.773 → 0.776 | +0.003 |
| Add attention to dilation and strip pooling | 0.776 → 0.785 | +0.009 |
| Add the proposed loss to that combination | 0.785 → 0.792 | +0.007 |

Attributing the full 0.046 gain to the shape of the pooling window would overstate its contribution. The marginal benefit depends on which other operations already gather spatial information. Table 4 pairs test-image Dice scores across complete models. The reported advantage over PraNet is 0.007. For a reader interested in a fold, the unanswered question is where those extra pixels occur.

**What transfers.** A row or column can cross several nearby membranes. This suggests two competing explanations for a gain in a lung field. Extended support might recover a dim continuation, or it might favour the straighter neighbouring line. The NOMAD comparison therefore measures recovery along the actual bend and the score assigned to an alternative between the same endpoints. Gaussian smoothing in Phase 4 acts on a finished score map. SSPNet learns how to combine internal features during training. The two operations have different mechanisms.

### 2.3. How can one annotated example prompt a segmentation model?

**[Liu et al., GBMSeg, MICCAI 2024 · Figures 1–3 and Table 1](https://papers.miccai.org/miccai-2024/paper/1841_paper.pdf) · [Review and author response](https://papers.miccai.org/miccai-2024/317-Paper1841.html)**

The input is one reference image with its mask and a new, clean target image. DINOv2 ViT-L/14 assigns a feature vector to each image patch. The reference mask labels a patch according to whether its centre falls inside the annotated region. The system then has to turn patch matches into point coordinates that SAM can use.

| Stage | Operation | Cumulative Dice (%) with SAM ViT-H |
|---|---|---:|
| Forward match | Find the nearest target vector in Euclidean distance for each reference vector. Transfer the reference class to the target patch centre | 9.68 |
| Reverse check | Match the proposed target point back to the reference. Keep it if the returned class agrees | 54.46 |
| Exclusion | Remove negative prompts close to positive ones | 62.38 |
| Spacing | Reduce clusters of redundant same-class points, favouring points separated from the opposite class | 84.44 |
| Hard negatives | Restore selected rejected matches as warnings about confusing background | 85.56 |

SAM receives the target and the resulting positive and negative points. Neither model is retrained for the task. The same SAM backbone produces radically different results as the point set changes. The 22.06 percentage point jump at the spacing step is conditional on the earlier filters. Testing spacing alone would require a separate comparison.

The authors report 2,538 images from 286 biopsies, one reference and the remaining images for evaluation. The main table varies the prompting procedure. The review exchange raises a separate source of variation, the choice of that reference. Pooling many target images behind a single reference gives little information about how much the result moves when the reference changes.

**What transfers.** With the nine marked NOMAD images there are 62 permitted ordered reference–target pairs after excluding references from the target’s overlap group. To study dependence on the reference, keep a target fixed and compare its allowable references. Then summarize each target equally. For a missing bend, inspect whether a positive match existed there, whether filtering removed it and whether the final mask included it. A retained point followed by failed delineation directs attention to the full prompt set and mask-generation step. This is a separate one-reference design from the pooled training in Phase 4.

### 2.4. What changes when a small network proposes the points?

**[Fang et al., CoFi, 2025 preprint · §§2–4, Table 1](https://arxiv.org/html/2508.11469v1) · [Inference implementation](https://github.com/ddrrnn123/CoFi/blob/main/inference.py)**

CoFi replaces reference matching with a coarse mask learned from three annotated images. The investigators initialized a DeepLabV3 model with a pretrained ResNet-50 backbone, froze batch normalization and trained for 60 epochs with Adam at 0.0001 and batch size one. The objective combined 70% binary cross-entropy with 30% soft Dice loss. Five runs changed the sampled support images.

The coarse mask is broken into connected regions. The authors describe removal of small regions using a 1,000-pixel area threshold and filtering by a 275-pixel extent criterion. Farthest-point sampling spreads 20 foreground and 20 background prompts across the remaining evidence. SAM 2 then predicts the final mask from the image and points.

Table 1 reports mean Dice of 56.30% for DeepLabV3, 68.70% for the authors’ GBMSeg comparison and 74.54% for CoFi. The reported standard deviations across the five runs are 12.22, 9.33 and 1.06 percentage points respectively. The stability of the result under changed support is especially relevant with few annotations. The full pipeline changes filtering, prompt generation and decoding together. The table leaves the separate contribution of each operation unresolved.

**What transfers.** At native NOMAD sampling, 275 pixels span approximately 0.93 µm in T17 and 4.29 µm in T05. A 2 µm horizontal extent occupies about 592 pixels in one and 128 in the other. A fixed pixel rule can therefore change which structures are eligible for refinement before SAM sees a point. Reproducing a filter requires its working resolution, any resizing and the actual width/height condition. A fair attribution would compare the coarse prediction, retained components, sampled prompts and final mask on the same marked intervals.

### 2.5. What is a frozen encoder contributing in the proposed lung study?

GBMSeg uses a feature vector to find a similar patch. Phase 4 instead asks whether the vector helps a classifier rank individual locations. This changes both how the annotations enter the method and what is learned.

**[Fuster-Barceló and Uhlmann, 2026 preprint · §§3–4, Tables 1–2](https://arxiv.org/html/2602.08505v1)** held a segmentation head and training schedule common across encoders. They first trained the head alone, then allowed low-rank updates inside the encoder. They compared separate training on two EM mitochondria datasets with training on their union. Across five runs, frozen DINOv2-L/14 produced foreground IoU of 0.717 and 0.723 in the individual settings and 0.053 for the paired macro-average. Low-rank updates moved these to 0.802, 0.818 and 0.058. That unusual result belongs to the authors’ particular joint-training setup. The useful design feature is the explicit change in training distribution under a common evaluation procedure. The NOMAD groups differ in sampling and tissue together, which precludes isolating those factors from group scores alone.

[Průšek et al., *Exemplar*, 2026 preprint](https://arxiv.org/abs/2609.03080) motivates a different comparison, combining fine local measurements with a learned representation. Here is how the proposed NOMAD version would handle one pixel on a faint bend.

1. **Describe the original image.** Record intensity, then the local mean and standard deviation at 50 and 100 nm half-widths. That gives five numbers. Adding the same summaries at 250 and 500 nm gives nine. The wider measurements let the classifier use differences between a fairly uniform neighbourhood and a mixed one.
2. **Describe the surrounding patch.** The proposed frozen ViT-S/14 produces a grid of feature vectors for a 448-pixel tile. A 32 × 32 grid is interpolated back onto pixel locations. A 14-pixel patch spans about 47 nm in T17, 77 nm in T11 and 219 nm in T05. Interpolation supplies nearby positions with smoothly changing features. The original intensity channel still contains fine differences between adjacent pixels.
3. **Learn the weighting.** Fit the same type of regularized logistic classifier on identical sampled pixels for each feature set. In the combined model the decision score is an intercept plus a weighted sum of native features plus a weighted sum of encoder features. Each sum can be inspected at the bend and at the neighbouring line. Fitting the combined model also changes the native weights, so the encoder sum alone is a poor estimate of the improvement over a separately fitted native model.
4. **Test what depends on location.** Compare the combined model with each branch alone. Then move the encoder grid relative to the native image while retaining the combined weights. A fall after this mismatch indicates dependence on spatial correspondence. Because a shifted grid can create implausible feature combinations, the separately fitted native model remains the primary comparator.

The central difference between these approaches is what can be inspected. A reference-based failure can be traced to a missing prompt. A linear model’s ranking can be traced to competing feature contributions. A postprocessing failure can be traced to changes between the incoming and outgoing map. These are separate explanations even when the final masks look alike.

## 3. How a segmentation becomes a measurement or a classification

A system can draw the right structure, get its edges wrong and still produce a plausible average width. To find out where an error entered, studies use different references for the **mask**, the **measurement** and the **finding**. Two renal TEM studies make this distinction unusually clear.

### 3.1. Substitute the mask and keep the measurement algorithm fixed

**[Yamashita et al., 2025 · study design and reported agreement](https://pubmed.ncbi.nlm.nih.gov/40354728/)**

Three nephrologists and two nephropathologists produced consensus masks for several structures in 196 images from 83 subjects. The authors used 165 images for development and 31 for evaluation. For each test image they sent three alternative inputs through the same downstream measurement code, the consensus mask, a DeepLabV3+ prediction and a U-Net prediction.

The GBM mask supplied a corrected harmonic mean thickness. A separate podocyte mask supplied an estimate of foot process effacement. The authors compared each automated measurement with the corresponding consensus-mask measurement. They used intraclass correlation coefficients (ICC) to describe agreement and Bland–Altman plots to inspect signed differences and limits of agreement.

| Output on the same 31 test images | DeepLabV3+ | U-Net |
|---|---:|---:|
| Weighted intersection over union across the segmentation task | 0.869 | 0.800 |
| Thickness agreement, ICC | 0.991 | 0.881 |
| Effacement agreement, ICC | 0.926 | 0.928 |
| Direction of reported bias for both measurements | Positive | Negative |

The choice between the systems depends on which quantity matters. The thickness ICC differed by 0.110, while the effacement ICCs differed by 0.002 in the opposite direction. The signed differences further show why reporting a high ICC alone can conceal systematic overestimation. Both automated and reference measurements share the same calculation, so any bias built into that calculation is common to both.

**The lung analogue.** Hold the clean micrograph, normal direction, sampling offsets and profile formula fixed. Change only the point at which the profile is centred. Comparing these two values measures the consequence of moving the sampling location. If a site drops out altogether, its loss belongs in the coverage and selection analysis. Assigning it a zero intensity would create a fictitious tissue observation.

### 3.2. Learn a mask, calculate a distribution, then classify a case

**[Curti et al., 2025 · manuscript pp. 6–13, Figures 1–4](https://cris.unibo.it/retrieve/handle/11585/1014423/95c7587b-2ed8-474a-b160-4b7abae3cf60/Curti%2BN%2Bet%2Bal.%2BAJN%2B2025.pdf)**

This study is particularly useful for understanding what the second stage of a two-stage system actually consumes. It used 89 renal TEM images from 42 patients. Each stage had its own unit of analysis.

| Stage | Operation | How it was checked |
|---|---|---|
| Expand the training set | Start with 15 annotated images. Train an EfficientNet-B3 U-Net on 256 × 256 patches. Reassemble predictions over the full field for review | Pathologists accepted patches with complete segmentation for subsequent training. The process took six rounds |
| Assess whole fields | Reserve 20 images outside the iterative annotation procedure | An expert required the full membrane to be identified. Seventeen of 20 images passed |
| Construct a thickness distribution | Average overlapping predictions, close small defects and filter small components. Skeletonize the mask and sample the distance to background along its middle | Compare the automated median with manual measurements from at least 15 random positions per image, reviewed by a second expert. Reported regression R² was 0.85 |
| Classify patients | Summarize each distribution by minimum, maximum, median, mean and standard deviation. Average corresponding features over each patient’s images. Fit a support vector machine | Use report-informed thin, normal and thick categories. The study reports accuracy 0.76 and Matthews correlation coefficient 0.63 |

The classification analysis standardized features inside the training folds and used stratified ten-fold cross-validation, with repeated two-fold splits as a robustness check. The 42 patients included 10 thin, 21 normal and 11 thick cases. The 20-image segmentation assessment and patient-level classification have different denominators. The classification analysis drew features from all 89 images. Assessing transfer of the **entire** workflow to new patients would require keeping each evaluated patient outside upstream segmentation development as well.

Two choices have direct consequences for lung. First, the distance from a mask’s middle to its background approximates a local half-width when its boundaries describe the tissue edges. In the NOMAD example, the [organizer notebook](https://nomad.physik.hu-berlin.de/projects/NE1mfyAZTMGXYMzBg_bhCQ/files/example_basallamina.ipynb) documents brush widths. Running the same distance transform on that drawing measures the brush footprint. Second, closing can remove small interruptions, and retaining only aggregate width statistics discards their locations. A system intended to flag focal abnormalities needs to retain the sequence of observations along the course before either operation.

### 3.3. What could a local finding actually mean in the lung fields?

A case classifier can rely on a distribution over an entire biopsy. A reader asking *where does the interface become difficult to follow?* needs a location, inspectable evidence at that location and an indication of whether the adjacent course was recovered. The following distinctions connect the lung observations in §1 to specific operations in image analysis.

| Intended use | What the algorithm would calculate from existing data | How to evaluate the relevant error | Additional reference for classifying a finding |
|---|---|---|---|
| Keep a faint stretch available for review | At each reference point, sample the centre and two sides along a normal. Compare the centre with the mean of the two sides | Compare the fraction reached across contrast strata. On shared sites, measure how much moving the centre changes the value | A reader rates visibility and local loss of definition separately |
| Follow a turn rather than a neighbouring line | Score the whole field, then compare the marked curve with a straight and a reflected route joining the same ends | Pair route preference with the amount of the drawn turn actually selected. Vary interval length and starting point | A reader identifies the competing line and whether the interface switches |
| Preserve a possible interruption | Retain the original score along an ordered reference course. Locate runs of low scores between reached flanks and record which runs are bridged after refinement | Compare positions and lengths before and after processing. Keep gaps in the annotation separate from gaps in the model response | Reviewed intact and interrupted stretches, with unresolved sites retained |
| Quantify apparent widening | Inspect the original transverse intensity profile and the stability of candidate edges as location or normal changes | Report displacement sensitivity, agreement across corresponding views and the share of profiles with ambiguous edges | Independent paired anatomical edges or reviewed orthogonal intercepts |

Phase 4 specifies the first two comparisons and measures omissions and profile placement. Adjudicating true interruptions and tissue edges requires further reference observations. In particular, a list of where a model lost confidence is useful for inspecting model behaviour. Assigning disease classes to that list would make model error part of the disease definition.

### 3.4. Worked example of the measurement error

Consider four illustrative locations with reference contrasts of **2, 4, 10 and 12** grey levels. Their mean is **7**. A method reaches the last three. At the original positions their mean is **8.67**. After moving the profiles to the model’s preferred positions, suppose their values become **8, 11 and 13**, with mean **10.67**.

| Source of the change | Calculation | Interpretation |
|---|---:|---|
| Selection | 8.67 − 7 = +1.67 | Dropping the faintest site made the retained tissue appear more distinct |
| Placement | 10.67 − 8.67 = +2.00 | Moving the remaining profiles increased contrast again |
| Total | 10.67 − 7 = +3.67 | The number reported to the reader incorporates both effects |

These are invented values for arithmetic illustration. The decomposition is an identity for means with matched weights. It does not carry over to medians. Its scientific value is that the two effects suggest different remedies. Recovering omitted stretches addresses selection. Improving transverse alignment addresses placement. If two methods reach different sites, their placement errors should also be compared on the intersection, with the omitted sites counted separately.

## 4. Which comparisons justify a run?

The first proposed study asks whether the information that improves whole-field recognition also preserves evidence at faint, curved or displaced stretches. The three interventions in Phase 4 each address a different part of the published workflows.

| Comparison | Published rationale | Question specific to the lung drawings |
|---|---|---|
| **Context** · Local versus wider native statistics | Cao documents sensitivity to brightness. SSPNet separates several ways of collecting spatial evidence | Does extra context recover the lowest-contrast quarter within the same field? |
| **Representation** · Native, frozen and combined features | GBMSeg shows how patch correspondence affects localization. A common classifier removes point selection and SAM from this comparison | Does the learned representation add evidence on the correct side of a turn when native measurements are available? |
| **Smoothing** · The same prediction before and after smoothing | Curti prepares masks for measurement. Yamashita changes masks under fixed measurement code | Is extra coverage accompanied by changed profile values at the locations both versions reach? |

| Critique of a tempting conclusion | What would decide it on this export? | Consequence for the specification |
|---|---|---|
| A high score on focal attenuation means the system can recognize a finding | A pixel transform alone can solve the proposed discrimination task algebraically | Remove it from the objectives. Use the naturally occurring range of profile contrast |
| A correctly continued curve shows that the system identified the membrane | Straight interpolation can remain within the drawing, and the reflected curve may lie inside it too | Give the model the whole field. Use candidate curves only to explain local failures |
| Better aggregate overlap gives better quantitative evidence | Compare the same tissue before selection, after selection and after moving the profile | Carry site identities and missed observations through every comparison |
| Agreement on a second view indicates a correct choice | Count which route was favoured on each view, including consistently choosing the alternative | Show the complete paired table by acquisition |
| A representation generalizes to new organs | The available marked TEM fields come from human lung, with overlapping acquisitions | Limit the estimate to transfer across the specified image groups. Independent tissue and organs would change the study population |

### Implications for the two research aims

1. **Search and discrimination need separate tests.** A score map must first compete across the field. Candidate-route tests then explain what information survives locally. Location-only and intensity-only controls belong in every comparison.
2. **Context has two effects worth separating.** It can help select plausible regions while weakening precise local evidence. Compare native, frozen and combined representations with the same training sample, then break their alignment and assess which advantage disappears.
3. **Continuity is an intervention on a particular output.** Evaluate the same map before and after refinement. Inspect gains on straighter intervals and losses on bends, plus the original evidence available at the affected locations. A polished binary mask is a poor sole record of that experiment.
4. **A diagnostic category needs a reference with the same meaning.** In the current export, scoring a candidate route, tracking a recurring image signal and characterizing selection error are feasible. The desired classification of true interruption, thickening or loss of definition remains a distinct target. Automatic conversion of any proxy into those diagnoses would make the study circular.

**Review scope.** This is a focused methodological synthesis. Human lung studies ground the distinctions, EM studies motivate the interventions and measurement studies inform the controls. Phase 4 specifies which parts are runnable on NOMAD. The appendices report exploratory checks on this project’s images. The 2026 representation studies cited above are preprints. The analytic framework follows [Metrics Reloaded](https://www.nature.com/articles/s41592-023-02151-z) for matching metrics to the task and [Bland and Altman](https://pubmed.ncbi.nlm.nih.gov/17613642/) for the distinction between repeated measurements and independent observations.

## Appendix A. Exploratory checks on candidate scoring rules

These checks were performed while developing the study. They are excluded from the future experiment queue. The [historical design check script](reference/nomad_design_checks.py) reproduces the calculations in this appendix from the exported TIFFs. It identifies groups by the first marked field in each group. Phase 4 uses the corresponding region names from Phase 1.

### Detecting the editing operation

The original plan reduced contrast globally in one image and within a small disk in another. It scored the mean response at two supplied flanks minus the response at the centre. We tested a score that measures only distance from middle grey, **s(I) = 2|I − 0.5|**. Global attenuation halves s everywhere. Focal attenuation halves it only at the centre of this three-point comparison. The focal-minus-global score difference is therefore exactly half the native mean flank response.

The result was **121 wins in 121 pairs**. Moving the edit away from the course left the original centre intact and produced **110 wins in 110 comparisons**. An intensity operation with no learned parameters passed both tests. The joint score also inherited this defect because it multiplied discrimination credit by localization credit. The three scores are retired. Phase 1 §5 preserves the construction for reproducing this failure. The active research question is in [Phase 3](NOMAD_Phase_3.md).

### How much can straight interpolation recover?

We extracted unbranched stretches of the existing drawings and replaced each by the straight line between its endpoints. We measured how much of the middle half of that line still fell within the paint. The alternative saw the two ends and used no image. Results below weight each interval equally to describe the geometry of the pool.

| Trace length | Complete intervals | Mean paint occupancy of the straight alternative |
|---|---:|---:|
| 0.5 µm | 510 | 93.9% |
| 1 µm | 238 | 71.6% |
| 2 µm | 105 | 45.0% |

The shortest intervals are easy to interpolate within a brush stroke. At larger scales fewer routes remain and the dependence on field changes. Phase 4 uses the middle scale for a common comparison and repeats both extremes. The endpoint count changes when the start of the partition changes. These overlapping scales contribute sensitivity analyses on the same images.

### Good route choice with poor search

For each 1 µm interval we reflected the curve across the line joining its endpoints. The two candidate paths have the same length and curvature magnitude. Models scored the unaltered image before the evaluator sampled either path. The question is whether the score prefers the marked path. In some cases both paths pass through the paint. The alternative is a geometrical comparator of unknown anatomical identity.

A simple preference for low gradient magnitude reached 69.5% paired wins. At a 2% selected area it recovered **0.30%** of the marked skeleton. A score increasing towards the image corners reached 59.8% paired wins with no tissue input. These results expose the effects of candidate selection and image layout. A paired preference can be useful at supplied locations and still be a poor search method.

### Can an average hide a reversal?

We fitted two standardized linear classifiers on identical training pixels, holding out all marked fields of one overlap group at a time. The narrower classifier used intensity and local moments at two physical scales. The wider one added two larger scales. Phase 4 documents all inputs. Entries are percentages, averaged within field and then equally across fields in each group. The last row weights the five groups equally.

| Held-out group | Centreline recovery at 2%, local | Wider | Marked route preferred, local | Wider |
|---|---:|---:|---:|---:|
| T01 | 0.36 | 0.08 | 70.4 | 70.8 |
| T24 | 0.00 | 15.41 | 70.6 | 70.6 |
| T28 | 0.00 | 0.00 | 45.2 | 61.3 |
| T32 | 1.72 | 9.65 | 63.2 | 57.1 |
| T40 | 12.19 | 15.71 | 66.1 | 76.6 |
| **Mean** | **2.85** | **8.17** | **63.1** | **67.3** |

**T32 is the instructive result.** Wider support improved the aggregate recovery of marked locations and reduced preference for the drawn route. Both constituent fields, T38 and T39, show that direction. T28 showed a different failure. Its route score improved while the top 2% of the field still missed the skeleton entirely. Such cases would be obscured by averaging the two tasks into a single score.

These are exploratory pilots. The same small collection informed the design. Some controls were chosen after inspecting alternatives. The logical shortcut in the original test follows from its arithmetic. The magnitudes and rankings in the revised tests need independent replication.

A further check illustrates how repeatability can mislead. Of 23 intervals with both routes inside a second view, the wider baseline made the same choice 20 times. In 14 cases it favoured the drawing twice. In six it favoured the reflected alternative twice. The second view uses transferred coordinates. Registration error and the original choice of route affect both judgments.

## Appendix B. Exploratory check of repeat-view profiles

I tested a simple candidate signal before introducing a segmentation model. At a point on the supplied path, how much darker is the centre than the average of the two sides? The organizer notebook proposes transverse grey-value profiles for examining the band. For offset *r*, define local contrast as **C(r) = [I(−r) + I(+r)] / 2 − I(0)** along the normal to the path. Positive values indicate a darker centre. This measures local appearance. The choice of *r* controls how much surrounding tissue contributes.

I transferred the same path and normal directions into four overlapping acquisitions of matching scale. The table shows Spearman rank correlation across corresponding sites at three offsets and the median absolute difference at 100 nm. The first measures whether the two views rank sites similarly. The second measures how much the values change in the original 8-bit intensity units.

| Marked → second view | Shared sites | ρ at 50 nm | ρ at 100 nm | ρ at 150 nm | Median absolute difference at 100 nm |
|---|---:|---:|---:|---:|---:|
| T26 → T25 | 662 | 0.44 | 0.61 | 0.79 | 8.6 |
| T44 → T45 | 621 | 0.08 | 0.49 | 0.54 | 6.8 |
| T11 → T13 | 253 | 0.24 | 0.32 | 0.54 | 16.2 |
| T17 → T18 | 274 | −0.08 | 0.27 | 0.36 | 14.6 |

**What this changes.** All four pairs had higher rank agreement at 150 nm than at 50 nm. The wider profile samples more adjacent tissue, so an apparent gain in reproducibility may come from cell context. At 100 nm, T26/T25 preserved rank better than T44/T45, while T44/T45 had smaller absolute differences. The choice of endpoint matters even for this simple feature. A system ranking sites for review and one applying a fixed intensity cutoff would face different errors.

**How much could placement alone explain?** Repeating the 100 nm calculation on T11 itself after shifting the sampling coordinates four pixels (22 nm) in each cardinal direction gave median absolute differences of 9.6–11.9 grey levels, compared with 16.2 across T11/T13. Four pixels is a sensitivity example. The true local registration error is unknown. Before interpreting a change in density, the useful comparison is how much that score moves under small path displacements in the same field.

**Reproduction details.** I sampled every fourth skeleton pixel in row order after Zhang–Suen thinning. I estimated the local tangent by principal components within 175 nm, retaining neighbourhoods with more than six points and a leading eigenvalue more than four times the other. I smoothed the original images with a Gaussian of 10 nm standard deviation and sampled bilinearly where both full profiles fit. These are exploratory settings. Offsets in pixels added to the first image’s coordinates to sample the second were (x, y) = (−119, 1075), (1107, 48), (−735, 1044) and (1286, −319), respectively. They came from correlation of filtered image texture. [Rohlfing (2012)](https://pubmed.ncbi.nlm.nih.gov/21827972/) explains why image similarity can be high despite local misalignment. These descriptive results combine acquisition and alignment effects. Neighbouring sites are correlated, and the four pairs span three overlap groups.
