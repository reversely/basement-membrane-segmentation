# Did the positions on the two visible sides matter?

17 December 2026 · [Prior ranking](context-ranking-result.md) · [Protocol](../cycles/flank-profiles/protocol.md) · [Released profiles and hits](../experiments/visible-flank-profiles/results.json) · [Compare T17](http://127.0.0.1:8765/research?area=representation&thread=visible-flank-profiles&field=T17#flankEvidence)

**There was a small positional effect, confined to T17.** Alignment found 21 marked windows in 36 slots. The original final-layer ranking found 21 too. The experiment supports an effect of alignment relative to shifting one flank. It gives no evidence of higher yield than the original ranking.

## How strong is the result?

The same four windows per field were available for review. Each score used the upper and lower strips of the final-block response after the center had been hidden from inference. The aligned arm averaged products at the same columns. The control rotated the lower strip by every possible nonzero offset. Each field gets one control estimate, irrespective of its pixel spacing.

| Region | Field | Aligned hits | Mean shifted hits | Original final hits | Shifts retaining the same four windows |
| --- | --- | ---: | ---: | ---: | ---: |
| T01 | T05 | 0 | 0 | 0 | 17 / 24 |
| T01 | T11 | 0 | 0 | 0 | 72 / 72 |
| T01 | T17 | 3 | 2.3898 | 3 | 46 / 118 |
| T24 | T26 | 4 | 4 | 4 | 41 / 118 |
| T28 | T28 | 3 | 3 | 3 | 72 / 72 |
| T32 | T38 | 1 | 1 | 1 | 23 / 72 |
| T32 | T39 | 3 | 3 | 3 | 72 / 72 |
| T40 | T44 | 4 | 4 | 4 | 59 / 118 |
| T40 | T46 | 3 | 3 | 3 | 118 / 118 |

Across all slots the rate rose from 56.64% to 58.33%, **+1.695 percentage points**. Giving each region the same weight it rose from 66.48% to 67.50%, **+1.017 points**. The paired excess is exactly 3/295 of a region-balanced review slot. T01 gained 5.085 points. Omitting that region leaves no gain. No shift tied at a selection cutoff in a drawn field. A different selection can still produce the same number of hits.

```mermaid
flowchart LR
  A["208 fixed windows in 13 acquisitions"] --> B["Hide each target and reuse the sealed final responses"]
  B --> C["Match native columns"]
  B --> D["Shift one side by every nonzero offset"]
  C --> E["Lock all fields and offsets"]
  D --> E
  E --> F["9 fields with drawings"]
  E --> G["4 fields with ranks only"]
  F --> H["21 hits aligned, 20.3898 shifted, 21 original"]
  H --> I["Remove T01 and the improvement disappears"]
```

## Execution history

At 22:16:13 UTC the [first registration](../cycles/flank-alignment/alignment/registration.json) stopped on T05 because the profile exporter referenced an undefined name. The [retained ledger extract](../cycles/flank-alignment/alignment/pre-reveal-stop.json) shows no committed prediction, no assessment and 0.046875 CPU seconds. That attempt and the first review count against the original allowance.

After the exporter was corrected, the [second admission](../cycles/flank-profiles/alignment/assignment.json) preserved every input, measurement rule and control. It allowed one dispatch. All 13 predictions were sealed before the nine evaluations. The 22 jobs completed at 22:23:19 UTC in 2.48 elapsed seconds with zero training fits. Replay reproduced the published digest. The held windows had already been examined in an earlier study. This is a retrospective test of review yield. Segmentation of unseen tissue and the accuracy of physical boundaries remain separate questions.
