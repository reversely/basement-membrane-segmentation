# More marked windows from the same review budget

17 December 2026 · [INTERPLANE](../../INTERPLANE.md) · [Selection map](context-selection.md) · [Registered question](../cycles/context-ranking/protocol.md) · [Results and ordering](../experiments/censored-tem-ranking/results.json) · [Live inspector](http://127.0.0.1:8765/research?area=representation&thread=censored-tem-ranking#selectionEvidence)

**The preregistered two-depth average raised access to a drawn course from 5 to 20 of 36 reviews.** The same four slots per acquisition now reached 80% of the highest count possible given the candidate pool. A single layer reached 21, the best observed count. The data support replacing the original ordering in an exploratory review. They do not establish an advantage from combining depths.

## What changed

The original [conditional study](../microscopy-interplane.md) selected only five marked sites on nine drawn TEM images. That leaves little evidence for comparing hidden morphology. We kept its candidate locations and changed the ranking. The agent first [checked the question](../cycles/context-ranking/selection/assignment.json) against the released depth comparison. Its primary was the two-depth mean, called late in the code. Both individual layers were diagnostic controls.

```mermaid
flowchart TD
  A["13 TEM fields · censor all 16 bands together"] --> B["Reproduce W columns and 52 original choices"]
  B --> C["Withhold the entire acquisition group from both classifiers"]
  C --> D["361 recomputed views per field on the censored raster"]
  D --> E["Rank on the weaker visible flank at the fixed column"]
  E --> F["Seal four complete orderings per field"]
  F --> G["4 repeat acquisitions · 64 windows without outcomes"]
  F --> H["9 drawings · 144 windows · 32 contain marks"]
  H --> I["4 slots per field · at most 25 hits"]
  I --> J["W 5 · Block 6 19 · Block 12 21 · Mean 20"]
  J --> K["Compare every region, omitted-region mean and cutoff tie"]
  K --> L["Valency review · alignment or extensive markings?"]
```

Withhold every row within 30 nm of any target before normalization, tiling or feature extraction. Use visible rows 50–100 nm from the center. Smooth the lesser of the two flank means horizontally at 15 nm. Score a hit only after freezing the complete order. It takes one or more drawn pixels in the hidden sampling window between −20 and +20 nm. A window has a binary outcome even when a wide stroke covers many pixels. All arms sample 15,660 native pixels across their four choices per drawn field.

## One result, two denominators

| Ranking | Hits / 36 | Pooled | Five regions equally | Change vs W, equal regions | Marked pixels |
|---|---:|---:|---:|---:|---:|
| W | 5 | 13.89% | 17.50% | Reference | 521 |
| Block 6 | 19 | 52.78% | 63.33% | +45.83 pp | 2,564 |
| Block 12 | 21 | 58.33% | 67.50% | +50.00 pp | 2,790 |
| Mean, sole primary | 20 | 55.56% | 65.00% | **+47.50 pp** | 2,606 |

Pooling weights each review equally. The primary gained 41.67 percentage points pooled, or 300% relative to the original five hits. Giving each region one fifth instead gave a 271.43% relative increase. No cutoff ties occurred. The gain survived every deletion of one region, ranging from +40.63 to +53.13 points. The score is **window yield**. It cannot be added to five-region segmentation Dice.

| Region | W | Mean | Change | Gain without region |
|---|---:|---:|---:|---:|
| T01 | 0% | 25% | +25.00 pp | +53.13 pp |
| T24 | 50% | 100% | +50.00 pp | +46.88 pp |
| T28 | 0% | 75% | +75.00 pp | +40.63 pp |
| T32 | 25% | 50% | +25.00 pp | +53.13 pp |
| T40 | 12.50% | 75% | +62.50 pp | +43.75 pp |

## Where the four slots went

| Field | Marked among 16 | Ceiling | W | Block 6 | Block 12 | Mean | Gained / lost vs W |
|---|---:|---:|---:|---:|---:|---:|---:|
| T05 | 1 | 1 | 0 | 0 | 0 | 0 | 0 / 0 |
| T11 | 0 | 0 | 0 | 0 | 0 | 0 | 0 / 0 |
| T17 | 3 | 3 | 0 | 2 | 3 | 3 | 3 / 0 |
| T26 | 8 | 4 | 2 | 4 | 4 | 4 | 4 / 2 |
| T28 | 4 | 4 | 0 | 3 | 3 | 3 | 3 / 0 |
| T38 | 1 | 1 | 1 | 1 | 1 | 1 | 0 / 0 |
| T39 | 4 | 4 | 1 | 3 | 3 | 3 | 2 / 0 |
| T44 | 7 | 4 | 0 | 4 | 4 | 4 | 4 / 0 |
| T46 | 4 | 4 | 1 | 2 | 3 | 2 | 2 / 1 |

Only six selected windows were common to W and the average. Two were hits. Reordering gained 18 hits and displaced three. Three cases matter for interpretation.

- [T05, row 820](http://127.0.0.1:8765/research?area=representation&thread=censored-tem-ranking&field=T05&arm=late&window=820-745#selectionEvidence) contains 19 drawn pixels out of 75. Every method missed the only available hit. The mean ranked it sixth. T11 has no marked opportunity to recover in this pool.
- [T26, row 431](http://127.0.0.1:8765/research?area=representation&thread=censored-tem-ranking&field=T26&arm=late&window=431-1762#selectionEvidence) illustrates displacement. The average reached the ceiling while dropping both W hits. A better count can still hide a particular finding from the reviewer.
- [T46, row 826](http://127.0.0.1:8765/research?area=representation&thread=censored-tem-ranking&field=T46&arm=final&window=826-428#selectionEvidence) explains the lead of block 12. It ranked the marked window third. The average ranked it fifth. The original hit at row 694 fell to eighth under both.

## What the harness decided

The [interpretation](../cycles/context-ranking/selection/interpretation.json) raised a competing explanation. Longer or wider marks may be easier to find under a one-pixel hit rule. The [two searches and review](../cycles/context-ranking/selection/followup/review.json) recommended comparing aligned profiles on opposite visible sides with all nonzero circular shifts of one side. That preserves each profile's values. It changes their spatial correspondence. The [source check](../cycles/context-ranking/selection/followup/inputs.json) found the inputs eligible. The proposal needs its own signed protocol. Block 12 was chosen after seeing this comparison, so the follow-up remains exploratory.

Do not select new validation sites from the revealed hits. These reused fields cannot establish unseen-specimen accuracy, true boundaries, biological continuity or the utility of serial geometry. The original conditional result stays unchanged. A prediction from serial surfaces needs a new comparison against frozen image, interpolation and other-region TEM controls on identical hidden sites.

## Receipt

At 21:06:08 UTC the harness committed the ninth drawing evaluation. Thirteen ordering jobs and nine evaluations completed in 22 attempts with no training, 2,641.32 job seconds, 9,689.23 CPU seconds and 874,764,481 local bytes. Replay matched result `6f591a0e273b9aacd6def25c764d2c9609e554c47d42ddb9d60cbdb069c2cad3`. The controller then accepted the score interpretation at 21:06:50, the literature review at 21:07:28 and the provenance check at 21:07:55 UTC. See [operating instructions](../../handoff/OPERATIONS.md) and the [thread](../threads/censored-tem-ranking.md).
