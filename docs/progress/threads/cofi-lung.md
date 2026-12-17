# Can protecting rejected foreground shorten missed stretches?

[Research map](../research-map.md) · Few-shot segmentation and automatic prompts · [Open in the dashboard](http://127.0.0.1:8765/research?area=prompting&thread=cofi-lung)

**Discard** · 7.09% Dice across all five studied regions. -36.498 pp against archived overlap (-83.74% relative). Precision -39.245 pp, recall -34.472 pp. Dice increased in 0 of five regions. Average longest missed stretch changed by -64.6 nm against the published prompts. The registered protection hypothesis failed.

## What would distinguish the explanations?

Protecting rejected foreground from negative sampling will shorten final longest missed lengths versus source filtering, especially where source negatives occupy missed intervals. Lower intermediate coverage can still produce better final masks.

For each held-out overlap group, preselect three training images outside it. Train one shared 512-square, single-channel DeepLabV3 with pretrained ResNet-50, frozen batch normalization, Adam 0.0001, batch one, 60 epochs and 70% BCE plus 30% soft Dice. Bilinearly resize probabilities to native resolution. Score coarse, area-only and area-plus-extent masks using source thresholds 0.5, 1000 pixels, 0.8 and 275 pixels on either axis. Run frozen original SAM ViT-H on unpruned, source-filtered and protected-filtered proposals. In the protected arm exclude rejected pixels only from negative eligibility. Match support, weights, seeds, sampling randomness, decoder settings and budgets. Use automatic positives ≥0.9 and negatives ≤0.1, random pools up to 200 and farthest-first up to 20 per class. Log shortfalls. No validation labels or clinician prompts.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| protected vs area | Fixed · Five regions | 11.13% | 7.09% | -4.04 pp | -36.30% | -14.77 pp | +6.07 pp | 1/5 |
| protected vs coarse | Fixed · Five regions | 11.17% | 7.09% | -4.08 pp | -36.55% | -14.70 pp | +5.94 pp | 1/5 |
| protected vs extent | Fixed · Five regions | 4.73% | 7.09% | +2.36 pp | +49.92% | Unavailable | +13.42 pp | 5/5 |
| protected vs overlap-tanh | Fixed · Five regions | 45.79% | 7.09% | -38.70 pp | -84.52% | -44.79 pp | -33.97 pp | 0/5 |
| protected vs source | Fixed · Five regions | 7.29% | 7.09% | -0.20 pp | -2.76% | +0.41 pp | -0.13 pp | 2/5 |
| protected vs unpruned | Fixed · Five regions | 15.10% | 7.09% | -8.01 pp | -53.06% | -4.66 pp | -26.44 pp | 1/5 |
| protected vs overlap-archive | Fixed · Five regions | 43.59% | 7.09% | -36.50 pp | -83.74% | -39.24 pp | -34.47 pp | 0/5 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| protected vs area | Fixed · Five regions | Unavailable | Unavailable | Unavailable | Unavailable |
| protected vs coarse | Fixed · Five regions | -7.49 pp | -5.73 pp | -8.99 pp | Unavailable |
| protected vs extent | Fixed · Five regions | Unavailable | Unavailable | Unavailable | Unavailable |
| protected vs overlap-tanh | Fixed · Five regions | -47.27 pp | -54.79 pp | -35.13 pp | -45.26 pp |
| protected vs source | Fixed · Five regions | +0.37 pp | +0.27 pp | -2.52 pp | +0.00 pp |
| protected vs unpruned | Fixed · Five regions | -2.92 pp | -6.03 pp | -8.47 pp | -13.21 pp |
| protected vs overlap-archive | Fixed · Five regions | -43.72 pp | -53.33 pp | -33.69 pp | -28.36 pp |

[Trial protocol](../experiments/cofi-lung/protocol.md) · [Matched inputs](../experiments/cofi-lung/registration.json) · [Measurements](../experiments/cofi-lung/results.json)

## Observed outcomes

Each stage is compared to archived overlap on all nine fields. Three decoder variants share the same trained model and image embedding within a field.

| Mask | Dice | Precision | Recall | vs archive | Relative | Regions improved |
| --- | --- | --- | --- | --- | --- | --- |
| coarse | 11.17% | 20.10% | 10.32% | -32.415 pp | -74.37% | 0 |
| area | 11.13% | 20.16% | 10.20% | -32.459 pp | -74.47% | 0 |
| extent | 4.73% | Unavailable | 2.85% | -38.858 pp | -89.15% | 0 |
| unpruned | 15.10% | 10.06% | 42.71% | -28.485 pp | -65.35% | 0 |
| source | 7.29% | 4.99% | 16.40% | -36.296 pp | -83.28% | 0 |
| protected | 7.09% | 5.40% | 16.27% | -36.498 pp | -83.74% | 0 |

[Source records](../experiments/cofi-lung/results.json)

## Next decision

Propose · Train the coarse recognizer with a feature-fusion head that bilinearly aligns shallow, intermediate and deep encoder maps to the prediction grid, projects each to equal width and concatenates them before classification. Prespecify repeated group-disjoint support draws and paired initialization seeds. Change only the feature inputs to the head.

[Screened literature and proposals](../literature/prompting/README.md) · [Screening decisions](../cycles/model-investigations/references/cofi/review.json)

**Future protocol** · [Prompting · recognition](../literature/agenda.md#method-cofi-lung)

Clean TEM and partial binary drawings support an exploratory paired training test if enough independent support groups exist. Restrict scoring to the established annotation protocol, exclude unknown pixels from supervised negatives, and retain physical calibration for omission lengths. Verify group identities, calibration, support availability and valid scoring regions before registration. Defer confirmatory promotion pending independent unseen groups and adjudicated evaluation regions. Defer thickness-specific and cross-domain causal claims because the required measurements and source-domain evidence are absent.

## Worklog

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

- [What does CoFi remove before prompting?](cofi.md)
- [Can three examples teach a dense coarse mask?](cofi-coarse.md)
- [Where do the positive and negative points land?](cofi-prompts.md)
- [Does the prompted decoder improve the coarse mask?](cofi-decoder.md)
- [Five regions · Does nonlinear feature mixing help?](five-nonlinear-head.md)
