# Image context, crop position and tile overlap

[Research map](../research-map.md) · [Dashboard](http://127.0.0.1:8765/research?area=context) · [Journal](../research-journal.md)

**Retain uniform overlap as a segmentation candidate. Reject the prediction that it improved route choice at seams.** The five-region comparison gained **2.55 Dice points**. In the four-region development comparison the old join weakened, a new one appeared and the model became less likely to favor the drawn route at seams. The individual center predictions recovered less marked tissue in every region, so the weighting branch closed.

[1. Models](#model-comparisons) · [2. Alignment](#alignment-and-capacity) · [3. Grid shifts](#grid-shifts) · [4. Overlap](#overlap-on-two-draws) · [5. Discontinuities](#where-the-jump-went) · [6. Next comparison](#before-averaging) · [Sources](#evidence-trail)

## How to read the evidence

| Scope | What the comparison can tell us |
|---|---|
| **Fixed benchmark** · [native02](../../../artifacts/reports/native02/results.json) | Each of five regions was held out in turn. Four methods used the same training pixels. These are previously released reference results. |
| **Development** · [inner01](../../../artifacts/reports/inner01/) | One region stayed sealed for each search. Of the other four, three trained the head and one evaluated it, rotating through all four. A second draw changes training pixels on the same images. |
| **Retrospective** · [overlap01](../../../artifacts/reports/overlap01/comparison.json) and [the join diagnostic](../experiments/moving-seam/README.md) | The first applies one fixed change across five previously studied regions. The second explains the first development draw using saved maps. Neither supplies a new decision to a sealed search. |

Whole-field Dice measures agreement with the supplied drawing. Fields have equal weight inside each region and regions have equal weight overall. **pp** means percentage points. **Relative** is the change divided by the parent mean, computed before rounding. No result here measures a challenge-wide ranking or independent replication on new tissue.

## Model comparisons

```mermaid
flowchart TD
    L["L · Intensity and local moments<br/>50 and 100 nm"] --> W["W · Add 250 and 500 nm<br/>Higher Dice, lower recall"]
    W --> WE["W+E · Joint linear head"]
    E["E · Frozen DINOv2<br/>ViT-S/14 features"] --> WE
    W --> D{"D · Repeated loss<br/>on bends?"}
    D -->|One region| STOP["No directional refit<br/>Recurrence criterion unmet"]
    WE --> C["Check whether gains depend<br/>on spatial alignment"]
    classDef keep fill:#e4f6ed,stroke:#267251,color:#123c2e
    classDef stop fill:#fcece6,stroke:#a34d30,color:#622d1b
    class W,E,WE keep
    class STOP stop
```

All four fixed methods used a regularized logistic head. Each cutoff came from the training regions. The model graph shows which features changed. Development eligibility came from the separate four-region comparisons.

| Five-region comparison | Mean Dice | Δ Dice | Relative | Δ Precision | Δ Recall | Regions gaining Dice |
|---|---:|---:|---:|---:|---:|---:|
| [W over L](../threads/native.md) | 9.10% → 16.36% | +7.26 pp | +79.78% | +5.73 pp | −44.58 pp | 5/5 |
| [E over W](../threads/encoder.md) | 16.36% → 40.41% | +24.05 pp | +146.98% | +28.09 pp | +10.65 pp | 5/5 |
| W+E over W | 16.36% → 41.04% | +24.68 pp | +150.83% | +29.44 pp | +11.60 pp | 5/5 |
| W+E over E | 40.41% → 41.04% | +0.63 pp | +1.56% | +1.36 pp | +0.95 pp | 3/5 |

**Wider support had a cost.** W removed many unmarked predictions but missed substantially more paint. With T01 sealed, the W versus L route loss in T32 persisted on high bends, low-overlap reflections and a shifted partition. [The geometry record](../../../artifacts/reports/inner01/mechanisms-evidence.json) showed only one qualifying region. Two distinct regions were required for training. Removing the 500 nm moments and the possible follow-up comparing aligned and transverse ellipses remain untested on this branch.

**The encoder supplied most of the gain.** Adding W to E cost 0.46 points in T28 and 1.75 in T32 on the fixed benchmark. In the separate development searches, E led with T01 sealed and W+E led elsewhere. All original leaders beat W on the second draw in all 20 regional comparisons. These confirmations preceded the overlap investigation.

## Alignment and capacity

Two different losses opened the same question in T40. **Recovery** counts covered skeleton positions at fixed selected area. **Faint reach** measures whether the score reaches the lowest-contrast quarter of reference sites. **Route preference** compares a drawn bend with its reflection. **Retrieval** counts faint targets found in ten review slots.

| T40 validation · W+E minus W | Recovery | Faint reach | Route preference | Retrieval | After shifting E only · recovery / faint reach vs W |
|---|---:|---:|---:|---:|---:|
| T01 sealed | +17.91 pp | +14.20 pp | +13.16 pp | **−12.50 pp** | −10.82 / −20.93 pp |
| T28 sealed | +21.16 pp | +17.95 pp | **−2.37 pp** | +37.50 pp | −15.64 / −27.42 pp |

```mermaid
flowchart TD
    T["T40 · Better coverage with a route<br/>or review loss in two searches"] --> A["Roll only E by 1,024 pixels<br/>on each axis. Keep W and the head fixed."]
    A --> Q{"Does the coverage gain<br/>over W survive?"}
    Q -->|No in both searches| G["G · Probe the encoder grid"]
    Q -.->|A surviving gain would open| N["N · Match channel count with<br/>a random native expansion"]
    N --> NO["Trigger absent<br/>Capacity remains unresolved"]
    classDef observed fill:#e4f6ed,stroke:#267251,color:#123c2e
    classDef inactive fill:#f4f4f4,stroke:#787878,color:#343434
    class G observed
    class N,NO inactive
```

The [alignment comparison](../../../artifacts/reports/inner01/grid-evidence.json) implicates spatial correspondence. Rolling features also produces unusual feature combinations. It cannot establish which learned feature helped. These are two searches observing **the same region**. They do not count as two independent regional triggers for a refit.

## Grid shifts

The [frozen probe](../threads/grid.md) moved the tile origin by 7 pixels and 14 pixels on both axes, then mapped scores to the same image coordinates. The first shift changes token phase. Both change visible context. These results keep the original threshold.

| Sealed region | Model | Half token · Δ Dice / relative | Whole token · Δ Dice / relative |
|---|---|---:|---:|
| T01 | E | −0.53 pp / −1.44% | −0.79 pp / −2.16% |
| T01 | W+E | −0.35 pp / −0.94% | −0.90 pp / −2.46% |
| T28 | E | −0.36 pp / −0.99% | −0.71 pp / −1.95% |
| T28 | W+E | −0.16 pp / −0.43% | −0.70 pp / −1.87% |

```mermaid
flowchart TD
    S["Same images and heads<br/>Two changes of origin"] --> I{"Interior route sign flips at 7 px<br/>and returns at 14 px?"}
    S --> B{"Seam preference falls<br/>under both shifts?"}
    I -->|Neither search| X["No shifted-map average"]
    B -->|T01 sealed| Y["No qualifying region<br/>Stop this grid branch"]
    B -->|T28 sealed| Z["T32 alone qualifies<br/>−5.56 pp and −1.39 pp"]
    Z --> O["Test 112 px stride on all<br/>four development regions"]
    classDef open fill:#e4f6ed,stroke:#267251,color:#123c2e
    classDef closed fill:#fcece6,stroke:#a34d30,color:#622d1b
    class Z,O open
    class X,Y closed
```

T32 supplied nine seam routes in T38 and twelve in T39. With T01 sealed, its losses were 4.17 points at seven pixels and zero at fourteen. The same fields gave a different answer under another training partition. [Phase 5 G](../../NOMAD_Phase_5.md) permits the frozen overlap probe from one region. That rule does not authorize a new trained model.

## Overlap on two draws

[The projection](../../../src/nomad_harness/grid_features.py) kept each W+E head, the native branch and the 448-pixel input with a 112-pixel halo. The spacing of 224-pixel cores fell from 224 to 112 pixels. Coincident scores were averaged and each threshold was recalibrated on training fields. A 112-pixel step spans eight whole tokens.

| Scope | Mean Dice | Δ Dice | Relative | Δ Precision | Δ Recall | Regions gaining Dice |
|---|---:|---:|---:|---:|---:|---:|
| [T28 sealed · draw 1](../../../artifacts/reports/inner01/grid-interventions.json) | 37.28% → 39.35% | +2.07 pp | +5.56% | +2.72 pp | +1.29 pp | 3/4 |
| [T28 sealed · draw 2](../../../artifacts/reports/inner01/grid-repeat.json) | 37.05% → 39.39% | +2.35 pp | +6.33% | +3.63 pp | +0.25 pp | 3/4 |
| [Five-region fixed exploration](../../../artifacts/reports/overlap01/comparison.json) | 41.04% → 43.59% | +2.55 pp | +6.20% | +4.58 pp | +0.57 pp | 4/5 |

| Δ Dice, pp | T01 | T24 | T28 | T32 | T40 |
|---|---:|---:|---:|---:|---:|
| Draw 1 | −2.00 | +2.10 | Sealed | +3.99 | +4.21 |
| Draw 2 | −1.62 | +2.42 | Sealed | +4.74 | +3.84 |
| Fixed exploration | +2.53 | −1.01 | +3.19 | +2.91 | +5.10 |

* **Sampling and cutoff.** On draw two, seven of eight fields improved. T17 lost 7.60 points. Keeping the parent cutoff still gained 2.30 mean points, weakening a cutoff-only explanation.
* **Fixed comparison.** Seven of nine fields improved. T46 gained 8.04 points. T17 lost 0.33. T26, the only marked field of T24, gained 4.15 precision points while losing 6.34 recall points. Its mask recovered 6,056 marked pixels and lost 14,732. The different training sets matter.
* **Review.** On draw one, recovery gained 4.01 points and faint reach gained 2.66. Route preference fell 1.18 and ten-slot retrieval fell 3.125. T44 gained one target out of four. T46 lost one of two to suppression. The opposing counts did not cancel under equal field weights. [Trace the review losses](../threads/retrieval.md).

## Where the jump went

**The original mechanism failed.** On draw one, Dice rose 2.04 points in seam bands and 2.05 in the interior. Seam route preference fell 1.57 points while interior preference rose 0.18. No region gained seam preference. T01 lost 4.88 points and T32 lost 1.39. T24 and T40 tied.

The [first Valency review](../literature/context/README.md) separated an abrupt score change from choosing the right line. A [registered retrospective diagnostic](../experiments/moving-seam/protocol.md) compared absolute one-pixel jumps at the old and added joins against the other fourteen token-aligned phases. It read saved maps and clean images without opening drawings. Line jumps and route bands have different denominators.

![Score jumps on both grids and clean-image jumps at each phase](../experiments/moving-seam/phases.svg)

| Join diagnostic · logits | Original | Overlap | Change |
|---|---:|---:|---:|
| Reference phases · mean jump | 0.205 | 0.177 | −0.028 |
| Old join · excess over reference | 2.981 | 1.289 | −1.692 |
| Half stride · excess over reference | −0.007 | 1.299 | +1.306 |
| Sum of both excesses | 2.974 | 2.588 | −0.386 |

```mermaid
flowchart TD
    J{"Old join weaker?"} -.->|No| A["Persistent original discontinuity"]
    J -->|Yes| H{"Added join stronger?"}
    H -.->|No| B["Consistent with repair"]
    H -->|Yes| K{"Did total excess fall?"}
    K -.->|No| C["Redistribution without reduction"]
    K -->|Yes in all eight fields| D["Partial redistribution<br/>Combined excess down 12.98%"]
    D --> E["The ordinary phases also softened<br/>Individual reliability is unknown"]
    classDef measured fill:#e4f6ed,stroke:#267251,color:#123c2e
    classDef other fill:#f4f4f4,stroke:#787878,color:#343434
    class D,E measured
    class A,B,C other
```

The [field report](../experiments/moving-seam/README.md) shows combined reductions ranging from 4.92% in T17 to 18.67% in T39. The clean image showed tiny excesses of 0.017 and 0.032 against a mean jump of 7.601 grayscale levels. Keep those units separate from model logits.

**A competing explanation emerged after registration.** The [follow-up calculation](../research-journal.md#2026-12-16--2332-et--check-which-prediction-is-right-before-changing-the-blend) found that the fourteen ordinary phases softened by **13.78%**, close to the **12.98%** decrease in combined seam excess. Uniform averaging may reduce variation generally. The two percentages use different denominators and neither measures a change in Dice.

## Before averaging

**The [matched contributor comparison](../threads/contributors.md) closed the weighting branch.** The [second Valency review](../literature/context/rounds/edge-reliability/README.md) motivated comparing individual predictions on identical pixels. Every region showed the same trade-off on contained inputs and on all inputs. The center predicted fewer pixels both inside and outside the drawing. [Raw paired counts](../experiments/unblended-core-errors/results.json) preserve both directions of disagreement.

| Matched input pairs | Difference in marked coverage | Unmarked predictions avoided | Regional evidence |
|---|---:|---:|---|
| All pairs | −2.113 pp | +0.268 pp | Trade-off in all four regions |
| Fully contained | −2.334 pp | +0.304 pp | Trade-off in all four regions |
| With reflection | −2.274 pp | +0.175 pp | Center helped both classes in T01 and T40, with trade-offs in T24 and T32 |

```mermaid
flowchart TD
    P["Pair two unblended contributors<br/>Same pixel, head and cutoff"] --> T["Record paint recovered and<br/>unmarked predictions avoided"]
    T --> F{"Does the center help without<br/>a loss on the other class?"}
    F -->|No in all four regions| A["Record the trade-off<br/>Withhold central weighting"]
    F -.->|Yes| S{"Recurs in contained and all pairs<br/>with consistent directions?"}
    S -.->|No| B["Inspect field-edge reflection<br/>and direction dependence"]
    S -.->|Yes| C["Separate exploratory comparison<br/>Uniform vs central vs reversed weights"]
    C -.-> D["Compare Dice and route costs<br/>against both controls"]
    classDef planned fill:#e8efff,stroke:#425b9d,color:#243765
    classDef measured fill:#e4f6ed,stroke:#267251,color:#123c2e
    class P,T,A measured
    class C,D planned
```

**Pairing.** Use eight first-draw fields with T28 excluded. Move one core origin by 112 pixels on one axis, holding the other origin fixed. Keep the native score and the original W+E threshold identical. Determine which core center lies closer using full core dimensions. Leave singly covered positions unpaired. Separate fully contained inputs from those using reflection. Seal projected scores before the evaluator compares them with the drawing.

**Decision.** Count both directions of disagreement in paint and outside it. An advantage requires improvement on at least one class with no loss on the other. In both the full and contained comparisons, the center must win on average and in at least two regions, with only wins or ties elsewhere. Check each axis and which origin was closer. A directional reversal, class trade-off or unavailable comparison blocks progression. [Contributor proposal](../literature/agenda.md#unblended-core-errors) · [Control logic](../../../src/nomad_harness/core_views.py).

**What still competes.** Central predictions may have better context. Equal averaging may reduce variation regardless of which contributor is correct. Changing the crop also changes the token's position inside the encoder. If the test supports centrality, compare central Hann weighting with uniform averaging and the same weights swapped between contributors. The reversal preserves the set of weights and changes who receives them. Even a win would leave positional encoding and tissue context partly entangled.

## Evidence trail

| Question | Primary local record | Interpretation |
|---|---|---|
| What counts as improvement? | [Objective](../../NOMAD_Phase_3.md) · [Measurements](../../NOMAD_Phase_4.md) · [Policy](../../NOMAD_Phase_5.md) | [Native](../threads/native.md) · [Encoder](../threads/encoder.md) |
| Which probes were eligible? | [Alignment and shifts](../../../artifacts/reports/inner01/grid-evidence.json) · [Geometry](../../../artifacts/reports/inner01/mechanisms-evidence.json) | [Grid thread](../threads/grid.md) · [Sampling alternative](../threads/sampling.md) |
| Did both draws improve? | [First draw](../../../artifacts/reports/inner01/grid-interventions.json) · [Second draw](../../../artifacts/reports/inner01/grid-repeat.json) | [Overlap thread](../threads/overlap.md) · [Review losses](../threads/retrieval.md) |
| Did the join move? | [Registration](../experiments/moving-seam/registration.json) · [Full measurements](../experiments/moving-seam/results.json) | [Join thread](../threads/moving-seam.md) · [All fields](../experiments/moving-seam/README.md) |
| Why investigate individual views? | [First screening](../literature/context/screening.json) · [Second screening](../literature/context/rounds/edge-reliability/screening.json) | [First review](../literature/context/README.md) · [Follow-up](../literature/context/rounds/edge-reliability/README.md) |

The two reviews screened 69 distinct Valency record IDs across nine queries and retained 14 abstracts. They supplied controls and competing explanations. Neither review supplies an efficacy estimate for a new lung model.
