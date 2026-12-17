# Pixel classifiers on frozen representations

[Map](../../maps/classifier.md) · [Protocol](protocol.md) · [Queries](queries.json) · [Screening](screening.json) · [Findings](findings.json)

Three Valency searches returned 24 distinct identifiers. The [dense feature search](searches/frozen-dense-probes.json) contributed two retained abstracts, [microscopy](searches/microscopy-pixel-classifiers.json) two and [probe controls](searches/nonlinear-probe-controls.json) one. Twelve records supplied background. Five addressed unrelated classifier tasks or interventions. Two overlapping reports on sparse label bootstrapping were linked as duplicates.

**What transfers.** [Dietlmeier et al.](https://doi.org/10.1016/j.patrec.2019.10.031) used a nonlinear pixel classifier after selecting interpolated VGG features for mitochondria in FIB-SEM. [Jiang et al.](https://arxiv.org/abs/2605.07221v1) paired lightweight perceptrons with frozen DINOv3 features for medical segmentation. Feature selection in the first and multi-view fusion in the second complicate attribution. [Amidi et al.](https://arxiv.org/abs/2611.27796v1) reported that a compact local classifier worked best for their multiresolution electron microscopy transformer. That encoder learned from the labels.

**What might fail.** [Kerssies et al.](https://arxiv.org/abs/2404.12172v2) found a linear decoder representative of more complex designs in their fine-tuning benchmark. [Wang et al.](https://arxiv.org/abs/2603.02293v3) showed that fitting choices can change conclusions about linear probes under label noise. Keep the original logistic regression and a second linear classifier with the same optimization as the nonlinear arm.

These abstracts motivate a [separate test](../../experiments/nonlinear-head/protocol.md). None supplies a matched activation effect in lung TEM. The width, activation and update budget are local experimental choices.
