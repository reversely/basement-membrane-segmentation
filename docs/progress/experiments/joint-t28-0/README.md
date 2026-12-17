# Which interventions work together?

[Control policy](authority.json) · [Trial inputs](registration.json) · [Investigator proposal](protocol.md) · [Decision thread](../../threads/joint-t28-0.md)

The full combination changed Dice by +0.947 pp against head. 7 combinations beat the strongest single and every immediate subset.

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

## Measured effects

| Cell | Dice | vs parent | vs strongest single | Relative to strongest | Interaction |
| --- | --- | --- | --- | --- | --- |
| course | 37.63% | +0.35 pp | -2.85 pp | -7.04% | Single |
| depth | 39.73% | +2.45 pp | -0.75 pp | -1.86% | Single |
| examples | 37.56% | +0.28 pp | -2.92 pp | -7.22% | Single |
| head | 40.48% | +3.20 pp | +0.00 pp | +0.00% | Single |
| course-depth | 39.81% | +2.53 pp | -0.67 pp | -1.65% | -0.27 pp |
| course-examples | 37.92% | +0.64 pp | -2.56 pp | -6.33% | +0.007 pp |
| course-head | 40.59% | +3.31 pp | +0.11 pp | +0.28% | -0.24 pp |
| depth-examples | 40.21% | +2.93 pp | -0.27 pp | -0.67% | +0.20 pp |
| depth-head | 40.63% | +3.35 pp | +0.15 pp | +0.37% | -2.30 pp |
| examples-head | 41.03% | +3.75 pp | +0.55 pp | +1.35% | +0.27 pp |
| course-depth-examples | 40.15% | +2.87 pp | -0.33 pp | -0.81% | -0.15 pp |
| course-depth-head | 40.76% | +3.48 pp | +0.28 pp | +0.70% | +0.29 pp |
| course-examples-head | 41.07% | +3.79 pp | +0.59 pp | +1.46% | -0.075 pp |
| depth-examples-head | 41.27% | +3.99 pp | +0.79 pp | +1.96% | -0.11 pp |
| course-depth-examples-head | 41.43% | +4.15 pp | +0.95 pp | +2.34% | +0.23 pp |

## Regional differences from the strongest single

The final column requires a positive average difference from the best single and every immediate subset. A qualifying combination can still decline in individual regions.

| Cell | T01 | T24 | T32 | T40 | Smallest gain | Qualifies |
| --- | --- | --- | --- | --- | --- | --- |
| course-depth | +0.19 pp | +3.34 pp | +1.90 pp | -8.11 pp | -0.67 pp | No |
| course-examples | -5.60 pp | -1.39 pp | -4.21 pp | +0.95 pp | -2.56 pp | No |
| course-head | +0.17 pp | +0.56 pp | +0.50 pp | -0.78 pp | +0.11 pp | Yes |
| depth-examples | -0.099 pp | +4.38 pp | +0.56 pp | -5.93 pp | -0.27 pp | No |
| depth-head | +2.38 pp | +7.32 pp | +4.64 pp | -13.73 pp | +0.15 pp | Yes |
| examples-head | -0.36 pp | +0.21 pp | -0.12 pp | +2.45 pp | +0.55 pp | Yes |
| course-depth-examples | +0.017 pp | +4.03 pp | +1.19 pp | -6.55 pp | -0.33 pp | No |
| course-depth-head | +2.73 pp | +6.76 pp | +5.55 pp | -13.91 pp | +0.13 pp | Yes |
| course-examples-head | -0.52 pp | +0.046 pp | +0.52 pp | +2.32 pp | +0.044 pp | Yes |
| depth-examples-head | +1.94 pp | +8.13 pp | +4.34 pp | -11.23 pp | +0.25 pp | Yes |
| course-depth-examples-head | +1.97 pp | +7.49 pp | +4.61 pp | -10.28 pp | +0.15 pp | Yes |

## Conditional interactions

Each row measures the extra benefit of the first change when the second is enabled. The remaining enabled changes stay fixed. A negative interaction can coexist with a positive total effect.

| First | Second | Also enabled | Interaction |
| --- | --- | --- | --- |
| course | depth | parent | -0.27 pp |
| course | depth | examples | -0.41 pp |
| course | depth | head | +0.021 pp |
| course | depth | examples-head | +0.11 pp |
| course | examples | parent | +0.007 pp |
| course | examples | depth | -0.14 pp |
| course | examples | head | -0.067 pp |
| course | examples | depth-head | +0.022 pp |
| course | head | parent | -0.24 pp |
| course | head | depth | +0.048 pp |
| course | head | examples | -0.31 pp |
| course | head | depth-examples | +0.21 pp |
| depth | examples | parent | +0.20 pp |
| depth | examples | course | +0.057 pp |
| depth | examples | head | +0.095 pp |
| depth | examples | course-head | +0.18 pp |
| depth | head | parent | -2.30 pp |
| depth | head | course | -2.01 pp |
| depth | head | examples | -2.40 pp |
| depth | head | course-examples | -1.88 pp |
| examples | head | parent | +0.27 pp |
| examples | head | course | +0.19 pp |
| examples | head | depth | +0.16 pp |
| examples | head | course-depth | +0.32 pp |

[Full release and field-level outcomes](results.json)

## Investigator interpretation

The primary course-depth-examples-head achieved the highest Dice (0.414277), beating head, the best single (0.404807), by 0.009470. Precision increased by 0.058893 and recall decreased by 0.001501. All four additions were positive, with head contributing most (+0.012734), followed by examples (+0.006635), depth (+0.003559) and course (+0.001543). These are descriptive results without uncertainty estimates.

Examples-head (+0.002676) and depth-examples (+0.002024) showed positive interactions across every conditioning context. Depth-head showed the strongest negative interaction (−0.022955), consistently negative across contexts, suggesting overlapping benefits. Course-depth and course-head were initially negative but became positive in some contexts. The positive four-way interaction (+0.002346) indicates additional complementarity in the full combination.

Adding course to depth-examples reduced Dice by 0.000536. This demonstrates that a factor with a positive standalone effect can become detrimental in combination. Conversely, depth-head beats both singles despite its strongly negative interaction.

## What happens next

7 combinations qualified. The [transfer rule](../../cycles/model-investigations/transfer.md) advances all of them. Investigator preferences cannot remove any.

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
