# What would isolate orientation in the frozen route library?

[Feasibility and experiment](../../maps/route-preference.md) · [Signed review](../../cycles/route-opportunity/opportunity/followup/review.json) · [Exact requests and records](screen.json)

17 December 2026 UTC. Two focused Valency semantic searches across all sources. Screened titles and abstracts for distinct orientation versus intensity information, spatial permutation validity and leakage through repeated signals. Twelve returned IDs, six included records, four related versions, one background record, one exclusion. Related titles and abstracts suggest overlap. No claim of six independent replications.

The earlier screen connected [directional voting](https://pubmed.ncbi.nlm.nih.gov/21421432/) and [separate perturbation of orientation and position](https://pubmed.ncbi.nlm.nih.gov/29026194/) to the proposed contrast. [Contour completion](https://pubmed.ncbi.nlm.nih.gov/27168599/) warns that a grouping change can leave pixelwise results nearly unchanged. This pass asks how to measure that contrast with a frozen library. A1–A4 support separating directional and transverse information. B2, B3 and B6 motivate disjoint upstream learning and checking which parts of the signal a permutation disrupts.

The second search was ambiguous and returned neuroimaging material. None of these abstracts establishes conditional exchangeability of spatially dependent orientation samples, the right confidence bins, a lung-specific effect, or an appropriate training size. The proposed shuffled arm is a sensitivity control. Its variation does not measure biological uncertainty.

## Directional cue

> How can local structure tensor orientation and its confidence discriminate true curvilinear membrane or vessel continuations from equally strong transverse ridge contrast at competing image paths?

Valency reported `good_match`. Results follow the returned order.

| Hit | Valency ID and article | Screen | Relevance and limit |
| --- | --- | --- | --- |
| A1 | [26099143 · Detecting Curvilinear Features Using Structure Tensors.](https://pubmed.ncbi.nlm.nih.gov/26099143/) | include | A structure-tensor comparison includes scanning electron microscopy and estimates magnitude and orientation. It does not test competing lung continuations. |
| A2 | [28237921 · Curvilinear Structure Analysis by Ranking the Orientation Responses of Path Operators.](https://pubmed.ncbi.nlm.nih.gov/28237921/) | include | RORPO separates path intensity and directional features in 3D. Motivation for two cues only. Its operator and performance do not transfer. |
| A3 | [1809.08678v2 · Curvilinear Structure Enhancement by Multiscale Top-Hat Tensor in 2D/3D Images](https://arxiv.org/abs/1809.08678) | related | Likely preprint of A6 based on method and title. Count once as background. |
| A4 | [22287240 · Contrast-independent curvilinear structure detection in biomedical images.](https://pubmed.ncbi.nlm.nih.gov/22287240/) | include | Oriented phase congruency challenges dependence on intensity alone. Different filter and imaging conditions. |
| A5 | [1902.00550v1 · 2D and 3D Vascular Structures Enhancement via Multiscale Fractional Anisotropy Tensor](https://arxiv.org/abs/1902.00550) | exclude | Hessian vessel enhancement introduces a new detector rather than isolating alignment on fixed pairs. |
| A6 | [31176770 · The multiscale top-hat tensor enables specific enhancement of curvilinear structures in 2D and 3D images.](https://pubmed.ncbi.nlm.nih.gov/31176770/) | background | Multiscale top-hat tensor enhancement targets noisy and low-contrast structures. No controlled orientation shuffle on identical paths. |

## Conditional control and leakage

> How should conditional permutation controls preserve correlated predictors and spatial dependence when measuring orientation information, and how can data leakage bias feature validation across grouped images?

Valency reported `ambiguous_match`. Results follow the returned order.

| Hit | Valency ID and article | Screen | Relevance and limit |
| --- | --- | --- | --- |
| B1 | [10.1101/2025.04.01.646146v2 · Stimulus-Driven Leakage in Naturalistic Neuroimaging](https://doi.org/10.1101/2025.04.01.646146) | related | Preprint title matches B2. Count this leakage concern once. |
| B2 | [43075068 · Stimulus-driven leakage in naturalistic neuroimaging.](https://pubmed.ncbi.nlm.nih.gov/43075068/) | include | Repeating signals can leak across nominally different participants. Analogy for dependence between related images or derived examples. |
| B3 | [38418819 · Data leakage inflates prediction performance in connectome-based machine learning models.](https://pubmed.ncbi.nlm.nih.gov/38418819/) | include | Feature selection and subject recurrence inflated prediction accuracy in small connectome datasets. Supports tracking upstream fitting and split identities. |
| B4 | [10.1101/2023.06.09.544383v2 · The effects of data leakage on connectome-based machine learning models](https://doi.org/10.1101/2023.06.09.544383) | related | Related preprint of the connectome leakage study. No independent replication assumed. |
| B5 | [38234740 · The effects of data leakage on connectome-based machine learning models.](https://pubmed.ncbi.nlm.nih.gov/38234740/) | related | Matching connectome title and abstract. No independent replication assumed. |
| B6 | [10.64898/2026.09.14.750774v1 · A Test for Confounding in Coupling of Multimodal Neuroimaging Data](https://doi.org/10.64898/2026.09.14.750774) | include | A preprint on covariate-dependent exchangeability in brain-map permutations. Motivates checking strata and avoiding a significance claim. It does not validate pixel shuffling. |
