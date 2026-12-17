# What does exchanging the image axes buy?

17 December 2026 · [Investigation](../threads/five-axis-exchange.md) · [Forecast](../cycles/axis-exchange/protocol.md) · [Evidence](../experiments/five-axis-exchange/results.json) · [Inspect masks](http://127.0.0.1:8765/research?area=representation&thread=five-axis-exchange#orientationEvidence)

**The mean placed more marks inside its mask, but its apparent advantage was sensitive to calibration and region.** At 22:13:20 UTC the controller released all nine original TEM acquisitions under the same five regional exclusions. The mean uses acquired logits and inverse-mapped transposed logits from the same frozen block 6 and block 12 heads. The experiment changed no weights.

| Five-region result | Original grid | Overlap grid |
| --- | ---: | ---: |
| Acquired Dice | 50.6941% | 52.3038% |
| Transpose Dice | 50.9054% | 51.0103% |
| Mean Dice | 52.2040% | 52.5783% |
| Mean vs acquired | +1.510 pp | +0.274 pp |
| Relative Dice improvement | +2.978% | +0.525% |
| Precision change | −1.284 pp | −0.969 pp |
| Recall change | +4.177 pp | +1.791 pp |
| Change in mean longest marked omission | −64.51 nm | −30.13 nm |
| Dice change using acquired cutoff for both | −0.367 pp | −0.910 pp |

The overlap mean had 59.59% precision and 55.97% recall. Against acquired alone, it gained 45,590 marked pixels and lost 31,837. It selected 38,135 more pixels in total. The net gain of 13,753 marks is compatible with a change in the amount selected. These pooled pixels cannot replace the equally weighted regional comparison.

## Where did the estimate come from?

| Region | Acquired | Mean | Change | Omission change | Dice change excluding this region |
| --- | ---: | ---: | ---: | ---: | ---: |
| T01 | 44.29% | 45.87% | +1.588 pp | −51.26 nm | −0.054 pp |
| T24 | 68.11% | 67.83% | −0.279 pp | −57.84 nm | +0.413 pp |
| T28 | 58.85% | 60.03% | +1.183 pp | −40.72 nm | +0.047 pp |
| T32 | 43.51% | 42.93% | −0.579 pp | −87.09 nm | +0.488 pp |
| T40 | 46.76% | 46.22% | −0.540 pp | +86.28 nm | +0.478 pp |

T40 is especially informative. The transpose alone outperformed the mean there. The mean simultaneously lost Dice and increased the longest omission against the acquired view. Removing T01 reversed the small pooled advantage. The registered majority, leave-one-region-out and shared-cutoff conditions failed. The comparison stays outside the qualified lead.

## What can distinguish the two explanations?

```mermaid
flowchart TD
  A["Same field, same frozen heads"] --> B["Acquired view"]
  A --> C["Swap axes and invert the returned coordinates"]
  B --> D["Average completed score maps"]
  C --> D
  D --> E["Set cutoffs on training fields"]
  D --> F["Share the acquired cutoff"]
  E --> G["Overlap Dice +0.274 pp, two regional wins"]
  F --> H["Overlap Dice −0.910 pp"]
  H --> I["Separate changes in score scale from changes in rank"]
  G --> I
  I --> J["Compare identical pixel counts at three budgets on each grid"]
  J --> K["Measure recall and omissions against both individual views"]
```

The [investigator's interpretation](../cycles/axis-exchange/orientation/interpretation.json) led to a [screened proposal](../cycles/axis-exchange/orientation/followup/review.json) and a separate [input review](../cycles/axis-exchange/orientation/followup/inputs.json). The proposed budgets are 80%, 100% and 120% of each field's acquired selection. An improvement after a change of threshold alone does not establish complementary anatomical recognition. Every comparison on these nine fields remains exploratory.

## Reproduction

41 committed jobs used 8,020.06 CPU seconds and 3,650.96 elapsed seconds with 4,467,801,028 bytes of storage. All nine predictions preceded the eighteen assessments. Ledger replay reproduced the result digest `4899f963362e58731416b4dac2c9ec21f17346286090a241ce3d9c8895ed7463`. The visible browser check exercised both grids and both cutoff policies against the original field receipts.
