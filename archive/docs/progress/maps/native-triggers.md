# When does a lost stretch justify another fit?

[Research map](README.md) · [Phase 5 §§5–6](../../NOMAD_Phase_5.md) · [Directional operator](directional-support.md) · [Decision code](../../../src/nomad_harness/native_triggers.py) · [Replay checks](../../../tests/test_native_triggers.py)

The controller asks whether lost painted tissue fell below a score cutoff, moved away from the drawn course or became sensitive to how much area was selected. These explanations lead to different tests. **B** compares local and global brightness normalization. **D** tests whether broad spatial support mixes nearby courses. Whole-field Dice remains the selection measure. Every comparison also retains precision, recall and local costs.

## From the development fields to the next experiment

```mermaid
flowchart TD
    A["One private search · four validation regions"] --> B{"Matched fits, native counts, sealed scores and valid controls?"}
    B -->|No| X["Reject inconsistent inputs or request implementation review"]
    B -->|Yes| C["Compare W with L, and W+E with W and E separately"]
    C --> D{"Dice rose and recall fell?"}
    D -->|Yes| E["Follow the lost painted sites at equal area"]
    E -->|Recovered| F["Threshold sensitivity"]
    E -->|Neither reached| G["No discriminating reach evidence"]
    E -->|Persistent loss| H["Compare causes within fields that lost sites"]
    C --> I{"Dice or R rose, and F fell or tied?"}
    I -->|Yes| J["Decompose gained, lost, shared and missed sites at 1%, 2% and 4%"]
    J -->|Change reverses| K["Area trade-off"]
    J -->|No lost sites| L["Plateau"]
    J -->|Loss persists| H
    H -->|Rank dominates| M["B · Native branch required"]
    H -->|Displacement dominates| N["D · W moments required"]
    H -->|Nonempty tie| M
    H -->|Nonempty tie| N
    C --> O{"Dice or R rose, and P fell?"}
    O -->|Yes| P["Check high bend, low overlap and shifted partition"]
    P -->|Empty or reversed| Q["Unavailable or geometry dependent"]
    P -->|All losses persist| R["Compare middle recovery, chord recovery and route choices"]
    R -->|Complete| N
    R -->|Encoder present| S["Pass a frozen grid question to G"]
    C --> T{"Neither raw native map reached any faint site?"}
    T -->|Yes| U["Verify the clean image, nonflat L and W, constant control and faint versus strong ranks"]
    U -->|Invalid| X
    U -->|Valid| M
    M --> V{"Same parent, comparison and cause in two or more regions?"}
    N --> V
    V -->|One region| W["Frozen within-image probe only"]
    V -->|Recurring B| Y["Local and global channels · eight fits"]
    V -->|Recurring D| Z["Remove only the 500 nm moments · four fits"]
    Z --> AA{"P rose and R fell together in two or more regions?"}
    AA -->|Yes| AB["Along and transverse pooling · eight fits"]
    AA -->|No| AC["Retain the observed effect and close the training branch"]
```

**How losses are counted.** R is skeleton recovery, F is reach on the faintest quarter of reference sites and P is preference for the marked route over its reflection. Compare the same fields in the two arms, average field differences inside each region and weight the four regions equally. Keep the exact unrounded effects. A zero denominator gives an unavailable measurement.

The calibrated-mask question starts from previously hit reference positions lost by the candidate. The equal-area question starts from sites the comparator reached at 2% area and the candidate missed at that same area. Each uses its own denominator. A maximum above the candidate cutoff outside ±100 nm, on the same fully in-bounds ±250 nm normal, indicates displacement. Otherwise the loss is attributed to rank. The wider corridor never changes F. The stored site archive links the position to its contrast, component, bend, rank and displacement.

For each cause, average the fraction of lost low-quarter sites across **fields with losses**. A field with many losses still receives one field's weight. Exact fractions distinguish a nonempty tie, which opens both explanations, from no comparable losses. Separate the calibrated loss, equal-area loss, persistent route reversal and raw zero-reach observations even when two of them suggest B. Count distinct regions within each comparison and cause before merging equivalent fit requests.

## What replay found

The [mechanism records](../../../artifacts/reports/inner01/mechanisms-evidence.json), [calibrated losses](../../../artifacts/reports/inner01/losses-evidence.json), [controls](../../../artifacts/reports/inner01/controls-evidence.json) and [inner fits](../../../artifacts/reports/inner01/inner-receipts.json) reproduced the following recurring **calibrated rank-loss** findings. Each row is a separate development replay. Evidence never crosses rows.

| Excluded group | W compared with L | W+E compared with W |
|---|---|---|
| T01 | T32, T40 | No recurring rank loss |
| T24 | T01, T32 | No recurring rank loss |
| T28 | T32, T40 | No recurring rank loss |
| T32 | T01, T28, T40 | No recurring rank loss |
| T40 | T01, T32 | T24, T28 |

**One region can expose a problem without qualifying a refit.** With T01 excluded, W compared with L gained 2.95 Dice points and 6.12 recovery points in T32. Route preference fell 2.50 points. The losses persisted on high bends (5.00 points), low-overlap alternatives (5.56 points) and the shifted partition (15.19 points). Replaying the original T38 and T39 maps also supplied the middle-section and straight-chord recovery measurements. This left one region supporting the direction question.

In that search T28 was a separate zero-reach observation. L and W both missed every faint site at 2% area. After checking the original image, the two score maps, constant response and faint versus strong ranks, this supported a frozen brightness probe. The W-minus-L change in faint reach was zero at 1% and 2% but positive by 13.15 points at 4%. That area dependence cannot provide an additional rank-loss observation.

**Two different questions do not establish recurrence.** With T24 excluded, W+E compared with E lost faint reach in T01 at all three areas. Rank losses accounted for 57.22% of the mean field fraction at 2%. In T28 the same pair exhibited a calibrated recall loss while Dice improved. The two causes remain separate localized findings.

**Measured outcomes of the archived brightness trials.** The [adaptive fits](../../../artifacts/reports/inner01/adaptive-receipts.json) and [independent assessments](../../../artifacts/reports/inner01/assessment-evidence.json) show how parent and matched-control comparisons change interpretation. Positive differences favor the local channel on the stated endpoint.

| Excluded group and parent | Parent → local Dice | Relative change | Precision change | Recall change | Local minus global Dice |
|---|---:|---:|---:|---:|---:|
| T01 · W | 17.051% → 17.774% | +4.24% | +0.821 pp | −3.257 pp | +0.426 pp |
| T40 · W+E | 37.211% → 37.175% | −0.10% | −0.075 pp | +0.069 pp | −0.103 pp |

The T01 local-channel gain came with lower recall. The encoder-backed T40 local channel lost Dice against both the parent and the global channel. These are historical development observations. No five-region gain follows from these rows.

## Controller handoff

1. Call `diagnose(search, mechanisms, losses, controls, *, native, sites=None, routes=None, audit=None)` with the three reports for that search and exactly its sixteen committed `inner/search/fold/method/0` receipts. The code checks field partitions, masks, coordinates, cutoffs, control provenance, constant behavior and equal-area losses. It derives actions from field observations independently of prior action labels.
2. Optional inputs use field IDs as keys. Supply original NPZ bytes in `sites` for paired area changes and rank comparisons. For routes, use the trusted evaluator's `encoder_triggers.observe_routes` with the required method set, including L for W versus L. It checks the original score, route identities, subset counts and cutoffs and measures recovery on the drawing and straight chord. Pass `audit_native(field, image, archives)` under `audit` for a zero-reach field. Its inputs are the clean image and the L and W score archive bytes. A missing check stays pending. A failed provenance audit sends the result to repair.
3. Use `assess(search, report, *, native, sites=None, routes=None)` on an independently evaluated intervention. Supply exactly the inner and adaptive receipts named by the report's inputs. Its site evidence is the evaluator's original compressed JSON. Keep the matched control and declared parent separate. Existing matched arms cannot authorize their own rerun.
4. Each decision carries a content digest, field observations, regional comparisons, signed effects, matched mask estimates, `probes`, `training`, `pending`, `repair` and `inapplicable`. Replaying the same scoped inputs reconstructs the decision. A training item binds its parent, signed supporting observations, validation folds, arms, fit count and ID. The controller must still check capacity and authorize the complete comparison. Diagnostic eligibility does not dispatch work.
5. For D, retain the exact removal authorization ID under the assessment's `plan.authorization`. Call `removal(decision, assessment, *, native)` with the original decision and all named fit receipts. It verifies the parent score, receipt and coordinate digest. W uses `W-no500`. The corresponding encoder-backed arm is `W-no500+E`. Only recurring higher P together with lower R in the same regions can authorize both orientations. Keep the encoder unchanged when present.

## Verification and remaining evidence

On 17 December 2026 the attached workspace ran `.\interplane.cmd submit test -q --tb=short tests/test_native_triggers.py`. Nine checks passed on the first submission. The second passed ten in 5.36 seconds after adding the content-checked route receipts, fit bindings and encoder-backed brightness replay. The tests used the original development releases and local archives. No fitting, new trial or historical selection occurred.

The stored evidence contains no authorized four-split removal trial for this branch. The checks exercised refusal of an unrelated assessment. The positive removal-to-orientation path and a recurring raw zero-reach finding still lack measured examples. The controller owns isolation, reservation, scheduling and durable decision writes.
