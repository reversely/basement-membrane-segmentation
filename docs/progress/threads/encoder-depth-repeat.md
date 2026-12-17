# Second draw · Which transformer block follows the drawing?

[Research map](../research-map.md) · Encoder and learned features · [Open in the dashboard](http://127.0.0.1:8765/research?area=representation&thread=encoder-depth-repeat)

**Registered** · Repeat the same intervention and controls with new training pixels in every fold.

## What would distinguish the explanations?

Block 6 again exceeds both block 9 and block 12 on equal-region Dice and marked-route preference. The small route advantage over block 12 is the most vulnerable prediction.

Retain original W+E block 12 and equally wide block 9. Apply identical final normalization, native channels, linear head and estimator recipe across all arms.

[Trial protocol](../experiments/encoder-depth-repeat/protocol.md) · [Matched inputs](../experiments/encoder-depth-repeat/registration.json)

## Next decision

Withhold the joint depth explanation and stop progression to combinations if either Dice or route preference fails to improve against either comparator on the repeat. Preserve any mask-only gain and regional effects. A successful repeat establishes sensitivity to training-pixel sampling only within these development images.

[Screened literature and proposals](../literature/representation/README.md) · [Screening decisions](../literature/representation/screening.json)

## Worklog

### Replicate · Which transformer block follows the drawing?

2026-12-17 · 05:24 UTC · Investigator · [Full entry](../cycles/journal.md#model-investigations-decision-encoder-depth)

Block 6 merits one independent training-pixel draw before combining interventions. Equal-region Dice reached 39.73%, gaining 2.446 percentage points over block 12 and 3.865 over block 9. Route preference improved by 0.257 and 1.925 points respectively, meeting the joint prediction. Dice improved against both comparators in three of four regions and four of eight fields. Recovery improved by 7.737 and 4.265 points, faint reach by 4.500 and 1.427 points, and Q10 by 0.158 and 0.206 hits. These gains justify replication despite the fragile route advantage over block 12. Frozen encoder depth is distinct from the previously tested weighting and head changes.

## Related questions

- [Which transformer block follows the drawing?](encoder-depth.md)
- [Controlled combinations](interactions.md)
