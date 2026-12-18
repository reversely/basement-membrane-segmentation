# Align intensity before encoding

[Research map](../research-map.md) · Contrast and physical scale · [Open in the dashboard](http://127.0.0.1:8765/research?area=robustness&thread=encoder-alignment)

**Discard** · Histogram changed Dice by -6.157 pp against the parent (-16.55% relative) and -5.945 pp against affine. Faint reach changed by -0.908 pp against the parent and -2.562 pp against affine.

## What would distinguish the explanations?

Histogram matching before the encoder improves Dice and faint-site reach against both affine scaling and unchanged input.

Fit both transformations on the same training-only reference. Keep the native branch, model weights, pixels, head recipe and scoring fixed. Record clipping and merged levels.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Affine vs parent | T40 excluded · Original grid | 37.21% | 37.00% | -0.21 pp | -0.57% | -0.041 pp | -0.24 pp | 2/4 |
| Histogram vs affine | T40 excluded · Original grid | 37.00% | 31.05% | -5.94 pp | -16.07% | -2.82 pp | -7.44 pp | 1/4 |
| Histogram vs parent | T40 excluded · Original grid | 37.21% | 31.05% | -6.16 pp | -16.55% | -2.86 pp | -7.68 pp | 0/4 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| Histogram vs affine | T40 excluded · Original grid | -6.95 pp | -2.56 pp | -4.15 pp | -2.74 pp |
| Histogram vs parent | T40 excluded · Original grid | -7.41 pp | -0.91 pp | -4.16 pp | +4.55 pp |

[Trial protocol](../experiments/encoder-alignment/protocol.md) · [Matched inputs](../experiments/encoder-alignment/registration.json) · [Measurements](../experiments/encoder-alignment/results.json)

## Next decision

Reopen only if an audit of the existing development images shows reproducible loss of local membrane contrast from clipping or merged gray levels at independently marked faint sites, concentrated in fields harmed by histogram matching. The reviewed EM feature-mismatch study does not establish brightness as the cause, and the histology normalization studies offer mixed evidence for transfer.

[Screened literature and proposals](../literature/robustness/README.md) · [Screening decisions](../literature/robustness/screening.json)

**Measured** · [Test brightness alignment at the encoder input](../literature/agenda.md#encoder-alignment)

Histogram changed Dice by -6.157 pp against the parent (-16.55% relative) and -5.945 pp against affine. Faint reach changed by -0.908 pp against the parent and -2.562 pp against affine.

## Worklog

### Start two matched training comparisons

2026-12-16 · 23:44 ET · Training · [Full entry](../research-journal.md#2026-12-16--2344-et--start-two-matched-training-comparisons)

Commit e4d06d6 fixed two exploratory protocols before either trial started. With T40 excluded, compare a training-region histogram reference with affine scaling and unchanged encoder input. The two altered arms require 56 field encodings, eight matched fits and fourteen predictions. Only the frozen encoder sees the intensity change. Clipping and merged gray levels are retained in every transformation record.

### Result · Align intensity before encoding

2026-12-17 · 05:34 UTC · Measured result · [Full entry](../cycles/journal.md#model-investigations-result-encoder-alignment)

Histogram changed Dice by -6.157 pp against the parent (-16.55% relative) and -5.945 pp against affine. Faint reach changed by -0.908 pp against the parent and -2.562 pp against affine.

### Close · Align intensity before encoding

2026-12-17 · 05:34 UTC · Investigator · [Full entry](../cycles/journal.md#model-investigations-decision-encoder-alignment)

Close global histogram alignment for this frozen encoder. The prespecified distribution-shape prediction failed against both comparators. Equal-region Dice fell 6.16 percentage points against W+E and 5.94 against affine scaling. Faint reach also fell 0.91 and 2.56 points, respectively. Recall declined more than precision, with recall losses in every region against W+E. Route preference and recovery worsened against both comparators, and profile error increased by 1.31 and 1.57 units. These development results falsify the tested prediction. They provide insufficient evidence to identify the physical cause of the losses or establish stability across training-pixel draws. Closure is justified by the failed prediction, rather than diminishing returns.

## Related questions

- [Local brightness on native features](brightness.md)
- [Brightness with the encoder](joint-brightness.md)
- [Does the encoder change the brightness effect?](interaction.md)
- [Pixel pitch versus information loss](sampling.md)
