# Where can a choice between two bends matter?

17 December 2026 · [Prior failure](directional-gaps-result.md) · [Geometry](curved-routes.md) · [Protocol](../cycles/route-opportunity/protocol.md) · [Evidence](../experiments/curved-route-opportunity/results.json) · [Inspector](http://127.0.0.1:8765/research?area=representation&thread=curved-route-opportunity#routeEvidence)

**Two bends reached different parts of 77 of 283 bounded misses on overlap and 62 of 293 on the original grid.** Every region contributed. The narrow feasibility criterion passed on both grids. Most misses remained beyond either path. The test changed no segmentation and measured no Dice gain.

## From a failed correction to a smaller question

The straight correction gained two marked chain pixels on overlap, matched intensity alone and shortened no region's mean longest omission. Its [reviewer](../cycles/late-correction/interruptions/followup/review.json) proposed curves. Before training a scoring rule, the supervisor required evidence that any pair could reach different missed marks.

```mermaid
flowchart LR
  A["Frozen two-depth TEM score"] --> B["Apply the fold's training cutoff"]
  B --> C["Find predicted tips in distinct fragments"]
  C --> D["Same tips, length and added area · opposite bends"]
  D --> E["Seal 18 field and grid records"]
  E --> F["Open original marked chain inventories"]
  F --> G["Count distinct sites touched by just one path in a pair"]
  G --> H["Both grids have choices in every region"]
  H --> I["Agent proposes contrast, alignment and shuffled alignment"]
  I --> J["Source review defers · document the origin of the paths"]
```

The [operator](../../../src/interplane/curved_routes.py) enumerated existing endpoint pairs within 350 nm, tested both directions of a parabolic offset, retained one background run and matched the additions. The field's drawing played no role in choosing endpoints or generating proposals. A *span* is a contiguous missed stretch between covered sites on the marked chain. A *site* is one pixel on that chain. A site can distinguish two routes when exactly one reaches it. A tie in the **number** of contacts can still place them at different coordinates.

## Regional coverage

| Grid | Region | Route pairs | Distinguishable spans / bounded spans | Distinguishable sites / missed sites |
|---|---|---:|---:|---:|
| Original | T01 | 315 | 22 / 118 | 314 / 3,247 |
| Original | T24 | 394 | 9 / 31 | 194 / 800 |
| Original | T28 | 87 | 9 / 50 | 86 / 1,547 |
| Original | T32 | 395 | 4 / 43 | 58 / 1,374 |
| Original | T40 | 467 | 18 / 51 | 303 / 3,030 |
| Original | **All** | **1,658** | **62 / 293 (21.16%)** | **955 / 9,998 (9.55%)** |
| Overlap | T01 | 386 | 33 / 129 | 466 / 3,552 |
| Overlap | T24 | 291 | 10 / 20 | 143 / 818 |
| Overlap | T28 | 75 | 12 / 47 | 111 / 1,352 |
| Overlap | T32 | 344 | 8 / 38 | 159 / 1,240 |
| Overlap | T40 | 507 | 14 / 49 | 335 / 2,618 |
| Overlap | **All** | **1,603** | **77 / 283 (27.21%)** | **1,214 / 9,580 (12.67%)** |

Counting contact by either path gives 959 sites on the original grid and 1,223 on overlap. Of those, four and nine respectively had no pair distinguishing them. The counts are unions across possibly incompatible routes. A single mask cannot be expected to realize the union. The route test also excludes 75 terminal and 14 entirely missed chains on the original grid, and 73 terminal and 15 entirely missed on overlap. A pair with two predicted endpoints cannot address those failures.

### Three native examples

- [T28 pair 14](http://127.0.0.1:8765/research?area=representation&thread=curved-route-opportunity&field=T28&grid=overlap&choice=13#routeEvidence) adds 15 pixels on either side. A reaches six internal misses. B reaches zero. Both paths measure 206.56 nm.
- [T28 pair 25](http://127.0.0.1:8765/research?area=representation&thread=curved-route-opportunity&field=T28&grid=overlap&choice=24#routeEvidence) adds 36 pixels per path. A reaches 20 internal misses, B reaches two. The paths share one proposed pixel. Both sets of contacts are distinct.
- [T38, original grid](http://127.0.0.1:8765/research?area=representation&thread=curved-route-opportunity&field=T38&grid=original#routeEvidence) has 196 choices but none reaches a bounded miss. Overlap reaches four sites on one stretch. The number of proposals alone is misleading.

## What remains open

The [agent's interpretation](../cycles/route-opportunity/opportunity/interpretation.json) led to a [Valency review](../cycles/route-opportunity/opportunity/followup/review.json). Its proposal compares alignment along the exclusive part of each path against contrast alone and contrast with shuffled orientations. It would measure preference on common pairs with unequal contact counts. The table above cannot give that denominator. Count disagreement and positional disagreement are distinct.

At 21:11:12 UTC the [independent source check](../cycles/route-opportunity/opportunity/followup/inputs.json) **deferred scoring**. The review text omitted how the geometry was obtained. The next evidence must link the exact endpoint library to the acquired image, frozen score and pre-reveal record. A separate decision is needed. Neither a contact nor a high route preference can validate a biological connection or justify filling an aperture.

## Receipt and timing

The controller dispatched the census at 21:08:32 UTC. It published 18 geometry and 18 coverage jobs at 21:09:12, in 36 attempts. Recorded cost was 30.52 job seconds, 28.52 CPU seconds and 2,963,893 local bytes. Replay reproduced `128626e3c5bf7aa9f37e0d7764db91f1b2371cf95c714759575ef367d496d13f`. The [attached browser check](../../handoff/OPERATIONS.md) used the original and overlap T28 pairs, the drawing and the original local artifacts.
