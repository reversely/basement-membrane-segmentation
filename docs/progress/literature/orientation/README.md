# Would a second orientation help the same frozen model?

17 December 2026 · [Proposed comparison](../../maps/orientation.md) · [Search receipts and twelve screening decisions](screen.json) · [Earlier two-depth result](../../maps/depth-readouts-result.md)

**Decision for review.** A single exact transpose is worth testing against each orientation on its own. Microscopy evidence supports a plausible gain from geometric averaging. The strongest contrary evidence concerns cues whose interpretation changes when axes move, and the diminishing value of extra views with some frozen encoders. None of these studies establishes a benefit for pulmonary basal lamina. No external percentage sets a target or decision threshold.

## What was screened

The two Valency MCP semantic queries below each requested six results with abstracts and no category, source or date filter. The [screening record](screen.json) retains their order, request IDs, authors, identifiers, dates, links and limitations. The search returned a good match for benefit and an ambiguous match for the competing explanation. These are search confidence labels. The review covered titles, abstracts and metadata only. Five records inform the design, three supply background, three were excluded and one duplicates a later journal paper.

1. Can test-time augmentation by rotation and reflection with prediction averaging improve membrane segmentation in electron microscopy and biomedical image segmentation?
2. When does test-time augmentation hurt semantic segmentation accuracy through orientation bias, incorrect equivariance or sensitivity of vision transformers to rotations and flips?

## Why compare the individual orientations?

| Evidence inspected | What it contributes | Limit on interpretation |
|---|---|---|
| [Moshkov et al., 2020](https://pubmed.ncbi.nlm.nih.gov/32193485/) | Pooling geometric test views improved microscopy segmentation with U-Net and Mask R-CNN. | Their cell and nuclear tasks do not isolate a diagonal transpose on thin lung tissue. The [2019 preprint](https://doi.org/10.1101/814962) reports the same study. |
| [Shaga Devan et al., 2022](https://pubmed.ncbi.nlm.nih.gov/35988009/) | A weighted ensemble improved segmentation across seven biological EM datasets. | Combining distinct trained models could itself help. Keep the two existing heads fixed in every arm. |
| [Xie et al., preprint](https://arxiv.org/abs/2310.16783) | Biomedical test transformations can give harmful predictions. | Their scale and style selection uses additional learning. Preserve the transpose alone and fix the average weight before scoring. |
| [Chen et al., preprint](https://arxiv.org/abs/2611.21565) | In histology, geometric pooling benefits varied with representation and task. | Eight views and slide or patch outcomes do not predict a dense segmentation gain. Count encoder cost explicitly. |
| [Wang et al., preprint](https://arxiv.org/abs/2612.17735) | Mirroring can change the anatomical cues a segmenter uses for laterality. | The basal lamina has one class. Check for displaced predictions and course loss without assuming a left–right label problem. |

## Competing explanations and exclusions

[Roels et al.](https://arxiv.org/abs/1810.09735) give membrane and inference-cost context. [Razmara et al.](https://arxiv.org/abs/2612.17013) discuss a damaged or irrelevant view in classification. [Huang et al.](https://pubmed.ncbi.nlm.nih.gov/42740294/) separate rotation consistency from segmentation accuracy in remote sensing. These are background. None tests this pairing.

The remaining records change the evidence or training procedure. [Jiang et al.](https://arxiv.org/abs/2601.15779) generate training pairs, [Yi et al.](https://arxiv.org/abs/2310.05341) adapt model parameters at inference, and [Rodriguez Salgado et al.](https://arxiv.org/abs/2412.01941) perturb features in training. Those interventions fall outside the question.

A gain over the acquired orientation alone could arise because the transpose is individually better. Require the pooled prediction to beat both. A gain confined to separately optimized cutoffs could reflect a different operating point. Test the unchanged training cutoff as a competing explanation. Even if both tests pass, the agreement of two predictions of the same observation gives no independent evidence of an anatomical boundary.
