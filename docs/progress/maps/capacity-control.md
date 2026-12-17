# Does feature count explain the encoder gain?

[Representation](representation.md) · [Phase 5 N](../../NOMAD_Phase_5.md) · [Implementation](../../../src/nomad_harness/capacity_control.py) · [Real-data checks](../../../tests/test_capacity_control.py)

The fixed encoder contributes 384 channels to the nine native W channels.
More dimensions can make a linear classifier more flexible even if the
added channels contain no new image context. N tests that explanation.

```mermaid
flowchart TD
    A["Compare W and W plus encoder on four development folds"] --> B{"R or F rises while route preference or retrieval falls?"}
    B -->|No| C["Retain observed effects"]
    B -->|Yes| D["Roll encoder features by half a field"]
    D --> E{"Does the gain survive in at least two regions?"}
    E -->|Yes| F["Reserve N for every development fold"]
    E -->|No| G["Keep the displacement evidence"]
    D --> H{"Does displacement remove any of the gain?"}
    H -->|Yes| I["Check encoder grid sensitivity separately"]
    F --> J["Standardize W on training rows only"]
    J --> K["9 by 384 Gaussian projection then positive part"]
    K --> L["Concatenate with W and refit the matched logistic head"]
    L --> M["Compare W, native expansion and W plus encoder"]
    M --> N["Dice, precision, recall and the triggering endpoint"]
```

The alignment check uses the same field and the same endpoint throughout.
A partial loss can open both questions. One region alone does not authorize
a refit. All comparisons use matched coordinates, training-only calibration,
and the original held-out fields of the private search.

## Exactly what changes

The projection uses the existing native projection seed 1905, independently
of the sampling draw. Every entry is Gaussian with standard deviation
one divided by the square root of nine. Negative responses become zero.
The second standardization and logistic fit match the other heads. The
fitted artifact retains the exact matrix, two scalers and head. Loading
checks the digest and reproduces the matrix from the declared seed. A
new training draw retains the same projection.

If the expansion reproduces the gain, capacity remains an explanation.
A shortfall leaves spatial support, representation and feature geometry
unresolved. The experiment does not match receptive field size.

## Observed evidence

The local development records in `.nomad/inner01/controls` contain no
recurring N trigger in the route analysis. In the T28-excluded search,
T40 faint reach changed from 29.64% for W to 47.59% for W plus the encoder,
then fell to 2.21% after displacement. That gain did not survive. This
route analysis alone does not resolve the retrieval trigger.

The split check matched all twenty pairs of archived W and W plus encoder
training partitions. The operator test used one real training field,
recomputed the full projected feature matrix, restored the model and
compared sampled predictions with the corresponding native logits.
Neither check estimates the held-out efficacy of N.
