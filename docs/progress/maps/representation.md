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

**Draw one passed both controls.** T28 remained excluded. Block 6 reached 39.73% Dice, up 2.446 points over block 12 and 3.865 points over block 9. Route preference increased by 0.257 and 1.925 points respectively. The gain over the final block appeared in three of four regions. See the [measured endpoints](../threads/encoder-depth.md), [repeat](../threads/encoder-depth-repeat.md) and [five-region assignment](../threads/five-encoder-depth.md).
