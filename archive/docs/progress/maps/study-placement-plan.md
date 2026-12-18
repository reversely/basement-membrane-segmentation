# What changed when the search map was smoothed?

[Phase 5 §§4–7](../../NOMAD_Phase_5.md) · [Measurement procedure](../../../src/nomad_harness/smoothing.py) · [Decision rules](../../../src/nomad_harness/placement_triggers.py) · [Private planner](../../../src/nomad_harness/study_placement_plan.py) · [Replay tests](../../../tests/test_study_placement_plan.py)

The benchmark asks whether smoothing improves the mask, which marked
sites it reaches, and where it places a contrast measurement. The
placement investigation (M) asks a narrower question. When smoothing
improves reach and increases profile error in the same region, can the
original map choose better positions inside the smoothed search area?

## T01-excluded replay

The [recorded smoothing results](../../../artifacts/reports/inner01/smoothing-evidence.json)
and [review measurements](../../../artifacts/reports/inner01/smoothing-reviews.json)
compare each support with its own unchanged parent. Each entry below is
a percentage-point change, averaging equally over the four development
regions after averaging fields within each region.

| Arm | Dice | Precision | Recall | Recovery R | Faint reach F | Route preference P | Q5 | Q10 | Q20 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| W@50 | +0.16 | +0.54 | −4.40 | −2.27 | −5.91 | −7.40 | +6.25 | +12.50 | 0.00 |
| W@100 | −0.45 | −0.06 | −3.76 | −2.97 | −8.39 | −8.21 | +6.25 | +6.25 | −6.25 |
| W+E@50 | −2.62 | −2.75 | −2.27 | −4.56 | −14.04 | −2.99 | +6.25 | +20.68 | 0.00 |
| W+E@100 | −7.79 | −9.22 | −3.29 | −11.46 | −18.57 | −5.24 | −6.25 | 0.00 | −12.95 |

The small Dice gain at W@50 came with less marked tissue recovered
and lower route preference. W+E@50 retrieved more faint intervals in
the first ten review slots even as it reached fewer faint reference
sites. These measures have different denominators. Q10 counts retrieved
one-micrometre intervals and F counts individual low-contrast sites.

**No arm qualified for M.** Across these four comparisons no region
gained R or F. W+E@50 increased the shared-site contrast error by 0.054
and reduced median displacement by 1.38 nm. W+E@100 increased error by
2.398 and displacement by 9.09 nm. Error is measured in the original
image's contrast units. Both W supports had zero shared sites on T28 and
T44, so their four-region paired error and displacement are unavailable.

| Arm | T26 | T28 | T38 | T39 | T44 | T46 |
|---|---:|---:|---:|---:|---:|---:|
| W@50 | 131 | 0 | 49 | 138 | 0 | 196 |
| W@100 | 96 | 0 | 49 | 95 | 0 | 166 |
| W+E@50 | 374 | 542 | 296 | 412 | 325 | 227 |
| W+E@100 | 315 | 433 | 229 | 357 | 225 | 154 |

Each cell counts identical reference sites admitted by both the parent
and smoothed search. Measured changes in error and displacement subtract
the two medians over this intersection. The evaluator also retains the
gained, lost and jointly missed site IDs, signed selection and placement
bias, and the effect of moving the transverse measurement by one pixel.

## Control and decision flow

```mermaid
flowchart TD
    A["Released private benchmark and four folds"] --> B["One mandatory comparison"]
    B --> C["Reuse each W head for 50 and 100 nm"]
    B --> D["Reuse each W+E head for 50 and 100 nm"]
    C --> E["16 support-specific training calibrations, zero new fits"]
    D --> E
    E --> F["Verify all maps, thresholds, original head receipts and coordinates"]
    F --> G["Compare each support with its own parent on every marked field"]
    G --> H["Mask and local evidence, including paired profile errors and biases"]
    G --> I["Image-only proposal pools, then paired Q5, Q10 and Q20"]
    H --> J{"Gain in R or F and larger shared-site Err in the same region?"}
    J -->|Missing Err| K["Preserve the missing denominator"]
    J -->|No| L["Keep the measured outcome"]
    J -->|Yes| M["M · hold smoothed search fixed and place from raw logits"]
    M --> N{"Same mask, reach, route preference and admitted sites?"}
    N -->|No| X["Invalidate the comparison"]
    N -->|Yes| O["Compare placement with smoothed and unchanged controls"]
    I --> P["Retain the earliest lost review stage and target identity"]
    P -->|Missing search response| Q["Return to search evidence"]
    P -->|Selected, no proposal| R["T · tracing investigation"]
    P -->|Suppression, budget, assignment| S["V · ranking investigation"]
    H --> T["Whole-field selection with local effects attached"]
    I --> T
```

One eligible region can open M because it consumes existing predictions.
M leaves the segmentation ranking unchanged. A Q10 loss can open a
review investigation independently. The controller keeps a missed faint
target paired with a retrieved strong interval as separate evidence,
including when smoothing produced no retrieval loss.

## Supervisor interface

1. Call `proposals(search, diagnostics, native=native, probes=limits)`
   with the sealed diagnostic and the exact compact native products.
   Pass the returned `briefs` to `study_policy.schedule`. The
   `smoothing` stage includes the four registered arms and their W and
   W+E parents. Timing reservations authorize only the specified timing
   operation. For a complete reservation, `jobs(plan)` returns 16
   calibration and inference specifications. Each names an existing
   inner fit. The head, original balanced coordinates and feature
   sources must match. The numeric role calibrates each smoothed map
   using the training fields only.
2. After the matched products seal, call
   `observation(config, storage, plan, fold, field, native_products=..., products=..., reviews=...)`.
   The first two mappings contain only the current fold, with the four
   original or four smoothed products by method respectively. The
   optional original reviews are keyed by fold, field and method. When
   present they must reproduce the verified raw observation receipts.
   Otherwise the evaluator measures the original worklists directly.
   The field worker verifies the actual blurred logits against the
   original prediction at the field's calibrated pitch.
3. Call `assess(plan, observations, native_products=..., products=...)`
   with all four folds and `observations[fold][field]`. Keep this sealed
   result private. The `reviews[fold][field][arm]` records include the
   full proposal pools, matched interval IDs and all review budgets.
   `receipts[arm][fold]` identifies the committed numerical product.
4. Rebuild proposals using `smoothing=result`. Each eligible support
   receives a distinct `placement` plan with `placement_only=True`.
   Its `search_map` is the selected smoothed arm and its
   `placement_map` is the registered raw control. Lease one
   `placement_observation(config, storage, plan, fold, field, smoothing=result, native_products=..., products=...)`
   per marked field. The placement maximum can move only among
   positions admitted by the smoothed score within the original
   transverse window. No new calibration or head is issued.
5. Reduce those returns with
   `placement_effect(plan, observations, smoothing=result)`. The
   comparison under the numeric scale isolates placement. The
   `raw` comparison includes the change of search map. Return each
   completed result in `placements[plan['id']]` to replay it and
   suppress duplicate work.

## Reading an exact arm

Use the published method label as the key, including both parent and
support. For example, `measurements['W+E@50']` has the following views.

| Key | Evidence |
|---|---|
| `mean`, `regions[g]`, `fields[g][f]` | Absolute Dice, precision, recall, R, F, P, profile error, displacement and all three review budgets |
| `mask`, `mask_vs_W` | Equal-region mask effects against the unchanged parent and against W |
| `delta`, `signs`, `shared_sites[f]` | Paired effects and the number and fraction of sites common to both maps |
| `decisions[arm].regions[g]` on the release | Regional and field effects, missing observations, review-stage counts and target-level evidence |
| `decisions[arm].fields[g][f]` on the release | Search and mask hashes, profile identities, bias components, paired errors and review arms |
| `review_actions[arm]` on the release | Authorized tracing, ranking and return-to-search regions, including strong-versus-faint evidence |

## Verification boundary

Run `.\interplane.cmd submit test -q --tb=short tests/test_study_placement_plan.py`
in the attached workspace. The replay uses original T01-excluded score
archives and support-specific training thresholds, builds new review
pools with strong IDs, and compares the field measurements, paired
statistics and review decisions with the recorded observations. It
also checks the scheduler and incomplete-release barriers. The archive
predates the prospective product format. A full isolated-role release
and a positive M run require qualifying signed products.
