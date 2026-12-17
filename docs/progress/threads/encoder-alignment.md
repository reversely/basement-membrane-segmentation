# Align intensity before encoding

[Research map](../research-map.md) · Contrast and physical scale · [Open in the dashboard](http://127.0.0.1:8765/research?area=robustness&thread=encoder-alignment)

**Registered** · With T40 excluded, reducing contrast lowered Dice and faint reach in T01 and T24. Compare eight fits on the four matched folds. The outcome remains sealed until all predictions are complete.

## What would distinguish the explanations?

Histogram matching before the encoder improves Dice and faint-site reach against both affine scaling and unchanged input.

Fit both transformations on the same training-only reference. Keep the native branch, model weights, pixels, head recipe and scoring fixed. Record clipping and merged levels.

[Trial protocol](../experiments/encoder-alignment/protocol.md) · [Matched inputs](../experiments/encoder-alignment/registration.json)

## Next decision

Check whether a closer distribution match preserves tissue evidence. A change in tissue composition can alter the histogram without any acquisition shift.

[Screened literature and proposals](../literature/robustness/README.md) · [Screening decisions](../literature/robustness/screening.json)

**Registered** · [Test brightness alignment at the encoder input](../literature/agenda.md#encoder-alignment)

Specify a training-only reference, verify an eligible acquisition-linked loss and register both transformations for the frozen encoder in a new protocol.

## Worklog

### Start two matched training comparisons

2026-12-16 · 23:44 ET · Training · [Full entry](../research-journal.md#2026-12-16--2344-et--start-two-matched-training-comparisons)

Commit e4d06d6 fixed two exploratory protocols before either trial started. With T40 excluded, compare a training-region histogram reference with affine scaling and unchanged encoder input. The two altered arms require 56 field encodings, eight matched fits and fourteen predictions. Only the frozen encoder sees the intensity change. Clipping and merged gray levels are retained in every transformation record.

## Related questions

- [Local brightness on native features](brightness.md)
- [Brightness with the encoder](joint-brightness.md)
- [Does the encoder change the brightness effect?](interaction.md)
- [Pixel pitch versus information loss](sampling.md)
