# Five-region transfer of development combinations

[Development matrix](../joint-t28-0/README.md) · [Shared protocol](../../cycles/model-investigations/transfer.md) · [Investigator assignment](../../cycles/model-investigations/transfers/joint-t28-0/assignment.json)

The primary cell is **examples-head**. Every qualifying change is included. Reserve 55 new fits across five groups. The registered primary grid is overlap. Positive changes are required against every control below.

| Candidate | Smallest development gain | Fixed controls |
|---|---:|---|
| examples-head | +0.547 pp | archive, linear, course, depth, examples, head |
| depth-examples-head | +0.246 pp | archive, linear, course, depth, depth-examples, depth-head, examples, examples-head, head |
| course-depth-examples-head | +0.154 pp | archive, linear, course, course-depth-examples, course-depth-head, course-examples-head, depth, depth-examples-head, examples, head |
| depth-head | +0.151 pp | archive, linear, course, depth, examples, head |
| course-depth-head | +0.133 pp | archive, linear, course, course-depth, course-head, depth, depth-head, examples, head |
| course-head | +0.112 pp | archive, linear, course, depth, examples, head |
| course-examples-head | +0.044 pp | archive, linear, course, course-examples, course-head, depth, examples, examples-head, head |

## Prediction

I predict examples-head will retain a positive five-region overlap Dice gain over head and examples and has the best chance of clearing all controls. Its original-grid Dice was 0.410273, with gains of 0.005466 from adding examples last and 0.034682 from adding head last. Its minimum gain is the largest among admitted cells. The examples-head interaction remains positive across all four conditioning contexts (+0.001604 to +0.003204). I expect the incremental gains from course and depth to be less reproducible.

## Alternative

The primary gain could reflect a favorable regional mix or calibration on the original grid. T40 contributes +0.024487 against head, while T01 and T32 decline and T24 gains only +0.002133. The mean across the other three development regions is approximately −0.000874. Rotating refits and overlap could erase the aggregate advantage even with consistently positive development interactions.

## Risk in T40

Depth-examples-head gains 0.007927 over head and improves three development regions, yet loses 0.112332 in T40. Course-depth-examples-head achieves the highest Dice (0.414277) but loses 0.102806 there and gains only 0.001543 from adding course last. All four depth-containing cells lose substantially in T40. The field risk is that an aggregate improvement conceals a large segmentation loss in an individual field, or that the primary depends on encountering fields resembling T40. Regional results do not establish independent specimen replication.

## Controls

Test all seven admitted cells, including course-head, depth-head, course-depth-head and course-examples-head alongside the primary and both depth-containing examples combinations. Use common rotating groups, training-only calibration and both grids. Compare each cell with archived overlap, local logistic refit, all four singles and every immediate subset listed for that cell. Use overlap as primary and the original grid to assess grid sensitivity.

## Rejection rule

Reject a combination’s survival claim if its five-region overlap Dice ties or falls below any required comparator. Reject the primary forecast of retained gains over its components if either component matches or exceeds it. Report regional reversals and grid dependence even when the aggregate comparison passes.
