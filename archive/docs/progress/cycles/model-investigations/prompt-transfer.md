# Can excluding rejected foreground from negative prompts prevent a missed stretch?

[Investigator decision](references/cofi/review.json) · [Prompting map](../../maps/prompting.md) · [Source audit](../../literature/prompting/README.md) · [Checkpoint identity](../../../../studies/cofi/checkpoints.json)

## What is being tested

The investigator retained three sources after screening twelve Valency records. It identified a specific hazard in the released code. A pixel above the coarse foreground cutoff can fail the native component tests, acquire probability zero and enter the background pool. Test that mechanism on lung TEM with the original SAM ViT-H decoder and the upstream DeepLabV3 wrapper. This is a controlled transfer study. Its population, seeds, support draws and endpoint differ from the paper’s renal evaluation.

## Data, support and pairing

Rotate the held-out acquisition group through the five registered groups. All nine native images receive predictions. The only supervision for each coarse model is one image from each of three distinct training groups. Use a single predeclared support draw. Rank eligible training groups by the SHA-256 digest of the encoded seed, excluded group, role and candidate key. Rank images in each selected group the same way. Ties use the key. Separate deterministic seeds govern fitting and the point draw on each field. The published registration records the actual selection before training. One draw cannot establish variability under support changes.

Apply the upstream 512-square training transform to the actual clean grayscale image and paired binary drawing. Use pretrained DeepLabV3 ResNet-50 with the published replacements of the first and final convolutions. Train for 60 epochs, batch one, freeze batch normalization at each epoch, and use Adam with learning rate 0.0001. The loss is 0.7 binary cross entropy with logits plus 0.3 upstream soft Dice. Save each epoch loss, update count and the fitted state digest. All three decodings use the very same model and probabilities for that group.

## Six native masks

1. **Coarse.** Apply the grayscale inference transform. Take sigmoid probabilities at 512 square, then bilinearly resize probabilities to the native field. Use a strict foreground cutoff above 0.5.
2. **Area.** Apply the upstream area function with a minimum of 1,000 pixels at native resolution. Retain probabilities above 0.5.
3. **Extent.** Apply the upstream extent function above 0.8 to the area output. An extent of at least 275 pixels on either axis suffices.
4. **Unpruned.** Sample from the unfiltered native probabilities and decode with original SAM ViT-H on the clean field.
5. **Source.** Run the authors’ point generator on the extent-filtered probability map. This is the published prompt policy.
6. **Protected.** Keep the source foreground candidates, selection and realized positive prompts. Exclude only rejected coarse foreground from negative eligibility. Use the same random ordering of the source background pool, replenishing from eligible sites in that order. Select by the original farthest-first function. This changes which points can count as negative evidence.

Both classes start with at most 200 randomly sampled candidates. Greedily spread up to 20 points in each class. Require an exact replay of the upstream point selection, including its random first point, before accepting the protected contrast. Record shortages instead of padding. No manually placed point, mask prompt, synthetic warm-up image, validation drawing, substitute decoder or validation cutoff is allowed. Preserve the decoder’s binary mask and native output logits. Validate strict threshold agreement.

## Score and rejection rule

Seal every fit, probability map, prompt and mask before opening held-out drawings for evaluation. Score Dice, precision and recall on native pixels, then average images within region and give each region one vote. Show both absolute changes in percentage points and relative Dice change. Report unavailable precision when no pixels are predicted. The common comparison remains the archived overlap prediction on the same fields. Report the direct comparison to the motivating five-region model as well.

Use the existing course measure. For each thinned drawing chain, measure the longest uninterrupted miss in native physical units and average these lengths over chains within the image. Compare the same chains and the same images. Report how many marked sites were lost at each gate, the locations of positive and negative points relative to the drawing, and final misses with and without pruning. A point near a missed site cannot by itself establish causality.

The investigator’s mechanism passes only if the protected output strictly reduces the equal-region average longest miss relative to the source decoder **and** its Dice is at least as high as both source and unpruned decoders. Distinguish this from common-score promotion. Promotion requires a strict Dice gain over archived overlap, the motivating model, the raw coarse mask and both decoder controls. Report null and adverse results. This is exploratory evidence on previously studied fields. It cannot establish an independent ranking or membrane thickness.

## Ownership

Training requires the positive signed source review, exact source hashes and both original model checkpoints. The research controller registers the study and dispatches it into the same bounded queue as all other numerical comparisons. Its investigator receives all regional contrasts, point and stage coverage, identifies counterexamples and records whether a follow-up should target recognition, pruning, prompts or decoding. No branch may replace a failed model with another decoder.
