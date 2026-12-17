# Did directional correction shorten any marked interruption?

17 December 2026 · [Question](directional-gaps.md) · [Registration](../experiments/five-directional-gaps/registration.json) · [Scores and receipts](../experiments/five-directional-gaps/results.json) · [Inspect the fields](http://127.0.0.1:8765/research?area=representation&thread=five-directional-gaps#gapEvidence)

**No.** The longest omission did not decrease in any region on either
grid. The only two newly covered chain pixels came from T26. Intensity
alone recovered the same two pixels. In T28 the directional operator
proposed nothing on either grid. No change qualifies for promotion.

## What was tested

The [inventory](../threads/late-gap-inventory.md) established that some
missed spans on the drawings had a covered point on both sides.
The operator could see only the acquired pixels and the frozen model's
response. The distinction matters. A continuous drawing across a gap
does not guarantee opposing predicted tips, or an admissible path.

At 19:39 UTC the [investigator](../cycles/late-correction/interruptions/assignment.json)
admitted the comparison. The supervisor dispatched it at 20:02 when a
slot opened. Five held-region fits selected the strength using training
fields alone. All nine predictions were sealed before the first of 18
field and grid assessments. Release at 20:21:49 freed a slot for
[context ranking](context-selection.md) at 20:21:51. Replay verified
all 32 jobs. The result includes both the ordinary operating point
and the separately calibrated recall comparison.

| Grid | Directional Dice | Control | Dice change (pp) | Relative Dice change | Matched recall change (pp) | Longest omission change |
|---|---:|---|---:|---:|---:|---:|
| Original | 50.69484% | Frozen average | +0.00073 | +0.00144% | −0.00043 | 0 nm |
| Original | 50.69484% | Intensity alone | +0.00202 | +0.00398% | +0.00237 | 0 nm |
| Overlap | 52.30432% | Frozen average | +0.00047 | +0.00090% | +0.00005 | 0 nm |
| Overlap | 52.30432% | Intensity alone | 0 | 0% | −0.00067 | 0 nm |

Each rate averages fields within region and then gives each of the five
regions equal weight. Dice changes use the ordinary cutoff. Changes in
matched recall use the registered training-only matching rule. Both
corrections missed its tolerance of 0.000001 on the original grid with
T28 excluded, with absolute residual 0.00000108153. No tolerance was
relaxed. Of the 32 failed conditions, 28 covered mean omission, T28 or
leave-one-region-out omission. Two covered held recall and two covered
training residuals. The matched comparison is therefore inconclusive
even before considering the lack of an omission benefit.

## Where did the correction have a chance?

Each cell gives the **number of bounded spans on the drawing / selected
pixels per intervention / pixels selected by both**. The selections
have equal area on a field. A selected pixel may be off the drawing,
or already above the decision cutoff.

| Field | Original | Overlap |
|---|---:|---:|
| T05 | 48 / 0 / 0 | 54 / 0 / 0 |
| T11 | 25 / 11 / 11 | 30 / 11 / 11 |
| T17 | 45 / 11 / 11 | 45 / 11 / 0 |
| T26 | 31 / 34 / 5 | 20 / 33 / 33 |
| T28 | 50 / 0 / 0 | 47 / 0 / 0 |
| T38 | 11 / 52 / 43 | 8 / 45 / 44 |
| T39 | 32 / 0 / 0 | 30 / 0 / 0 |
| T44 | 31 / 16 / 16 | 32 / 16 / 16 |
| T46 | 20 / 7 / 7 | 17 / 0 / 0 |

- Of 39,910 chain pixels, the frozen average missed 9,998 inside
  bounded spans on the original grid and 9,580 on overlap. Direction
  recovered 0 and 2 respectively. Both gains required a raised score.
  No end or whole-chain miss was recovered and no chain pixel was lost.
- T17 on overlap separates selection from effect. None of the eleven
  selected pixels coincided, yet neither selection recovered a chain pixel.
- T28 allowed 52 pixels. On the original grid six intensity candidates
  survived, but none had eligible opposing tangents. On overlap neither
  arm had an eligible candidate. Equal budgets forced both to abstain.

## What the investigator chose next

```mermaid
flowchart TD
    A["Frozen two-depth mean"] --> B["Count bounded misses on held drawings"]
    A --> C["Propose straight paths from predictions and image only"]
    C --> D{"Do both arms have eligible pixels?"}
    D -->|No| E["Retain both abstentions and their reasons"]
    D -->|Yes| F["Match areas and seal predictions"]
    E --> G["Compare coverage to the inventory"]
    F --> G
    B --> G
    G --> H["Two shared gains and no shorter omissions"]
    H --> I["Close straight-path test"]
    I --> J{"Can competing curved routes reach misses on both grids?"}
    J -->|No| K["Record proposal failure"]
    J -->|Yes| L["Seek admission for contrast, orientation and shuffled orientation"]
```

The [interpretation](../cycles/late-correction/interruptions/interpretation.json)
identified limited path coverage and contrast as competing explanations.
The [literature review](../cycles/late-correction/interruptions/followup/review.json)
screened ten records and selected five. Its proposal holds the candidate
paths fixed while changing the scoring rule. At 20:23:42 the
[input review](../cycles/late-correction/interruptions/followup/inputs.json)
found that the required image and derived quantities are eligible.
Candidate availability is still unmeasured. A new comparison needs an
independent decision and a bounded allowance. False bridges and actual
membrane interruptions require independent anatomical adjudication.
