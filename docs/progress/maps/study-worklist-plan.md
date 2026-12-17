# Does a missing review interval need tracing or a different ranking?

[Phase 5 §§4–7](../../NOMAD_Phase_5.md) · [Review evaluator](study-review.md) · [Attribution rules](review-triggers.md) · [Private assessment](study-assessment.md) · [Planner](../../../src/nomad_harness/study_worklist_plan.py) · [Replay checks](../../../tests/test_study_worklist_plan.py)

The review budget is ten positions in a field. Q10 is the fraction of the faintest quarter of eligible reference intervals found in those ten positions. A review change must preserve the original score, calibrated segmentation and placement map. **T** tests whether a missing predicted tangent prevented proposal generation. **V** tests whether repeatedly choosing the same predicted chain wasted scarce review positions. Neither earns a better place in the segmentation ranking.

```mermaid
flowchart TD
    A["One complete four-fold assessment"] --> B["Verify maps, mask identities, review receipts, target IDs and worklist pools"]
    A --> A1["Optional paired W and W+E smoothing assessments at 50 nm and 100 nm"]
    A1 --> A2["Check the exact smoothed score, cutoff, parent fit and original strong intervals"]
    A2 --> B
    B --> C{"Faint reach improved but Q10 did not?"}
    B --> B1{"Smoothing improved recovery or faint reach but reduced Q10?"}
    B1 -->|Yes| D
    C -->|Yes| D["First stage with more lost than gained intervals at ten slots"]
    B --> E{"A strong stretch was retrieved while a faint one was missed?"}
    E -->|Yes| F["Inspect the actual stage of that missed target"]
    D --> G{"How far did the target get?"}
    F --> G
    G -->|No selected pixel nearby| H["Return evidence to the search investigation"]
    G -->|Selected, no proposal| I["T · Recheck native tangent failures with the image tensor"]
    G -->|Suppression, budget or assignment| J["V · Rank the same pool with a first pass over distinct predicted chains"]
    I --> K["Verify every original proposal and unchanged segmentation"]
    J --> L["Verify all positions, suppression, ordering and assignments"]
    K --> M["Compare Q5, Q10 and Q20 across all fields and four regions"]
    L --> M
    M --> N{"Did T improve mean Q10?"}
    N -->|No| O["Close the tracing branch and preserve budget sensitivities"]
    N -->|Yes| P{"Does V still have eligible evidence on the new pool?"}
    P -->|No| Q["Retain the tracing result"]
    P -->|Yes| R["T+V · Verify diverse rankings on original and traced pools"]
    R --> S["Compare the ranking change on T with the ranking change on the original"]
    S --> U["Retain the interaction field by field before region averaging"]
    M --> V["Record distinct chains, intervals gained, lost and kept, and ranking eligibility false"]
```

## What opens a comparison

The planner takes the [trusted segmentation diagnosis](study-evidence.md) and the full sealed reviews of L, W, E and W+E. It compares W with L, E with W, and W+E with each branch. An eligible strong hit and a missed faint target in the same field also qualify within an individual arm. L has no narrower benchmark. Its `within_arm` record contains the observed hits and misses without a comparative effect. The planner groups repeated evidence by method and intervention. Each retained trace identifies the affected field, region, target, stage, reason and whether selection and generation succeeded.

When the private [smoothing evaluator](../../../src/nomad_harness/study_placement_plan.py) has finished, each map at 50 nm and 100 nm is compared only with its own unsmoothed parent. Every field must agree with the registered review decision, including the full set of upper-quarter reference intervals. This keeps losses caused by smoothing distinguishable from an existing strong hit paired with a missed faint interval. The original segmentation and thresholds remain frozen for each review comparison.

| Evidence at the missed interval | Owner | What stays fixed |
|---|---|---|
| No selected pixel within 100 nm of the middle section | Search | The review planner records the exclusion and grants no tracing or ranking change for this target |
| Selected pixels exist, but no valid proposal was generated | T | The native logits, 2% search cutoff, 100 nm sample positions, profile bounds and contrast ranking |
| A proposal was generated and then lost in suppression, beyond the prefix or in a competing assignment | V | Every proposal, its predicted chain, the 500 nm suppression rule, review budgets and one-to-one matching |

T only considers original positions rejected for insufficient nearby native tangent samples. It uses the clean-image structure tensor and rejects an eigenvalue tie. The evaluator checks that every original proposal is preserved and records the additional positions. V takes the lowest-contrast proposal from each predicted chain first, then visits the remaining positions in their original order. The evaluator verifies the chain-diverse list before opening the drawing and independently checks its assignments.

## How the supervisor closes the loop

1. Call `proposals(search, diagnostics, *, native, reviews, probes=None, completed=None, smoothing=None)` with one [assessment](study-assessment.md). Keep the original four reviews in `reviews`. Pass the complete sealed smoothing result separately as `smoothing` when available. Use the returned `briefs` in the [scheduler](study-policy.md). The sealed response retains `decisions`, exact target proofs on each plan, `excluded` reasons and the results already applied. A single localized review loss can authorize a frozen comparison, which keeps every validation fold.
2. Resolve `plans[brief_id]`. The `map_method` identifies the original scored product. The `arm` names the new review list. The `parent`, `controls`, `singles` and `prior` records identify matched comparisons. Each new worklist is one map operation per fold with a timing unit per marked field. The supervisor reserves the complete comparison. No review operation fits a head.
3. For each marked field pass the plan, fold and field to `field_request` with `products=products[fold]`, `reviews=reviews[fold][field]` and the completed results. For a smoothed map, extend those two dictionaries with the matching fold's smoothing products and the field's smoothing reviews, keyed by `W@50`, `W@100`, `W+E@50` and `W+E@100`. The request retains just the required scored product and review controls. Pass it to `observe(config, storage, request)`. The trusted evaluator verifies the product and score archive, loads the frozen map and clean image, and delays the reference accessor until the proposal list is sealed. The proposal and ranking operators receive no drawing.
4. Collect `rows[fold][field]` and call `assessment(plan, rows, completed=completed)`. Store the sealed result as `completed[plan['id']]`. The next call to `proposals` reconstructs the effects from the field receipts and removes completed work. A changed result, missing control or incomplete partition cannot advance the investigation.

The **T+V** comparison is eligible only when T improves mean Q10 and a new diagnosis of the traced pool still authorizes V. It keeps both single changes. The original review already contains a sealed diverse ranking. The paired operation verifies that ranking again on the original pool and compares it with the ranking on the recovered pool. For each field and budget the interaction is

```text
(Q on T+V − Q on T) − (Q on V − Q on the original)
```

The result carries per-arm field summaries, including hits, target count, proposals returned, empty and unmatched slots, covered reference length and distinct predicted chains. `effect` retains paired changes, signed regional support, the verdict and the matched interaction when present. `changes` reports gained, lost and kept counts and the signed net at each budget. The individual target IDs stay in the effect records. Compute the mean of field changes within each region and then average regions equally. Raw hit totals answer a separate question. An empty target stratum leaves the rate unavailable.

## Evidence with T24 excluded

The [original tracing experiment](../../../artifacts/reports/inner01/tangents-evidence.json) identified a missed faint interval at tracing on T44 after E had retrieved a strong stretch. Two other faint targets had already failed during search. Tensor recovery added 255 proposals across the eight development fields. The [archived rankings](../../../artifacts/reports/inner01/review-evidence.json) show why changing a list and improving ten-slot retrieval must be tracked separately.

| Change on E | Q5 change | Q10 change | Q20 change | Ten-slot interpretation |
|---|---:|---:|---:|---|
| Recover tensor-supported tangents | 0.000 pp | 0.000 pp | +3.125 pp | Q10 tied, so T cannot authorize T+V |
| Put distinct predicted chains first | 0.000 pp | −4.167 pp | −1.042 pp | One faint interval lost, none gained and nine retained |

At ten slots the contrast and diverse lists found 10 and 9 of the 51 faint intervals. Their respective means over the four validation regions were 38.869% and 34.702%. At twenty slots both found 15 intervals. The ranking gained one interval and lost another. Their different field denominators and region weights explain the negative mean change despite a net count of zero. These archived orderings describe sensitivity to ranking. A new V comparison still requires an eligible loss after proposal generation.

The [smoothing comparisons](../../../artifacts/reports/inner01/smoothing-evidence.json) and their [paired reviews](../../../artifacts/reports/inner01/smoothing-reviews.json) also show why the supervisor keeps the segmentation and review outcomes separate. These are changes against each map's own unsmoothed parent, with T24 excluded throughout.

| Map | Dice change | Faint-site reach change | Q10 change |
|---|---:|---:|---:|
| W at 50 nm | −0.263 pp | −3.266 pp | +6.250 pp |
| W at 100 nm | −0.960 pp | −4.071 pp | +6.250 pp |
| W+E at 50 nm | −0.853 pp | −5.976 pp | −17.589 pp |
| W+E at 100 nm | −5.485 pp | −16.822 pp | −15.129 pp |

Both W lists found a larger share of faint targets at ten slots despite lower Dice and lower faint-site reach. The supervisor uses unrounded regional evidence for each eligibility decision. These development measurements establish neither pathological identity nor a new five-region segmentation score.

All four [replay checks](../../../tests/test_study_worklist_plan.py) passed in the attached harness on 17 December 2026. Run `.\interplane.cmd submit test -q --tb=short tests/test_study_worklist_plan.py` with the original development objects and frozen encoder cache. The tests read the released maps, original acquisitions, marked fields and calibrated thresholds. They check action eligibility, tracing effects, ranking effects and agreement with all four smoothed review decisions. No model is fitted.

The T24 replay supplies no positive tracing result to exercise a T+V release. Verifying the complete worker request against newly committed products requires the prospective queue. No development receipt is substituted for such a product.
