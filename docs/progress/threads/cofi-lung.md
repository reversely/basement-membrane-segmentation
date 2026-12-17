# Can protecting rejected foreground shorten missed stretches?

[Research map](../research-map.md) · Few-shot segmentation and automatic prompts · [Open in the dashboard](http://127.0.0.1:8765/research?area=prompting&thread=cofi-lung)

**Registered** · Three training images for each of five excluded regions. Six paired masks per field.

## What would distinguish the explanations?

Protecting rejected foreground from negative sampling will shorten final longest missed lengths versus source filtering, especially where source negatives occupy missed intervals. Lower intermediate coverage can still produce better final masks.

For each held-out overlap group, preselect three training images outside it. Train one shared 512-square, single-channel DeepLabV3 with pretrained ResNet-50, frozen batch normalization, Adam 0.0001, batch one, 60 epochs and 70% BCE plus 30% soft Dice. Bilinearly resize probabilities to native resolution. Score coarse, area-only and area-plus-extent masks using source thresholds 0.5, 1000 pixels, 0.8 and 275 pixels on either axis. Run frozen original SAM ViT-H on unpruned, source-filtered and protected-filtered proposals. In the protected arm exclude rejected pixels only from negative eligibility. Match support, weights, seeds, sampling randomness, decoder settings and budgets. Use automatic positives ≥0.9 and negatives ≤0.1, random pools up to 200 and farthest-first up to 20 per class. Log shortfalls. No validation labels or clinician prompts.

[Trial protocol](../experiments/cofi-lung/protocol.md) · [Matched inputs](../experiments/cofi-lung/registration.json)

## Next decision

Reject protection if the equally weighted five-group mean paired change in final longest omission versus source is nonnegative or the Dice guard fails. Persistent gaps despite retained positives weaken the proposed mechanism.

[Screened literature and proposals](../literature/prompting/README.md) · [Screening decisions](../cycles/model-investigations/references/cofi/review.json)

## Worklog

### CoFi · register three prompt policies and six masks

2026-12-17 · 07:02 UTC · Controlled fit · [Full entry](../cycles/journal.md#model-investigations-transfer-cofi-lung)

Protecting rejected foreground from negative sampling will shorten final longest missed lengths versus source filtering, especially where source negatives occupy missed intervals. Lower intermediate coverage can still produce better final masks.

## Related questions

- [What does CoFi remove before prompting?](cofi.md)
- [Can three examples teach a dense coarse mask?](cofi-coarse.md)
- [Where do the positive and negative points land?](cofi-prompts.md)
- [Does the prompted decoder improve the coarse mask?](cofi-decoder.md)
- [Five regions · Does nonlinear feature mixing help?](five-nonlinear-head.md)
