# Which four hidden windows should a reviewer see?

17 December 2026 · [INTERPLANE §§3–6](../../INTERPLANE.md) · [Original study](../microscopy-interplane.md) · [Selection receipt](../microscopy-interplane.json) · [Valency review and limits](../literature/context-selection/README.md)

**Question before admission.** Can the frozen late depth average rank the original W candidates so that more of the four windows offered per field contain a drawn course? The existing selector reached **5 of 36 slots (13.89%)** across nine drawn TEM fields. Giving each of the five tissue regions equal weight gives **17.50%**. These are the two baselines. The [protocol](../cycles/context-ranking/protocol.md) fixes the outcome rules.

## What the archive establishes

**Replay on 17 December at 19:57 UTC.** The [input reader](../../../src/interplane/selector_sources.py) verified the original archive, the [second study's](../microscopy-interplane-reference.json) operator hashes and the unchanged W weights. The [replay test](../../../tests/test_selector_sources.py) recovered 16 band winners on each of the 13 real acquisitions. All 52 recorded selections matched down to the flank strengths, native rows and edge records. All censored image hashes matched. This verifies the input pool. Comparison of the new rankings still requires a signed study.

The automatic study `fe6bf521-70cb-46d5-8cd3-721ff23631f4` used [W excluding each field's tissue region](../../../microscopy/acquire.py). I verified the original evidence ZIP against `archive.sha256` in the [receipt](../microscopy-interplane.json). In its `manifest.json`, each of the 13 prediction ledger hashes agrees with `packets[field].locked`. Each `data.footprint` lists 16 centres, 16 eligible bands and four selected sites. The archive retains the four winners per field. It supplies neither the entire ordering nor proof that fourth and fifth place differ. The four retained strengths within each field were distinct.

| Region | Drawn fields | Eligible bands | Selected | Hits | Hit rate | Marked pixels / sampled pixels |
|---|---|---:|---:|---:|---:|---:|
| T01 | T05, T11, T17 | 48 | 12 | 0 | 0% | 0 / 4,140 |
| T24 | T26 | 16 | 4 | 2 | 50% | 241 / 2,380 |
| T28 | T28 | 16 | 4 | 0 | 0% | 0 / 1,460 |
| T32 | T38, T39 | 32 | 8 | 2 | 25% | 81 / 2,920 |
| T40 | T44, T46 | 32 | 8 | 1 | 12.5% | 199 / 4,760 |
| **Drawn panel** | **9** | **144** | **36** | **5** | **13.89%** | **521 / 15,660** |

Reproduce the table from `outcomes.cases` with an image score. A hit means `scores.image.marked > 0`, independent of the predicted mask. T26-2, T26-4, T38-1, T39-3 and T46-3 contained 106, 135, 74, 7 and 199 marked pixels. One T46 window therefore accounts for 38.2% of all sampled marked pixels. Counting hits gives it one vote.

The other **64 opportunities** belong to T13, T18, T25 and T45. These repeat-only fields supply 16 historical review slots and no drawing-based outcomes. Preserve their counts and selections as descriptive evidence only. They never enter fitting, thresholds, paired differences or denominators. An empty drawing window in the scored panel provides no proof of anatomical absence.

## The one change to test

Keep the W winner within every transverse band. Change only the ordering of those 16 locations per field. [EM context studies](../literature/context-selection/README.md#mechanism) support testing whether the two visible approaches distinguish similar dark structures. The [competing explanation](../literature/context-selection/README.md#competing-explanation) is enrichment for an easy pitch, brush style or region. The [52.30% whole-field late score](depth-readouts-result.md) was measured with visible targets and supplies no forecast for censored windows.

```mermaid
flowchart TD
    A["Bind acquisition, pitch, tissue group and released fold"] --> B["Define all bands from shape and pitch"]
    B --> C["Copy visible rows only and censor the entire union"]
    C --> D["Replay W, one fixed column per eligible band"]
    D --> E{"All original opportunities and top four reproduced?"}
    E -->|No| F["Stop and record the mismatch"]
    E -->|Yes| G["Recompute both frozen readouts on the same censored raster"]
    G --> H["Rank the same band winners with W, middle, final and late"]
    H --> I["Seal all memberships, ties and scores across all fields"]
    I --> J["Single drawing reveal for 144 opportunities"]
    I --> K["Keep 64 repeat-only opportunities descriptive"]
    J --> L["Compare late with W at four slots per field"]
    L --> M{"Every positive condition holds under adverse tie bounds?"}
    M -->|Yes| N["Support ranking on the reused panel"]
    M -->|No| O{"Can all conditions hold under favorable bounds?"}
    O -->|Yes| P["Unresolved due to tie sensitivity"]
    O -->|No| Q["Reject this ranking forecast and report lost hits"]
```

### 1. Exclude the targets before selecting a location

1. Bind the [acquisition manifest](../../reference/nomad_inputs.json), archived plan, operator hashes, W weights and original fold identities in the trusted input reader. Fix shape, pitch, field and group from those records. Give the selector only a censored raster, identities and geometry. Prevent access to drawings, uncensored images, prior predictions, rankings with outcomes and the earlier reveal.
2. Reuse [design and censor](../../../microscopy/interplane_inputs.py) from the locked microscopy environment. For every band, exclude the full native rows within 30 nm of the centre across the entire width. Combine **all 16 exclusions before any preprocessing**. Copy only allowed rows. The existing censor computes blocked rows from the two exterior rows alone. Assert every actual target sample falls inside the exclusion and every flank sample outside it. The guard remains excluded. A visible target from another candidate band would leak information during ranking.
3. Reproduce `contexts(..., extent=100, limit=16)` on that protected input. Keep the original distinct rounded stations 50–100 nm on each side. W takes the smaller of the two flank means by column, then smooths horizontally at 15 nm. Keep the original local maximum test, ±400 nm profile support, first 12 peaks in descending strength and ascending column on ties, and the first candidate with at least two opposing gradient pairs per flank. Preserve the exact original station indices and native coordinates. Never propose a second column for a band.
4. Verify the original censored hash, excluded rows, centres, method, eligible counts and exact first four site records against the archive. The requested limit changes only how many winners are returned. Keep all 208 band records, including the 64 descriptive ones. On mismatch, stop before reveal. Never shorten a denominator or replace a lost opportunity.

### 2. Score identical locations with frozen heads

Use the [registered source pair](../experiments/five-split-depth/registration.json) and [original fit records](../experiments/centerline-joint-t28-0/results.json). Verify both state hashes, scalers, source inputs and training membership for each fold. Exclude the whole acquisition group, including related fields. No refit, target-specific normalization, threshold tuning or manual prompt is allowed.

| Arm | Source | Role |
|---|---|---|
| W | Original native model excluding this region | Active control and sole candidate generator |
| M | Block 6, `centerline-course-depth-examples-head` | Diagnostic for the middle representation |
| F | Block 12, `centerline-course-examples-head` | Diagnostic for the final representation |
| L | Pixelwise float32 `(M + F) / 2` | Sole primary ranking against W |

Recompute [native features](../../../src/nomad_harness/methods.py), padding, normalization, [block tokens](../../../src/nomad_harness/five_depth.py) and [per-view nonlinear logits](../../../src/nomad_harness/five_models.py) from the censored raster. Retain 448 px tiles, 224 px cores, 112 px stride and the registered 18 × 18 token crop. Use the overlap grid only. The [late operation](../../../src/nomad_harness/frontier_prediction.py) averages the two completed logit maps. The block named `late` in [the extraction code](../../../src/nomad_harness/depth_features.py) is block 9 and has no role in this average. Require separate cache identities bound to the censored bytes, exclusions, encoder, grid and code. Whole-image activations, score maps, ranks or masks computed before censorship are ineligible even when sampled only at a flank.

For each arm and candidate, use exactly W's two sets of distinct flank rows. Compute each side's columnwise mean logit, take their pointwise minimum, apply the same horizontal Gaussian, then read the value at the **fixed W column**. Compute L before taking flank minima. Preserve unrounded scores and side means. Order by descending strength, then native centre row and column. Retain every equal-score block and its complete membership, including ties straddling fourth place. Offer exactly four sites per field. The single depths cannot replace L after scoring.

### 3. Lock once and evaluate paired availability

Before the evaluator sees any drawing, seal the source identities, candidate keys, withheld and visible rows, pitches, all rankings, tie blocks, selected sets and access receipts for every field. Use the native key (field, centre row, column), because rank numbers change between arms. The selector must reproduce its manifest from the allowed inputs alone.

The evaluator reads each drawn opportunity once. Follow [the original reveal](../../../microscopy/interplane_eval.py) for the nominal −20 to +20 nm stations and ±200 nm transverse window. Deduplicate native rows after rounding. Store the sampled pixel count, marked count and binary hit. Join the same observation to every arm that selected the site. Require the W case identities, five hits and all native denominators to reproduce. Missing evidence or a broken lock makes the comparison unresolved.

Report each field's shared sites, retained hits, lost hits, gains among L-only sites, empty selections and ties. A paired field difference is **(L hits − W hits) / 4**. Average fields within each region, then average the five regional differences equally. Show the pooled 36-slot change alongside that estimate, each regional sign and loss, and all five means after omitting one region. Report M and F the same way for diagnosis only.

**Proposed decision, frozen before running.** Require all four conditions simultaneously.

| Condition | Evidence for improvement |
|---|---|
| Offered slots | Strictly more hits for L than W across 36 slots |
| Region balance | Equal-region mean difference above zero |
| Recurrence | Strict gain in at least three of five regions |
| Concentration | Each of the five leave-one-region-out means above zero |

For a cutoff tie of size n containing h hits with k slots still open, the tied contribution ranges from max(0, k − (n − h)) to min(k, h). Add the hits strictly above the tie. Preserve deterministic operational choices. Apply **all four tests** to adverse per-field differences (L minimum minus W maximum) and favorable differences (L maximum minus W minimum). Support requires every adverse test to pass. Failure even under favorable bounds rejects the forecast. Otherwise record unresolved tie sensitivity. Zero is never a strict gain.

## What the result can change

After the single reveal, report the maximum possible hits in this pool per field as the smaller of four and its number of positive opportunities. This diagnostic distinguishes scarcity in the available pool from a failure to rank its useful sites. Never promote an ordering built from this ceiling. Retain pitch, sampled area, pixel overlap and any prior segmentation outcomes separately. A hit measures access to a mark. It cannot validate localization Dice, predicted continuity, a membrane edge or a 3D advantage.

These drawings have already informed model development and the original failure analysis. Keep this comparison exploratory. Never use the revealed 144 outcomes to tune or rescore another selector, or to choose windows for a confirmatory geometry claim. A wider peak search needs a recorded failure or opportunity limit, a new investigator decision, a separately registered candidate universe, controls and resource budget, and independent evaluation material before claiming confirmation. Any later cross-modal test must lock its sites and predictions before an independent reveal, retaining straight interpolation and other-region TEM controls alongside serial geometry.
