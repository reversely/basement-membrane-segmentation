# Which transformer block helps trace a membrane?

[Encoder history](../threads/encoder.md) · [Tiling and context](context.md) ·
[Literature review](../literature/representation/README.md) ·
[Controlled comparison](../experiments/encoder-depth/protocol.md)

On the archived first development draw excluding T28, adding final-block
features to the native W head raised mean Dice from **16.87% to 37.28%**
(+20.41 percentage points, about +121% relative). That comparison changes
the number of inputs. The depth trial keeps all three heads at 393 inputs.

```mermaid
flowchart TD
  W[Native W] -->|Observed gain with 384 learned channels| F[Archived W+E block 12]
  V[Frozen ViT-S/14 on the original 224 stride] --> C{Final tokens match archive?}
  F --> C
  C -->|No| X[Stop and investigate extraction]
  C -->|Yes| L[Block 9 late control]
  C -->|Yes| M[Block 6 middle candidate]
  L --> T[Matched samples and training-only calibration]
  M --> T
  T --> E[Four validation regions, eight fields]
  F --> E
  E --> D{Middle improves Dice against both?}
  D -->|No| B[Reject joint prediction and retain late vs final contrast]
  D -->|Yes| R{Route preference improves against both?}
  R -->|No| A[Record mask gain and unresolved tracing]
  R -->|Yes| S[Candidate for replication on a new draw]
```

## Reading the branches

If both earlier blocks beat the parent but late beats middle, the evidence
would favor leaving the final block while weakening the midpoint hypothesis.
If neither improves, preserve the losses by region. Undefined route evidence
leaves the joint claim unsupported. Learned fusion would require its own
capacity control.

This is a development comparison. T28 stays excluded. The branches describe
the [registered decisions](../experiments/encoder-depth/design.json), with
no held-out challenge claim.
