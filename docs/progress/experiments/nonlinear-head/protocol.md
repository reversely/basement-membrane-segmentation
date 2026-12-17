# Does a nonlinear classifier improve segmentation?

[Review](../../literature/classifier/README.md) · [Design](design.json) · [Original draws](../../../../artifacts/reports/inner01/inner-receipts.json) · [Classifier](../../../../src/nomad_harness/head_models.py)

W+E assigns a constant weight to each feature across the field. A shallow tanh layer can alter the response to a native edge depending on the frozen representation around it. The test asks whether this improves whole-field Dice. It cannot by itself locate the responsible feature.

```mermaid
flowchart TD
    W["Original nine native channels"] --> X["Same 393 features per pixel"]
    E["Frozen 384 DINOv2 channels"] --> X
    X --> P["Original logistic regression"]
    X --> A["Matched 16-unit affine layer"]
    A --> I["Identity then linear output"]
    A --> T["Tanh then linear output"]
    I --> C["Calibrate per fit on training regions"]
    T --> C
    P --> S["Compare sealed validation scores"]
    C --> S
```

## Paired development comparison

Use inner01 with T28 excluded. Validate T01 (T05, T11, T17), T24 (T26), T32 (T38, T39) and T40 (T44, T46) in turn. Train only on the other three regions. Keep the original 224-pixel stride, 112-pixel halo, frozen encoder, original images and physical sampling. Verify the first draw of 4,096 marked and 4,096 unmarked pixels per training field against W+E. Match the [original standardization and calibration](../../../NOMAD_Phase_4.md).

Both arms train 393 → 16 → 1 with biases. Use PyTorch CPU linear layer initialization with seed zero in both arms. A separate generator with the same seed shuffles the training rows each epoch. Use binary cross-entropy on logits, AdamW at 0.001 with 0.01 weight decay, batches of 1,024 and exactly 12 epochs. Cap training at two threads. Record initialization and permutation hashes and training loss. No validation-based stopping or parameter selection. The identity activation retains a linear decision boundary under the same parameterization, initialization and optimization as tanh. The existing logistic regression controls for the overall change in training recipe.

For dense inference, project the encoder part of the first affine layer before bilinear interpolation. Add the native contribution and bias at actual pixels, then apply the activation and final linear output. Hold at most one 224-pixel core of hidden activations at a time. Require projected logits to agree with direct classification of every sampled training row within absolute and relative tolerance 0.00002 for float32 interpolation. Block invalid states, flat maps, mismatched draws and incomplete arms. Each fit sets a threshold by equal-region training Dice, higher on ties. Seal all validation scores before evaluating drawings.

## Decision and cost

Average fields within region then weight regions equally. Support the prediction only if tanh exceeds **both** the factorized identity head and W+E on unrounded mean Dice. Report precision, recall, region wins, percentage-point change and relative Dice change against both. A gain shared with identity can reflect optimization or regularization. Flag worse recall, faint reach, route preference, placement or ten-slot retrieval separately. Do not promote the result as independent confirmation.

Eight fits require 48 training calibration maps and 16 validation predictions. The budget allows four CPU hours, two elapsed hours, eight GB and at most two attempts per job. Use only existing cached features. A further trial or combination requires a new design.
