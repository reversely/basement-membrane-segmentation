# Weakest quarter · five-encoder-depth

[Scientific protocol](../../cycles/model-investigations/implementation.md) · [Assignment](../../cycles/model-investigations/implementations/five-encoder-depth/assignment.json) · [Submitted code](../../cycles/model-investigations/implementations/five-encoder-depth/submission.json) · [Independent checks](../../cycles/model-investigations/implementations/five-encoder-depth/validation.json)

## Why test this change?

Thin the original training drawings within each fold. At each update, select the lowest-scoring quarter of annotated skeleton pixels using detached current sigmoid probabilities. Add their mean negative log probability to the middle logistic loss with coefficient one, skipping empty skeleton batches. Each update covers the complete training skeleton batch, so the available operator matches exactly. Preserve the architecture and require L-BFGS convergence. The recurring recall deficits and weaker faint reach motivate this untested hypothesis. Validation recall drift limits the prior ranking interpretation.

Train the middle model with one additional skeleton-weighted positive loss. Skeletonize training drawings, select the lowest-scoring quarter of annotated skeleton pixels per batch using detached current probabilities, and add their mean negative log probability with fixed coefficient one. Skip empty batches for this term.

## Prediction and controls

Targeted positive gradients should shorten omissions and improve faint reach, especially in T28 and T32. Report T40 separately and assess false bridges and precision loss.

Pair the weight-one middle model with the identical original-loss middle model at weight zero. Match initialization, seeds, clean inputs, folds, features, grids, batches, optimizer, ordinary updates, update budget, calibration and threshold protocol. Retain the fresh logistic refit as the second control.

The primary endpoint is mean Dice across five acquisition groups, weighting groups equally. Report change against archived W+E, the fresh logistic fit, the original trained parent and the zero-weight reimplementation. Admission requires a positive difference against every comparator on the overlap grid. Control and parent predictions must be identical. Also report the original grid, precision, recall, longest missed stretches and routing diagnostics.

## Risk and rejection

Changes in membership at the quarter cutoff make the objective nonsmooth and may prevent L-BFGS convergence. Emphasizing difficult positives may also introduce false bridges and reduce precision.

Reject if equally weighted mean validation Dice gain is nonpositive against either the active control or the fresh logistic refit, or if mean omission length fails to decrease. Reject the recurrent-loss explanation if neither T28 nor T32 improves in recall.

Reject if equally weighted mean validation Dice gain is nonpositive against either active control or refit, or mean omission length fails to decrease. Reject the recurrent-loss explanation if neither T28 nor T32 improves in recall.

Reserve 10 fits. No result can be used to update a sealed adaptive search.
