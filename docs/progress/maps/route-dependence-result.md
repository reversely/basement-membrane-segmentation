# How many different route comparisons remain?

**17 December 2026, 23:03 UTC.** Every region retained unequal
comparisons on each grid after removing the largest connected group
from each field. The smallest cell fell from 11 contests to seven.
This clears a support check. Dependence within a field remains possible.

[Why count first](route-counts-result.md) · [Protocol](../cycles/route-dependence/protocol.md) ·
[Component sizes and counts](../experiments/curved-route-dependence/results.json) ·
[Decision](../cycles/route-dependence/dependence/interpretation.json) ·
[Dashboard](http://127.0.0.1:8765/research?area=representation&thread=curved-route-dependence)

## From route pairs to groups

Two possible bends between the same predicted endpoints can reach
different numbers of drawing sites. Several bend heights can describe
one missed stretch. Counting each as independent would give more weight
to locations with many plausible alternatives.

```mermaid
flowchart LR
  C["Original route catalogue"] --> A["Replay unequal contact counts"]
  A --> B["Hide which route won"]
  B --> T["Common endpoint"]
  B --> P["Shared added pixel"]
  B --> S["Same bounded missed interval"]
  T --> G["Merge transitively within field and grid"]
  P --> G
  S --> G
  G --> D["Remove largest component per nonempty field"]
  D --> E{"All 10 cells retain support?"}
  E -->|No| F["Leave preference unresolved"]
  E -->|Yes| H["Check strict geometric matching and controls"]
```

Each triple below gives the original unequal count, number of connected
groups, and unequal count remaining after deletion. Groups are built
within acquisitions. In multi-field regions more than one group can be
removed. The two grids repeat the same tissue.

| Region | Original grid | Overlap grid |
|---|---:|---:|
| T01 | 87 / 11 / 49 | 125 / 25 / 80 |
| T24 | 74 / 5 / 43 | 42 / 5 / 14 |
| T28 | 21 / 6 / 13 | 21 / 10 / 17 |
| T32 | 11 / 4 / 7 | 43 / 8 / 22 |
| T40 | 62 / 12 / 40 | 89 / 13 / 43 |
| All | 255 / 38 / 152 | 320 / 61 / 176 |

On the original grid the entire T32 contribution came from T39.
Its groups had sizes 4, 3, 2 and 2. The reciprocal sum of squared
mass shares is 3.67. This describes how concentrated the comparison
mass is. It does not establish the number of independent biological
observations. The deletion tests whether one component accounts for
all support. It leaves at least one alternative in all ten cases.

## Which direction is worth testing?

The [literature review](../cycles/route-dependence/dependence/followup/review.json)
and [input assessment](../cycles/route-dependence/dependence/followup/inputs.json)
identify a distinct comparison. Compare the absolute native intensity
gradient along the local normal of geometrically matched bends, before
examining which one reaches more marked sites. Keep shared-pixel and
endpoint evidence out. Preserve the same eligible pairs and component
weighting for common within-field shifts. A result needs its own
admission, support after matching, and a defensible randomization
scheme before any inferential claim.

No directional score, preferred route or fitted model entered this
audit. The single job committed in 6.38 seconds, consuming 6.13 CPU
seconds and 203,508 bytes. Replay reproduced the digest. The earlier
[learned contrast proposal](route-preference.md) remains untested.
