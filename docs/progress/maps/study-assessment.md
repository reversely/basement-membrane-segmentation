# Which four predictions belong in one private decision?

[Phase 5 §§3–5](../../NOMAD_Phase_5.md) · [Isolated roles](study-roles.md) · [Assessment code](../../../src/nomad_harness/study_assessment.py) · [Replay checks](../../../tests/test_study_assessment.py) · [Segmentation evidence](study-evidence.md) · [Review evidence](study-review.md)

The supervisor needs four scores from the **same development split** to explain why a wider native context or a frozen encoder changed the result. A reported Dice value alone cannot identify which raw map, threshold, drawing or review list was measured. The field assessment ties these together before the controller receives the private comparison.

```mermaid
flowchart TD
    A["One search and one inner fold"] --> B["Completed split products for L, W, E, W+E"]
    B --> C{"Same original build, training draw, runtime and native procedure?"}
    C -->|No| X["Reject assessment"]
    C -->|Yes| D["Verify fit and prediction receipts and archive hashes"]
    D --> E{"Marked field in this validation fold?"}
    E -->|No| X
    E -->|Yes| F["Load its native score and mask from each prediction"]
    F --> G{"Exact score archive bytes and submitted mask at the fitted cutoff?"}
    G -->|No| X
    G -->|Yes| H["Load the W+E displacement control"]
    H --> I["Evaluator opens the clean plane and reference drawing"]
    I --> J["Segmentation, placement, routes, area checks and controls"]
    J --> K{"Whole-field counts and mask identities match all split products?"}
    K -->|No| X
    K -->|Yes| L["Generate four proposal pools using clean image and scores"]
    L --> M["Seal each pool, then match against the private targets"]
    M --> N["Seal field evidence, full reviews and four product receipts"]
    N --> O{"Every marked field and all four validation folds present?"}
    O -->|No| P["No private diagnosis"]
    O -->|Yes| Q{"Unchanged field, review and product identities?"}
    Q -->|No| X
    Q -->|Yes| R["Compact 16 split records and reduce one private search"]
    R --> S["Native and encoder eligibility plus review evidence"]
    S --> T["Controller applies the separate scheduling policy"]
```

## What the supervisor passes

`observation(config, storage, search, fold, field, products)` takes complete [split evaluation products](../../../src/nomad_harness/study_products.py) indexed by `L`, `W`, `E` and `W+E`. Each product seals the split record, its fitted receipt, the individual prediction receipts and the score archive identity. The bridge requires an original inner fit with the registered native procedure and seed. It verifies the same training coordinates in all four methods and the same token cache in both encoded methods.

Only the requested marked field is opened for assessment. The original split evaluator already accounts for repeat views. The bridge checks the fit and score archives, reopens each isolated score and mask, compares the logits byte for byte with the field in the archive and checks the worker's thresholded mask. The W+E prediction also identifies the stored map with only the encoder contribution displaced. A whole-output roll is a separate diagnostic control.

The trusted evaluator then reads the image and drawing. The proposal operator sees only the clean image, scores and physical pitch. The review evaluator seals the proposal pool before calling its reference accessor. No candidate code, fit operation, coding agent or new study is invoked during assessment.

| Field receipt member | Retained evidence |
|---|---|
| `search`, `fold`, `field` | The excluded group, validation region and marked field |
| `products[method]` | Digest of the exact split product, including its fit and prediction receipts |
| `evidence` | The sealed [field measurements](study-evidence.md), controls and compressed site details |
| `reviews[method]` | Full [review result](study-review.md), including pool, worklists, retrieval trace, source identities and sealed observation |
| `receipt` | Digest of the complete field assessment |

`diagnose(search, rows, products)` expects `rows[fold][field]` and `products[fold][method]`. It checks that every marked field in every development region has exactly its original four products. It validates the review source and uses each review's sealed `observation` for the trigger computations. A missing fold, a changed source or a product from another search prevents the join.

The returned receipt has `search`, `diagnostics`, `reviews`, `native` and `receipt`. The [private diagnostics](study-evidence.md) contain native and encoder decisions. Full reviews remain addressable by fold, field and method for later review comparisons. Each `native[inner/{search}/{fold}/{method}/0]` is exactly the [compact split record](../../../src/nomad_harness/study_products.py), including the digest of the original record and excluding the coordinate array. Keep these private records inside the controller. The [scheduling policy](study-policy.md) decides which work may be authorized.

## Reading the T28 field with T01 excluded

The archived [segmentation measurements](../../../artifacts/reports/inner01/mechanisms-evidence.json) and [review results](../../../artifacts/reports/inner01/review-evidence.json) describe 168,338 painted pixels, 327 faint reference sites and seven faint review intervals. Recovery and faint reach use 2% selected area. Q10 counts how many of those seven intervals appeared in ten review slots.

| Method | Dice | Precision | Recall | Recovery | Faint reach | Q10 hits |
|---|---:|---:|---:|---:|---:|---:|
| L | 13.18% | 7.22% | 74.79% | 0.00% | 0.00% | 0 of 7 |
| W | 16.93% | 10.87% | 38.25% | 0.00% | 0.00% | 0 of 7 |
| E | 43.83% | 51.07% | 38.38% | 38.38% | 55.35% | 3 of 7 |
| W+E | 44.84% | 54.34% | 38.16% | 41.49% | 57.49% | 2 of 7 |

On this field, adding native context to E gained 1.01 percentage points of Dice and reached more faint sites. The ten-slot review found one fewer faint interval. The measurements concern different denominators and both belong in the research history. A single field cannot establish a recurring effect or a five-region result.

## Verification on 17 December 2026

Both checks passed in 467.81 seconds in the attached workspace. The test ran the four actual isolated fits and field predictions in its own storage directory. All four training cutoffs, native score arrays, six whole-field measurements, proposal-pool digests and contrast-ranked review summaries matched their archived counterparts. The evaluator also reproduced the nine controls and the original faint-site loss counts.

The checks rejected the excluded region, a training field, an exchanged method, an altered prediction receipt, a mismatched assessment product and an incomplete search. The [separate six-field evidence replay](study-evidence.md) exercises the downstream decision functions. A complete prospective assessment with all 16 newly sealed split products remains to be exercised by the supervisor.
