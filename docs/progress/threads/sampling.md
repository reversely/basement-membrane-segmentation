# Pixel pitch versus information loss

[Research map](../research-map.md) · Contrast and physical scale · [Open in the dashboard](http://127.0.0.1:8765/research?area=robustness&thread=sampling)

**Inconclusive** · A grid-specific loss did not recur across two regions within a search. The probe did not authorize fixed-pitch training.

## What would distinguish the explanations?

A relative loss confined to the coarser inference grid would support a working-pitch intervention.

Compare each fine field with itself under an identity operation, area-averaged coarsening and a return to the original grid. Keep physical reference locations fixed.

## Observed outcomes

Counts over eligible fine regions in each search. The same tissue can appear in more than one search.

| Excluded | Pair | No loss | Detail loss | Grid only |
| --- | --- | --- | --- | --- |
| T01 | W+E vs E | 2 | 0 | 0 |
| T24 | W+E vs E | 1 | 1 | 0 |
| T28 | W+E vs E | 3 | 0 | 0 |
| T32 | W+E vs E | 3 | 0 | 0 |
| T40 | W+E vs E | 0 | 1 | 1 |

[Source records](../../../artifacts/reports/inner01/sampling-evidence.json)

## Next decision

Distinguish digital resampling from differences between microscope acquisitions.

[Screened literature and proposals](../literature/robustness/README.md) · [Screening decisions](../literature/robustness/screening.json)

**Trigger absent** · [Separate encoder working pitch from loss of fine detail](../literature/agenda.md#encoder-pitch)

Two distinct regions in the same search must show the relative grid loss. A branch-specific refit also requires a prospective protocol decision.

## Worklog

### Testing magnification without changing the tissue

2026-12-16 · 20:14 ET · Design · [Full entry](../research-journal.md#2026-12-16--2014-et--testing-magnification-without-changing-the-tissue)

W+E beat E in three development regions of the T01 search and lost in T32. That sign change opened the digital sampling probe. The question was whether changing pixel pitch on the same image could reproduce the relative loss.

### The brightness trial left the encoder input untouched

2026-12-16 · 22:48 ET · Research · [Full entry](../research-journal.md#2026-12-16--2248-et--the-brightness-trial-left-the-encoder-input-untouched)

Nine Valency searches returned 97 hits. The robustness worker screened 82 distinct IDs and retained ten abstracts. The original brightness trial added one channel after extraction. It could test redundancy with learned features, but it could not show whether normalizing the input would change those features.

### Six literature proposals now have explicit decision criteria

2026-12-16 · 23:18 ET · Review · [Full entry](../research-journal.md#2026-12-16--2318-et--six-literature-proposals-now-have-explicit-decision-criteria)

The three area reviews yielded 223 hits across 21 Valency searches, 167 distinct source IDs and 31 distinct retained IDs. One topology paper was selected for two questions. It counts as two readings and one source. Each of the 21 original response digests matched before adding the first author and the reported date and precision. No query was repeated. The evidence is at abstract level.

## Related questions

- [Repeat-view stability](repeats.md)
- [Patch origin and seam errors](grid.md)
