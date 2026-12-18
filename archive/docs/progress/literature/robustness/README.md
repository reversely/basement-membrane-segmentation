# Acquisition robustness

**One brightness question remains open.** Does variation in image intensity matter *before* a frozen encoder computes its features? The previous experiment added an intensity channel beside those features. It left the encoder input unchanged. The sampling results also give a clear stopping point. Only one region showed a loss specific to a coarser working grid.

[Local results and denominators](observations.md) · [Search protocol](protocol.md) · [Query definitions](queries.json) · [Valency receipts](searches/) · [Screening decisions](screening.json) · [Evidence and proposals](findings.json)

## Decision map

| Lever | What happened on the lung images | What is still plausible | Decision |
|---|---|---|---|
| Local brightness beside native features | Dice rose by 0.44–4.24% relative across the five development searches. Recall fell in each. | Added intensity information may chiefly remove unmarked predictions. Faint-site retention under reduced contrast worsened in one search. | Keep the measured gain and recall cost together. |
| Local brightness beside learned features | With T40 excluded, the same channel gave a 2.82% relative Dice gain on W and a 0.097% relative loss on W+E. | The encoder may duplicate the useful information. Alternatively, a downstream channel may arrive too late to affect its features. | Propose a controlled change to encoder input. The observed interaction rests on one search. |
| Digital sampling | Three of twelve regional comparisons lost some of the W+E advantage over E after coarsening. Two still lost after restoring the grid. | Lost image detail can explain two cases. A change in physical support remains possible in one. | Hold the pitch proposal. No search met the two-region prerequisite. |

W represents local image statistics. E represents a frozen DINOv2 encoder. Each search sealed one of five overlapping tissue groups. A region excluded from development contributes no outcomes to that search. The rows above use the same nine originals repeatedly and establish no independent tissue replication.

## What the papers add

### Renal TEM reveals the problem but leaves the cause open

[Cao et al.](https://doi.org/10.1155/2019/1684218) approached brightness differences by pooling pixels from several gray ranges and combining intensity-specific forests. Their design changes the distribution of training examples and the way predictions are selected. The [original review](../../../NOMAD_Phase_2.md) also identifies an expert choice between candidate masks. A gain from that system cannot tell us whether changing the input to a fixed representation would help.

[Curti et al.](https://doi.org/10.1159/000542658) report robustness across magnification and contrast in a renal TEM pipeline evaluated on 42 biopsies. Their reported R² of 0.85 concerns thickness estimates. It gives no Dice difference for the faintest parts of an image. The [TEAMKidney preprint](https://doi.org/10.1101/2025.11.05.686793) combines self-training and panoptic segmentation on a collection of 12,991 renal images spanning instruments, magnifications and species. Both studies show why acquisition diversity matters. Neither abstract reports a matched normalization effect for a frozen encoder in lung tissue.

### Normalization can help or hurt

| Evidence | What changed | What that permits us to infer |
|---|---|---|
| [Fuster-Barceló and Uhlmann, preprint](https://arxiv.org/abs/2602.08505v2) | Frozen and low-rank-adapted models trained separately and jointly on two EM mitochondria datasets | Joint training degraded performance even after adaptation. The feature mismatch could arise from preparation, tissue, sampling or intensity. |
| [Franco-Barranco et al.](https://doi.org/10.1016/j.cmpb.2022.106949) | Image style, self-supervision and multitask strategies for mitochondrial transfer across three EM datasets | Input appearance and learned features offer distinct intervention points. Methods that learn from target volumes would change the current held-out contract. |
| [Ivanov et al., preprint](https://arxiv.org/abs/2406.02077v3) | Multiple references for stain normalization in colorectal nuclei segmentation | A single reference can restrict coverage of appearance. A distribution built from all training regions avoids choosing a preferred field by validation performance. |
| [StainCUT](https://doi.org/10.3390/jimaging8070202) and [Yeung et al., preprint](https://arxiv.org/abs/2311.06552v1) | Stain handling for different histology segmentation tasks | StainCUT reports improvement across laboratories. Yeung and colleagues found normalization comparable or worse in their comparisons. The disagreement makes an unchanged control essential. Neither study establishes the direction of a TEM effect. |

Two background studies identify hazards. [Sintorn and colleagues](https://doi.org/10.1111/j.1365-2818.2010.03415.x) describe how differences in object density can distort histogram matching. [Kreinin and colleagues](https://doi.org/10.1093/mam/ozae098) warn that local equalization can alter relative contrast in volume EM. These records contribute cautions only. Measure tissue profiles on the original image and inspect which neighboring structures gain rank.

### Changing resolution during training asks a different question

[ReScale4DL](https://doi.org/10.1038/s41467-026-77930-1) trained segmentation models at different microscopy resolutions. Some lower-resolution settings improved mean IoU. [An et al., preprint](https://arxiv.org/abs/2305.02569v1) adjusted neuronal membrane resolution together with structural feature weighting and decomposition. The latter combines three interventions. Neither result isolates encoder pitch for the lung images. The existing digital probe used frozen fitted heads, making it informative about sensitivity at inference only.

## Two controlled proposals

Both proposals require a future protocol decision under [Phase 5 §5.4](../../../NOMAD_Phase_5.md). They have no efficacy scores and authorize no training. The [structured records](findings.json) include source IDs, controls, rejection conditions and incremental work.

### 1. Change only what the encoder sees

**Question.** Would the shape of the intensity distribution matter after controlling for global brightness and contrast?

For each development split, average the 256-bin gray-level probability distributions of the clean training images within each region, then average the three region distributions equally. Use that frozen training reference for the split. Compare the following three inputs to the same encoder.

1. Retain unchanged W+E as the baseline.
2. Match the image mean and standard deviation to the training reference using one linear scaling and shift.
3. Map each gray level to its midrank in the current image and then to the corresponding quantile of the same training reference. Keep ties together.

Use the same rounding, clipping and frozen feature extraction recipe. For each changed method refit only the logistic head. Compute W and all reference profiles on original pixels. The mapping for an unseen field may inspect its clean pixels only. No other validation images or drawings contribute to the reference.

**What would change the decision?** Require gains over both controls in mean development Dice and reach of faint sites at 2% selected area to support the distribution-shape explanation. A tie with linear scaling would leave simple exposure correction plausible. A gain with worse course or profile measurements remains a trade-off. Report region-specific losses, precision, recall, the fraction of pixels clipped and how many gray levels merged.

**Cost.** Two arms × four splits require eight fits. A search has six to eight authorized images. Both arms share a training reference within a split. The reference changes across splits, giving 48–64 whole-image encoder passes including calibration and validation. Measure one authorized field before reserving time. No extra labels are needed.

### 2. Keep fine native features and vary only the encoder grid

**Status.** Deferred. The [current sampling evidence](observations.md) gives just one qualifying region.

If the prerequisite recurs within a future search, hold W at native pitch and compare the original encoder with two matched branches on the 3.377 nm images. Both branches receive the same area-averaged pixels. One uses the realized coarse grid. The other interpolates the same coarse image back to the native grid before encoding. Other images stay unchanged. Train on the original physical sample positions and calibrate on the same training regions. This would separate the working grid from loss of fine detail more directly than a changed raw input to both branches. Interpolation and tile context would still vary.

Require the coarse arm to beat the original and round-trip controls on equal-region Dice. Inspect missed length, displacement and faint-site reach on the original images. The proposal requires eight paired fits and at most two new frozen extractions per authorized fine field, with no new labels.

## How the literature was screened

Valency MCP returned **97 hits across nine searches** on 17 December 2026 UTC. The first six queries yielded 72. The three permitted follow-ups addressed a gap in the direct studies, which combined preprocessing, models and supervision. All calls explicitly requested PubMed, arXiv and bioRxiv. Valency returned article records and abstracts. Full methods, split details and effect sizes absent from the abstracts remain unverified.

| Search | Hits | Purpose |
|---|---:|---|
| [Basement membrane TEM](searches/tem-basement.json) | 12 | Direct comparisons and existing methods |
| [Contrast](searches/tem-contrast.json) | 12 | Input transformations and membrane recovery |
| [Transfer](searches/em-transfer.json) | 12 | Acquisition mismatch versus representation changes |
| [Physical sampling](searches/em-pitch.json) | 12 | Resolution and context |
| [Frozen representations](searches/em-encoder.json) | 12 | Learned features and cross-dataset failures |
| [Basement membrane title check](searches/basement-titles.json) | 12 | Direct title matches. The provider warned of weak matches. |
| [Histogram matching](searches/em-histogram.json) | 1 | Seek a separate EM input intervention. The sole hit concerned registration. |
| [Intensity normalization](searches/em-normalization.json) | 12 | Seek a direct abstract comparison. Biological terminology generated unrelated hits. |
| [Broader microscopy](searches/microscopy-intensity.json) | 12 | Examine controlled input changes and contrary findings in nearby tasks. |

Fifteen repeated hits left 82 distinct identifiers. [Screening](screening.json) flags nine linked reports of overlapping work, including a likely common renal pilot identified by authors, sample counts and matching outcomes. Of the remaining 73 records, 38 were excluded for an unrelated target, task or intervention, and 25 provide context only. The ten retained abstracts cover three renal TEM studies, three adjacent EM studies and four other microscopy studies. Their results are discussed individually because the endpoints and data do not support a pooled efficacy estimate.
