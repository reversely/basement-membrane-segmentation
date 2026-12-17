# Does local evidence help a frozen classifier recognize thin marks?

17 December 2026 · [Experiment proposal](../../maps/spatial-head.md) · [Search records and screening decisions](screen.json)

**Open question.** The strongest reason to add local information is that adjacent responses might distinguish a weak course from an isolated bright response. The strongest objection is that a feature encoder already integrates context. An additional spatial average could dilute a thin mark, join two courses or add little beyond adjusting the relative weights of the two depths.

## Search and inclusion

Two Valency semantic searches, six abstracts each, ranked by the service. No full texts reviewed. The [record](screen.json) preserves both calls, search arguments, service warnings, identifiers, URLs and screening. We treated the two DINOSim records as one method. The included papers inform controls or failure modes. None tested this operator on pulmonary TEM.

- **A, potential benefit.** Lightweight trainable convolutional decoder with local spatial context over frozen DINOv2 transformer patch features versus pointwise linear probing for dense semantic segmentation of biomedical microscopy images with few annotations
- **B, potential harm.** Thin structure segmentation boundary blurring from spatial feature aggregation and oversmoothing in fine retinal vessel microscopy segmentation, loss of tiny branches and false connections

| Rank | Valency record | Decision | Transfer and limitation |
|---|---|---|---|
| A1 | [DINO-Nucleus: Multi-Level Self-Supervised Features for Nucleus Instance Segmentation](https://arxiv.org/abs/2611.09133) | background | Multi-level DINOv2 features used for microscopy instance recognition. LoRA, flow and center supervision all change together. |
| A2 | [DINOSim: Training-Free Semantic Segmentation on Microscopy Images.](https://pubmed.ncbi.nlm.nih.gov/42952137/) | background | Feature matching provides a competing route to low-label recognition. Nearest neighbors in feature space do not establish a spatial effect. |
| A3 | [DINOSim: Zero-Shot Object Detection and Semantic Segmentation on Microscopy Images](https://doi.org/10.1101/2025.03.09.642092) | duplicate | DINOSim preprint with overlapping authors and method. Group with PMID 42952137. No second independent replication. |
| A4 | [Prompt-Free Lightweight SAM Adaptation for Histopathology Nuclei Segmentation with Strong Cross-Dataset Generalization](https://arxiv.org/abs/2603.20326) | exclude | Residual decoding with multi-level histopathology features. SAM and adapter training require a different backbone and fit. |
| A5 | [SegDINO: An Efficient Design for Medical and Natural Image Segmentation with DINO-V3](https://arxiv.org/abs/2509.00833) | include | Frozen multi-level features and an MLP provide a serious pointwise alternative. DINOv3 and other targets. Spatial correspondence of individual inputs is unspecified. |
| A6 | [Step-Attention Refinement of DINOv3 Features for Efficient Anterior Eye Segmentation](https://arxiv.org/abs/2607.27087) | include | Convolutional decoding following progressive feature refinement. Attention and full fine-tuning confound attribution to the decoder. |
| B1 | [Topology-Aware Retinal Vasculature Segmentation using Multi-Branch Dynamic Convolutions and Topological Loss.](https://pubmed.ncbi.nlm.nih.gov/41336308/) | background | Adaptive filters and topology loss aim to retain thin structures. Neither contribution isolated. Continuity cannot be assumed here. |
| B2 | [U-Net with Graph Based Smoothing Regularizer for Small Vessel Segmentation on Fundus Image](https://arxiv.org/abs/2009.07567) | include | Graph smoothing is compared with ordinary U-Net and reported to recover small vessels. A graph regularizer on fundus labels differs from a signed filter on TEM logits. |
| B3 | [A high-resolution network with adaptive spatial channel fusion for retinal vessel segmentation.](https://pubmed.ncbi.nlm.nih.gov/41130233/) | include | Multiscale spatial kernels and noise suppression target uncertain edges. Coupled changes leave the sign of a spatial-only effect unresolved. |
| B4 | [Masked Vascular Structure Segmentation and Completion in Retinal Images.](https://pubmed.ncbi.nlm.nih.gov/40031819/) | exclude | Completion deliberately trains for restoring interrupted vessels. Artificial gaps and an assumed continuous network conflict with this comparison. |
| B5 | [Improving sensitivity and connectivity of retinal vessel segmentation via error discrimination network.](https://pubmed.ncbi.nlm.nih.gov/35338781/) | exclude | Training for errors reported better thin-vessel sensitivity. Artificial error examples and auxiliary discriminator fall outside the allowed input and fit. |
| B6 | [BPENet: Boundary perception enhancement network for retinal vessel and coronary angiogram segmentation.](https://pubmed.ncbi.nlm.nih.gov/42411995/) | include | Explicit boundary supervision and deep feature aggregation address poor contours. Paint thickness does not supply physical edge supervision. No isolated smoothing test. |

## What the evidence changes

[B2](https://arxiv.org/abs/2009.07567) argues for testing whether smoothing alone recovers weak structures. [A5](https://arxiv.org/abs/2509.00833) supports a competitive pointwise comparison. [B3](https://pubmed.ncbi.nlm.nih.gov/41130233/) and [B6](https://pubmed.ncbi.nlm.nih.gov/42411995/) motivate separately tracking imprecise borders and propagation of background responses. **No abstract isolated a harmful effect of spatial averaging.** Blurring remains a falsifiable risk. The [local placement study](../../threads/smoothing.md) supplies a stronger reason for caution than transferring fundus results directly to TEM. Neither connected vessels nor necessarily continuous basal lamina can be assumed from these drawings.
