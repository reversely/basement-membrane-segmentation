# Where do frozen patch features retain boundary information?

Three [registered searches](queries.json) through Valency returned 24 hits.
The [receipts](searches/) contain 23 distinct IDs. Of those, four contributed
evidence, nine provided background, three repeated earlier work or another
version and seven lacked an applicable comparison. The [screening log](screening.json)
gives individual decisions under the [protocol](protocol.md).

## Evidence and competing explanations

The strongest direct [layer comparison](https://arxiv.org/abs/2604.23452v1)
reports peak boundary performance at blocks 5–6 and depth performance at
block 8. Both declined toward the final block. The tasks used a different
transformer and natural images. A [local retrieval comparison](https://arxiv.org/abs/2401.00463v2)
also found cases where DINO surpassed DINOv2. The value of a representation
depends on the task.

[Adaptive fusion](https://arxiv.org/abs/2305.01279v1) and
[nucleus segmentation](https://arxiv.org/abs/2611.09133v1) offer alternatives.
The former learns how to combine layers. The latter changes training and
supervision too. Neither isolates the effect of replacing one frozen layer.

These are abstract-level observations. None establishes a winning layer or
expected gain for electron microscopy. The [proposal](findings.json) uses
three equally spaced depths to separate a middle-block advantage from a
general advantage of moving away from the final block. See the
[trial](../../experiments/encoder-depth/protocol.md) and
[decision map](../../maps/representation.md).
