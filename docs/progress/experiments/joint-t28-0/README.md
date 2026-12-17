# Which interventions work together?

[Control policy](authority.json) · [Trial inputs](registration.json) · [Investigator proposal](protocol.md) · [Decision thread](../../threads/joint-t28-0.md)

44 additional fits. All four candidates improve aggregate Dice over both parent and matched control. The tanh head is the strongest observed single against the parent (+0.03201), although its advantage over identity is only +0.00488. Intermediate features and tanh both sacrifice recall in region four. Skeleton weighting improves recall there, while hard examples show mixed regional effects.

The measured eligibility criteria come from the registered combination policy. The investigator supplies a forecast, alternatives and paper readings only.

The export groups overlapping acquisitions. Independent specimens are not established. Specimen-clustered intervals are unavailable and cannot be decision criteria.
Precision and recall use the registered training threshold. No matching or recalibration on validation labels is authorized.
The singles retain their matched controls. The complete factorial crosses the candidate changes and their absence, without additional control factors.

## Complete design

The arrows connect cells differing by one factor. Each comparison uses the same omitted region, sampled training pixels and original inference grid.

```mermaid
flowchart TD
    m0["W+E"]
    m1["course"]
    m2["depth"]
    m3["examples"]
    m4["head"]
    m5["course + depth"]
    m6["course + examples"]
    m7["course + head"]
    m8["depth + examples"]
    m9["depth + head"]
    m10["examples + head"]
    m11["course + depth + examples"]
    m12["course + depth + head"]
    m13["course + examples + head"]
    m14["depth + examples + head"]
    m15["course + depth + examples + head"]
    m0 --> m1
    m0 --> m2
    m0 --> m3
    m0 --> m4
    m2 --> m5
    m1 --> m5
    m3 --> m6
    m1 --> m6
    m4 --> m7
    m1 --> m7
    m3 --> m8
    m2 --> m8
    m4 --> m9
    m2 --> m9
    m4 --> m10
    m3 --> m10
    m8 --> m11
    m6 --> m11
    m5 --> m11
    m9 --> m12
    m7 --> m12
    m5 --> m12
    m10 --> m13
    m7 --> m13
    m6 --> m13
    m10 --> m14
    m9 --> m14
    m8 --> m14
    m14 --> m15
    m13 --> m15
    m12 --> m15
    m11 --> m15
    classDef measured fill:#e1f5ef,stroke:#196a57,color:#1d4b42
    class m0,m1,m2,m3,m4 measured
```

The green cells reuse the original verified maps and training cutoffs. Every other cell requires fresh fits.

## Valency review

All four candidates improve aggregate Dice over both parent and matched control. The tanh head is the strongest observed single against the parent (+0.03201), although its advantage over identity is only +0.00488. Intermediate features and tanh both sacrifice recall in region four. Skeleton weighting improves recall there, while hard examples show mixed regional effects.

Screening uses only the supplied abstracts and excerpts. No included study establishes this lung TEM interaction. Single-factor results cannot establish joint effects, statistical reliability or recovery of the regional deficit. Literature scores are not transferable.

Predict a negative intermediate-depth × tanh interaction on Dice. Both may preferentially retain high-confidence positives, compounding missed detections in region four. Predict a positive skeleton-weighting × intermediate-depth interaction if skeleton emphasis restores weak true positives while retaining discrimination. Hard-example sampling may attenuate that benefit by concentrating training on ambiguous pixels. Overall, I predict the full combination will fail to reliably beat tanh alone.

- How does skeleton-based spatial reweighting interact with intermediate vision transformer features to improve recall and precision in sparsely annotated microscopy segmentation?
- Do nonlinear classification heads and intermediate frozen vision transformer representations produce redundant discrimination or compounded recall loss in biomedical image segmentation under distribution shift?

| Work | Decision | Reason |
| --- | --- | --- |
| [$\varepsilon$-SegFormer: Multi-Resolution Vision Transformers for Sparsely Supervised Segmentation in Electron Microscopy](https://arxiv.org/abs/2611.27796v1) | included | Sparse EM segmentation directly informs encoder context and compact token-head design through ablations. |
| [Skeleton-guided sparse anchors for rotated instance segmentation in cell microscopy.](https://pubmed.ncbi.nlm.nih.gov/41950615/) | background | Skeleton-guided cell anchors provide a spatial supervision analogy, but target rotated instances. |
| [Skeleton-Guided Sparse Anchors for Rotated Instance Segmentation in Cell Microscopy](https://arxiv.org/abs/2401.09895v3) | duplicate | Same A2B-IS method and title as 41950615. Count once. |
| [Skeleton Recall Loss for Connectivity Conserving and Resource Efficient Segmentation of Thin Tubular Structures](https://arxiv.org/abs/2404.03010v2) | included | Skeleton recall supervision directly informs the proposed coverage mechanism for thin structures. |
| [Data-Efficient Bone Segmentation Using Feature Pyramid- Based SegFormer.](https://pubmed.ncbi.nlm.nih.gov/39796872/) | background | Feature pyramids improve bone contours, offering an indirect analogy for representation depth. |
| [SASFormer: Transformers for Sparsely Annotated Semantic Segmentation](https://arxiv.org/abs/2212.02019v5) | background | Sparse-label propagation through attention and affinity differs from skeleton-location weighting. |
| [Transformer Utilization in Medical Image Segmentation Networks](https://arxiv.org/abs/2304.04225v1) | background | Transformer replacement ablations motivate architectural controls but do not isolate frozen feature depth or classifier nonlinearity. |
| [Do Vision Foundation Models Enhance Domain Generalization in Medical Image Segmentation?](https://arxiv.org/abs/2409.07960v1) | background | Medical domain shifts inform regional robustness concerns without identifying the proposed interactions. |
| [Prompt-Based Tuning of Transformer Models for Multi-Center Medical Image Segmentation of Head and Neck Cancer](https://arxiv.org/abs/2305.18948v2) | excluded | Prompt-based adaptation across centers addresses a different intervention. |
| [Shaken or Stirred? An Analysis of MetaFormer's Token Mixing for Medical Imaging](https://arxiv.org/abs/2510.05971v4) | background | Local token mixing informs spatial discrimination indirectly, without testing the candidate classifier heads. |
| [Vision Transformer-Conditioned UNet for Domain-Adaptive Semantic Segmentation](https://arxiv.org/abs/2605.16393v1) | included | Frozen ViT representations paired with biomedical decoding directly inform representation–decoder complementarity for fine structures. |
| [MDViT: Multi-domain Vision Transformer for Small Medical Image Segmentation Datasets](https://arxiv.org/abs/2307.02100v3) | excluded | Multi-domain knowledge transfer for skin lesions does not isolate any candidate factor. |
