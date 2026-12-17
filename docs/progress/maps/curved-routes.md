# Do equal-area curved alternatives reach different marked misses?

[Investigator review](../cycles/late-correction/interruptions/followup/review.json) · [Input classification](../cycles/late-correction/interruptions/followup/inputs.json) · [Geometry](../../../src/interplane/curved_routes.py) · [Replay test](../../../tests/test_curved_routes.py)

The [straight intervention](../experiments/five-directional-gaps/results.json) changed longest omission by **0 nm in every region** on both grids. It gained zero original and two overlap chain sites against late averaging, with no advantage over intensity. Both T28 comparisons abstained. The signed review proposes testing whether distributed orientation helps when all arms see the same curves. This prerequisite measures opportunity only.

[Parabolic extraction](https://pubmed.ncbi.nlm.nih.gov/26956730/) motivates a simple bend family. [Orientation correlation](https://pubmed.ncbi.nlm.nih.gov/17116405/) and [anisotropic voting](https://pubmed.ncbi.nlm.nih.gov/24625523/) motivate the later score. [Ridge descriptors](https://pubmed.ncbi.nlm.nih.gov/23085430/) and [thresholded growth](https://pubmed.ncbi.nlm.nih.gov/25143802/) motivate the contrast rival. These abstracts supply no pulmonary curvature limit.

## Fixed geometry

1. Authenticate the native late logits and training cutoff. Use the [prior detector’s](directional-gaps.md) degree-one skeleton tips and eight-connected mask components. Count all unordered pairs within twice the 175 nm support radius, retaining distinct fragments without a nearest, alignment or intensity gate.
2. At chord fraction t use transverse offset 4ht(1−t). Try every positive whole-pitch h up to 100 nm with peak curvature 8h/L² ≤ 1/(100 nm) for chord length L. The prior 100 nm flank sets both the continuous corridor half-width and minimum radius to avoid tighter bends than the intended transverse probe. These are design limits. Sample at most half a native pitch apart, round ties to even, collapse consecutive duplicates and centrally invert the raster about the chord midpoint. Retain a full flank margin.
3. Require two simple paths with one contiguous background run each between the same components. Record clipped counts and reject unequal or identical additions. Full digital lengths match under inversion. Each arm pays the same native pixel area. Shared pixels contribute once. Budget histograms count individual contests. A later joint selection must fix contests before ranking and exclude overlaps across their unions so either winner spends the same area.

```mermaid
flowchart LR
  A["Frozen mask"] --> B["Seal mirrored alternatives"]
  B --> C["Open independent missed-chain inventory"]
  C --> D{"Different internal sites reachable on both grids?"}
  D -->|No| E["Defer and report exclusions"]
  D -->|Yes| F["Seek separate ranking admission"]
```

Coverage deduplicates native sites and bounded span IDs across all choices. A differential site lies in exactly one alternative of at least one matched pair. Unbounded misses remain separate. Zero is retained. All nine fields are required before deciding eligibility.

## Released T28 replay · 17 December 2026

Attached test `29751` passed in 4.03 seconds. These are potential contacts across mutually exclusive choices.

| Grid | Nearby pairs | Matched contests | Internal spans reached | Differential sites |
| --- | ---: | ---: | ---: | ---: |
| Original | 159 | 87 | 9 / 50 | 86 |
| Overlap | 183 | 75 | 12 / 47 | 111 |

No scores were fitted. A future comparison must retain contrast alone, added orientation and shuffled orientation with identical candidates and budgets. Unmarked tissue cannot adjudicate false connections.
