# NOMAD 1.12 — Basement membrane segmentation and quantification

**Phase 1 · Problem specification and feasibility analysis**  
Charité – Universitätsmedizin Berlin · Machine Learning for Microscopy Hackathon 2026  
[Challenge brief](https://nomad.physik.hu-berlin.de/projects/NE1mfyAZTMGXYMzBg_bhCQ/files/README.md) · [Project files](https://nomad.physik.hu-berlin.de/projects/NE1mfyAZTMGXYMzBg_bhCQ/files) · Export examined 16 December 2026

[Phase 2 — Methods and evidence](NOMAD_Phase_2.md) · [Phase 4 — Experimental protocol](NOMAD_Phase_4.md)

## 1. What the data can tell us

The organizers ask for automated detection, pixel segmentation and quantitative analysis of basement membrane thickness, continuity, interruptions and irregularities. Their broader aim includes discovering new patterns across organs. Our extension is to use **the distinctions a pathologist needs to make** to decide which recognition errors deserve investigation.

Consider a band that fades along a capillary. A system could lose the interface, switch to a nearby cell border, continue along the right course but erase the change, or both follow the course and flag the change. Each failure has a different remedy. The two intended outputs at the same location are **which structure is here?** and **what, if anything, has changed about it?**

This audit identifies the observations available for each judgment. Sections 2–4 document the anatomy, sampling and supervision. Sections 5–6 translate them into experimental units and state what a run can resolve. The literature review supplies the scientific rationale for the comparisons. The protocol selects a first series of experiments.

| Question about recognition | What would go wrong for a reader? | Evidence available in this export |
|---|---|---|
| Detection | An entire stretch is missed | Count marked components receiving any prediction and how much of each is recovered. The 37 unmarked fields have unknown target status |
| Discrimination | A neighbouring cell border or collagen is selected | Measure excess area and movement away from the drawing. Specific lookalikes have no identity labels |
| Localization | The profile is sampled off centre | Compare offsets from the marked course in nm and vary placement within the original image |
| Delineation | One or both tissue edges are misplaced | Compare image-derived profiles and their response to known geometric changes. The drawings give locations, with no paired edge standard |
| Continuity | A real change is bridged or a faint stretch is dropped | Track score and coverage between marked flanks before and after refinement. Natural interruptions have no event labels |
| Instance association | Two nearby interfaces merge or the contour switches between them | Inspect spatial correspondence across views. The binary labels omit instance and epithelial versus endothelial identity |
| Dependence on context | The same local evidence receives different interpretations as surroundings change | Compare local and wider context using the same training coordinates and native image |
| Uncertainty | Difficult intervals disappear from the report or receive high confidence | Relate score and abstention to missed marks, displacement and reproducibility. Calibration for disease requires outcome labels |

Scale, contrast, reference selection and transfer to another region are conditions under which these capabilities can change. Each experiment needs both a capability and a condition. For example, the effect of contrast on localization has a different reference and denominator from the effect of contrast on classification of a local change.

## 2. Scientific background and definition of the target

### The structure of interest

The [biological background document](https://nomad.physik.hu-berlin.de/projects/NE1mfyAZTMGXYMzBg_bhCQ/files/Biological%20Background%20for%20the%20Hackathon%20Challenge_only%20lung.pdf), pp. 1–4, defines the basement membrane as a specialized layer of extracellular matrix at the interface between cells and supporting tissue. It supports and anchors cells and separates tissue compartments. The term originated in light microscopy. Electron microscopy resolves finer components, which matters when deciding exactly what a segmentation encloses.

| Anatomical component | Position and appearance in the organizers’ description | Relevance to segmentation |
|---|---|---|
| Lamina rara, also called lamina lucida | Relatively electron-lucent zone adjacent to the basal cell surface | A lighter region can lie within the target |
| Lamina densa | Relatively compact, electron-dense zone beneath the lamina rara | A recognizable band that can help locate the interface |
| Fibroreticular lamina | More fibrous region linking the basal lamina to the underlying connective tissue | Its outer extent can be difficult to distinguish from surrounding material |

The first two components form the **basal lamina**. The broader basement membrane includes the fibroreticular lamina. The organizers recommend beginning with the basal lamina, and the distributed notebook explicitly identifies it as the object marked by hand. This gives the project a consistent primary target. A measurement confined to the dense band, a measurement of the basal lamina and a measurement spanning the entire basement membrane refer to different anatomical extents. The name attached to a reported width needs to identify the extent actually measured.

### Why the human lung is a useful setting

At the alveolar blood–air barrier, an epithelial cell faces the air space and an endothelial cell lines the adjacent capillary. Each has an underlying basal lamina. In thin portions of the barrier these layers can come together and form a shared structure that helps keep the diffusion distance short. Elsewhere, intervening tissue separates them. Consequently, a field can contain several nearby interfaces, and the number of distinguishable bands can change along the tissue.

The organizers identify **location, shape and electron density** as complementary recognition cues. Location relates a band to the cells and the intervening tissue. Shape allows it to be followed along a changing contour. Electron density supplies local evidence about its internal structure. The brief specifically names collagen fibres and cell membranes as potential lookalikes. Preparation, staining, magnification and contrast affect how readily individual layers can be distinguished.

This makes anatomical identity central to both project objectives. A system that switches from a basal lamina to a neighbouring cell border can produce an uninterrupted contour with a precise but irrelevant width. Conversely, a system that correctly follows the interface through a faint region may still need to flag that region as unsuitable for measuring both edges.

### What constitutes a structural change?

The project background discusses thickening, thinning, irregularity and discontinuity in disease. It uses tumour invasion to illustrate the importance of the relationship between epithelial cells and their supporting boundary. For the lung challenge, the immediate observations are variations **along an interface**, **between interfaces** and **across serial sections**. Comparing disease states or observing progression over time would require a different sampling design.

Human lung research gives a concrete reason to retain separate descriptors. [Sirianni and colleagues](https://pmc.ncbi.nlm.nih.gov/articles/PMC2662946/) studied apertures beneath type II alveolar epithelial cells. The observed frequency of gaps differed between emphysematous and nonemphysematous regions, while mean gap width was similar. They counted gaps relative to eligible cell profiles and examined the corresponding structures through serial sections. The relevant lesson for this project is that **how often a feature occurs, how large it is and where it occurs can carry different information**. The definition of the structure and the denominator determine the interpretation.

## 3. Data available to the project

### Acquisition and supervision

The export contains 53 original image arrays in two acquisition series. A field identifier below consists of the modality and the number in the original filename. T26 and S26, for example, refer to different acquisitions.

| Property | Conventional TEM | Serial block-face SEM |
|---|---|---|
| Instrument recorded in NeXus | Zeiss EM 906, 80 kV, 2,048 × 2,048 CCD | Zeiss GeminiSEM 300 |
| Organization | 46 fields, T01–T46, acquired at several magnifications | Seven consecutively numbered planes, S25–S31 |
| Original image array, width × height | 2,048 × 2,048 | 4,638 × 4,068 |
| Encoding | 8-bit greyscale | 8-bit greyscale |
| Lateral sampling | 2.548–25.735 nm per pixel | 7 nm per pixel |
| Physical field size | Square fields, 5.22–52.71 µm per side | 32.466 × 28.476 µm per plane |
| Binary basal-lamina references | T05, T11, T17, T26, T28, T38, T39, T44, T46 | S31 |
| Additional unmarked images | 37 fields | Six adjacent planes |
| Main analytical value | Recognition across fields and sampling scales, local measurement and comparison with existing markings | Spatial correspondence, continuity through depth and transfer to a second imaging modality |

The TIFFs and NeXus files provide alternative representations of the acquisitions. The two files under `data/` duplicate marked T05 and original S26. Across the export the NeXus sample name is `Os80_IIb`. The available sampling units for analysis are fields, identifiable regions of shared tissue and a serial sequence. Patient-level grouping would require a specimen map.

### What the sampling permits

The [TEM metadata table](https://nomad.physik.hu-berlin.de/projects/NE1mfyAZTMGXYMzBg_bhCQ/files/TEM_metadata.pdf) reports the pixel width and height for each field. The NeXus coordinate axes provide the corresponding values at higher precision. The following table groups the original acquisitions by lateral sampling and identifies the coverage available at each scale.

| Sampling, nm/px | Recorded magnification | Field width, µm | Fields | Count | Marked |
|---:|---:|---:|---|---:|---|
| 2.548 | 16,700× | 5.22 | T16 | 1 | — |
| 3.377 | 12,930× | 6.92 | T17–18, T21–26, T44–46 | 11 | 17, 26, 44, 46 |
| 4.188 | 10,000× | 8.58 | T02–04, T06–07, T35–36, T42 | 8 | — |
| 5.510 | 7,750× | 11.29 | T08–09, T11–15, T19–20, T27–31, T37–39, T43 | 18 | 11, 28, 38, 39 |
| 7.345 | 6,000× | 15.04 | T34 | 1 | — |
| 12.133 | 3,597× | 24.85 | T40–41 | 2 | — |
| 15.610 | 2,784× | 31.97 | T05, T33 | 2 | 05 |
| 19.980 | 2,156× | 40.92 | T01, T10 | 2 | — |
| 25.735 | 1,670× | 52.71 | T32 | 1 | — |

**The two best represented scales are 3.377 and 5.510 nm per pixel.** Each group has four marked fields. A difference between groups can reflect both acquisition scale and the particular tissue photographed. Resampling an individual field allows the effect of digital sampling to be examined with its anatomy held fixed. The 4.188 nm group adds eight images at an intermediate scale. T05 supplies a marked wide field. The remaining scales broaden the range over which the system can be exercised. Quantifying accuracy at the unmarked scales would require corresponding references.

Scale affects both the detail available for measurement and the physical context available for identification. A 512-pixel window covers 1.73 µm at the finer of the two main marked scales and 2.82 µm at the coarser. A hypothetical 50 nm band would span about 15 and 9 pixels respectively, and just over 3 pixels in T05. The 50 nm example illustrates sampling geometry. It is independent of the biological width of the target and the physical thickness of the tissue section.

### Data properties that have practical value

**The unmarked fields expand the range of appearances.** Of 37 unmarked TEM fields, 22 share a sampling scale with at least one annotated field. The other 15 represent six additional scales. The former offer material for studying variation in image content at familiar sampling. The latter support exploratory transfer and representation learning. When a field contributes to adaptation or reference selection, its role changes from independent evaluation material to development material.

**Some acquisitions permit comparisons on the same tissue.** Registration of original images identified examples of shifted fields at the same sampling, including T25/T26 and T44/T45. There are also overviews containing higher-magnification fields, including T10 with T11 and T17, and T40 with T44 and T46. These relationships offer a way to distinguish repeatability from generalization. For generalization, a crop, its parent overview and overlapping views belong to the same tissue region. For repeatability, the correspondence itself is valuable.

**The target occupies a small proportion of a field.** The nine TEM masks contain 846,152 marked pixels out of 37,748,736, or 2.24% combined. Individual fields range from 0.87% to 4.15%. At this prevalence an all-background output would reach 97.76% pixel accuracy while missing every mark. A useful assessment therefore needs to account for how much target was recovered and how much additional tissue was selected.

**The serial data support two distinct uses.** The seven SEM planes share a lateral calibration and field size. S31 can serve as a reference for transfer from TEM or as an annotated starting point for tracking toward S25. In the first use, S31 provides an evaluation example. In the second it supplies information to the algorithm. This distinction determines what can be concluded from the resulting sequence.

### Which fields can be held out together?

The audit screened all 1,035 pairs of TEM fields and retained 49 candidate overlaps after review. **Two pairs have drawings in both views**, T05/T11 and T11/T17. They share T11. In 16 pairs only one image is marked, and in 31 neither is marked. The two drawings in a pair refer to separate acquisitions. Their authorship and independence are unknown.

The approximate registered footprint covers 66% of T17 in T11 and 18% of T11 in T05. The latter footprint contains only about 0.3% of T05’s marked pixels. T11/T17 is therefore the most informative direct comparison between two drawings. For the other pairs, the principal question is how the system behaves on the same visible tissue.

A practical way to avoid reuse of the same tissue is to connect fields whenever the audit found an overlap, then hold each connected group out as a unit. The 49 links yield eight groups, five containing drawings. The current route and repeat inventories are defined in Phase 4 §§4B and 6. The earlier 121-site set is historical. The screen used translations of scale-matched, contrast-filtered tissue on a 768-pixel grid after an initial coarse search. Keeping even tentative links together is a conservative choice for this comparison. These are provisional image groups. The common sample string `Os80_IIb` gives no patient count.

| Marked fields kept together | All fields in that connected group | Eligible single references per held-out target |
|---|---|---:|
| T05, T11, T17 | T01–T18 | 6 |
| T26 | T24–T26 | 8 |
| T28 | T28 | 8 |
| T38, T39 | T32–T39 | 7 |
| T44, T46 | T40–T46 | 7 |

This yields **62 ordered reference–target comparisons** from nine marked fields, including 20 at matching scales and 42 across scales. The design permits exhaustive testing of reference choice. Its evidence about transfer rests on the five held-out groups. Several apparent replicates share both tissue and training examples. A useful summary shows every target, averages targets within each group, then gives each group equal weight. Report the full range and the effect of leaving each group out of the summary. A significance test treating 62 comparisons or thousands of pixels as independent would overstate precision.

## 4. What the supplied notebook contributes

The [example notebook](https://nomad.physik.hu-berlin.de/projects/NE1mfyAZTMGXYMzBg_bhCQ/files/example_basallamina.ipynb) gives a worked example on T05. It reads the NeXus coordinate axes, derives physical sampling, separates connected regions of the drawing, extracts their centrelines and applies a Euclidean distance transform. Its saved output provides a concrete reference for verifying the data import.

| T05 quantity | Organizer’s worked example |
|---|---:|
| Image and field size | 2,048 × 2,048 pixels over 31.97 × 31.97 µm |
| Marked pixels | 61,658, or 1.47% |
| Connected regions using eight neighbours | 21 |
| Largest region | 20,451 pixels |
| Approximate length by counting skeleton pixels | 90.0 µm |
| Median width of the drawing | 156 nm |

The notebook supplies the starting location for morphometry. It explicitly suggests estimating tissue thickness from the grey-value profile across the band. It also explains why several preferred brush widths appear in its demonstration. The supplied drawings serve as localization references. The positions of the anatomical edges in the original image determine the apparent tissue width.

For computational work, the clean original and the corresponding binary mask are the two inputs to pair. The notebook’s last section explains that the marked TIFF was also converted to greyscale, so its tint can affect the signal. The conversion records describe how the colour information became a separate binary array. In this export every marked field has an original counterpart.

## 5. What a run can use

### Whole fields for recognition

Use each clean field as the model input. A marked field supplies a location reference for training or scoring, according to its group. For a held-out group, withhold all overlapping acquisitions from fitting, normalization, example choice and adaptation. The unmarked groups T19–T23, T27 and T29–T31 provide additional images for exploratory application. The primary comparison uses the five marked groups.

### Historical design check only · retired focal edit

Phase 2 Appendix A explains the circular discrimination score. Keep the following construction solely for audit. The active benchmark uses unedited reference fields. The optional global contrast stress test in Phase 5 has a different purpose.

A local comparison needs a marked centre, a course on both sides, and enough visible tissue to manipulate context without touching another test site. I counted eligible sites on the original masks for one proposed experiment. Selection used geometry alone, before fitting any model or inspecting which sites would yield a favourable score.

| Held-out group, named by its first field | Marked fields and eligible sites | Total |
|---|---|---:|
| T01 | T05 (53), T11 (9), T17 (5) | 67 |
| T24 | T26 (9) | 9 |
| T28 | T28 (13) | 13 |
| T32 | T38 (8), T39 (10) | 18 |
| T40 | T44 (8), T46 (6) | 14 |
| **All** | **9 fields** | **121** |

T05 alone supplies 53 of the 121 sites. A pooled site average would give this single wide field almost half the influence. Report sites within fields, fields within groups and groups with equal weight. The eligibility rule favours long, locally traceable stretches. Short fragments, endpoints and junctions remain in the whole-field recognition analysis.

**Reproduction.** Thin the binary drawing by Zhang–Suen thinning and retain the eight-connected component ID of the original paint. Visit skeleton pixels in row-major order. Require at least 700 nm from the image boundary and at least 1,600 nm from any previously accepted centre in the same field. Within 175 nm, require at least seven skeleton points of the same component and a principal variance greater than four times the other. Project same-component skeleton points at radii 400–550 nm onto that principal axis. Retain the centre if both signs occur. Distances use the original pixel pitch. This selects two flanks by geometry. A complex component may still contain more than one anatomical course.

**Control construction checked.** For intensities scaled to [0, 1], a global contrast reduction maps each value *I* to *0.5I + 0.25*. Its focal counterpart uses the identical map inside 180 nm of each centre, returning to the original through a half-cosine taper ending at 300 nm. The minimum spacing keeps the surrounding profiles separate. I constructed the two images for every marked field and verified identical intensities within 180 nm to absolute tolerance 10⁻¹², and unchanged focal-image surroundings from 300 to 700 nm at all 121 sites. The proposed scales are experimental controls, with no clinical cutoffs implied.

The evaluator uses the supplied positions to construct the challenge and score the responses. Models receive only images and calibration. Performance at a known site measures a different ability from finding it unaided across a full field. Both denominators matter.

### Natural repeats for checking reproducibility

T26/T25, T44/T45, T11/T13 and T17/T18 supply four same-sampling overlaps across three groups. Phase 2 gives their registration offsets and an exploratory profile calculation. T11/T17 adds a comparison across magnifications. The common footprint is the denominator. S25–S31 are different planes through tissue, so a change between planes may be anatomical. Report persistence by plane separately.

## 6. What counts as evidence for each branch?

**Robust recognition.** Estimate how an intervention changes recovery of the marked course at comparable selected area. Inspect which components, positions and groups gained or lost coverage. The drawing is the reference for location. Identifying the exact structure responsible for an extra prediction requires a reviewed identity at that position.

**Morphological review.** Quantify which observations change when a method misses or displaces the course. The primary comparison is whole-field Dice, with precision and recall. Use the continuity, route and profile checks to explain effects on the same stretches. The export contains no independently adjudicated local findings or case diagnoses.

[Phase 3](NOMAD_Phase_3.md) states both hypotheses. [Phase 4](NOMAD_Phase_4.md) defines the common benchmark. [Phase 5](NOMAD_Phase_5.md) governs subsequent investigations.

## 7. Source and implementation notes

**Project documents.** The [README](https://nomad.physik.hu-berlin.de/projects/NE1mfyAZTMGXYMzBg_bhCQ/files/README.md) defines the expected output. The five-page biological background document covers the tissue and layer definitions, the lung application, practical recognition cues and the SEM calibration. The [TEM metadata PDF](https://nomad.physik.hu-berlin.de/projects/NE1mfyAZTMGXYMzBg_bhCQ/files/TEM_metadata.pdf) tabulates all 46 fields. The [notebook](https://nomad.physik.hu-berlin.de/projects/NE1mfyAZTMGXYMzBg_bhCQ/files/example_basallamina.ipynb) is the source for the T05 worked example. The [TEM electronic lab notebook](https://nomad.physik.hu-berlin.de/projects/NE1mfyAZTMGXYMzBg_bhCQ/files/TEM_nxs_files/Lung_Alveolar_basement_membrane.eln_data.yaml), [experiment record](https://nomad.physik.hu-berlin.de/projects/NE1mfyAZTMGXYMzBg_bhCQ/files/TEM_nxs_files/Lung_Alveolar_basement_membrane.archive.yaml) and [conversion record](https://nomad.physik.hu-berlin.de/projects/NE1mfyAZTMGXYMzBg_bhCQ/files/TEM_nxs_files/Lung_Alveolar_basement_membrane.nxem.archive.yaml) document the acquisition and processing history. The inventory counts refer to the arrays present in the export.

The [input manifest](reference/nomad_inputs.json) lists the active NeXus files, array checksums and group assignments. The image files remain in the separate NOMAD export.

**Array mapping.** The paths below are relative to `/entry1/measurement/`. For example, the T05 input comes from `TEM_nxs_files/Os80_IIb_05.nxs` and its location reference from `TEM_nxs_files/Os80_IIb_05_Basallamina.nxs`. The suffixes for T28 and S31 are `Basallmina` and `Basalamina` respectively.

| Quantity | File | NeXus location |
|---|---|---|
| Original greyscale intensities | Original acquisition | `event1/image1/image_2d/real` |
| Horizontal and vertical position | Original acquisition | `event1/image1/image_2d/axis_i` and `axis_j` with their units |
| Binary drawing | Marked counterpart | `event2/image1/image_2d/real` |

**Calibration.** The interval between adjacent axis coordinates gives the in-plane pixel spacing. TEM coordinates use nm and SEM coordinates use µm. The original TEM arrays match the first 2,048 rows of their 2,099-row TIFFs. The SEM arrays match the full TIFFs. The brief gives approximately 70 nm for section thickness and the structured sample record gives 50 nm. Neither value specifies the verified step between successive SEM planes. In-plane measurements use the calibrated axes, and depth can be reported by plane number until the acquisition step is confirmed.

**Derived quantities.** The field widths, grouped scale counts, painted fractions and crop examples are calculations from the export. The shared-region examples come from matching tissue texture in the clean images at common sampling. They illustrate relationships relevant to research design and leave the complete specimen layout open. The literature links support the methodological interpretation. The companion [Phase 2 review](NOMAD_Phase_2.md) compares the studies and their evaluation methods in detail.
