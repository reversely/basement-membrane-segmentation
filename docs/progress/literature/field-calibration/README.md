# Can one segmentation cutoff travel between fields?

17 December 2026 · [Proposed comparison](../../maps/field-calibration.md) · [Complete screen](screen.json) · [Earlier intensity work](../../maps/robustness.md)

**The evidence is indirect.** None of the returned abstracts tested a field median of frozen TEM logits. The most relevant positive analogy, [Chalfoun et al.](https://pubmed.ncbi.nlm.nih.gov/26046924/), derives a microscopy threshold from gradient evidence across many reference images. It motivates an acquisition-dependent statistic but supplies no justification for choosing a particular logit offset. The median is a proposed one-parameter summary computed independently on each clean field.

Two objections should shape the comparison. [Silberberg and Grecco](https://pubmed.ncbi.nlm.nih.gov/37132946/) question the adequacy of a single background statistic. [Sintorn et al.](https://pubmed.ncbi.nlm.nih.gov/21077885/) show how density complicates histogram normalization. The latter issue was already recognized during [input-intensity alignment](../../maps/robustness.md). A tissue-rich field may need a larger mask. Benchmark a field offset against a method that approximately equalizes selected areas and preserve the unchanged detector.

## Search and screening

Two Valency semantic searches with six results each. We inspected the returned abstracts and metadata. The [machine-readable record](screen.json) includes requests, identifiers, authors, original URLs, score metadata and limitations. Search A carried an ambiguous-match warning. Twelve records yielded ten identifiers and seven method or publication groups. We retained three groups for the reasoning above. No independent replication is inferred from repeated records.

- **A, potential benefit.** Does robust per-image background median centering or intensity normalization improve global threshold transfer in sparse bioimage segmentation across microscopy fields with varying background?
- **B, potential confound.** Can per-image intensity normalization or percentile thresholding in quantitative microscopy segmentation cause artifacts by removing true biological variation with foreground prevalence and cell density?

| Rank | Paper | Decision | Reason and limitation |
|---|---|---|---|
| A1 | [Robust and unbiased estimation of the background distribution for automated quantitative imaging.](https://pubmed.ncbi.nlm.nih.gov/37132946/) | include | Direct challenge to treating a single median as an adequate background estimate. The proposed estimator assumes spatially uncorrelated background. Frozen EM logits can be strongly correlated. |
| A2 | [Robust and unbiased estimation of the background distribution for automated quantitative imaging](https://doi.org/10.1101/2021.11.09.467975) | duplicate | Preprint of A1. Count the background estimator once. |
| A3 | [Global gray-level thresholding based on object size.](https://pubmed.ncbi.nlm.nih.gov/26800009/) | exclude | Object-size constraints can inform a global cutoff. Requires a reliable size interval, unavailable for variable painted courses. |
| A4 | [Local Mean Suppression Filter for Effective Background Identification in Fluorescence Images.](https://pubmed.ncbi.nlm.nih.gov/39386682/) | duplicate | Same local mean suppression method and nearly identical abstract as A6. Count this method once, using A6. |
| A5 | [Local Mean Suppression Filter for Effective Background Identification in Fluorescence Images](https://doi.org/10.1101/2024.09.25.614955) | duplicate | Preprint with the same local suppression method as A6. No additional independent evidence. |
| A6 | [Local mean suppression filter for effective background identification in fluorescence images.](https://pubmed.ncbi.nlm.nih.gov/40375425/) | background | Multiple neighborhood means support separating fluorescence from background. The filter can reorder pixels. The proposed comparison isolates a field-wide offset. |
| B1 | [Gradient based intensity normalization.](https://pubmed.ncbi.nlm.nih.gov/21077885/) | include | Object density alters global grayscale distributions and can confound alignment. Raw microscopy intensities differ from network logits. Density remains a live confound here. |
| B2 | [Robust and unbiased estimation of the background distribution for automated quantitative imaging](https://doi.org/10.1101/2021.11.09.467975) | duplicate | Repeat of A2, the preprint of A1. One background estimation study. |
| B3 | [Intensity quantile estimation and mapping--a novel algorithm for the correction of image non-uniformity bias in HCS data.](https://pubmed.ncbi.nlm.nih.gov/22914219/) | exclude | Quantile transfer can address acquisition bias under explicit spatial sampling assumptions. Many comparable acquisitions with no within-image spatial preference are needed. |
| B4 | [Robust and unbiased estimation of the background distribution for automated quantitative imaging.](https://pubmed.ncbi.nlm.nih.gov/37132946/) | duplicate | Repeat of A1. One background estimation study. |
| B5 | [Segmentation metric misinterpretations in bioimage analysis.](https://pubmed.ncbi.nlm.nih.gov/37500758/) | background | Segmentation rankings depend on metric definitions and reporting. Informs denominators only. |
| B6 | [Empirical gradient threshold technique for automated segmentation across image modalities and cell lines.](https://pubmed.ncbi.nlm.nih.gov/26046924/) | include | An image-derived gradient statistic can transfer a segmentation rule across microscopy contexts. Large empirical reference set and different modalities. No median-logit evidence. |
