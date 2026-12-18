# Can correspondence consistency rerank the frozen depth average?

17 December 2026 · [Measured comparison](../experiments/five-local-references/results.json) · [Investigator review](../cycles/training-references/references/followup/review.json) · [Input classification](../cycles/training-references/references/followup/inputs.json) · [Feasibility check](../../../src/interplane/reference_consistency.py)

**The proposed 5% band is infeasible in all five regions.** Every image has fewer pixels above the baseline cutoff than the proposal requires on that side alone. Even the largest deployed foreground falls at least 79,134 pixels short. This rules out the signed operation before any choice of correspondence or permutation. No reranking, control draw or efficacy test was performed.

## How the question arose

The [original study](../experiments/five-local-references/protocol.md) paired the weighted middle-depth classifier with local training references. The [released score comparison](../experiments/five-local-references/results.json) places this fusion 15.67 Dice points and 9.97 route-preference points below the frozen average of middle and final logits. The [interpretation](../cycles/training-references/references/interpretation.json) prompted two [Valency queries](../cycles/training-references/references/followup/queries.json). The [retrieval search](../cycles/training-references/references/followup/search-1.json) and [competing explanation](../cycles/training-references/references/followup/search-2.json) are preserved with the review.

The investigator proposed exchanging pixels immediately above and below the late classifier cutoff at unchanged predicted area. Each side would contain 5% of the image. Rank by the fraction of eight neighbors whose nearest patch belongs to the same reference image and preserves displacement within one feature step. Keep classifier order on ties. The input classifier accepted the provenance of the required material. That decision leaves numerical feasibility to the harness.

```mermaid
flowchart TD
    A["Signed result, review and input decision"] --> B["Validate nine held fields and five exclusions"]
    B --> C["Frozen late count at each training cutoff"]
    B --> D["Fixed-area mass with fractional ties"]
    C --> E{"Can both sides supply 5%?"}
    D --> E
    E -->|No in all regions| F["Infeasible. Zero exchanges or permutations"]
    B --> G["Separate audit of sealed reference evidence"]
    G --> H["Source core, sampled pixels, class maxima and ties"]
    G --> I["Query tokens, overlapping views and source pitch"]
    H --> J["No unique cross-view correspondence was specified"]
    I --> J
    F --> K["Preserve the signed forecast for reassessment"]
    J --> K
```

## Exact area check

For each native image let N be its pixel count and S its selected mass. The signed band needs N/20 pixels **on each side**. Even rounding demand down and supply up, the exchange capacity is at most the smaller of ⌈S⌉ and ⌈N − S⌉. The reported minimum shortfall subtracts this bound from ⌊N/20⌋. This deliberately favors feasibility. It never rounds a score map or allocates tied pixels.

- **Deployed area** comes from the overlap-late predicted count at the fold's own training cutoff. The code reconciles that cutoff and the published metrics between [the original late release](../experiments/five-split-depth/results.json) and its reuse as a comparator.
- **Fixed area** comes from [the existing recovery measurement](../../../src/nomad_harness/grid_evaluation.py). Its [fractional tie rule](../../../src/nomad_harness/evidence.py) gives S = N/50. Including an entire cutoff tie to enlarge this mass would change the area. Route preference uses the continuous scores independently of this selection.

Each field contains 4,194,304 pixels. The signed requirement is 209,715.2 per side. Fixed-area mass is 83,886.08, leaving at least 125,828 pixels missing per field after favorable rounding. The following counts come only from public summaries. A route is an eligible drawn course compared with its reflection.

| Region | Field | Deployed pixels | Minimum deployed shortfall | Routes | Reference images | Same pitch |
|---|---|---:|---:|---:|---:|---:|
| T01 | T05 | 119,059 | 90,656 | 96 | 6 | 0 |
| T01 | T11 | 83,530 | 126,185 | 22 | 6 | 3 |
| T01 | T17 | 45,795 | 163,920 | 9 | 6 | 3 |
| T24 | T26 | 130,581 | 79,134 | 17 | 8 | 3 |
| T28 | T28 | 99,810 | 109,905 | 31 | 8 | 3 |
| T32 | T38 | 120,638 | 89,077 | 14 | 7 | 2 |
| T32 | T39 | 79,220 | 130,495 | 20 | 7 | 2 |
| T40 | T44 | 111,253 | 98,462 | 19 | 7 | 2 |
| T40 | T46 | 26,073 | 183,642 | 10 | 7 | 2 |

Pooling pixels within a region before rounding still fails. The two shortfall columns are lower bounds. Rounding each image independently also leaves a positive deficit in every region.

| Region | Pixels | Minimum per side | Deployed pixels | Fixed-area ceiling | Deployed shortfall | Fixed shortfall | Routes |
|---|---:|---:|---:|---:|---:|---:|---:|
| T01 | 12,582,912 | 629,145 | 248,384 | 251,659 | 380,761 | 377,486 | 127 |
| T24 | 4,194,304 | 209,715 | 130,581 | 83,887 | 79,134 | 125,828 | 17 |
| T28 | 4,194,304 | 209,715 | 99,810 | 83,887 | 109,905 | 125,828 | 31 |
| T32 | 8,388,608 | 419,430 | 199,858 | 167,773 | 219,572 | 251,657 | 34 |
| T40 | 8,388,608 | 419,430 | 137,326 | 167,773 | 282,104 | 251,657 | 29 |

## Which correspondences survive projection?

**Recoverable evidence.** The [bank builder](../../../src/interplane/reference_study.py) and [projection](../../../src/interplane/reference_projection.py) preserve a source image, region, class, exact 224 px core origin, and all sampled native positions used in its unit centroid. A source core can hold separate painted and unmarked prototypes. The query has a cropped 18 × 18 token lattice at 14 px spacing. View origins advance 112 px, or eight token steps. The view lattices align in native pixels. Physical step size changes with image pitch. T05 has no reference at its own pitch.

Every contributing view interpolates four token positions. For **each** source image at each position the trace records both class maxima, their cosine similarities and every tied prototype identifier. The registered score subtracts the unmarked maximum from the painted maximum and balances fields within regions, then regions. Six to eight sources imply at least 48 to 64 signed contributions per native pixel even before additional views or ties. This multiplicity follows from the operator and holds even if every individual class maximum is unique.

**Unspecified decisions.** The trace supplies no single chosen image, class, location or global winner. A prototype's support set is distinct from its core origin. The review does not select a reduction over the contributing tokens, views, classes and ties. Eight neighboring native pixels are identifiable, but the comparison lattice, edge treatment and displacement units between native pixels, tokens and source cores are unspecified. Neither a globally winning patch nor a common physical displacement follows from grid alignment.

## Frozen controls and limits

The two proposed controls are unchanged late averaging and the same exchange after shuffling reference coordinates within each source image. The review calls for 100 predetermined permutations, preserving match identity, similarity and image membership, with the median endpoint per region. It does not define which coordinates move together or supply a permutation schedule. All target-region references stay excluded. No training traces are needed for this feasibility check.

The signed prediction requires shorter missed runs in native pixels **and** higher route preference against both controls in the same three or more regions, with no loss of pooled drawn-course recall against either. A tie fails a strict comparison. All five regions have evaluable routes, 238 in total. [Route preference](../../../src/nomad_harness/geometry.py) compares mean scores on the central halves of paired paths. A changed mask alone does not specify those scores. No inference about anatomical continuity, boundary accuracy or generalization follows from this check.

The [tests](../../../tests/test_reference_consistency.py) independently recompute the bounds from signed summaries. The optional local audit verifies the completed ledgers, bank core membership, trace metadata, winner identifiers, finite similarities, tie counts and frozen prediction areas. It uses sealed arrays without projecting another image. Public replay can decide the area condition without those local products.
