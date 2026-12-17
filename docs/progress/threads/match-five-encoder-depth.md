# Match training recall · overlap-middle

[Research map](../research-map.md) · Encoder and learned features · [Open in the dashboard](http://127.0.0.1:8765/research?area=representation&thread=match-five-encoder-depth)

**Registered** · Middle gained 0.01578 mean Dice and 0.02945 precision over late, with recall down 0.00227 on average and declining in three regions. A conservative operating point remains plausible. Retained comparisons motivate testing but do not establish matched-recall superiority.

## What would distinguish the explanations?

Middle retains positive mean paired validation Dice gains against late and the fresh logistic refit, with higher precision than late and no increase in mean omission length.

Match the recall of the fresh logistic refit on each fold's training fields. Compare overlap-middle with its original overlap-late control and the refit. Use the nearest attainable training rate, then higher training Dice and the higher cutoff. Reuse the original maps and single draw. No new permutations or fits.

[Trial protocol](../experiments/match-five-encoder-depth/protocol.md) · [Matched inputs](../experiments/match-five-encoder-depth/registration.json)

[Score-triggered screening and next intervention](../cycles/model-investigations/continuations/five-encoder-depth/review.json)

## Next decision

Reject superiority if mean Dice gain is nonpositive against either comparator or precision gain against late is nonpositive. Increased mean omission length defeats omission safety. Material achieved-recall differences leave the ranking explanation unresolved.

[Screened literature and proposals](../literature/representation/README.md) · [Screening decisions](../literature/representation/screening.json)

**Future protocol** · [Training proposal · overlap-middle](../literature/agenda.md#method-five-encoder-depth)

Train the middle model with one additional skeleton-weighted positive loss. Skeletonize training drawings, select the lowest-scoring quarter of annotated skeleton pixels per batch using detached current probabilities, and add their mean negative log probability with fixed coefficient one. Skip empty batches for this term. A new protocol and data-availability check are required.

## Worklog

### Match training recall · overlap-middle

2026-12-17 · 06:11 UTC · Follow-up question · [Full entry](../cycles/journal.md#question-five-encoder-depth)

overlap-late/recall · T28 -11.830 pp, T32 -10.993 pp, T40 -0.953 pp

### Research · Match training recall · overlap-middle

2026-12-17 · 06:11 UTC · Valency review · [Full entry](../cycles/journal.md#screen-five-encoder-depth)

Middle gained 0.01578 mean Dice and 0.02945 precision over late, with recall down 0.00227 on average and declining in three regions. A conservative operating point remains plausible. Retained comparisons motivate testing but do not establish matched-recall superiority.

## Related questions

- [Five regions · Which transformer block follows the drawing?](five-encoder-depth.md)
