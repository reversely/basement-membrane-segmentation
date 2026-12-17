# INTERPLANE · What can a virtual section predict?

17 December 2026 · [Methodology of record](../../INTERPLANE.md) · [Research map](../research-map.md)

**The decisive comparison is a prediction made before the target is visible.** Given the same flanking membrane morphology, can virtual sections from serial block-face scanning electron microscopy (SBF-SEM) predict a withheld transmission electron microscopy (TEM) interval better than a straight continuation and a collection of TEM examples?

The eight papers below inform individual steps. None demonstrates that unpaired pulmonary SBF-SEM improves prediction of hidden TEM morphology. All tests on this page are proposals for controlled investigation. They have no local result or trial authorization.

## Where each source applies

| Question | Relevant evidence | What would count locally |
|---|---|---|
| Where is the basal lamina? | [DINOSim](#2-reference-based-recognition), [sparse EM supervision](#3-sparse-supervision-across-em-domains), [generalist EM models](#4-training-across-microscopy-modalities) | Recovery of the drawn course on excluded tissue, with traceable training references |
| Where are the two edges? | [Renal TEM](#1-recognition-and-native-boundaries), [orthogonal intercepts](#8-what-width-can-mean) | Native intensity evidence at calibrated locations, coverage and independent edge comparisons where available |
| What can the flanks predict? | [Patch-based label fusion](#5-context-based-reference-selection), [masked label completion](#6-when-the-target-image-may-enter) | Paired predictions on exactly the same withheld intervals, with the target inaccessible through correspondence and ranking |
| Could a discontinuity matter? | [Human lung reconstructions](#7-preserving-gaps-and-apertures) | Separate counts for false bridges, missed continuous course and unresolved intervals, each with its own denominator |

## Eight readings and their controlled tests

### 1. Recognition and native boundaries

**Kamenetsky, Rangayyan and Benediktsson · [Renal split-and-merge pilot](https://pmc.ncbi.nlm.nih.gov/articles/PMC3046663/) · [PubMed abstract and figure captions](https://pubmed.ncbi.nlm.nih.gov/19760293/)**

**Observed.** The authors evaluated a semi-automated procedure on 34 renal TEM images from six patients. The illustrated workflow filters regions, trims skeleton branches and measures width along normals to the remaining course. An experienced renal pathologist supplied manual comparisons.

**Transfer limit.** Renal measurements and operator-assisted region selection cannot establish pulmonary boundary accuracy. The supplied TEM drawings vary in brush width. Agreement with their paint measures localization, and the edge of the brush has no independent claim to be a physical interface.

**Test.** Fix the recognized course, eligible locations, physical pitch and normal directions. Compare mask-derived intercepts with opposing transitions estimated from the original greyscale profiles. Keep both masks. Report paired edge displacements, apparent width in nm, ambiguous profiles and coverage. Without independent boundary marks, report method disagreement and image support only. Preserve failed localization separately from unresolved edges.

### 2. Reference-based recognition

**González-Marfil, Gómez-de-Mariscal and Arganda-Carreras · [DINOSim](https://pubmed.ncbi.nlm.nih.gov/42952137/) · Valency abstract**

**Observed.** The method compares DINOv2 patch features with user-selected references, generates provisional labels and uses nearest neighbours to refine segmentation. The authors investigate prompt selection and model size.

**Transfer limit.** Prompt choice is a source of supervision. A semantically useful patch can span both sides of a thin membrane. The abstract supplies no calibration for pulmonary edge location.

**Test.** Select references automatically from training drawings only. Compare the same frozen encoder and reference set with and without neighbour refinement. Keep a separate comparison with the existing image-only recognizer. Use identical held regions, operating-point rules and review budgets. Log contributing field, coordinate, pitch, compartment when known, similarity and weight. Evaluate Dice, precision, recall, faint-course recovery and incorrect nearby routes. Keep native edge estimation fixed.

### 3. Sparse supervision across EM domains

**Qiu and colleagues · [Weakly supervised EM segmentation](https://arxiv.org/abs/2404.00667) · [Methods, annotation refinement and Tables I and III](https://arxiv.org/html/2404.00667v1)**

**Observed.** The authors transferred mitochondrial segmentation across EM datasets using labeled source data and sparse center points on target training instances. They studied counting, detection and segmentation together. The reported 15% condition concerns sampled instance centers. Datasets differed on whether the mitochondrial membrane counted as foreground. Their refinement changed source training annotations and preserved the target evaluation labels.

**Transfer limit.** An extended basal lamina has no corresponding organelle count. A painted course and a center-point sample have different denominators. One marked serial plane cannot independently train and validate transfer to the stack.

**Test.** First hold out that plane's drawing and evaluate a locked TEM-only recognizer there as a single-plane check. A later adaptation comparison would pair source-only training with the same training plus genuine target marks, reserving independently annotated target tissue for evaluation. Until that exists, disclose adaptations as exploratory. Do not convert missing annotations to certified background.

### 4. Training across microscopy modalities

**Bhardwaj and colleagues · [NucleoNet and DropNet](https://pmc.ncbi.nlm.nih.gov/articles/PMC13060279/) · [PubMed record](https://pubmed.ncbi.nlm.nih.gov/41959384/) · Preprint, methods and benchmark discussion**

**Observed.** Both models operate on 2D images. The nucleus training set included 2,130 serial TEM images and 2,500 SBF-SEM images among 31,082 labeled images. The paper describes inference in orthogonal planes for volumes and discloses some source overlap for a nuclear benchmark.

**Transfer limit.** These are organelle instance models trained with extensive annotation. Applying a recognizer across planes does not by itself demonstrate useful 3D membrane geometry. Adjacent views of one structure share evidence.

**Test.** Compare TEM-only and mixed-modality references on the same excluded TEM regions with equal reference counts, matched physical scale and identical feature extraction. Record source composition and keep related views together. Separately compare native SBF-SEM plane predictions with serially supported contours. Retain which contour portions have direct image support, interpolation or unresolved registration. Require demonstrable membrane geometry before testing a volumetric contribution.

### 5. Context-based reference selection

**Coupé and colleagues · [Patch-based segmentation using expert priors](https://pubmed.ncbi.nlm.nih.gov/20851199/) · Abstract**

**Observed.** The authors fused expert MRI labels using nonlocal patch similarity. They varied patch size and training collection size in hippocampus and ventricle segmentation.

**Transfer limit.** The MRI study supports similarity-weighted label transfer. It does not establish target-blind retrieval of a thin structure from another modality.

**Test.** Compare a library of eligible TEM examples with SBF-SEM virtual sections under one context distance, physical support, candidate budget and weighting rule. Preserve the linear baseline. Rank by the flanks only. Group multiple views of the same parent surface when weighting evidence and report sensitivity to removing each parent. Record incompatible cases and abstentions. Agreement among candidates is conditional on the particular library.

### 6. When the target image may enter

**Jia and colleagues · [Label masked autoencoder](https://pmc.ncbi.nlm.nih.gov/articles/PMC12998695/) · [PubMed abstract and Figures 2–3](https://pubmed.ncbi.nlm.nih.gov/41858566/)**

**Observed.** The model reconstructs incomplete semantic labels. Its image-patch supplement reintroduces corresponding visual information at masked locations. The reported evaluation includes Pascal VOC and Cityscapes.

**Transfer limit.** Concealing a label can still leave its image visible. That experiment addresses image-guided completion. INTERPLANE's geometry prediction requires stricter separation.

**Test.** First lock each geometry prediction without access to the target image. After release, compare the native image operator alone with the same operator examining candidate boundaries supplied by each locked predictor. Equalize how many proposals may be evaluated. Record accepted, rejected and unresolved changes. A gain confined to this second stage supports guided image inspection only.

### 7. Preserving gaps and apertures

**Sirianni and colleagues · [Human emphysematous lung](https://pmc.ncbi.nlm.nih.gov/articles/PMC2662946/) · [PubMed record](https://pubmed.ncbi.nlm.nih.gov/16415275/) · Methods, reconstruction results, Figures 1–4 and Table 1**

**Observed.** The authors distinguish a gap in a thin section from an aperture in a surface. They reconstructed two alveolar walls from 140 and 170 serial sections. In the first reconstruction they estimated apertures of 110 × 900 nm and 155 × 800 nm from gap width and serial extent. A separate morphometric analysis covered 403 type 2 pneumocytes from five patients. They reported fewer apertures and less aperture area in emphysematous tissue than in matched control tissue.

**Transfer limit.** Those dimensions describe individual observations. They supply no cutoff for closing a gap. Seven SBF-SEM acquisitions with one marked plane support a different level of inference. A 2D interruption could also reflect contrast, orientation or a detection error.

**Test.** Keep the original image segmentation, predicted continuation and image-supported revision independently inspectable. Compare all predictors on the same assessable continuous and discontinuous intervals. Count unsupported bridges separately from recoveries on continuous course. Preserve competing routes and unassessable intervals. If event labels are missing, report proposed bridges and visible evidence for review. No aperture frequency or biological diagnosis follows from a drawing omission.

### 8. What width can mean

**Jensen, Gundersen and Østerby · [Membrane thickness distributions from orthogonal intercepts](https://pubmed.ncbi.nlm.nih.gov/423237/) · Abstract**

**Observed.** The paper derives a distributional relationship between measured orthogonal intercepts and membrane thickness under a membrane model with random section planes. It discusses assumptions for reconstructing a thickness distribution.

**Transfer limit.** A skeleton-normal profile, a boundary-defined orthogonal intercept and an underlying 3D thickness are distinct measurements. The acquisition history here does not establish random sampling or a representative surface population.

**Test.** On the same supported serial patch, vary a registered cut orientation while holding slab thickness and sampling fixed. Then vary thickness at fixed orientation. Measure how the apparent 2D intercept and visible course change. Retain calibration, contours and interpolation support. This tests the forward operator and sensitivity to sectioning. A unique recovered anatomy or a population thickness distribution remains outside the evidence.

## The comparison that separates geometry from ordinary smoothness

```mermaid
flowchart TD
    S["Acquired SBF-SEM planes and calibrated contours"] --> G{"Supported local membrane surface?"}
    G -->|No| H["Report limited geometry and retain image-only results"]
    G -->|Yes| V["Virtual sections with parent, orientation, slab and sampling"]
    T["Predeclare a TEM interval U and surrounding context C"] --> Q["Expose only admissible C inputs to matching"]
    Q --> L["Linear continuation from both flanks"]
    Q --> D["Retrieve from other TEM tissue"]
    Q --> R["Rank virtual sections by C alone"]
    V --> R
    L --> K["Lock choices, weights, predictions on U and abstentions"]
    D --> K
    R --> K
    K --> A["Reveal independent target evidence and score each prediction"]
    K --> B["Allow native pixels to evaluate proposed edges"]
    I["Original image-derived segmentation"] --> B
    A --> M["Report conditional prediction separately"]
    B --> N["Compare image-only and guided refinement, retaining disagreements"]
```

1. **Define the test before retrieval.** Lock held tissue groups, interval coordinates, physical context, reference eligibility, cut ranges, scoring rules and the treatment of abstentions. Keep overlapping tissue and alternate magnifications of the target out of reference and calibration data. Record intervals selected after seeing a failure separately as exploratory cases.
2. **Check what each feature could see.** Disjoint pixel sets alone are insufficient. A full-image segmentation, global normalization, attention token, skeleton, spline, registration transform or crop decision may already encode the hidden interval. Derive the matching representation from permitted context only, with recorded input footprints. Exclude features whose support touches the target. If a valid flank is unavailable, abstain. Keep the acquired image product separate and inaccessible to ranking. Replay correspondence in a process that receives only the allowed context and reference records. Require identical candidates, weights and predictions.
3. **Make the lock replayable.** Retain source hashes, tissue group, context and target footprints, calibration, descriptor support, reference IDs, parent contours, observation parameters, scores, ties, candidate weights and every prediction before revealing target evidence. The target portion of a virtual section may supply a prediction only after its rank and weight are fixed. If no compatible reference carries positive weight, record an abstention. A changed window or reranking after disclosure creates a new exploratory record.
4. **Evaluate one claim at a time.** Compare the three locked predictions on the same intervals. Pair within field, then summarize by tissue region with coverage and signed differences. Report course recovery, wrong routes, visible gaps, apparent width error where independent edges exist, and unresolved counts. A spline can serve as a second smoothness control. A gain over linear continuation alone leaves the TEM-library explanation open. A gain obtained by dropping difficult intervals or bridging verified gaps requires explicit qualification.
5. **Keep endpoints separate.** Score conditional prediction before any image-guided revision. Then compare the unchanged native operator against each guided variant with the same proposal budget. Preserve the original mask, geometric agreement map and revised image-supported mask. Export observed profile widths and virtual-section sensitivity separately. Neither comparison identifies the true 3D anatomy of an unpaired TEM field.

## Retrieval record

Valency MCP `get_paper_by_id` resolved all eight supplied identifiers on 17 December 2026 with abstracts enabled and citation enrichment disabled. The numbered readings identify the inspected material. The following request IDs allow the lookups to be traced. The direct links above lead to the corresponding records. No additional studies entered this review.

| Reading | Lookup | Valency request |
|---|---|---|
| 1 | [PMC3046663](https://pmc.ncbi.nlm.nih.gov/articles/PMC3046663/) | `c0a43c0900a145738d186eb8ce03b0a1` |
| 2 | [PMID 42952137](https://pubmed.ncbi.nlm.nih.gov/42952137/) | `4a82f2d1c22546489955bdfd1074d0d5` |
| 3 | [2404.00667v1](https://arxiv.org/abs/2404.00667) | `118dbcba64734229b009cc580af351d3` |
| 4 | [PMC13060279](https://pmc.ncbi.nlm.nih.gov/articles/PMC13060279/) | `82a0927c50b14d9e8f33bfc89692e08f` |
| 5 | [PMID 20851199](https://pubmed.ncbi.nlm.nih.gov/20851199/) | `27648db470a1488a88c12a247a1a174b` |
| 6 | [PMC12998695](https://pmc.ncbi.nlm.nih.gov/articles/PMC12998695/) | `5032e7784709459488e8c2ab0b20f5a7` |
| 7 | [PMC2662946](https://pmc.ncbi.nlm.nih.gov/articles/PMC2662946/) | `bcb2a96fed424505a4adfdbdb3b37073` |
| 8 | [PMID 423237](https://pubmed.ncbi.nlm.nih.gov/423237/) | `d6d9371255324e899bb3f6c4c25aa607` |
