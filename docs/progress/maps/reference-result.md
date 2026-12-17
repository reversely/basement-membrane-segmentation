# When do local training examples help?

17 December 2026 · [Study design](reference-recognition.md) · [Registered comparison](../experiments/five-local-references/registration.json) · [Scores](../experiments/five-local-references/results.json) · [Inspect a prediction](http://127.0.0.1:8765/research?area=representation&thread=five-local-references#trainingReferences)

**Discard full-image rank fusion.** Equal-region overlap Dice fell from 48.81% to 36.64%, a change of −12.17 percentage points (−24.94% relative). Precision fell 18.08 points and recall fell 8.77. Route preference fell 5.14 points. The mean longest omitted marked course grew 158.05 nm. None of the three regions selected before the trial recovered both recall and route preference. Two were required.

## How the result was obtained

At 18:23 UTC the supervisor dispatched the registered experiment. A reference bank was rebuilt independently for each training field in each of the five outer folds. Each calibration query also excluded its own field. Only its fold's training data were used to set the cutoff. After the 36 banks, 36 training projections and 40 calibrations, the controller sealed all nine held predictions before opening any held drawing for scoring. There was no new fit.

The release at 18:46:09 UTC covers 130 committed jobs on the first attempt, 1,333.01 elapsed seconds, 1,290.98 CPU seconds and 6,009,936,414 bytes. Local replay verified the signed release `d3e1b74e258f64ddbacced556613759ddae92bcb2c0d1c52b5295d1ba3f5b08d`. Scores average fields within each region and give the five regions equal weight. They describe the reused TEM panel.

| Region | Dice change (pp) | Precision change (pp) | Recall change (pp) | Route change (pp) | Omission change (nm) |
|---|---:|---:|---:|---:|---:|
| T01 | −9.56 | −9.26 | −6.57 | +2.88 | +98.47 |
| T24 | −19.23 | −21.79 | −16.96 | −23.53 | +349.63 |
| T28 | −16.77 | −20.73 | −14.08 | −3.23 | +51.58 |
| T32 | −4.99 | −4.10 | −3.71 | +6.07 | +78.94 |
| T40 | −10.30 | −34.52 | −2.53 | −7.89 | +211.61 |

## What the controls exclude

| Five-region overlap arm | Dice | What it checks |
|---|---:|---|
| Late average | 52.30% | Average two trained depths before thresholding |
| Rank alone | 48.94% | Change only the classifier scale |
| Frozen parent | 48.81% | Keep the weighted classifier |
| Paired classifiers | 48.67% | Combine two classifier ranks |
| Alternate classifier | 48.08% | Remove hard-example weighting |
| Archive | 43.59% | Reproduce the earlier fixed overlap masks |
| Local fusion | 36.64% | Primary candidate |
| Pooled fusion | 31.75% | Pool the reference collection |
| Nearest alone | 20.48% | Remove the classifier |
| Displaced control | 16.02% | Break the location correspondence |

The spatially aligned signal beat its displaced and pooled controls. Giving that signal equal rank weight across an entire field still lost 12.31 points to the rank-only control. This comparison isolates a failure of the proposed combination. It leaves open whether some reference matches are useful near an uncertain cutoff. The training libraries contain six to eight fields. T05 had no matching pitch. T24 and T28 also lost despite having matching pitches.

## Restore the evidence

Select a native TEM pixel in the [trace inspector](http://127.0.0.1:8765/research?area=representation&thread=five-local-references#trainingReferences). Each row identifies an actual training field, its excluded region, image pitch and signed contribution. Choose a field and sample class to inspect the contributing locations. The full export preserves ties, token positions, interpolation weights and hashes. Only the nearest score decomposes as that signed sum. Local fusion uses ranks across the field. Neither operation establishes true membrane thickness.

```mermaid
flowchart TD
    A[36 fold-specific banks] --> B[Exclude each calibration query]
    B --> C[Freeze 40 operating points]
    C --> D[Seal all nine held predictions]
    D --> E[Compare against all nine controls]
    E --> F[All five regions lose Dice]
    E --> G[Aligned fusion beats displaced control]
    F --> H[Discard global fusion]
    G --> I[Review local consistency near the cutoff]
    I --> J[Require same marked area budget and a displacement control]
```

The [investigator](../cycles/training-references/references/interpretation.json) returned to the stronger late-average baseline. The [two-query review](../cycles/training-references/references/followup/review.json) proposes testing whether neighboring matches point to consistent reference locations. Its [input check](../cycles/training-references/references/followup/inputs.json) allows acquired evidence. This is a proposed separate test. No candidate from that proposal has earned a score.
