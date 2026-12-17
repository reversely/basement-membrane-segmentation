# Five regions · Does nonlinear feature mixing help?

[Research map](../research-map.md) · Classifier and optimization · [Open in the dashboard](http://127.0.0.1:8765/research?area=classifier&thread=five-nonlinear-head)

**Registered** · Compare both grids in all five folds against the archived overlap score, a fresh logistic fit and the matched active control.

## What would distinguish the explanations?

Overlapping tanh will exceed archived W+E overlap in equal-region Dice and also exceed fresh W+E and identity on overlap. Original-grid results will indicate whether the advantage depends on grid choice. A persistent recall deficit would qualify any Dice gain as a trade-off.

Match tanh and identity on all 393 features, width 16, initialization, training pixels, batch order, AdamW updates and calibration procedure. Change only the hidden activation. Fit fresh W+E on the same training groups and matched pixels to assess whether refitting explains the archived comparison.

[Trial protocol](../experiments/five-nonlinear-head/protocol.md) · [Matched inputs](../experiments/five-nonlinear-head/registration.json)

## Next decision

Reject the primary improvement if overlapping tanh ties or loses to archived W+E overlap. Withhold the specific nonlinear advantage if it ties or loses to either fresh W+E or identity on overlap, even if the primary comparison passes. Original-grid or auxiliary gains cannot rescue a failed overlap comparison. A repeated image 8 Dice loss against both controls accompanied by lower recall would rule out interpreting a positive mean as broadly improved recovery. Retain image 7 and any new reversals in the assessment.

[Screened literature and proposals](../literature/classifier/README.md) · [Screening decisions](../literature/classifier/screening.json)

## Worklog

### Test all regions · Does nonlinear feature mixing help?

2026-12-17 · 05:20 UTC · Five-region assignment · [Full entry](../cycles/journal.md#model-investigations-assignment-nonlinear-head)

Tanh raised equal-region Dice from 37.28% to 40.48% against W+E (+3.201 percentage points, 8.59% relative), but only from 39.99% against identity (+0.488 points, 1.22% relative). It beat both comparators in three of four regions and six of eight fields. Against identity, precision gained 3.398 points while recall lost 1.032 points. Both region 4 fields reversed the Dice benefit. Image 8 fell from 42.53% to 38.48% against identity, with recall falling from 34.42% to 27.35%. This supports evaluating a precision-led trade-off. Unmarked tissue remains of unknown status.

## Related questions

- [Does nonlinear feature mixing help?](nonlinear-head.md)
- [Controlled combinations](interactions.md)
