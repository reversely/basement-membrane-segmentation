# What does CoFi remove before prompting?

[Research map](../research-map.md) · Few-shot segmentation and automatic prompts · [Open in the dashboard](http://127.0.0.1:8765/research?area=prompting&thread=cofi)

**Measured** · The two gates removed marked pixels in 3 of 9 fields. Affected regions include T01. T05 lost 17.82%, T11 lost 17.56%, T17 lost 37.71%.

## What would distinguish the explanations?

A single pixel extent rule removes different fractions of marked course at different pitches.

Count every connected component, then apply the upstream area test and extent test in order.

## Observed outcomes

Native drawing components. Area and extent losses count pixels at each step. No prediction was made and no drawing supplied model prompts.

| Field | nm/px | 275 px in µm | Before | After area | After extent | Area loss | Extent loss | Removed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T05 | 15.61 | 4.29 | 21 | 7 | 4 | 7001 | 3987 | 17.82% |
| T11 | 5.51 | 1.52 | 11 | 6 | 3 | 3713 | 7451 | 17.56% |
| T17 | 3.38 | 0.93 | 6 | 6 | 2 | 0 | 17088 | 37.71% |
| T26 | 3.38 | 0.93 | 1 | 1 | 1 | 0 | 0 | 0.00% |
| T28 | 5.51 | 1.52 | 3 | 3 | 3 | 0 | 0 | 0.00% |
| T38 | 5.51 | 1.52 | 3 | 3 | 3 | 0 | 0 | 0.00% |
| T39 | 5.51 | 1.52 | 3 | 3 | 3 | 0 | 0 | 0.00% |
| T44 | 3.38 | 0.93 | 2 | 2 | 2 | 0 | 0 | 0.00% |
| T46 | 3.38 | 0.93 | 3 | 3 | 3 | 0 | 0 | 0.00% |

[Source records](../cycles/model-investigations/references/cofi/audit.json)

## Next decision

Freeze splits, seeds, checkpoint and scoring rules before training. Trace matched intervals through coarse evidence, component rejection, signed prompts and actual decoded masks. Score held-out annotations only after inference. Report paired group results and distinguish absent proposals from filtering losses and decoder failures.

[Screened literature and proposals](../literature/prompting/README.md) · [Screening decisions](../cycles/model-investigations/references/cofi/review.json)

## Worklog

### CoFi · separate recognition, selection and decoding

2026-12-17 · 06:34 UTC · Source review · [Full entry](../cycles/journal.md#model-investigations-reference-cofi)

overlap-tanh reached 45.79% on the five studied regions. It had the highest Dice among individual changes that cleared all controls and still had a repeated loss in course coverage, placement or route choice.

### CoFi · eligibility of marked tissue before point selection

2026-12-17 · 06:34 UTC · Diagnostic · [Full entry](../cycles/journal.md#model-investigations-gate-cofi)

The two gates removed marked pixels in 3 of 9 fields. Affected regions include T01. T05 lost 17.82%, T11 lost 17.56%, T17 lost 37.71%.

### CoFi · investigate longest missed stretch

2026-12-17 · 06:34 UTC · Follow-up question · [Full entry](../cycles/journal.md#model-investigations-question-cofi)

The nonlinear head increased the longest missed length relative to identity in all four affected groups. A CoFi-style component filter could aggravate this loss by deleting fragmented foreground proposals and making their pixels eligible for negative prompts. On identical coarse predictions, compare the original filter, bypassed filtering and filtering with rejected pixels excluded from negative sampling. Hold the decoder and sampling seeds fixed. Predict shorter omissions when rejected foreground is protected, particularly where negative prompts previously occupied missed intervals.

### CoFi · evidence types mixed in the source list

2026-12-17 · 06:35 UTC · Review returned · [Full entry](../cycles/journal.md#model-investigations-rejected-cofi)

The investigator included local observations and the repository URL in a list reserved for screened paper IDs. This response had no authority to start training.

### CoFi · compare three prompt policies

2026-12-17 · 06:36 UTC · Literature review · [Full entry](../cycles/journal.md#model-investigations-screen-cofi)

Authorize a controlled transfer experiment. Phase 2 already established CoFi’s renal Dice increase from 56.30% to 74.54%, GBMSeg’s sensitivity to prompt selection and the physical-scale concern. New implementation evidence identifies original SAM ViT-H despite the SAM 2 description, native-resolution filtering, width OR height eligibility and rejected pixels becoming negative candidates. The drawing audit removed 17.6–37.7% in T01 images and nothing in the other four groups. Against identity, tanh gained 0.00578 Dice while longest omissions increased by 28–141 nm in those four groups. This motivates a continuity test without establishing filter causation.

### CoFi · register three prompt policies and six masks

2026-12-17 · 07:02 UTC · Controlled fit · [Full entry](../cycles/journal.md#model-investigations-transfer-cofi-lung)

Protecting rejected foreground from negative sampling will shorten final longest missed lengths versus source filtering, especially where source negatives occupy missed intervals. Lower intermediate coverage can still produce better final masks.

### CoFi · separate the coarse, filtering and decoder effects

2026-12-17 · 13:19 UTC · Measured result · [Full entry](../cycles/journal.md#model-investigations-measured-cofi-lung)

7.09% Dice across all five studied regions. -36.498 pp against archived overlap (-83.74% relative). Precision -39.245 pp, recall -34.472 pp. Dice increased in 0 of five regions. Average longest missed stretch changed by -64.6 nm against the published prompts. The registered protection hypothesis failed.

### CoFi · examine recognition

2026-12-17 · 13:20 UTC · Investigator · [Full entry](../cycles/journal.md#model-investigations-interpreted-cofi-lung)

Reject promotion. The registered continuity prediction passed directionally, but both Dice safeguards failed. Protected minus source shortened the mean longest omission by 64.6 nm while reducing Dice by 0.0020. Against unpruned decoding, Dice fell by 0.0801 and omissions lengthened by 1478.6 nm.

All six native stages underperformed the common archive reference (Dice 0.4359). Dice and signed differences from archive were coarse 0.1117 (−0.3242), area 0.1113 (−0.3246), extent 0.0473 (−0.3886), unpruned 0.1510 (−0.2849), source 0.0729 (−0.3630) and protected 0.0709 (−0.3650).

Protected minus coarse, area and extent changed mean longest omissions by +334.9, +304.9 and −659.8 nm respectively. Against the prior tanh model, protected lost 0.3870 Dice and added 2427.6 nm. Against archive, it added 2444.7 nm. Both references outperformed protection on Dice and continuity in every group.

### CoFi · propose the next intervention

2026-12-17 · 13:20 UTC · Literature review · [Full entry](../cycles/journal.md#model-investigations-followup-cofi-lung)

Close the negative-protection intervention. Its 64.6 nm mean omission improvement accompanied a 0.0020 Dice loss and depended on one group. No source negative occupied rejected annotated foreground. Coarse recall of 0.1032 motivates testing recognition before pruning. Multiscale EM representation learning and aligned intermediate features provide a plausible intervention (2308.09917v3, 32863491). Resolution-sensitive membrane transfer supplies indirect motivation (2305.02569v1).

## Related questions

- [Five regions · Does nonlinear feature mixing help?](five-nonlinear-head.md)
- [Can three examples teach a dense coarse mask?](cofi-coarse.md)
- [Where do the positive and negative points land?](cofi-prompts.md)
- [Does the prompted decoder improve the coarse mask?](cofi-decoder.md)
- [Can protecting rejected foreground shorten missed stretches?](cofi-lung.md)
