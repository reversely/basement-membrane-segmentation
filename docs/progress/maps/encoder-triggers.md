# When does adding encoder features warrant another experiment?

[Phase 5 §§5.2–5.3](../../NOMAD_Phase_5.md) · [G and N policy](../../../src/nomad_harness/encoder_triggers.py) · [N implementation](capacity-control.md) · [Development replay](../../../tests/test_encoder_triggers.py)

W uses native image measurements, E uses the frozen encoder and W+E
fits the two together. A model can find more of the drawing at fixed
area while losing the correct route or spending the ten review slots
less effectively. Two questions then matter. Does the gain require the
encoder in the right place (G)? Could extra feature channels reproduce
it (N)? Both questions may apply.

## What the recorded development searches show

Each row describes a separate search on four development regions.
The excluded group identifies the search. Every number below is a mean
of paired field changes within **T40**, in percentage points. Decisions
use the full precision values. The final columns displace only the
encoder contribution of W+E by half the field in both axes.

| Excluded | W+E minus W, R | F | P | Q10 | Displaced minus W, R | F | Question |
|---|---:|---:|---:|---:|---:|---:|---|
| T01 | +17.909 | +14.197 | +13.158 | −12.500 | −10.818 | −20.925 | G from retrieval |
| T28 | +21.159 | +17.951 | −2.368 | +37.500 | −15.639 | −27.424 | G from route preference |

R measures skeleton recovery at 2% selected area, including fractional
credit at the cutoff. F measures reach within 100 nm of sites in the
lowest contrast quarter. P measures preference for the drawn route
over its reflection. Q10 measures the fraction of eligible faint
intervals retrieved in ten review slots. Their denominators differ.

* With T01 excluded, Q10 changed from 0% to 25% on T44 and from 50%
  to 0% on T46. Looking at P alone would have missed this reversal.
* With T28 excluded, the P loss changed sign on high bends (+15.000 pp),
  low-overlap alternatives (+11.538 pp) and the shifted route partition
  (+8.333 pp). Preference against a straight chord rose 2.895 pp.
  The evidence for a general route loss depends on the geometry.
  The independent displacement test still opens G.
* The searches excluding T24, T32 and T40 opened neither question.
  No displaced gain survived in these records. The positive N branch
  and the partial-loss branch therefore lack observed examples here.

The frozen grid checks compare **every** development region of an
eligible search. In T32 with T28 excluded, seam P fell 5.556 pp at
seven pixels and 1.389 pp at fourteen pixels versus unshifted W+E.
This permits overlapping cores. T38 has nine seam and five interior
routes. T39 has twelve seam and eight interior routes. The two fields
have equal weight. With T01 excluded, the T32 changes were −4.167 pp
and 0 pp, so only one shift disrupted the seam. Neither search showed
the interior sign reversal needed for averaging.

These are replays of [measured baselines](../../../artifacts/reports/inner01/mechanisms-evidence.json),
[displacement controls](../../../artifacts/reports/inner01/controls-evidence.json),
[retrieval](../../../artifacts/reports/inner01/retrieval-evidence.json)
and [grid checks](../../../artifacts/reports/inner01/grid-evidence.json).
They describe eligibility. They supply no estimate of the benefit of a
new model. No outer outcome enters a decision.

## Decision path within one search

```mermaid
flowchart TD
    A["Four complete private validation folds"] --> B["Pair W, E and W+E on identical fields and training coordinates"]
    B --> C{"W+E gains R or F over W and loses P or Q10?"}
    C -->|Yes| D{"Half-field displacement of encoder channels measured?"}
    C -->|No| END1["Retain paired changes"]
    D -->|No| WAIT["Request the missing measurement"]
    D -->|Yes| E{"For each gained endpoint, does displaced W+E beat W?"}
    E -->|No| G["G · Reuse frozen heads across the four development folds"]
    E -->|Yes| F{"Below aligned W+E?"}
    F -->|Yes| G
    E -->|Yes| N["N · Record surviving endpoint and region"]
    N --> NN{"Same gain survives in two or more distinct regions?"}
    NN -->|Yes| N2["Permit four matched capacity fits"]
    NN -->|No| N1["Preserve observation without fitting"]
    B --> H{"Against W or E, does Dice or R rise while P falls?"}
    H -->|Yes| I{"P strictly lower on high bends, low overlap and shifted intervals?"}
    H -->|No| END1
    I -->|Unavailable| MISS["Record missing subset"]
    I -->|Tie or reversal| GEOM["Record geometry dependence"]
    I -->|Yes| J{"Drawn middle recovery, chord recovery and chord P available?"}
    J -->|No| WAIT
    J -->|Yes| G
    G --> K["Compare native, 7 px and 14 px grids on common seams and interiors"]
    K --> L{"Interior P vs W reverses at 7 and preserves sign at 14?"}
    L -->|Yes| AVG["Permit aligned score average of original and 7 px"]
    K --> M{"Both shifts reduce seam P vs unshifted W+E?"}
    M -->|Yes| OV["Permit overlap with 112 px stride"]
    L -->|No or undefined| END2["Retain grid evidence for this comparison"]
    M -->|No or undefined| END2
```

Only the encoder contribution moves in `shift_E`. Rolling the entire W,
E or W+E score map provides three additional controls. They remain
separate in the field records. A partial loss leaves the displaced
score above W and below aligned W+E. This opens both G and N. Multiple
fields in one region count once. One region alone can open the frozen
G probe. Only a recurring gain on the same endpoint permits N training.

## Controller and evaluator interface

The functions return JSON-compatible dictionaries with a `receipt`
digest over every other key. The controller owns the inputs and checks
artifact bytes against the committed ledger. The functions write no
state, enqueue no tasks and load no encoder. Run separately for each
search. Expose only the permitted development context to a worker.

1. The evaluator calls `observe_routes(search, fold, field, *, truth,
   ref, scores, measurements, methods=METHODS)`. Pass the verified
   drawing, `evidence.reference`, native float32 logits keyed by method
   and the field row from the mechanism measurements. The default
   methods are W, E and W+E. Include L for one shared receipt with
   native branch checks. The evaluator returns the original and
   shifted route digests, choices, counts, middle and chord recovery,
   and a sealed `partition`. Central samples 25 through 75 include
   both endpoints. Score differences round to ten decimal places for
   route ties. The half-interval shift here changes reference routes.
   Grid shifts change encoder input placement in a later step.
2. Call `eligibility(search, *, mechanism, native, reviews,
   controls=None, routes=None)`. Use a single search's mechanism
   record and compact fit receipts keyed by
   `inner/<search>/<fold>/<method>/0`. Supply `reviews[fold][field][method]`
   from `review_triggers.observe` or a pair of `work` and `retrieval`
   records with a matching worklist digest. Supply the associated
   `controls.analyze` record and `routes[fold][field]` from step 1.
   An omitted optional source leaves explicit missing measurements.
   A foreign source or incomplete supplied partition fails validation.
3. Read `actions.G` and `actions.N` for the groups that opened each
   question. `regions` retains reasons, paired effects, geometry checks
   and the displacement response for each endpoint. `fields` retains
   denominators, evidence identities and paired changes. `mean` gives
   equal weight to regions. `pending_displacement`, `pending_geometry`
   and `missing` distinguish unavailable evidence from measured ties.
   Inspect `training.N.eligible` before allocating any new fits.
   `training.N.endpoints` records the recurring groups. N uses the
   recorded `coordinates`, 384 projected channels and seed 1905.
4. If G opens, run the existing [grid evaluator](../../../src/nomad_harness/grid_evaluation.py)
   for all four folds. Call `follow_up(decision, *, fields, tokens,
   partitions, jobs)`. Supply `analyze_field` records, independently
   checked `token_sources` and step 1 partitions, each keyed by fold
   then field. Supply committed inner job rows keyed by fold then
   method. The replay checks fitted heads, thresholds, runtime, training
   coordinates, feature identities, route choices, partitions and
   whole-field counts against their sources.
5. Read `questions` for nonempty authorized actions, `inputs` for
   field effects and missing values, `regions` for each sign test,
   and `missing` for undefined route contrasts. Both G actions reuse
   W+E heads and compare against W+E and W with zero new fits.

The [grid operator](../../../src/nomad_harness/grid_features.py) uses a
448-pixel tile, 224-pixel core, 112-pixel halo and 14-pixel token.
Translations move both axes together and map scores back to native
coordinates. The seam is the union of one-token bands on either side
of every internal boundary in all three grids. A route belongs to the
seam if the bilinear footprint of either central half touches it.
Each partition retains pixels, painted pixels, skeleton pixels, faint
sites and eligible routes. Empty strata yield missing fractions. The
shifted-grid diagnostic measures segmentation, R, F and P. Q10 comes
from the native review worklists. The grid probe alone cannot establish
a retrieval improvement or distinguish a token effect from changed
visible context.

## Replay checks

From the attached workspace run
` .\interplane.cmd submit test -q --tb=short tests/test_encoder_triggers.py `.
The first two checks use the published development receipts. They
replay each search separately and reject a mismatched control and a
missing field. The two grid replays also require the local `inner01`
ledger, audited fields, prediction archives and exact cached tokens.
They verify the route observations against both measured searches and
reject transposed token identities. All four checks passed in the
attached workspace on 17 December 2026. No new model was fitted.
