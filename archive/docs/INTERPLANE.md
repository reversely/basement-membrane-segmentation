# INTERPLANE

*Automated basement membrane segmentation and cross-modal morphometry through virtual sectioning.*

**Document of record · 17 December 2026**

The researcher's methodology follows in full. For what has been measured,
see the [evidence map](progress/maps/interplane.md) and [current state](handoff/CURRENT.md).
The [local dataset audit](NOMAD_Phase_1.md) and [challenge brief](http://127.0.0.1:8765/challenge)
provide the acquisition context.

---

I've gone back through the scientific literature and your original dataset audit. I think there is a solution worth pursuing, but there are several decisions we need to make about what constitutes evidence in this particular application.

I'm keeping your original research question fixed throughout.

> **Can AI learn how basement membrane morphology is expressed across different electron microscopy techniques, and use that relationship to improve the automated quantification and discovery of structural variations?**

## 1. Start with what the researchers actually need to segment

I revisited your [original dataset audit](https://chatgpt.com/library?file_id=libfile_fde3_f-151aa22de5b88191ae58c8fb030b5a8a_c451caad8a7881918b1f4770d57ae656&account_id=personal).

There are several particularly important details.

- The organizers explicitly identify the **basal lamina** as the initial segmentation target.
- The nine annotated TEM acquisitions contain approximately 846,000 marked pixels, representing 2.24% of their combined image area.
- The annotations were made with different brush widths.
- The organizers' notebook suggests examining greyscale profiles across the identified structure to estimate thickness.
- The SBF-SEM collection contains seven consecutive acquisitions, with one manually marked plane.

This implies two distinct computational problems.

**Recognition:** Where is the basal lamina?

**Delineation:** Where exactly are its physical boundaries?

These problems require different evidence. A model can correctly recognize the anatomical structure while producing an inaccurate estimate of its thickness. Equally, a boundary detector can accurately delineate the wrong anatomical structure.

Our framework needs to handle both.

There is published precedent for this decomposition. [Analysis of the Glomerular Basement Membrane in Images of Renal Biopsies Using the Split-and-Merge Method](https://pmc.ncbi.nlm.nih.gov/articles/PMC3046663/) combined image segmentation, morphological processing, skeletonization and statistical width analysis across 34 TEM images. [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC3046663/?utm_source=chatgpt.com)

This gives us the first implementation decision.

**The segmentation system should produce both a membrane localization mask and an anatomically estimated boundary mask.** Their training supervision and evaluation must remain distinguishable.

---

## 2. How do we get an automated segmentation system that works with this little data?

There is a considerably more appropriate literature base for your dataset than large-scale supervised volumetric segmentation.

### Reference-based segmentation

[DINOSim: Training-Free Semantic Segmentation on Microscopy Images](https://pubmed.ncbi.nlm.nih.gov/42952137/)

The authors use a pretrained DINOv2 encoder, compare image features against reference regions, generate initial segmentation labels and refine predictions through nearest-neighbour classification. They also developed an interactive napari implementation. [pubmed.ncbi.nlm.nih.gov](https://pubmed.ncbi.nlm.nih.gov/42952137/?utm_source=chatgpt.com)

### Weakly supervised cross-domain segmentation

[Weakly-Supervised Cross-Domain Segmentation of Electron Microscopy with Sparse Point Annotation](https://arxiv.org/abs/2404.00667)

This research directly addresses label scarcity, heterogeneous electron microscopy domains and incomplete annotations. The authors use sparsely annotated target-domain instances to support transfer from a labelled source domain. [arxiv.org](https://arxiv.org/abs/2404.00667?utm_source=chatgpt.com)

### Generalist electron microscopy segmentation

[NucleoNet and DropNet](https://pmc.ncbi.nlm.nih.gov/articles/PMC13060279/)

The authors established a shared segmentation system trained across several EM modalities, including TEM and SBF-SEM. [pmc.ncbi.nlm.nih.gov](https://pmc.ncbi.nlm.nih.gov/articles/PMC13060279/?utm_source=chatgpt.com)

### What I would take from these papers

Use the supplied annotations as a **reference collection for automated recognition**.

Extract features from annotated tissue and search for compatible features throughout the unannotated acquisitions. Preserve the physical scale and the surrounding anatomical context of each reference.

This gives the system a meaningful initial task without requiring the researcher to annotate hundreds of additional acquisitions.

There is an important limitation to address immediately. General-purpose vision-transformer features can be spatially coarse relative to a basal lamina. Therefore, feature correspondence should identify candidate regions, followed by high-resolution boundary estimation using the original pixels.

This also creates an opportunity to investigate the provenance of a segmentation. For any identified region, a researcher could inspect which reference examples contributed to its recognition.

That is the first join, at the level of **image representation and anatomical recognition**.

It still leaves the more interesting geometric relationship between TEM and SBF-SEM unresolved.

---

## 3. Where the third dimension makes a substantive difference

Here is the central mathematical problem.

Suppose a TEM segmentation contains this sequence of observations along a membrane:

- A clearly delineated membrane.
- A region where the membrane becomes difficult to distinguish.
- A clearly delineated membrane again.

There are multiple possible explanations for the middle region.

The membrane could genuinely be interrupted. It could change orientation. The boundary contrast could deteriorate. Two neighbouring anatomical structures could become difficult to distinguish. The segmentation algorithm could simply have failed.

An experienced microscopist uses surrounding tissue and structural context to interpret that region.

The computational question is whether we can use the morphology represented in SBF-SEM to improve this process.

### The critical change to the previous join

Previously, we were trying to find the three-dimensional geometry that best reproduced an entire observed TEM profile.

That approach introduces circularity.

If I search for a geometry that reproduces the observed thickness, and subsequently demonstrate that the retrieved geometry predicts that thickness, I've constructed an agreement through the search procedure itself.

There is a better way to formulate this.

**Use part of the observation to establish correspondence and reserve another part for prediction.**

This has methodological relatives in patch-based label fusion and masked segmentation completion.

- [Coupé et al., Patch-based segmentation using expert priors](https://pubmed.ncbi.nlm.nih.gov/20851199/) uses similarities between image patches and reference examples to estimate segmentations. [pubmed.ncbi.nlm.nih.gov](https://pubmed.ncbi.nlm.nih.gov/20851199/?utm_source=chatgpt.com)
- [A label masked autoencoder for image-guided segmentation label completion](https://pmc.ncbi.nlm.nih.gov/articles/PMC12998695/) investigates recovering missing segmentation information using image evidence and surrounding label context. [pmc.ncbi.nlm.nih.gov](https://pmc.ncbi.nlm.nih.gov/articles/PMC12998695/?utm_source=chatgpt.com)

These establish related computational principles. Applying them to virtual sections of pulmonary basal lamina is the proposed research contribution here.

## 4. The mathematical join — conditional morphological correspondence

This is the formulation I would develop further.

### Step A. Establish the observed segmentation

Let the automated TEM segmentation produce a probability field:

$$
p_T(x,y)=f_T(I_T)
$$

The corresponding SBF-SEM segmentation produces:

$$
p_S(x,y,z)=f_S(I_S)
$$

Preserve the original probabilities, segmentations and source images.

### Step B. Construct the geometric reference collection

Reconstruct local membrane patches from serial SBF-SEM observations.

For a reconstructed patch $G_j$, generate virtual sections under a set of observation parameters $\theta$:

$$
V_{j,\theta}=\mathcal P_\theta(G_j)
$$

Each virtual section retains its parent geometry, physical orientation, section thickness, sampling parameters and contributing serial contours.

The virtual sections provide a collection of two-dimensional morphological examples with known three-dimensional provenance.

### Step C. Separate the observed region into context and target

For a TEM region under investigation, define:

- $C$ as the surrounding membrane morphology available for establishing correspondence.
- $U$ as the region whose segmentation we want to investigate.

These regions are disjoint.

$$
C\cap U=\varnothing
$$

The context could include the direction of the membrane approaching the region, local curvature, apparent width on either side, neighbouring boundaries and anatomical compartment.

The target contains the information we want to predict.

### Step D. Search using the context alone

Compute the compatibility of candidate virtual sections with the observed context.

$$
d_{j,\theta}=
D\left(
\phi(M_T|_C),
\phi(V_{j,\theta}|_C)
\right)
$$

Here, $\phi$ represents the morphological descriptors, and $D$ represents an explicitly defined distance between them.

The target region is excluded from ranking.

That exclusion is fundamental.

### Step E. Investigate what compatible geometries predict

For each retrieved candidate, inspect its corresponding target region:

$$
V_{j,\theta}|_U
$$

The framework can now ask:

- Do compatible geometries consistently contain a membrane through this region?
- Do some contain interruptions?
- How variable is the expected apparent width?
- Are there multiple plausible courses for the membrane?
- Does the acquired image contain evidence supporting any of them?

One possible computational summary is a weighted agreement map:

$$
A_U(x,y)=
\frac{\sum_{j,\theta}w_{j,\theta}
V_{j,\theta}(x,y)}
{\sum_{j,\theta}w_{j,\theta}}
$$

The weights are derived from context similarity and adjusted for duplicate sampling of the same parent surface.

This map represents agreement among retrieved morphological examples. Its calibration as a biological probability would require additional evidence.

**Now we have a computational relationship that produces a prediction the original search was prevented from seeing.**

---

## 5. The objection I would raise against this myself

Why would we need SBF-SEM to do this?

Practically any competent segmentation model could infer a smooth continuation between two membrane fragments. Linear interpolation or spline fitting might produce comparable predictions at considerably lower computational cost.

This is a serious objection.

The three-dimensional representation must contribute information beyond ordinary two-dimensional smoothness.

There are several configurations where this becomes interesting.

| Configuration | Information available from surrounding 2D morphology | Additional information available from volumetric examples |
|---|---|---|
| Smooth membrane | Local direction and width | Orientation through depth |
| Fold | Multiple adjacent profiles | Whether profiles belong to a connected surface |
| Aperture | Apparent interruption | Spatial extent and surrounding surface configuration |
| Branching appearance | Several possible continuation paths | Relationships between neighbouring profiles through depth |
| Oblique section | Apparent broadening | Possible range of underlying surface inclinations |

An ordinary interpolation algorithm provides a useful competing explanation. So does a reference collection made exclusively from two-dimensional TEM segmentations.

The method needs to retain these alternatives.

The scientific value of the SBF-SEM contribution is the possibility of retrieving **different two-dimensional appearances derived from the same known three-dimensional structure**.

This is the property that an ordinary collection of independent TEM observations lacks.

## 6. The second objection — biological novelty

An algorithm that estimates the most typical continuation of a basement membrane could systematically erase unusual morphology.

This matters particularly for the lung.

Sirianni et al. documented apertures beneath alveolar epithelial cells, including individual reconstructed apertures measuring approximately 110 × 900 nm and 155 × 800 nm. They also found differences in aperture frequency between tissue conditions. [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC2662946/?utm_source=chatgpt.com)

The topology of the surface is therefore itself a biological measurement of interest.

A system designed to complete all gaps could destroy relevant evidence.

This gives us a concrete architectural decision.

### Preserve three separate computational products

| Product | Meaning |
|---|---|
| Image-derived segmentation | What the automated segmentation model detects in the acquired image |
| Geometry-derived prediction | What compatible volumetric examples predict from surrounding context |
| Image-supported refinement | What the segmentation procedure can recover when directed to examine those predictions against the original pixels |

For the initial implementation, the geometric prediction can propose additional boundary candidates. A high-resolution image operator evaluates those candidates against native evidence.

A discrepancy between the two representations becomes an investigable observation.

This creates a useful mechanism for morphological discovery. The system can identify locations where the acquired ultrastructure departs from the expectations generated by surrounding morphology and volumetric references.

Those locations could represent segmentation errors, acquisition effects, insufficient reference coverage or genuine structural variation. Their distinction remains part of the scientific investigation.

## 7. The third objection — are we actually learning an inverse?

We need to be precise about this.

There are three ascending levels of inference.

| Level | Computation | Required evidence |
|---|---|---|
| Geometric correspondence | Find compatible projected configurations | Calibrated segmentations, reconstruction and a defined similarity measure |
| Conditional prediction | Estimate unseen morphology from observed context | Independent evaluation of predicted regions |
| Biological inversion | Estimate underlying three-dimensional anatomy from a real TEM acquisition | Validated generative assumptions, representative geometric priors and appropriate reference data |

I would commit the project to the first two levels.

There is considerable prior literature on the third, especially statistical stereology. Jensen, Gundersen and Østerby derived an analytical relationship between distributions of measured intercept lengths and underlying membrane thicknesses under explicit sampling assumptions. [pubmed.ncbi.nlm.nih.gov](https://pubmed.ncbi.nlm.nih.gov/423237/?utm_source=chatgpt.com)

The supplied acquisitions offer little information about whether their sampling design supports a population-level inversion.

A conditional morphological correspondence framework can operate without making that population-level claim.

## 8. The fourth objection — where does the agent become necessary?

A conventional numerical implementation can execute most of what I've just described.

That is desirable. The scientific method should be reproducible through numerical procedures.

An autonomous agent earns its place when investigating cases in which those procedures disagree or return multiple viable explanations.

Consider an automatically identified interval where the acquired segmentation and geometric prediction disagree.

The agent has a bounded set of possible operations.

| Operation | Purpose |
|---|---|
| Retrieve additional references | Determine whether the observed discrepancy depends on limited reference selection |
| Change the physical context window | Investigate whether larger-scale anatomy resolves the ambiguity |
| Examine another acquired magnification | Obtain additional local image evidence where available |
| Inspect source serial sections | Determine whether a candidate depends on interpolation |
| Change virtual sectioning conditions | Investigate sensitivity to orientation or thickness |
| Run an alternative boundary estimation method | Determine whether segmentation assumptions drive the discrepancy |
| Preserve an unresolved observation | Record competing explanations when available evidence is exhausted |

Each operation changes the information available to the investigation.

The agent must preserve:

- The original segmentation.
- The region under investigation.
- The context used for matching.
- The reference geometries retrieved.
- The parameters of each virtual observation.
- The predictions made before examining the target.
- The subsequent image evidence.
- Any resulting segmentation changes.
- The previous and current judgments.

That gives you the durability and human-agent collaboration we discussed originally, directly connected to a scientific operation.

---

## 9. What I would actually put on the interface

Returning to DeepScan Pro and the overall winner, I would keep this extremely focused.

### Sidebar

**Acquisitions**

- TEM
- SBF-SEM

**Segmentation**

- Reference selection
- Segmentation model
- Run analysis

**Virtual sectioning**

- Orientation
- Section thickness
- Context extent
- Automatic search

**View**

- Raw
- Segmentation
- Geometric prediction
- Disagreement

### Main workspace

| Acquired TEM | SBF-SEM reconstruction | Virtual observation |
|---|---|---|
| Selected membrane and segmentation | Reference surface with interactive cutting slab | Corresponding projected morphology |
| Context and target region highlighted separately | Source contours and surface boundaries | Predicted target region |
| Native boundary evidence | Interactive orientation | Prediction agreement |

Immediately below the views, one physical profile plot comparing the image-derived and geometry-derived estimates.

Below that, a gallery of automatically identified regions where the two disagree.

Selecting a region restores its evidence. Selecting a different candidate changes the reconstruction and projection. Manipulating the plane updates the prediction. An expandable history exposes the agent's actions.

The ordinary researcher-facing operation remains straightforward.

**Load the acquisitions. Segment the membranes. Inspect where the morphology is difficult to explain. Export the measurements.**

## 10. Why this remains useful if the cross-modal prediction performs poorly

The implementation delivers several independently usable scientific outputs:

- Automated localization and segmentation of basal lamina.
- Quantitative morphology and physical measurements.
- Serial-section segmentation and reconstruction.
- An interactive virtual sectioning operator.
- A reproducible correspondence between observed and projected morphology.
- A means of investigating which observations are sensitive to geometric assumptions.

The empirical research concerns the additional contribution of volumetric information to segmentation and morphology.

The framework's utility does not require the volumetric model to outperform every image-only segmentation procedure.

However, there is a genuine minimum requirement. The acquired SBF-SEM data must support the extraction of some meaningful membrane geometry. If that is impossible, the cross-modal geometry component cannot be demonstrated on the supplied biological material. That would be a substantive reason to reconsider the project.

## 11. The research narrative I would defend

### INTERPLANE

*Automated basement membrane segmentation and cross-modal morphometry through virtual sectioning.*

**Motivation**

Basement membranes are thin, spatially complex structures whose appearance in electron micrographs varies with tissue geometry, section orientation and acquisition conditions. Automated segmentation is particularly challenging in regions containing weak boundaries, folds and apparent interruptions.

**Methodology**

We develop a framework for automated basement membrane segmentation and morphological analysis across transmission electron microscopy and serial block-face scanning electron microscopy. The framework reconstructs local membrane surfaces from serial acquisitions and computationally sections them to generate morphological reference examples with known geometric provenance.

A conditional correspondence procedure retrieves reference examples using the morphology surrounding a target region and examines their predictions within that region. The resulting geometric evidence can be compared with image-derived segmentation to investigate ambiguous boundaries and structural variation.

An interactive interface allows researchers and autonomous agents to explore these correspondences, manipulate sectioning conditions and preserve the evidence associated with their segmentation decisions.

**Scientific contribution**

A reproducible method for investigating how three-dimensional membrane morphology can inform automated segmentation and quantitative interpretation of two-dimensional electron micrographs.

---

I would retain this as the working methodology because it satisfies a particularly important constraint that our earlier approaches failed to satisfy.

**The cross-modal join has an explicit computational responsibility. It must predict something about a region that it was prevented from using to establish the correspondence.**

That makes the join scientifically interrogable. It gives the virtual sectioning environment a purpose, the agent a bounded responsibility, the interface an understandable interaction and the researchers a means of investigating the reliability of automated segmentation.

The conditional correspondence procedure is my proposed research contribution. The literature supports its individual foundations. Its application to unpaired pulmonary TEM and SBF-SEM remains an open research question, which is precisely what the methodology is designed to investigate.
