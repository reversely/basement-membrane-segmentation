# Does averaging choose better pixels at equal area?

**17 December 2026, 23:02 UTC.** The mean recovered more drawn pixels
on average in all six comparisons. It failed the joint regional test in
every one. Keep the difference between ranking and cutoff transfer open.

[Previous orientation result](orientation-result.md) ·
[Protocol](../cycles/axis-budget/protocol.md) ·
[Signed measurements](../experiments/five-axis-budget/results.json) ·
[Inspector on T38](http://127.0.0.1:8765/research?area=representation&thread=five-axis-budget&field=T38&grid=overlap&budget=1.0#allocationEvidence)

## Question and controls

The [earlier mean](orientation-result.md) gained 0.274 pp Dice at its
own cutoff and lost the gain at a shared cutoff. To test ordering alone
we counted pixels chosen by the acquired view's training cutoff on each
field and grid. We allocated the same number to each view and to their
mean, then repeated at 80% and 120% of that count. All 18 field and grid
jobs committed their masks before the first evaluation. Ordering ties
by row then column and repeating after cubing scores gave identical masks.

| Grid and area | Recall vs acquired | Miss vs acquired | Recall vs transpose | Miss vs transpose | Joint regional wins |
|---|---:|---:|---:|---:|---|
| Original 80% | +0.823 pp | −80.5 nm | +2.456 pp | +9.4 nm | T01 |
| Original 100% | +1.044 pp | −28.1 nm | +2.494 pp | +30.5 nm | T01, T32 |
| Original 120% | +1.216 pp | −1.4 nm | +2.473 pp | −11.7 nm | T01, T24 |
| Overlap 80% | +0.265 pp | −131.6 nm | +2.487 pp | +3.4 nm | T01, T32 |
| Overlap 100% | +0.385 pp | −22.0 nm | +2.498 pp | −15.2 nm | T01, T32 |
| Overlap 120% | +0.619 pp | −25.9 nm | +2.630 pp | −4.1 nm | T01, T32 |

Each cell compares the mean to the named control. The miss is the mean
of the longest missed run per ordered chain. Average within regions
first. A joint win requires higher recall and shorter mean misses against
both single views in the same region. Four wins and retention of the
gains after each regional exclusion were required in every row.

## Why the pooled result is insufficient

At 100% on overlap, averaging exchanged 113,782 pixels per side with
the acquired selection across nine fields. It recovered 37,876 newly
marked pixels and lost 35,657. Those counts weight large fields more
heavily than the primary region-balanced statistic. T24 lost 0.088 pp
of recall. T40's mean miss grew by 73.6 nm despite a recall gain of
0.024 pp. Excluding T32 made the aggregate miss 0.69 nm longer.
This is a failure of consistent improvement in connected coverage.

```mermaid
flowchart TD
  A["Two signed orientation maps"] --> B["Match the selected area in each field"]
  B --> C["Compare 3 views × 3 budgets × 2 grids"]
  C --> D["Improved average recall in 6 of 6"]
  C --> E["Joint test passed in 0 of 6"]
  E --> F["Keep deployed masks unchanged"]
  D --> G["Can local image orientation identify where to switch views?"]
  E --> G
  G --> H["Check coherent support and the cost of spatial shifts before scoring"]
```

## Evidence and next question

The [investigator](../cycles/axis-budget/allocation/interpretation.json)
identified the contrast between area gains and missed runs.
The [screened follow-up](../cycles/axis-budget/allocation/followup/review.json)
proposes using neighboring responses along the local image tangent.
The [input review](../cycles/axis-budget/allocation/followup/inputs.json)
allows design work. It leaves the shifted controls and an independent
admission outstanding.

The study committed 36 jobs with zero new fits, 127.72 CPU seconds,
133.13 elapsed seconds and 87.16 MB of recorded storage. Replay
reproduced the result digest. The inspector decodes the original
bit-packed selections so that even a partially retained tie can be
examined. The observations concern recognition on reused drawings.
No physical edge or independent test claim follows.
