# Skeleton recall · five-nonlinear-head

[Scientific protocol](../../cycles/model-investigations/implementation.md) · [Assignment](../../cycles/model-investigations/implementations/five-nonlinear-head/assignment.json) · [Submitted code](../../cycles/model-investigations/implementations/five-nonlinear-head/submission.json) · [Independent checks](../../cycles/model-investigations/implementations/five-nonlinear-head/validation.json)

## Why test this change?

The operator exactly implements the prospective tanh penalty at fixed unit weight. Each update averages 1 − mean sigmoid foreground probability over each nonempty drawing skeleton, giving every eligible drawing equal weight across the complete training batch. Binary skeletons are obtained by thinning original training drawings only. Clean training fields and existing drawings suffice. Persistent omissions motivate this experiment, but the continuity benefit remains untested.

In a separate prospective training experiment, add one skeleton recall penalty to the existing tanh objective. For each training drawing skeleton S and predicted foreground probabilities p, add 1 − mean(p over S), with unit weight fixed beforehand. Skip empty skeletons.

## Prediction and controls

Direct centerline supervision should shorten mean omissions and improve faint reach and route preference.

Pair unit-weight tanh with zero-weight tanh using identical clean inputs, folds, seeds, initialization, features, sampling, AdamW updates, grids, calibration and decision rules. Retain the fresh logistic refit with full-batch logistic loss and require L-BFGS convergence. Preserve both architectures.

The primary endpoint is mean Dice across five acquisition groups, weighting groups equally. Report change against archived W+E, the fresh logistic fit, the original trained parent and the zero-weight reimplementation. Admission requires a positive difference against every comparator on the overlap grid. Control and parent predictions must be identical. Also report the original grid, precision, recall, longest missed stretches and routing diagnostics.

## Risk and rejection

Fixed centerlines may penalize valid displaced routes and encourage excess foreground, reducing precision even if skeleton recall improves.

Reject if mean omission length fails to decrease against zero-weight tanh, faint reach or route preference worsens against that control, or mean validation Dice gain is not strictly positive against each of zero-weight tanh and the fresh logistic refit.

Reject if mean omission length fails to decrease against the active control, faint reach or route preference worsens, or mean validation Dice gain is not strictly positive against both active control and refit.

Reserve 10 fits. No result can be used to update a sealed adaptive search.
