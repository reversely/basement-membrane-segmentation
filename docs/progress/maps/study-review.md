# From a new segmentation score to a review decision

[Phase 5 §§4.2 and 5](../../NOMAD_Phase_5.md) · [Review decisions](review-triggers.md) · [Placement](placement-triggers.md) · [Evaluator](../../../src/nomad_harness/study_review.py) · [Replay checks](../../../tests/test_study_review.py)

A score map can cover a faint stretch and still leave it out of the
first ten review positions. The evaluator identifies where each target
was lost. The controller can then distinguish tracing (T), ranking (V)
and a missing search response. All three retain the original mask score.

## What happened in the T24-excluded search

On T44 the encoder-only E model retrieved a high-contrast interval
within ten slots. Of four faint reference intervals, it retrieved one,
missed one during tracing and missed two during search. The tracing miss
was `route:0:1000:0:0`. The other two had no nearby selected pixel.
Recovering a tangent can address the first of those misses. A different
ranking cannot retrieve a target absent from the proposal pool.

The [tracing records](../../../artifacts/reports/inner01/tangents-evidence.json)
show 255 additional proposals across the eight development fields.
Thirty were on T44. That field still returned one of four faint targets
in ten slots, then two of four in twenty slots. The extra coverage
arrived beyond the primary review budget.

| Change on an unchanged score map | Q5 | Q10 | Q20 |
|---|---:|---:|---:|
| E with recovered tangents minus E | 0.000 | 0.000 | +3.125 |
| E with chain-diverse ranking minus standard E | 0.000 | −4.167 | −1.042 |
| W with chain-diverse ranking minus standard W | 0.000 | 0.000 | 0.000 |
| Difference in the ranking effect between E and W | 0.000 | −4.167 | −1.042 |

Changes are percentage points. Each field gets equal weight within its
region and each of the four regions gets equal weight. The T01 region
accounted for the Q10 drop on E. The ranking comparison reuses the
[recorded orderings](../../../artifacts/reports/inner01/review-evidence.json)
as a paired control. It does not by itself authorize an intervention.
Neither change improved ten-slot retrieval. These observations concern
review of low-contrast marked intervals. They provide no diagnosis of
anatomical interruption or disease.

## Evidence flow

```mermaid
flowchart TD
    I["One verified native image, pitch, search logits and optional placement logits"] --> S["Select pixels strictly above the 2% area cutoff"]
    S --> P["Trace chains and sample every 100 nm"]
    P --> T{"Recover eligible missing tangents?"}
    T -->|T| A["Keep original positions and add eligible tensor tangents"]
    T -->|Standard| B["Use supported native tangents"]
    A --> C["Place within admitted samples and measure the original image"]
    B --> C
    C --> D["Order by contrast, score and chain diversity"]
    D --> E["Suppress within 500 nm and seal pools and top twenty lists"]
    E --> F["Open the private drawing and independently derive interval quarters"]
    F --> G["Assign each ranked proposal to its nearest unmatched interval within 100 nm"]
    G --> H["Verify every target, competing assignment and prefix at 5, 10 and 20"]
    H --> J["Pair complete arms over all four development regions"]
    J --> K{"Where did an eligible loss first occur?"}
    K -->|No response| L["Return to search and its own loss checks"]
    K -->|Selected but no proposal| M["T · Check tracing"]
    K -->|Suppression, budget or assignment| N["V · Hold pool fixed and compare rankings"]
    K -->|No net loss| O["Keep all counts and separate strong-hit evidence"]
    M --> Q["Compare Q10 and sensitivities with score, mask and placement unchanged"]
    N --> Q
    Q --> R["For a combined change subtract the matched control by field"]
```

## Integrating the evaluator

1. Call `study_review.observe(search, fold, field, method, image=...,
   truth=..., pitch=..., score=..., threshold=..., metrics=...)` on
   one authorized validation field. A zero-argument `truth` loader
   defers opening the drawing until after the image-only proposal
   pool is sealed. An already audited boolean drawing is also accepted.
   Use the original clean image, calibrated cutoff, finite native
   float32 scores and trusted geometry metrics. R and F may be flat
   or nested in `metrics['0.02']`. The optional `score_hash` and
   `mask_hash` identify C-order array bytes. Verify the separate
   archive or model artifact before passing arrays.
2. Keep each complete result private and key it by field. The
   `observation` member is the existing `review_triggers` receipt,
   ready for `encoder_triggers.eligibility` under fold, field and
   method. The `pool` contains all proposals, positional exclusions
   and three ordered worklists. `work` preserves the assignments.
   `retrieval.targets` retains per-target failures at every budget.
   `summary` holds counts, rates, returned slots, empty slots,
   unmatched slots and covered reference length by ordering.
   `source` binds the score, mask, placement, threshold, image,
   drawing, calibration, tracing mode and evaluator implementation.
   The controller owns persistence and isolation.
3. Use `diagnose(search, candidate, comparator, smoothing=False)`
   on two complete field dictionaries. Inspect `regions[g].stages`
   for the earliest stage with more losses than gains at each budget.
   Read `regions[g].authorization` for the actual target IDs and
   reasons. A strong hit with a missed faint target can independently
   raise a question. Optional `strong_ids` must agree with the upper
   quarter derived from the ordered reference intervals.
4. After controller authorization, rebuild a T arm on the same inputs
   using `recover_tangents=True`. Call `assess(search, parent, child,
   'T')`. The verifier requires the original positions to be intact.
   For V call `assess(search, parent, parent, 'V')` to compare
   contrast and chain-diverse rankings on exactly the same proposals.
   For a combined change pass `combined=True` with `single_before`
   and `single_after` for the matching benchmark comparison. Read
   `interaction.fields` before aggregation. Both review actions
   return `ranking_eligible=False`.
5. For M use the smoothed search score and its calibrated threshold
   for both observations. Set `placement` to the original score only
   on the placement arm. Share `pool` and `details` directly with
   the trusted evaluator. The latter is the complete
   `map_evidence.review_results` record. The placement evidence file
   stores this record under `work` beside the measured profile sites.
   Reuse the original scores and worklists for the raw control.
   [Placement decisions](placement-triggers.md) also require calibrated
   profiles, site identities and common-site error. The older archive
   adapter checks the parent NPZ digest separately. The Q10 comparison
   alone cannot establish a placement effect.

The focused replay starts from the actual T24-excluded maps and clean
fields. It checks reconstructed native and tensor proposal identities,
the [first-loss traces](../../../artifacts/reports/inner01/retrieval-evidence.json)
and all three ranking outputs against the stored evidence. It requires
the original local development assets and starts no training.
