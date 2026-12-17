# Following the drawn course and measuring what is lost

[Research map](../research-map.md) · [Dashboard](http://127.0.0.1:8765/research?area=morphology) · [Journal](../research-journal.md) · [Image context](context.md)

**Overlap improved the mask while leaving longer gaps in two regions.**
With T28 excluded, Dice rose **2.07 percentage points** on the original training draw. The longest missed section per chain grew by **128 nm in T01** and **291 nm in T24** on average. Both losses recurred when training pixels changed. [Course weighting](#course-weighting) shortened the mean longest omission against both controls on two draws.

[1. Read the evidence](#read-the-evidence) · [2. Placement](#placement-after-smoothing) · [3. Faint targets](#where-faint-targets-disappear) · [4. Tracing](#tracing-short-chains) · [5. Ranking](#ranking-review-positions) · [6. Repeats](#repeat-views-and-edge-spacing) · [7. Omissions](#missed-course-on-two-draws) · [8. Trial](#course-weighting) · [9. Limits](#anatomical-limits) · [Sources](#evidence-trail)

[Paired tracing and ranking decisions](review-triggers.md) explain which missed intervals authorize each test and how many additional intervals reached the reader.

## Read the evidence

```mermaid
flowchart TD
    A["One native score map"] --> B["Training cutoff<br/>Whole-field binary mask"]
    A --> C["Fixed selected area<br/>Search and review"]
    B --> D["Dice, precision and recall"]
    B --> E["Reference chains<br/>Longest missed length"]
    C --> F["Supplied direction<br/>Reach and placement"]
    C --> G["Predicted chains<br/>Reader worklist"]
    F --> M["M · Separate search and placement"]
    G --> T["T · Can we trace the short chains?"]
    G --> V["V · Which proposals get a slot?"]
    D --> H["Overlap gained Dice"]
    E --> I["T01 and T24 lost course"]
    H --> J["Test training weight by location"]
    I --> J
    classDef trial fill:#e8efff,stroke:#425b9d,color:#243765
    classDef loss fill:#fcece6,stroke:#a34d30,color:#622d1b
    class J trial
    class I loss
```

[Phase 4](../../NOMAD_Phase_4.md) separates overlap with paint, recovery at fixed selected area and measurement at a known location. [Phase 5](../../NOMAD_Phase_5.md) asks whether predictions alone find useful places to examine. **pp** means percentage points. A relative change divides the paired difference by the comparator mean before rounding. Average fields inside each region, then give regions equal weight. Where a table totals individual targets or chains, it says so explicitly.

| Fixed comparison · nine fields, five regions | Dice | Skeleton recovery R | Faint reach F | Route preference P | Ten-slot retrieval Q10 | Targets found |
|---|---:|---:|---:|---:|---:|---:|
| L · Short-range image statistics | 9.10% | 2.85% | 7.95% | 63.08% | 0.00% | 0/55 |
| W · Add wider surroundings | 16.36% | 8.17% | 18.01% | 67.28% | 5.00% | 1/55 |
| E · Frozen encoder | 40.41% | 43.94% | 59.39% | 77.56% | 34.52% | 9/55 |
| W+E · Combined features | 41.04% | 44.74% | 59.02% | 80.42% | 35.74% | 11/55 |

The [fixed benchmark](../../../artifacts/reports/native02/evidence-summary.json) supplies the first four metrics. The [saved-head replay](../../../artifacts/reports/transfer01/review-evidence.json) supplies contrast-ordered review positions. [Small numerical changes at the threshold](../../../artifacts/reports/transfer01/differences.json) are recorded separately. E reached a slightly larger share of faint sites than W+E, yet W+E retrieved more faint intervals.

- **R** credits reference skeleton pixels covered at the 2% area cutoff, with fractional tie credit. **P** compares the middle of a drawn route with its reflection about the chord, awarding half credit for a tie. There were 238 primary 1 µm routes.
- **F** asks whether the score reaches a position within 100 nm along a supplied normal. Among 9,655 eligible profile sites, 2,411 fall in the lowest contrast quarter within their own field. **Err** measures the median absolute change in original-image contrast after placement. Compare both medians on exactly the same reached sites.
- **Q10** counts distinct low-contrast intervals found in ten review positions, divided by the field’s eligible low-contrast intervals. One T39 route had 23 valid profile samples out of 51, below the required 26. This left 237 eligible intervals. Taking the bottom quarter separately in each field and rounding down yielded **55 targets**. Eleven total hits yield 35.74% under the specified field and region weights.
- **Development** uses [inner01](../../../artifacts/reports/inner01/). Each search excludes one region, rotates a validation region among the other four and fits on three. A target can appear in four searches. A second training draw uses the same images. None of these repeated observations adds independent tissue.

## Placement after smoothing

**Discard smoothing as a way to improve search. Leave M untested.** The [smoothing experiment](../threads/smoothing.md) compared 50 and 100 nm Gaussian smoothing with raw W and W+E. Each map received its own training cutoff.

```mermaid
flowchart TD
    A["5 searches × 2 parents × 2 scales<br/>4 validation regions each"] --> B{"Did R or F improve?"}
    B -->|77 of 80 no| C["No search benefit<br/>Stop this branch"]
    B -->|3 of 80 yes| D["All three used W<br/>All evaluated T01"]
    D --> E{"Shared-site Err rose?"}
    D --> F{"Q10 fell?"}
    E -->|Unavailable| G["T05 and T17 had no<br/>reached sites after smoothing"]
    F -->|No| H["Already 0 of 31 targets<br/>before smoothing"]
    E -.->|Would require a measured rise| M["M · Keep smoothed search<br/>Place with raw scores"]
    F -.->|If retrieval falls| V["Locate first loss<br/>Selection, tracing or ordering"]
    classDef inactive fill:#f4f4f4,stroke:#787878,color:#343434
    classDef stop fill:#fcece6,stroke:#a34d30,color:#622d1b
    class M,V inactive
    class C,G,H stop
```

| Excluded region | W 50 nm · Δ Dice / F | W 100 nm · Δ Dice / F | W+E 50 nm · Δ Dice / F | W+E 100 nm · Δ Dice / F |
|---|---:|---:|---:|---:|
| T01 | +0.16 / −5.91 | −0.45 / −8.39 | −2.62 / −14.04 | −7.79 / −18.57 |
| T24 | −0.26 / −3.27 | −0.96 / −4.07 | −0.85 / −5.98 | −5.49 / −16.82 |
| T28 | −0.42 / −5.31 | −2.04 / −6.75 | −2.80 / −13.28 | −9.63 / −21.15 |
| T32 | −0.32 / −4.33 | −1.36 / −6.03 | −2.57 / −16.95 | −8.07 / −21.25 |
| T40 | −0.16 / −4.81 | −0.96 / −6.29 | −2.20 / −13.69 | −8.51 / −20.90 |

All cells are [four-region mean changes in pp](../../../artifacts/reports/inner01/smoothing-evidence.json). All 20 comparisons lost mean R and F. Only W at 50 nm with T01 excluded improved mean Dice, by 0.97% relative. It lost 4.40 pp recall and 7.40 pp route preference. Across the ten W+E comparisons, zero of 40 regional Dice differences were positive.

**Why a placement test never opened.** The three region-level gains in F were +0.94 pp with T24 excluded at 100 nm and +0.12 pp each with T32 excluded at 50 and 100 nm. All three lost route preference. [The worklists](../../../artifacts/reports/inner01/smoothing-reviews.json) found zero of the same 31 targets before and after. An earlier calculation mixed changes in who was reached with changes in placement. The [shared-site correction](../research-journal.md#2026-12-16--2020-et--correcting-the-placement-comparison) keeps T05 and T17 in the denominator and records an unavailable regional Err.

**If a future parent qualifies**, M would compare raw search and placement, smoothed search and placement, and smoothed search with raw placement. Only transverse samples admitted by the smoothed search can move. A change in R, F or P between the last two arms would invalidate the comparison. A decrease in Err at unchanged reach would support better placement. Keep signed selection bias and placement bias separate so that cancellation cannot conceal either.

## Where faint targets disappear

The [review task](../threads/retrieval.md) uses the 2% search cutoff. Walk predicted chains at 100 nm intervals, estimate the local direction within 175 nm, then read the clean image across each chain. Order the valid proposals and suppress candidates within 500 nm of an accepted centre. After the list is sealed, match each position once to the nearest still-unmatched eligible interval within 100 nm of its middle section. A match to a stronger interval or an unmatched proposal consumes a slot.

```mermaid
flowchart TD
    A["W+E · Contrast order<br/>220 target appearances"] --> B{"Selected pixel nearby?"}
    B -->|77 no| C["Search loss<br/>Ranking cannot reach it"]
    B -->|143 yes| D{"Valid proposal nearby?"}
    D -->|18 no| E["Tracing loss<br/>Investigate T"]
    D -->|125 yes| F{"Survived suppression?"}
    F -->|37 no| G["Lost to nearby proposals"]
    F -->|88 yes| H{"Within ten positions?"}
    H -->|43 no| I["Lost to the review budget"]
    H -->|45 yes| J["45 hits in 220 appearances"]
    G --> V["Test V with the same pool"]
    I --> V
    classDef keep fill:#e4f6ed,stroke:#267251,color:#123c2e
    classDef loss fill:#fcece6,stroke:#a34d30,color:#622d1b
    class J keep
    class C,E,G,I loss
```

[Stage records](../../../artifacts/reports/inner01/retrieval-evidence.json) distinguish a missed response from a lost proposal. These are **pooled appearances under contrast ordering**. The first six rows each cover 36 field appearances. The two combined brightness variants cover seven fields in the T40-excluded search only.

| Parent | Targets | No pixel | No trace | Suppressed | Beyond ten | Retrieved |
|---|---:|---:|---:|---:|---:|---:|
| L | 220 | 196 | 7 | 14 | 3 | 0 |
| W | 220 | 188 | 6 | 10 | 15 | 1 |
| W with local scaling | 220 | 181 | 8 | 11 | 18 | 2 |
| W with global scaling | 220 | 183 | 9 | 9 | 15 | 4 |
| E | 220 | 74 | 19 | 37 | 52 | 38 |
| W+E | 220 | 77 | 18 | 37 | 43 | 45 |
| W+E with local scaling | 49 | 15 | 7 | 7 | 12 | 8 |
| W+E with global scaling | 49 | 14 | 9 | 3 | 13 | 10 |

On those same 49 targets raw W+E found nine. The [brightness comparison](../threads/brightness.md) and its [joint encoder test](../threads/joint-brightness.md) ask whether scaling helps search. A better score along a supplied normal may still leave a reader without a useful position. For a missing search response, test brightness only when its own rank-loss criterion holds. A recurrent omission in the calibrated mask opens a [separate question](#missed-course-on-two-draws).

## Tracing short chains

**T failed at the ten-position budget.** [The tracing comparison](../threads/tracing.md) kept the selected pixels, existing proposals and order rule. At positions rejected solely for insufficient native tangent support, it tried a direction from the clean image. Tied directions and out-of-bounds profiles remained ineligible.

```mermaid
flowchart TD
    A["44 field comparisons<br/>293 target appearances"] --> B["Add 1,592 proposals<br/>Keep the original candidates"]
    B --> C["Five positions<br/>36 to 34 hits"]
    B --> D["Ten positions<br/>55 to 49 hits"]
    B --> E["Twenty positions<br/>80 to 83 hits"]
    D --> F["Unmatched slots<br/>285 to 302 of 440"]
    F --> G["Keep original tracing<br/>Inspect displaced proposals"]
    E --> H["Budget-dependent gain"]
    classDef stop fill:#fcece6,stroke:#a34d30,color:#622d1b
    class D,F,G stop
```

| Excluded region and model | Fields | Targets | Added proposals | Q10 hits | Q10 change | Q20 hits |
|---|---:|---:|---:|---:|---:|---:|
| T24 · E | 8 | 51 | 255 | 10 → 10 | 0.00 pp | 15 → 16 |
| T28 · W+E | 8 | 48 | 362 | 9 → 9 | 0.00 pp | 11 → 10 |
| T32 · E | 7 | 48 | 238 | 7 → 5 | −6.60 pp | 12 → 11 |
| T32 · W+E | 7 | 48 | 286 | 11 → 10 | −6.25 pp | 16 → 15 |
| T40 · E | 7 | 49 | 214 | 9 → 9 | 0.00 pp | 14 → 16 |
| T40 · W+E | 7 | 49 | 237 | 9 → 6 | −11.49 pp | 12 → 15 |

The [six triggered comparisons](../../../artifacts/reports/inner01/tangents-evidence.json) all filled their ten slots. Relative changes in pooled hits were **−5.56% at five, −10.91% at ten and +3.75% at twenty**. The Q10 change column uses equal-region averages. A proposal can displace an existing hit through ordering or suppression. The aggregate counts cannot identify which individual displacement caused the decline. Recover those paired decisions before revisiting orientation. T leaves the mask and Dice unchanged.

## Ranking review positions

**V produced no Q10 gain for W+E in any of the five searches.** It gave the faintest proposal from each predicted chain the first pass, then returned to the original order. A separate comparator sorted by descending search score. Every order used the same pool and reran 500 nm suppression.

```mermaid
flowchart TD
    A["Same W+E proposals<br/>125 of 220 targets nearby"] --> C["Low contrast first"]
    A --> S["High score first"]
    A --> V["V · One per chain first"]
    C --> X["37 suppressed · 43 beyond ten<br/>45 hits"]
    S --> Y["34 suppressed · 44 beyond ten<br/>47 hits"]
    V --> Z["38 suppressed · 43 beyond ten<br/>44 hits"]
    Y --> R["Ordering advantage reverses<br/>in two searches"]
    Z --> D["Discard chain diversity<br/>at this budget"]
    classDef stop fill:#fcece6,stroke:#a34d30,color:#622d1b
    class D stop
```

| Excluded region | Faint targets | Contrast Q10 | Score Q10 | Chain-diverse Q10 |
|---|---:|---:|---:|---:|
| T01 | 24 | 22.77% | 48.21% | 22.77% |
| T24 | 51 | 41.99% | 31.13% | 37.83% |
| T28 | 48 | 35.63% | 45.42% | 35.63% |
| T32 | 48 | 42.34% | 31.28% | 42.34% |
| T40 | 49 | 32.38% | 40.06% | 32.38% |

[Per-search Q10](../../../artifacts/reports/inner01/review-evidence.json) gives each region equal weight. At five, ten and twenty slots, **pooled hits** were 31 / 45 / 64 for contrast, 31 / 47 / 63 for score and 30 / 44 / 62 for chain diversity. The two extra score-ordered hits at ten amount to a 4.44% relative increase, yet the score order lost at ten in T24 and T32 and at twenty overall. Across the [nine-field fixed replay](../../../artifacts/reports/transfer01/retrieval-evidence.json), contrast and score both found 11/55 and diversity found 10/55. Retain the original order for comparison. No ranking experiment changes segmentation.

**Overlap exposed a separate suppression failure.** On the first T28-excluded draw, T44 gained one of four targets. T46 lost one of two during suppression, even as its Dice gained 7.31 pp and faint reach gained 11.05 pp. Absolute contrast error rose by 0.812 grey levels on 435 common sites. Equal field weights give T40 a Q10 change of −12.50 pp, and the four-region mean fell 3.125 pp despite an unchanged total hit count. Investigate the competing proposals before changing suppression. This case alone says nothing about missed length in the binary mask.

## Repeat views and edge spacing

**Reach was unstable.** The [repeat comparison](../threads/repeats.md) translated the original reference sites and routes into four repeat acquisitions, retaining only pairs whose windows or paired routes fit. The original and its repeat used the same fitted procedure. A repeat has no independent drawing.

| Original → repeat | Eligible sites | L reached both | W reached both | E reached both | W+E reached both | W+E joint reach | W+E contrast difference, reference → placed |
|---|---:|---:|---:|---:|---:|---:|---:|
| T11 → T13 | 238 | 0 | 0 | 34 | 24 | 10.08% | 27.12 → 10.55 |
| T17 → T18 | 270 | 0 | 0 | 61 | 39 | 14.44% | 24.55 → 10.01 |
| T26 → T25 | 652 | 0 | 118 | 298 | 316 | 48.47% | 6.89 → 9.47 |
| T44 → T45 | 607 | 0 | 0 | 118 | 112 | 18.45% | 6.27 → 8.15 |

The final column compares the two acquisitions’ median absolute contrast difference in grey levels, using only sites W+E reached in both. Placement reduced the difference in two pairs and increased it in two. A method that reaches no shared site has undefined paired contrast error. [The evaluator](../../../src/nomad_harness/repeats.py) preserves that outcome.

| W+E route choices | Both chose drawing | Drawing → reflection | Reflection → drawing | Both chose reflection | Eligible |
|---|---:|---:|---:|---:|---:|
| T11 → T13 | 2 | 0 | 1 | 0 | 3 |
| T17 → T18 | 2 | 0 | 1 | 0 | 3 |
| T26 → T25 | 5 | 2 | 0 | 1 | 8 |
| T44 → T45 | 7 | 0 | 1 | 1 | 9 |

There were no ties for W+E. [Repeat records](../../../artifacts/reports/transfer01/repeats-evidence.json) include every translation and all four models. Two pairs contain a repeated preference for the reflected alternative. Counting agreement alone would give those choices the same credit as following the drawing twice. Alignment and changed image content both affect the measurements.

```mermaid
flowchart TD
    A["Observed · Four translated pairs<br/>W+E joint reach 10.08% to 48.47%"] --> B{"Same frozen parent and repeat maps<br/>available within an evaluation group?"}
    B -.->|Missing| C["Record missing prerequisite"]
    B -.->|Available| D["Proposed direction comparison<br/>Fixed centres and masks"]
    D -.-> E["Normal to predicted chain"]
    D -.-> F["Normal from clean image"]
    E -.-> G["Paired apparent edge spacing<br/>Usable fraction and disagreement"]
    F -.-> G
    G -.-> H{"Smaller disagreement with no<br/>coverage loss beyond pixel sensitivity?"}
    H -.->|Yes| I["Evidence for repeat stability"]
    H -.->|No or mixed| J["Direction unresolved"]
    classDef future fill:#f4f4f4,stroke:#787878,color:#343434
    class C,D,E,F,G,H,I,J future
```

**Future measurement study.** The [profile-direction proposal](../literature/agenda.md#profile-direction) has no result. Freeze the parent mask and each centre. Require a unique repeat chain within 100 nm, tracking absent and ambiguous chains. On the clean image smoothed at 10 nm, sample ±250 nm at the native pitch. Estimate apparent spacing between opposing gradient peaks flanking the dark centre. Keep missing, tied and boundary peaks unresolved. Compare signed and absolute paired differences in nm on shared usable sites, the usable fraction and sensitivity to moving the centre by one pixel either way. Opposing regional changes or an effect within placement sensitivity leave direction unresolved. No classifier refit or Dice change is involved.

## Missed course on two draws

**The [overlap decision](../threads/overlap.md) and the [length audit](../literature/morphology/rounds/missed-course/README.md) answer different questions.** On draw one with T28 excluded, halving the stride from 224 to 112 pixels increased whole-field Dice, recovery and faint reach. It also shifted transverse placement and reduced route preference. The separate [seam analysis](context.md#where-the-jump-went) found no region with improved route preference at seams.

| First draw · W+E overlap minus original | Equal-region change |
|---|---:|
| Dice · 37.28% → 39.35% | +2.07 pp · +5.56% relative |
| Precision / recall | +2.72 / +1.29 pp |
| Skeleton recovery / faint reach | +4.01 / +2.66 pp |
| Route preference / seam route preference | −1.18 / −1.57 pp |
| Q5 / Q10 / Q20 | −12.08 / −3.125 / −3.125 pp |
| Common-site contrast error / displacement | +0.159 grey levels / +0.422 nm |

[Field records](../../../artifacts/reports/inner01/grid-interventions.json) show a route preference loss of 7.14 pp on 14 routes in T38 while Dice rose 4.48 pp. T17 lost 11.11 pp on nine routes and 9.63 pp Dice. Both preference losses disappeared in the high-bend, low-overlap and shifted-partition checks. This weakens the case for a bend-specific failure.

```mermaid
flowchart TD
    A["Paired W+E heads<br/>Two archived grid cutoffs"] --> B["Longest consecutive missed length<br/>on each of 68 reference chains"]
    B --> C["Average by field, then region<br/>8 fields · 4 regions"]
    C --> D{"Longer omissions in at least<br/>two regions on draw one?"}
    D -->|Yes| E["T01 and T24<br/>Both also lose on draw two"]
    C --> F["T32 and T40<br/>Direction reverses on draw two"]
    F --> G["Total missed length still falls<br/>in both regions"]
    E --> H["Investigate the training weights"]
    D -.->|Otherwise| I["Keep as a local observation"]
    classDef keep fill:#e4f6ed,stroke:#267251,color:#123c2e
    classDef open fill:#e8efff,stroke:#425b9d,color:#243765
    class E keep
    class H open
```

The [registered rule](../literature/morphology/rounds/missed-course/protocol.md) used the calibrated mask at each grid’s own training cutoff. Every reference point contributes half of each incident physical step. For each chain take its longest consecutive missed length, including zero for full coverage. Compute paired differences, average chains within fields and then fields within each region. Positive values mean a **longer** miss. The second draw changed training rows on exactly the same images.

| Validation region | Fields | Chains | First Δ Dice | First Δ gap | Second Δ Dice | Second Δ gap |
|---|---|---:|---:|---:|---:|---:|
| T01 | T05, T11, T17 | 46 | −2.00 pp | +128.17 nm | −1.62 pp | +124.59 nm |
| T24 | T26 | 3 | +2.10 pp | +291.43 nm | +2.42 pp | +336.32 nm |
| T32 | T38, T39 | 8 | +3.99 pp | −177.19 nm | +4.74 pp | +18.72 nm |
| T40 | T44, T46 | 11 | +4.21 pp | −23.98 nm | +3.84 pp | +214.23 nm |
| **Mean** | **8 fields** | **68** | **+2.07 pp** | **+54.60 nm** | **+2.35 pp** | **+173.46 nm** |

**The clearest disagreement was in T24.** All three T26 chains had longer omissions on both draws even though Dice rose. That represents only one field. All three T01 fields also had longer average omissions on both draws. T32 and T40 had less total missed length per field on draw two, down 895.76 and 568.94 nm respectively, even as average longest omissions grew.

[Per-chain measurements](../literature/morphology/rounds/missed-course/lengths.json) show 27 longer, 23 shorter and 18 unchanged maxima on draw one. Corresponding counts were 30, 20 and 18 on draw two. The mean longest miss rose from 894.41 to 949.01 nm on draw one and from 851.75 to 1,025.22 nm on draw two. Completely missed components rose from 10 to 11 and from 9 to 11 respectively. These counts establish recurrence on the existing drawings. They cannot explain why a particular response disappeared.

## Course weighting

**Both training draws met the prediction.** [Design](../experiments/course-weighting/design.json) · [Protocol](../experiments/course-weighting/protocol.md) · [Registration](../experiments/course-weighting/registration.json). The question was whether many sampled painted pixels at one location give that stretch disproportionate influence.

| Overlapping grid | Dice vs uniform | Dice vs shuffled | Missed length vs uniform | Missed length vs shuffled |
|---|---:|---:|---:|---:|
| [Draw 1](../threads/course-weighting.md) | +0.425 pp | +0.635 pp | −15.38 nm | −23.06 nm |
| [Draw 2](../threads/course-weighting-repeat.md) | +0.161 pp | +0.224 pp | −23.02 nm | −6.93 nm |

The gain over uniform weights shrank on draw two. T32 reversed from +0.996 to −0.625 points. The course-by-grid interaction against uniform weights fell from +0.074 to −0.009 points. [The investigator closed standalone tuning](../cycles/model-investigations/decisions/course-weighting-repeat.json). [The common comparison](../threads/five-course-weighting.md) follows from the separate five-region admission rule.

```mermaid
flowchart TD
    A["T28 excluded · 4 validation folds<br/>Same W+E features and sampled rows"] --> U["Uniform · Archived heads"]
    A --> P["Permuted · 4 new fits"]
    A --> C["Course · 4 new fits"]
    U --> R["Original 224-pixel stride"]
    U --> O["Overlapping 112-pixel stride"]
    P --> R
    P --> O
    C --> R
    C --> O
    O --> D["Primary · Course vs uniform<br/>Attribution · Course vs permuted"]
    R --> I["Does overlap change the<br/>effect of location weighting?"]
    D --> I
    classDef running fill:#e8efff,stroke:#425b9d,color:#243765
    class P,C,D,I running
```

**What is held fixed.** Train on three regions and validate on one, rotating T01, T24, T32 and T40. Reuse the original 4,096 painted and 4,096 unmarked coordinates per training field, the nine native W features, frozen original-grid encoder features, unweighted scaler, regularized logistic solver and iteration ceiling. The [trial operator](../../../src/nomad_harness/course_trial.py) changes classifier row weights only. For every fitted head, select a cutoff independently on training fields for each stride. Compare both grids on the same validation fields. Eight new fits cover both grids.

**What changes.** The [weight assignment](../../../src/nomad_harness/course_weights.py) maps sampled painted pixels to the nearest skeleton pixel in the same connected drawing. If N sampled positives represent K sites, each positive at a site represented by n samples receives weight **N / (K × n)**. Unmarked rows retain weight one. The control permutes the identical positive weights within each field using a separate reproducible stream derived from its sampling seed. This preserves field and class mass, weight dispersion and effective sample size. A long component can still have more represented sites. Unsampled sites receive no direct training weight. One permutation leaves uncertainty about other assignments.

```mermaid
flowchart TD
    A{"All paired rows, scores and<br/>both controls verified?"} -.->|No| B["Incomplete comparison"]
    A -.->|Yes| C{"Overlap Dice above uniform?"}
    C -.->|No| D["No segmentation advance<br/>Keep any local trade-off"]
    C -.->|Yes| E{"Also above permuted?"}
    E -.->|No| F["No advantage attributable<br/>to location"]
    E -.->|Yes| G{"Shorter omissions than both?"}
    G -.->|No| H["Segmentation gain only<br/>Mechanism unsupported"]
    G -.->|Yes| I["Supports the location hypothesis<br/>Inspect regional costs"]
    classDef future fill:#f4f4f4,stroke:#787878,color:#343434
    class A,B,C,D,E,F,G,H,I future
```

**How to interpret a combination.** For each comparator, subtract the original-grid course effect from the overlapping-grid course effect. Also compare course weighting plus overlap directly with course weighting alone. A positive difference means the measured weighting effect was larger with overlap. Keep the primary comparison fixed and report precision, recall, route, placement and retrieval costs. A broader predicted mask alone can shorten an omission.

## Anatomical limits

```mermaid
flowchart TD
    A["A gap in a prediction"] --> B{"Is there a drawing here?"}
    B -->|Yes| C["Count an omission against the drawing"]
    B -->|No| D["Identity and anatomical status unknown"]
    C --> E["Inspect original pixels and route"]
    D --> E
    E -.-> F["Independent reader labels needed<br/>Identity, visibility and interruption"]
    E -.-> G["Independent edge annotations and<br/>section protocol needed for thickness"]
    classDef future fill:#f4f4f4,stroke:#787878,color:#343434
    class F,G future
```

- **Closing every gap could switch structures.** [Human lung serial sections](https://pubmed.ncbi.nlm.nih.gov/7103257/) described localized absence of basal lamina in 17 of 25 specimens. Epithelium could continue across the gap. A [continuity constraint on neuronal EM boundaries](https://arxiv.org/abs/2002.01036) addresses a different anatomy. Preserve the original image and avoid automatic bridges.
- **Connectedness can be misleading.** A [CT study](https://pubmed.ncbi.nlm.nih.gov/43083645/) found disagreement in component count in 51 of 81 predictions with Dice and clDice both above 0.85 against algorithmic references. In [tracer histology](https://arxiv.org/abs/2609.04454), combining two models raised sensitivity from 0.818 to 0.933 and false discovery rate from 0.296 to 0.509. Evaluate precision alongside recovery when combining candidates.
- **Brush width cannot establish anatomical thickness.** In [31 renal biopsies](https://pubmed.ncbi.nlm.nih.gov/8672019/), two sampling protocols yielded means of 202 and 282 nm on the same sections. [Section angle](https://pubmed.ncbi.nlm.nih.gov/35012461/) also affected renal measurements. These studies motivate the repeat and direction controls. Neither provides a target width for lung tissue.
- **Location weighting remains a hypothesis.** [Segment-level supervision](https://pubmed.ncbi.nlm.nih.gov/29993396/) and [inverse lesion weighting](https://arxiv.org/abs/2007.10033) motivate redistributing emphasis. A [matched architecture comparison](https://pubmed.ncbi.nlm.nih.gov/38544244/) found better foreground recovery alongside similar average performance. [Other component losses](https://arxiv.org/abs/2511.17146) traded recall against precision differently across datasets. None measures this weighting rule with a fixed logistic head on lung TEM.

## Evidence trail

| Branch | Primary records | Interpretation and next decision |
|---|---|---|
| Objective and assessment | [Objective](../../NOMAD_Phase_3.md) · [Measurement](../../NOMAD_Phase_4.md) · [Policy](../../NOMAD_Phase_5.md) | [Fixed benchmark](../threads/native.md) · [Encoder](../threads/encoder.md) |
| M · Placement | [Smoothing](../../../artifacts/reports/inner01/smoothing-evidence.json) · [Review stages](../../../artifacts/reports/inner01/smoothing-reviews.json) | [All twenty comparisons](../threads/smoothing.md) |
| T · Tracing | [Proposals and matches](../../../artifacts/reports/inner01/tangents-evidence.json) | [Short-chain investigation](../threads/tracing.md) |
| V · Ranking | [Review lists](../../../artifacts/reports/inner01/review-evidence.json) · [Stage attribution](../../../artifacts/reports/inner01/retrieval-evidence.json) | [Retrieval thread](../threads/retrieval.md) · [Evaluator](../../../src/nomad_harness/retrieval.py) |
| Repeats and orientation | [Registered views](../../../artifacts/reports/transfer01/repeats-evidence.json) · [Translations](../../reference/nomad_inputs.json) | [Paired results](../threads/repeats.md) · [Direction proposal](../literature/agenda.md#profile-direction) |
| Overlap and length | [First draw](../../../artifacts/reports/inner01/grid-interventions.json) · [Second draw](../../../artifacts/reports/inner01/grid-repeat.json) · [Audit](../literature/morphology/rounds/missed-course/measure.py) | [Overlap thread](../threads/overlap.md) · [Length comparison](../literature/morphology/rounds/missed-course/README.md) |
| Weighting and controls | [Registration](../experiments/course-weighting/registration.json) · [Weights](../../../src/nomad_harness/course_weights.py) · [Operator](../../../src/nomad_harness/course_trial.py) | [Training protocol](../experiments/course-weighting/protocol.md) · [Decision rules](#course-weighting) |
| Anatomy and transfer | [First screening](../literature/morphology/screening.json) · [Second screening](../literature/morphology/rounds/missed-course/screening.json) | [Initial review](../literature/morphology/README.md) · [Follow-up source notes](../literature/morphology/rounds/missed-course/findings.json) |

The two Valency reviews returned **136 hits from 12 searches**. The first screened 83 IDs and retained 16 abstracts. The second screened 37 IDs, including two seen earlier, and retained 14 new abstracts. Together they cover **118 distinct source IDs and 30 retained abstracts**. The [original queries](../literature/morphology/queries.json) and [follow-up queries](../literature/morphology/rounds/missed-course/queries.json) preserve the scope of both searches. These reviews inform the controls and interpretation. Only the matched local comparison can establish the effect on this dataset.
