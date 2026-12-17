# Match training recall · overlap-tanh

[Research map](../research-map.md) · Classifier and optimization · [Open in the dashboard](http://127.0.0.1:8765/research?area=classifier&thread=match-five-nonlinear-head)

**Registered** · Tanh gained 0.00578 mean Dice against identity, winning three regions, with precision up 0.03544 and recall down 0.01267. Omissions increased in T24, T28, T32 and T40 by approximately 141, 28, 118 and 121 nm. Increased selectivity remains plausible.

## What would distinguish the explanations?

A nonlinear discrimination benefit predicts positive mean Dice gains against both comparators and better route preference at comparable achieved recall, without worse faint reach or longer mean omissions. Disappearing gains favor selectivity. Persistent gaps suggest a separate continuity cost.

Match the recall of the fresh logistic refit on each fold's training fields. Compare overlap-tanh with its original overlap-identity control and the refit. Use the nearest attainable training rate, then higher training Dice and the higher cutoff. Reuse the original maps and single draw. No new permutations or fits.

[Trial protocol](../experiments/match-five-nonlinear-head/protocol.md) · [Matched inputs](../experiments/match-five-nonlinear-head/registration.json)

[Score-triggered screening and next intervention](../cycles/model-investigations/continuations/five-nonlinear-head/review.json)

## Next decision

Reject the Dice benefit if either mean validation Dice difference against identity or refit is zero or negative. Reject the broader continuity-preserving interpretation if route preference fails to improve, faint reach declines or mean omissions increase. Recall mismatch weakens attribution.

[Screened literature and proposals](../literature/classifier/README.md) · [Screening decisions](../literature/classifier/screening.json)

**Future protocol** · [Training proposal · overlap-tanh](../literature/agenda.md#method-five-nonlinear-head)

In a separate prospective training experiment, add one skeleton recall penalty to the existing tanh objective. For each training drawing skeleton S and predicted foreground probabilities p, add 1 − mean(p over S), with unit weight fixed beforehand. Skip empty skeletons. A new protocol and data-availability check are required.

## Worklog

### Match training recall · overlap-tanh

2026-12-17 · 06:06 UTC · Follow-up question · [Full entry](../cycles/journal.md#question-five-nonlinear-head)

overlap-identity/omission_nm · T24 +140.7 nm, T28 +28.4 nm, T32 +118.0 nm, T40 +120.6 nm

### Research · Match training recall · overlap-tanh

2026-12-17 · 06:07 UTC · Valency review · [Full entry](../cycles/journal.md#screen-five-nonlinear-head)

Tanh gained 0.00578 mean Dice against identity, winning three regions, with precision up 0.03544 and recall down 0.01267. Omissions increased in T24, T28, T32 and T40 by approximately 141, 28, 118 and 121 nm. Increased selectivity remains plausible.

## Related questions

- [Five regions · Does nonlinear feature mixing help?](five-nonlinear-head.md)
