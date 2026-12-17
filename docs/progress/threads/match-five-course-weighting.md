# Match training precision · overlap-course

[Research map](../research-map.md) · Continuity and measurement · [Open in the dashboard](http://127.0.0.1:8765/research?area=morphology&thread=match-five-course-weighting)

**Registered** · Aligned morphology gained mean Dice against archive, refit and permutations, but equal-area route preference declined in T01, T32 and T40 against both archive and refit. Retained evidence supports examining this discrepancy. No supplied abstract establishes precision matching as a calibration test.

## What would distinguish the explanations?

If morphology improves discrimination beyond an operating-point shift, mean Dice and recall advantages should persist at comparable achieved precision. Existing equal-area route losses already weaken a broad structural recovery claim.

Match the precision of the fresh logistic refit on each fold's training fields. Compare overlap-course with its original overlap-permuted control and the refit. Use the nearest attainable training rate, then higher training Dice and the higher cutoff. Reuse the original maps and single draw. No new permutations or fits.

[Trial protocol](../experiments/match-five-course-weighting/protocol.md) · [Matched inputs](../experiments/match-five-course-weighting/registration.json)

[Score-triggered screening and next intervention](../cycles/model-investigations/continuations/five-course-weighting/review.json)

## Next decision

Reject the overlap success criterion if mean validation Dice gain is nonpositive against either permutations or refit. Persistent route losses falsify uniform route recovery even with positive Dice. Divergent validation precision leaves operating-point attribution unresolved.

[Screened literature and proposals](../literature/morphology/README.md) · [Screening decisions](../literature/morphology/screening.json)

**Future protocol** · [Training proposal · overlap-course](../literature/agenda.md#method-five-course-weighting)

Add one differentiable route-ranking loss to the existing aligned model. Sample endpoint pairs along training drawing skeletons. Within a bounded corridor compare the drawn path with the highest-scoring length-matched alternative crossing confirmed background. Penalize failure of the drawn path's soft-minimum foreground logit to exceed the alternative's by a fixed margin using softplus. Skip ambiguous crossings. This adapts connectivity and repulsion principles without changing inference. A new protocol and data-availability check are required.

## Worklog

### Match training precision · overlap-course

2026-12-17 · 06:05 UTC · Follow-up question · [Full entry](../cycles/journal.md#question-five-course-weighting)

overlap-archive/P · T01 -2.210 pp, T32 -3.571 pp, T40 -2.632 pp

### Research · Match training precision · overlap-course

2026-12-17 · 06:06 UTC · Valency review · [Full entry](../cycles/journal.md#screen-five-course-weighting)

Aligned morphology gained mean Dice against archive, refit and permutations, but equal-area route preference declined in T01, T32 and T40 against both archive and refit. Retained evidence supports examining this discrepancy. No supplied abstract establishes precision matching as a calibration test.

## Related questions

- [Five regions · Recover long missed stretches](five-course-weighting.md)
