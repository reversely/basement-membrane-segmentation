# Encoder intensities · Follow-up review protocol

Registered for the brightness-with-encoder thread. This is a review of the existing [encoder alignment proposal](../../README.md) and the [matched development contrast](../../../../threads/interaction.md). The review cannot authorize training.

## Why reopen the question?

In the T40-excluded search, the native intensity channel improved native-model Dice in four regions. Three of those regions lost Dice when the same channel was appended alongside learned features. In two regions the unchanged joint model lost both Dice and faint reach under a frozen contrast probe. Those are measured changes. The previous test left the encoder input untouched. It gives no direct evidence that acquisition drift, histogram shape or loss of gray levels caused the changes.

## Questions registered before retrieval

1. Which segmentation changes in electron microscopy are associated with input contrast correction? Look for direct comparisons using unchanged encoder weights or a fixed training recipe.
2. Can tissue coverage produce differences in the intensity distribution that a histogram map would remove? Look for controlled variation of object density or background fraction.
3. Does matching the whole histogram beat linear scaling under matched segmentation, and what needs to remain fixed to attribute the result? Include non-EM imaging only where the comparison informs experimental control.
4. Can clipping, quantization or loss of local contrast explain apparent effects of intensity normalization? Look for evaluations that measure segmentation as well as image quality.

Use [four public Valency searches](queries.json), ten slots each, in provider order. Search PubMed, arXiv and bioRxiv with no date restriction. Identify repeated hits by provider ID, then inspect DOI, authors and title to link versions. Flag records already encountered in the preceding area review. A repeated paper does not count as independent support.

Read candidate abstracts for the image type, controlled change, comparator, evaluation split, endpoint and counterevidence. Separate tissue EM, adjacent microscopy, and comparisons in other imaging modalities. Methods without a relevant evaluation supply background only. Exclude papers with unrelated applications, material science or no identifiable link to these questions. Retain all distinct identifiers and reasons even when no new paper supports a change.

## Decision

Use only existing development observations from the T40-excluded search. Distinguish a recurring *response to a controlled perturbation* from measured acquisition drift. A comparison at the encoder input is informative only if it has an unchanged comparator and a matched transform that can separate global mean and variance from remaining distribution shape. Predefine handling of clipping, ties, unavailable inputs, reference construction, sampling, calibration and failure. Preserve unmodified image measurements and report every validation group. A negative result remains informative if the registered transformations measurably differ and keep original image coordinates.

Record supporting and adverse evidence, source limits and a precise decision on the existing proposal. Create a new proposal only for a distinct, independently testable explanation. No numeric jobs, cross-search decisions or external uploads are part of this review.
