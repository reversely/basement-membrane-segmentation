# How many bends can settle a preference?

17 December 2026 · [Opportunity census](curved-routes-result.md) · [Protocol](../cycles/route-denominators/protocol.md) · [Counts](../experiments/curved-route-denominators/results.json) · [Review](../cycles/route-denominators/denominators/followup/review.json)

**All ten regional comparisons have unequal contact counts.** The signed reader authenticated the previously sealed geometry and its corresponding omission inventory. It counted the contests in which one of the two equal-area bends reached more missed marked sites. The reader withheld which bend reached more.

| Category | Original grid | Overlap grid |
| --- | ---: | ---: |
| Distinct endpoint pairs among accepted bends | 633 | 588 |
| Accepted bends | 1,658 | 1,603 |
| Neither bend touches an internal miss | 1,383 | 1,240 |
| Both touch the same positive number of misses | 20 | 43 |
| Unequal counts | 255 | 320 |
| Invalid | 0 | 0 |
| Share with unequal counts | 15.38% | 19.96% |

| Region | Unequal on original | Fields contributing | Unequal on overlap | Fields contributing |
| --- | ---: | ---: | ---: | ---: |
| T01 | 87 | 3 | 125 | 3 |
| T24 | 74 | 1 | 42 | 1 |
| T28 | 21 | 1 | 21 | 1 |
| T32 | 11 | 1 | 43 | 2 |
| T40 | 62 | 2 | 89 | 2 |

## What remains unresolved?

A successful count permits a feasibility question. Multiple bend heights can connect the same endpoints. Even distinct endpoint pairs can share a tip, footprint or marked fragment. The [investigator](../cycles/route-denominators/denominators/interpretation.json) found particularly weak support in T32. The [literature review](../cycles/route-denominators/denominators/followup/review.json) deferred scoring until the controller can measure this dependence and demonstrate support after removing the largest component in each field.

```mermaid
flowchart TD
  A["Frozen paired bends"] --> B["Verify original lock and both contact counts"]
  B --> C["Unequal on original · 255"]
  B --> D["Unequal on overlap · 320"]
  C --> E["Check shared endpoints, pixels and marked fragments"]
  D --> E
  E --> F["Count independent spatial groups per field"]
  F --> G["Remove largest group and check residual support"]
  G --> H["No residual support → unresolved"]
  G --> I["Support remains → separate approval for scoring"]
```

The single measurement completed at 22:23:45 UTC in 1.61 elapsed seconds with 1.47 CPU seconds and zero fits. A second read reproduced the counts and digest. No mask, ranking or anatomical judgment changed.
