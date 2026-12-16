# NOMAD 1.12 · Research harness for lung basal lamina segmentation

**Phase 5 · Architecture and decision logic for implementation in Phase 6**  
[Challenge](https://nomad.physik.hu-berlin.de/projects/NE1mfyAZTMGXYMzBg_bhCQ/files/README.md) · [Data and group definitions](NOMAD_Phase_1.md) · [Methodological evidence](NOMAD_Phase_2.md) · [Grounding hypotheses](NOMAD_Phase_3.md) · [Benchmark and metric definitions](NOMAD_Phase_4.md)

## 1. The agent’s job

**Improve whole-field segmentation of the basal lamina.** Every trial returns the same primary result, the change in Dice against the supplied drawing. Precision and recall show how the balance of missed and extra pixels changed.

The agent investigates errors that matter for morphological review. If a method gains Dice but cuts across bends, the next experiment should test how to retain that gain while following the course more closely. If a change to the review list leaves the mask untouched, report the retrieval benefit separately.

| Step | Where to find it |
|---|---|
| Keep test images outside the search | §§2–3. Splits, roles and software interfaces |
| Score an intervention and trace the error | §4. Common benchmark and supporting measurements |
| Decide which experiment to run next | §§5–6. Branches, controls and budget |
| Confirm the candidate and report its limitations | §§7–10. Selection, worked example, verification and delivery |

Phase 4 defines the fixed benchmark. The adaptive search reuses its scoring procedure. The synthetic contrast task discussed in Phase 2 Appendix A is retired.

## 2. The boundary around an investigation

The central resource is five groups of overlapping images. An adaptive agent that reads the errors from every group can adapt its next implementation to all of them. To evaluate that behaviour, run **five independent searches**. In each, the controller seals one outer group, develops on the other four and evaluates a locked choice on the sealed group. The policy, allowed interventions and budgets are fixed before any search receives scores. After every search has locked or documented a block, run the twenty fixed outer fits and the locked outer selections behind a release barrier. Reuse their W predictions as the common comparator.

| Outer group | Sealed acquisitions | Scored originals | Repeat pairs scored with the same locked method |
|---|---|---|---|
| T01 | T01–T18 | T05, T11, T17 | T11 → T13, T17 → T18 |
| T24 | T24–T26 | T26 | T26 → T25 |
| T28 | T28 | T28 | — |
| T32 | T32–T39 | T38, T39 | — |
| T40 | T40–T46 | T44, T46 | T44 → T45 |

**Example with T32 sealed.** In the first development split, fit on T24, T28 and T40, then predict T05, T11 and T17 in T01. Rotate through T24, T28 and T40 as validation groups. Each proposed method receives four paired development results. After the search closes, refit its selected procedure on all four development groups and predict T38 and T39. T38 and T39 are always evaluated together. The procedure may select different methods in different searches. Its five outer results estimate the performance of the selection procedure.

Each search starts with an empty agent context, private workspace, result history and resource account. Supply the same protocol and method descriptions with historical per-field scores removed. No other search’s patches, examples, selected methods, failure reports or scores enter that context. The controller releases outer outcomes together after all five decisions are locked or explicitly blocked and outer scoring is terminal. A programmer fixing a shared defect must start a new revision if the change depends on released outer evidence.

**Accounting.** Each outer search uses four initial representations × four inner splits. That is 80 logical development fits across five searches, in addition to the 20 outer benchmark fits. Smoothing and rescoring reuse weights. Subsequent trials, replication and any extra outer refits are costed separately. The original fields have already informed the study design. The outer exercise measures adaptation within this collection. Fresh tissue is required for an independent replication.

The proposed first implementation uses the nine marked TEM fields and four repeat views. Exclude unused TEM acquisitions and SBF-SEM planes from fitting and adaptation. Treat all unpainted training examples as unmarked. Use physical spacing from each NeXus axis. The optimizer never receives a patient, organ-transfer or disease endpoint.

## 3. Runtime architecture and authority

A single controller owns the study database. Workers receive narrow jobs and return artifacts. The implementation agent can write a candidate method, inspect development failures and repair its code. A separate evaluator owns the reference geometry and scoring. A deterministic policy decides which scientific action can run next.

```mermaid
flowchart TD
  P["Locked study policy"] --> C["Controller and ledger"]
  C --> D["Discriminating experiment"]
  D --> A["Agent workspace"]
  A --> V["Build and contract checks"]
  V -->|repairable defect| A
  V -->|sealed build| F["Isolated fit and inference"]
  F --> E["Independent evaluator"]
  R["Reference store"] --> E
  E -->|development evidence| C
  C -->|search closed| L["Locked method and fallback"]
  L --> O["Outer refit and scoring"]
  O --> B["Sealed results"]
```

| Process | Receives | May produce | Boundary enforced by the launcher |
|---|---|---|---|
| Controller | Signed-off study manifest, budgets, evaluator receipts and outstanding hypotheses | Task leases, admissible actions, immutable decisions and a lock per search | Sole writer of scheduling and evidence state. No candidate code runs in this process |
| Implementation agent | One experiment brief, approved parent source, tested interfaces, generated fixtures, development summaries and failure examples | Patch to one named method module, unit tests and resource estimate | No evaluator source edits, fold assignment, scheduler access, raw label mounts or release credentials |
| Build worker | Submitted patch and pinned base image | Digest of a tested candidate image and test logs | Reject changes outside the permitted module and test paths. Resolve dependencies from the pinned environment |
| Fit worker | One training partition, its training labels, shared sample coordinates and a frozen representation cache when needed | Fitted state, training manifest, score threshold and convergence log | Read-only training volumes. No validation images, held-out labels, global paths, prior model state or network |
| Inference worker | Sealed candidate, fitted state, one anonymous clean image and its calibration | Native-grid score map, binary mask at the stored threshold and optional placement map | Fresh process per image. No references, filenames encoding target identity, state from other targets or score feedback |
| Evaluator | Verified maps, private drawings, calibrated images, repeat transforms and fixed scoring package | Signed metric tables, failure summaries, invariant results and evidence references | Loads only bounded numeric arrays and typed metadata. Never imports the submitted model |
| Release process | Five locked manifests, verified outer receipts and the full experiment history | Study report, per-field outputs and unresolved questions | No route back to the active search |

A proposed single-machine implementation uses a Python controller, SQLite in WAL mode, a local content-addressed artifact directory and isolated worker containers. The database and label store stay outside worker mounts. Build inputs include the exact package lock, encoder weights and base revision. Share only deterministic per-image frozen features through a controller-owned cache keyed by image content, preprocessing, tile geometry, encoder digest and precision. Fit scalers and learned transforms inside each split. The cache never exposes other images through directory listings.

### The interface between agent and harness

The implementation agent operates through four calls. The Phase 6 launcher starts and supervises this worker automatically. An approved built-in operator can satisfy a brief through the same validation path. It does not need to reconstruct the study from a conversation.

| Call | Contract |
|---|---|
| `lease_next(search_id)` | Returns one experiment brief, parent hashes, the change allowed, comparator, required controls, predicted outcomes, tests, remaining budget and lease token. Returns a terminal reason when no action remains |
| `inspect(evidence_id)` | Returns the authorized development summary, paired failures and relevant parent implementation for this search. A sealed or foreign ID returns an access error |
| `submit(lease, patch, tests, estimate)` | Stages a source revision. The controller checks scope, resource reservation and reproducibility before issuing jobs. Changes to the question or comparator require a distinct brief |
| `report_blocker(lease, cause, evidence)` | Records an unmet technical dependency or a missing observation. The controller continues independent branches |

The adapter exposes `fit(train_batches, config, seed)` and `predict(image, pitch_nm, fitted_state)`. The required output is a finite float32 score array with the same 2,048 × 2,048 origin and axes as the clean acquisition. Higher scores mean stronger evidence. An optional second array may control transverse placement. It defaults to the search score. The trusted runner thresholds the score array using the stored training cutoff to produce the binary mask. Separately, it computes the equal-area cutoff and passes it to the proposal worker. Tracing and ranking variants T and V are named modes of a separate proposal worker. It sees the maps, clean image and pitch, with no reference mount. It can run candidate code only inside that worker. The evaluator validates the returned coordinates and checks the declared mode with a separate reference implementation of candidate generation, ordering and suppression. A method cannot submit its own success metrics.

A trial is **one intervention and its matched reference across all four development splits**. A fit, prediction, retry or alternate scoring radius is a child job. An experiment may require more than one trial when a matched control is necessary. The scheduler reserves the whole comparison before dispatch.

**One experiment in the ledger.** For example, the logical key `study/outer-T32/D-02/along/validate-T01` resolves to training groups T24, T28 and T40. It has one fit and descendants for T05, T11, T17, T13 and T18. A second arm changes `along` to `transverse`. Only after both arms cover all four validation groups may their contrast update the hypothesis history. The storage key also includes the source and input digests. A retry has a new attempt ID and the same logical key.

## 4. What evidence reaches the controller

### 4.1 Recognition and location-dependent measurement

**Score the automatic mask first.** Use Phase 4 §4A to calibrate each score map on its training partition and save the threshold with the fit. The fit worker uses the same inference routine on its own training images for calibration. Store a separate training threshold for each deployable score transformation. For test-only perturbations (e.g. displaced features), reuse the unchanged parent threshold. The isolated inference worker applies that threshold unchanged. The evaluator checks the binary mask against the submitted scores and threshold. Charge calibration passes to the run.

For the equal-area diagnostics use 2% selected area, 1 µm routes and 100 nm profile offsets. Report paired field differences, then equal-weight region means. These checks identify what to investigate next.

| Quantity | What the evaluator joins | How the controller uses it |
|---|---|---|
| **Dice**, segmentation agreement | Predicted mask and supplied paint on the full field | Common score for every candidate. Keep precision and recall alongside it |
| **R**, skeleton recovery | Selection weights at every reference skeleton pixel. Ties receive fractional credit at the area cutoff | Explain changes in coverage at fixed selected area |
| **F**, faint-site reach | Reference sites in the lowest within-field quarter of transverse contrast. Search along the reference normal within ±100 nm | Whether the gain includes faint stretches. Store gained, lost, shared and missed-by-both IDs |
| **P**, route preference | Mean score over the central half of the drawn interval versus its reflection about the chord. A tie earns half credit | Inspect upper-bend and low-overlap subsets separately. Also retain the actual recovery on those intervals |
| **Err**, placement error | Absolute change in the original contrast measurement after transverse placement. Subtract the two medians over the same shared sites | Lower is better. Preserve displacement in nm, signed selection and placement biases, and the share of sites both methods reached |

Reach always comes from the search map. For a two-map method, select the placement maximum **among transverse samples above the search cutoff**. Resolve ties by smallest absolute displacement, then row and column. This recovers the Phase 4 rule when the two maps coincide. The raw image supplies contrast in every arm. If there are no shared sites, Err is undefined. Dropping that field would let a method evade a difficult comparison.

For sensitivity, change one factor at a time using Phase 4’s 1% and 4% areas, 0.5 and 2 µm intervals, half-interval partition shift, 50 and 150 nm profiles and the inclusive tie check. Retain the original reference strata. Use only the repeat views inside the current evaluation group. Preserve repeated choices of the alternative route as a separate cell from repeated choices of the drawing.

### 4.2 Can it actually put useful places in front of a reader?

F and Err use a supplied orientation. A deployable review tool has to find its own locations. This additional evaluation takes away the supplied normal and gives every method the same number of review positions. Its target is **retrieval of low-contrast marked stretches**, a measurable prerequisite for inspecting loss of definition. The choice of ten positions is a proposed review budget, with five and twenty as sensitivity checks.

1. **Generate proposals without the drawing.** Take pixels strictly above the 2% cutoff. Thin the selected mask using the same deterministic skeleton routine for every candidate. Walk the unbranched chains and sample every 100 nm from their first ordered endpoint. Estimate a tangent from the same chain within 175 nm. Apply the Phase 4 minimum point, anisotropy and profile-boundary checks to the native chain pixels. Count excluded chains and positions.
2. **Read the original image.** Use the predicted normal and the placement rule above. Discard positions with no admitted placement sample and record that cause. Rank valid positions by increasing measured contrast at 100 nm. Break ties by decreasing search score, then row and column. Greedily suppress subsequent proposals within 500 nm of an accepted centre. Emit up to twenty ranked points with both flanks and the original image coordinates. Seal this list before opening the drawing.
3. **Define the retrieval target independently.** On each primary 1 µm reference interval take the median reference contrast over the middle 51 equally spaced samples, using local normals from the ordered reference chain. Apply the same tangent and boundary rules as for proposals. Require at least 26 valid samples. Record exclusions. Within each field label the lowest quarter of eligible intervals by rank, with stable interval ID breaking ties. Use floor of the eligible count divided by four. Flag ties crossing the quartile boundary. F uses individual sites and this task uses intervals, so preserve both denominators.
4. **Match once.** In rank order assign a proposal to the nearest still-unmatched eligible interval whose middle section is within 100 nm of the proposal. Use distance to the sampled polyline and break ties by interval ID, without consulting contrast class. Assignments are fixed as the prefix grows. A matched higher-contrast interval consumes the slot. An unmatched proposal consumes the slot and has unknown tissue identity.
5. **Score the worklist.** Record **Q10**, distinct low-quarter intervals retrieved in ten slots divided by the number of low-quarter intervals in that field. Report the hit count, actual proposals, empty slots, unmatched slots and covered reference length alongside Q5 and Q20. Zero returned proposals with eligible targets means zero retrieval. No eligible low-quarter interval means an undefined endpoint. Inspect whether ranking by contrast beats taking the same proposal pool in descending search-score order, rerunning identical suppression for each order.

The evaluator also compares the supplied normal at the nearest reference sample with the predicted normal, recomputing both profiles around the identical proposed centre on matched locations where both profiles fit. This identifies sensitivity to orientation. Only proposals formed from predictions count toward Q10. A faint interval is an image-defined review target. To classify true interruption, thickening or another pathological finding, the missing observation is a reader’s local judgment of identity, assessability and condition. The handoff retains the locations where that judgment would distinguish the remaining explanations.

## 5. How results generate new experiments

### 5.1 Enter the search

Within each outer search, run Phase 4 on the four development splits. Keep split-specific scores separated until their matched comparison is complete. L uses intensity and local moments at 50 and 100 nm. W adds 250 and 500 nm. E uses frozen DINOv2 ViT-S/14 patch features. W+E concatenates both branches. All four fit the same type of regularized logistic head on identical training coordinates. Compare W with L, W+E with each branch, and each smoothed W and W+E map with its unsmoothed parent at 50 and 100 nm. Include the constant, location, intensity, low-gradient, shifted-feature and shifted-output controls. Preserve the two representation maps separately for inspection. The fixed outer benchmark is evaluated independently of these inner results.

**W is the common reference and fallback** because it is a fully specified native-resolution method available without the encoder. The controller also keeps promising and failed parents for mechanism tests. An informative failure can generate a child even if it would never be selected for deployment.

Each comparison records the paired change in Dice, precision and recall first. Keep changes in R, F, P, Err and Q10 alongside the following evidence.

- For every lost or gained position, the original contrast, physical displacement, containing field and component, route membership where defined, and rank before and after the intervention.
- For each review target missed, the first stage where it was lost. Determine whether any selected pixel lies within 100 nm of its middle section, any valid proposal lies there, any survives suppression, and any receives a match in the first ten. Record competing assignments separately. This distinction determines whether the next trial changes search, tracing or ranking.
- For each mechanism, the expected observation written before execution, the actual observation, an alternative explanation still compatible with it and the cheapest available action that would separate them.

The controller reads changes relative to the declared comparator. For each deployable candidate it separately recomputes the paired comparison with W. A mechanism test and a deployment comparison can have different answers.

An observation in one region opens a question. A **recurring** observation is the same signed condition in at least two distinct development regions. This is a scheduling convention for four groups. Preserve the exact effects and their denominators. A single-region reversal receives its measurement checks and any applicable frozen, within-image probe. New training requires a recurring trigger. For S, count groups with the same relative loss under controlled resampling of a fine field. Never treat adjacent intervals as independent replications.

### 5.2 Decide what to test first

The controller expands each applicable row into an experiment brief. Rows can apply together. Required validity checks run before any new model is authorized. A result that fails a prerequisite cannot generate a descendant that assumes it passed. The actions below are D (directional support), B (brightness), S (sampling), G (encoder grid), N (feature count), M (placement), T (tracing) and V (review ranking).

| Observed development result | First discriminator | Action released by its outcome |
|---|---|---|
| Dice improves but recall falls | Match lost painted stretches to the contrast, bend and displacement records. Compare calibrated-mask loss with equal-area recovery | If the lost stretches reappear at equal area, record threshold sensitivity. Otherwise route persistent rank losses to **B** and displaced courses to **D** under the rules below |
| Dice or R rises while P falls | Recompute the sign on high-bend routes, low-overlap alternatives and the shifted partition. Compare the actual middle-section recovery with the straight-chord result | If the P loss remains in all three checks in a triggering region, open **D**. If a check reverses or is empty, record geometry dependence or missing evidence for that region. If the parent contains encoder features, also open **G** |
| Dice or R rises while F falls or ties | Decompose gains and losses at 1%, 2% and 4%. Within the lowest quarter, check whether lost positions have fallen below the area threshold or moved outside the ±100 nm corridor | A sign reversal with area remains an area trade-off. Otherwise open **B** if rank losses outnumber displacements and **D** if displacements outnumber rank losses. On a nonzero tie open both. With no lost sites report a plateau |
| A larger support or encoder helps some regions and hurts others | First compare signs within each pitch. Then inspect the same fine fields after **S** | A loss reproduced under digital coarsening opens the paired scale intervention in **S**. Otherwise keep the observed region dependence and test the independent brightness or geometry explanation only if its trigger fires |
| W+E improves R or F but loses route accuracy or retrieval | Compare W, W+E and W+E with encoder channels rolled by half a field. Inspect the encoder-only model | If displacement removes the gain, test grid sensitivity with **G**. If the gain survives, test **N** before attributing it to aligned learned features |
| Smoothing improves R or F, and either Err rises or Q10 falls | On the same sites compare the two signed bias components, error and displacement. Locate the first lost review stage | For a placement loss run **M**. For targets present in the proposal pool but lost from the worklist run **V**. A loss already present in the selected mask returns to the search branch |
| F improves but Q10 does not, or strong marked stretches are found while some faint targets never enter the list | Count missed intervals at each proposal stage and compare the two orderings in §4.2 | A loss before proposal generation opens **T** if selected pixels were nearby. A loss after generation opens **V**. A missing search response opens **B** only if the rank-loss test above holds |
| Neither raw native method reaches any low-quarter sites in a region | Examine native maps, constant control and original input provenance, then compare the score ranks on faint and strong sites | A valid, recurring failure opens **B** even when there is no relative gain. A flat or invalid implementation goes to repair |
| A segmentation candidate improves mean development Dice over W | Add to the finalist set. Confirm once at closure under §7 | If confirmation fails, retain the failure for the investigator and use the fallback |

**Conventions for the controller.** In the trigger table, “Dice or R rises while P falls” means (Dice rises or R rises) and P falls. Apply the same grouping to F. The smoothing trigger requires improved R or F together with either increased Err or decreased Q10. A gain or loss is a strict difference in the expected direction on unrounded paired values, with Phase 4’s route-tie rounding. For the B/D split count lost low-quarter sites at 2% area. Within each region compare the two causes as mean fractions of the lost sites across fields with losses. Skip an empty stratum. In the encoder comparison a gain survives displacement if the displaced score still beats W on the triggering endpoint. A partial loss also opens G. For a review loss use the earliest stage with more lost than gained target intervals at the same review budget. Keep the other stage counts in the receipt.

For the corridor check, inspect the largest score along the same reference normal within ±250 nm. A missed site with an above-cutoff maximum outside ±100 nm is a displacement candidate. Otherwise record a rank loss. The larger window is an evaluator diagnostic. It never changes F. Use only full, in-bounds windows and preserve counts for ambiguous neighbouring structures.

### 5.3 The agent’s permitted changes

These are intervention families. The controller binds the parent, affected module, comparator and controls. D requires W moments, B requires a native branch and N requires W+E. M requires a smoothed parent, G an encoder and T or V a populated review-stage record. A failed prerequisite closes that action as inapplicable for that parent. It cannot silently introduce a new feature family. The agent implements the intervention and tests it against the parent’s interface. It can combine a supported change with a second intervention when the second observation is still present. A compound candidate must retain its immediate parent and both single-change controls for attribution. All candidates run across all four inner splits, including regions that did not trigger the question.

**D · Does broad support mix neighbouring trajectories?** On the native branch first refit W without the 500 nm mean and standard deviation. Keep coordinates, 250 nm features and the head fixed in form. If removing that support improves P and sacrifices R in the same region, compare orientation-aware and transverse pooling. Estimate local orientation from the smaller-eigenvalue direction of the image gradient structure tensor, with 20 nm Gaussian derivatives and 100 nm integration. Replace the two 500 nm square moments with moments in an ellipse of 500 × 100 nm semiaxes along the estimated direction. The matched control rotates that ellipse 90 degrees. On an eigenvalue tie use circular support of equal area in both arms. Refit both on the same coordinates. Improvement over the rotated control specifically on bends favours orientation-sensitive support. Equal improvement by both orientations points toward changing the support footprint. Declining R with improved P remains a real trade-off.

**B · Is absolute brightness controlling the ranking?** Add a locally standardized intensity channel to the native parent using its 500 nm mean and standard deviation, flooring the denominator at one grey level in original units. Compare with a matched extra channel standardized by the whole image. Keep the original channels and sampling. Evaluate on untouched fields, then apply the same frozen models to a half-contrast transformation about middle grey. Compare changes in F and R on the original fixed sites. A smaller transformation penalty plus better native faint-site reach supports robustness to this perturbation. Improvement confined to the edited input closes as transformation-specific. The edit supplies no disease label.

**S · Is a change in digital sampling sufficient to reproduce the loss?** On clean 3.377 nm images, low-pass filter and resample the same field of view to approximately 5.510 nm per pixel. Use area averaging over the new pixel cells, carry the realized pitch from the field extent, and map scores back by pixel-centre interpolation. Compare each frozen method with itself and compare the change in the candidate–parent difference. Keep original reference locations and original-image contrast. Include an identity resample and the same round trip back to the original input grid before inference. The latter keeps the information loss while restoring the model’s input grid. If the candidate loses relative to its parent only on the coarse grid, test 5.510 nm working pitch for that branch by resampling its training and inference inputs together. Fit on the original sample coordinates mapped to feature locations by physical position. Restore the output to the native grid before scoring. If both coarsened versions lose, retain the information-loss explanation. A different microscope acquisition remains a separate question.

**G · Is the encoder’s spatial grid influencing the choice?** Re-extract E after moving the tile origin by seven native pixels in each axis, mapping outputs back to the identical image coordinates. Repeat with a fourteen-pixel offset. The latter moves tile context by a whole token. Keep heads and native features fixed. Report paired changes in the interior and near tile seams separately, defining a seam band of one token around any compared core boundary. If the half-token shift reverses P in the interior while the whole-token shift preserves its direction, test averaging the aligned original and half-token score maps. If both shifts disrupt seam regions, test overlapping core inference with a 112-pixel stride and average coincident predictions. Multiple causes can remain compatible. A patch-origin intervention changes visible context as well as sampling.

**N · Is the extra feature capacity sufficient?** Replace E in W+E with the same number of standardized channels from a fixed random projection of native features through a frozen nonlinear map. Use one seeded Gaussian matrix with entries scaled by the inverse square root of the native feature count, then apply the positive part. Fit all standardization on training rows. Compare W, this expansion and W+E with identical heads. Similar gains show a simpler expansion can reproduce the observed benefit. A shortfall leaves representation, support and feature geometry as competing explanations. This control matches channel count only.

**M · Did smoothing help search but move the profile?** Keep exactly the smoothed search map. Use the unsmoothed parent as the placement map within the admitted transverse samples. Compare with smoothed placement, then with the entirely unsmoothed parent. R, F and P must be identical between the first two arms. If they move, invalidate the implementation. Lower Err at unchanged reach isolates a placement effect. Test Q10 separately because moving the sampling point can change the order in which locations are shown.

**T · Was a selected stretch lost during tracing?** Keep the score map and ranking rule. At the original 100 nm sample positions rejected solely for insufficient native tangent support, estimate the direction from the clean-image tensor in D at the proposed point. Retain the original tests for profile bounds and reject a tied tensor. Compare recovered eligible proposals, unmatched slots and Q10. Preserve the original proposals and identify each additional one. A larger list without additional retrieved targets closes as ineffective for this use.

**V · Is the ranking spending the review budget on redundant positions?** Keep the proposal pool fixed. Compare the original ranking with a first pass taking only the faintest eligible proposal per predicted chain, followed by the remaining positions in the original order. Keep the 500 nm suppression and ten-slot budget. Compare Q5, Q10, Q20 and the number of distinct reference intervals reached. If a gain comes only at twenty slots, return a budget-dependent finding. The candidate uses predicted chain IDs throughout.

### 5.4 What makes the search adaptive?

The action set depends on what has already been learned. A loss on bends can lead to removing distant support, then replacing it with directional measurements, then separating the search and placement maps if the new method displaces profiles. Another search may spend its effort entirely on proposal generation. The controller generates the child from the **actual accepted parent implementation** and a new matched control. Repeating the original seven comparisons cannot accomplish this.

The agent may choose the implementation strategy, numerical optimizations and internal tests. A new scientific intervention outside these families becomes a proposal for the investigator. It must identify the unresolved observation, a distinct prediction, a matched control, the labels consumed and incremental cost. The live search cannot authorize itself to add a label, change an endpoint or widen the admissible family after seeing a disappointing score.

## 6. Scheduling, memory and resource limits

### The experiment brief is the unit of authorization

The controller instantiates a brief from the triggering observation. The implementation agent sees only the allowed development context. Keep outer group IDs, original paths and sensitive metadata in the controller’s private record. The example below uses invented identifiers. Its parameters permit a specific change to the feature extractor. Everything else resolves to immutable records.

```yaml
search: outer-T32
experiment: D-02
question: Does pooling along the estimated course preserve bends better?
trigger_receipts: [dev-D01-T01, dev-D01-T40]
source_parent: W
prior_probe: W-without-500
write_scope: methods/native/outer_moments.py
arms: [along_500x100, transverse_500x100]
compare: [[along_500x100, transverse_500x100], [along_500x100, W]]
fixed: [split_manifest, training_rows, head_recipe, evaluator, review_budget]
primary: whole_field_dice
mechanism_check: preference_high_bend
guardrails: [R, F, P, Err, Q10]
predictions:
  orientation: along_beats_transverse_on_bends
  footprint: both_improve_over_W_without_directional_advantage
  unresolved: inconsistent_or_missing_effect
required_splits: [T01, T24, T28, T40]
new_fits: 8
on_contract_failure: quarantine
```

A valid submission is first built against fixture data. For D the test includes a rotated copy of an elongated pattern, a uniform patch, border handling and verification that both arms use identical coordinates. The arm direction must rotate with the pattern. The reflected or rotated control must differ on a non-symmetric fixture. A no-op patch cannot consume a full training allocation.

### Dispatch policy

1. **Validate and deduplicate.** Reject briefs with an unavailable reference, a forbidden change, identical predictions under every competing explanation, or an already completed equivalent test. Reuse a prior receipt only when all scientific inputs match.
2. **Reserve closure costs.** Keep sufficient capacity for the remaining fixed comparisons, outer scoring, one locked selection per search and verification of a finalist. Dispatch a paired intervention only if both arms and every required split fit inside the remaining allocation.
3. **Address the observed failure.** Identify the earliest stage responsible for the loss. A ranking change cannot recover an interval missing from the proposal pool. Use the matched controls in §5 to isolate the responsible stage.
4. **Prioritize discrimination.** Run mandatory measurement checks first, then interventions separating the greatest number of still-compatible explanations. Count pairs of explanations predicting different categorical outcomes on the declared mechanism check. Use whole-field Dice for selection. Break ties by more affected development regions, lower estimated worker time, then stable action ID. A cheap repeat of an already answered question has zero value.
5. **Update the queue.** Apply all valid results from a matched experiment together. Derive new eligible questions from §5, suppress actions whose prerequisites were contradicted, and return to step 1. A partial result never selects the better-looking arm.

For example, a geometry check predicts that an apparent reversal from interval placement will disappear under a shifted partition. Both a real support effect and a directional effect predict persistence. That check separates two of the three pairs of explanations. If it persists, the unmatched pair becomes the next question. Removing long-range support tests whether the reversal is responsive to the suspected source. The aligned-versus-transverse control then distinguishes the two remaining geometric predictions. Example predictions are design assumptions, checked against the recorded outcomes. The controller reads these predictions from the authorized brief. The agent cannot enlarge the set of explanations to inflate priority.

The proposed first allocation per outer search is **24 additional development fits**, **12 map-only experiments** and **one paired confirmation** outside those caps. Twenty-four buys six single-arm four-split refits, or three new two-arm comparisons. A rescore that uses new inference counts toward the map-only cap and actual compute. A read of existing summary tables is free. Limit each adaptive candidate to two changes from a benchmark parent, enough to test one interaction. A diagnostic probe that is discarded, such as removing 500 nm support before replacing it, adds no change to the final candidate. For a combined trial, reserve any missing single-change comparator too. These limits bound the initial investigation and can be changed before launch. At full allocation the ceiling for successful logical fits is 265 across the study, comprising 80 inner benchmark fits, 120 adaptive fits, 40 confirmation fits, 20 fixed outer fits and up to five additional locked refits. A locked procedure reuses a benchmark fit when identical. This count excludes failed attempts and describes no measured runtime.

The launch manifest must also specify elapsed-time, CPU-hour, accelerator-hour, storage and agent-token limits for the available machine. The scheduler estimates each operation from benchmark timings, logs actual usage against its reservation and releases the unused balance. A cold operation gets a bounded one-field timing job before its estimate is extrapolated. Divide discretionary capacity equally across searches to prevent activity in one revealing outcomes to another. If the protected work alone exceeds capacity, return the itemized shortfall before launching adaptive trials. No fold may be silently dropped to meet a deadline.

### What survives outside the agent context

| Store | Minimum durable record | Used for |
|---|---|---|
| Study manifest | Data digests, pitches, role assignments, frozen policy and metric versions, budget, package lock, seed schedule and encoder digest | Recreate the permitted environment |
| Experiment ledger | Search, trigger, brief digest, parent, arms, expected outcomes, actual costs, attempt numbers and terminal state | Reconstruct why an experiment ran or was skipped |
| Artifact index | Immutable hash, producer, direct input hashes, permissions, dimensions, units and storage path | Reuse valid results and invalidate descendants precisely |
| Evidence table | Per-field and per-region matched observations, eligibility, denominators, changes, controls and links to rows supporting each statement | Recompute every comparison without parsing agent prose |
| Hypothesis history | Mechanism, parent scope, predicted direction, contrary observations, unresolved alternatives, authorized next action and closure reason | Prevent repeating a failed idea under another name |

Each mechanism is scoped to the method, intervention and endpoint. For a directional prediction, record support in each eligible region with the predicted sign, contradiction for the opposite sign and ties separately. Classify as recurring support when at least two regions support it and none contradict, recurring contradiction by the symmetric rule, mixed when both signs occur, otherwise localized, tied or unavailable. Record every qualifying explanation when several predict the observation. A causal attribution requiring a control remains unresolved until that control has been evaluated. Preserve the evidence that changed the previous state.

A trial failing its scientific prediction closes its current explanation for that parent and exposes the remaining alternatives. A broken implementation supplies no scientific evidence. A corrected implementation invalidates the original receipt and all decisions that depended on it. The controller rebuilds eligible actions from valid evidence, preserving the original path in the audit history.

## 7. Which solution leaves the search?

**Use one comparison throughout.** The candidate with the highest mean development Dice across the four inner regions advances to confirmation. Include W as the fallback. Require all four regions and exclude reference-assisted variants, artificial mismatches and negative controls. Retain W on a tie with W. Resolve other ties by the lower recorded median inference time under the same timed protocol, then stable method ID. Use the ID alone when timings are unavailable or incomparable. Replay uses recorded timings.

**Keep the evidence for review attached.** For each candidate report where it lost marked tissue, deviated from the course or changed profile measurements. A candidate with a higher Dice and a worse local result remains an explicit trade-off. The agent investigates that failure under §5 while budget remains. A review-only change reuses its parent’s mask and remains a separate finding. It cannot move the parent up the segmentation ranking.

**Confirm once.** If W wins the first comparison, lock W directly. Otherwise repeat the leading challenger and W with the same second draw of training coordinates in each split, using the field seed plus 10,000. Reserve up to eight fits. Recalibrate on the corresponding training fields. Replay a saved build on a fixed development image. A failed replay triggers implementation review. If the Dice gain disappears on the second draw, report sampling sensitivity and retain W. Only a strictly positive second mean Dice difference over W confirms the challenger. A blocked challenger returns W with an explicit reason. If W itself fails, mark that outer decision blocked.

**Lock.** Commit the selected source digest, training recipe, ranking mode, seed, comparator, measurement version, evidence and outstanding concerns before outer inference. Use Phase 4’s original sampling schedule for the final refit. A fallback with no qualifying challenger is a valid selection. A budget-limited fallback is marked separately. All five searches must have immutable decisions or documented blocks before any outer report is released.

For each outer region, compare the locked method with W on the same targets. Report the five Dice differences and their equal-region mean, plus the identity of the chosen method in each group. If W is selected, the paired change is zero wherever the endpoint is defined. Report the fallback count. Keep field results, repeat views, failed trials, elapsed cost and unresolved effects visible. If any group is blocked, report only the observed subset and the missing comparison. No group receives a second selection after outer scores are known.

## 8. One investigation through the loop

The following numbers are hypothetical. T32 is sealed throughout. The controller can see T01, T24, T28 and T40.

**Observation.** W improves mean Dice over L by two percentage points. W gains six percentage points of skeleton recovery over L in T01 and four in T40. Its marked-route preference falls by eight and five points respectively. The loss persists on high bends, low-overlap alternatives and the shifted partition. In T24 and T28 the estimates tie. The controller records a recurring reversal. Removing the outer support is cheaper than implementing two new directional feature extractors, so D starts there.

**Experiment 1.** Remove the 500 nm moments and refit four times. Suppose both affected groups regain route preference and lose some of the coverage gain. The controller records the dependence on the outer support and retains two explanations. Either smaller support is enough, or the direction in which information is collected matters. The comparison has consumed four fits. Neither explanation yet justifies choosing an orientation-aware model.

**Experiment 2.** Issue the D-02 brief. The two ellipse orientations cost eight fits. Suppose both orientations improve route preference over W and tie each other on high bends. The controller closes the directional claim as unresolved and preserves the shared footprint effect. It has used 12 of 24 discretionary fits. If the along-course arm alone had won repeatedly, the orientation explanation would have gained support instead.

**Experiment 3.** Suppose both arms recover faint sites yet return fewer low-contrast intervals in the first ten positions. The evaluator finds the missed intervals already present in the unsuppressed proposal pool. The queue shifts to V. The controller compares the standard and chain-diverse rankings on the same maps and obtains the W-plus-ranking control as well. This uses no new fits. If Q10 rises equally on W, attribute the retrieval benefit to the ranking change. Compute the interaction per field as the ranking gain on the directional map minus the ranking gain on W. If only the combined method improves, retain the paired evidence for the interaction.

**Closure.** Apply §7 to the available candidates. The review ranking has no effect on the segmentation score. The unresolved directional effect remains in the report. Nothing observed on T38 or T39 influenced the three actions. When the frozen procedure is eventually scored there, its failure or success measures how the investigation transferred to that group.

## 9. Failure handling and acceptance tests

Jobs move through queued, leased, running, staged, validated and committed states. A worker writes to an attempt-specific staging path. A controller transaction checks the active lease and input hashes, commits the artifact reference, charges usage and enqueues unique children. Expired leases return work to the queue. A stale worker cannot overwrite committed evidence. Restarting reconstructs the queue from the ledger. Invalidation walks direct dependency edges.

Retry an infrastructure interruption once from the last validated parent. Permit one repair of a reproducible candidate defect with the same scientific brief and a fresh source digest. Quarantine a repeated failure and finish independent work. A failure in shared geometry, split integrity or scoring blocks all dependent decisions until corrected. A label exposure retires the affected search revision and its descendants. Reusing the same exposed context would preserve the leak.

The following tests belong to Phase 6. Run them with generated fixtures before consuming the study budget.

| Injected condition | Required observable behaviour |
|---|---|
| Worker requests a sealed mask, another search’s receipt or an evaluator write | Access denied and logged. No score released to that worker |
| A training manifest includes T11 while T01 is sealed | Job rejected before fitting, including any cached state derived from that partition |
| Candidate submits the reference mask, an empty mask and a strict subset on marked fixtures | Perfect Dice for the exact match, zero Dice for the empty prediction and reduced recall for the subset. A ranking-only patch leaves Dice identical |
| Constant score and position-only control | Constant R equals the selected fraction and P equals one half. A high route score from location alone cannot bypass whole-field and worklist evaluation |
| Perfect reference mask, smoothly displaced copy and a bridge across a known gap in a fixture | Correct ordering of displacement error on shared sites, recorded bridge and loss of the original gap. The fixture tests scoring behaviour |
| A method omits its hardest sites | Coverage and lost-site counts change, common-site errors use their actual denominator and empty shared sets remain undefined |
| Same search map with a changed placement map | R, F and P remain unchanged. Placement and downstream ranking may change |
| A scorer reads the reference before the proposal list is sealed | Review evaluation rejected. Changing reference labels after sealing must leave proposal bytes unchanged |
| A trigger fires twice after a restart, or a late worker submits an old lease | Exactly one child per scientific brief, with one committed result and an audit entry for rejected submissions |
| The second experimental arm would overrun the budget | Neither arm launches. Preserve the unanswered contrast and reservation shortfall |
| Two scripted evidence histories share the first observation but differ on the matched control | Removing outer support regains P and costs R in two groups in the first history, opening the directional comparison. In the second, P never recovers and the directional comparison stays closed. Both can be replayed from receipts alone |
| All challengers fail or a confirmation reverses the Dice gain | W is locked with the precise fallback reason. No new tuning after release |

A search closes when its admissible questions are exhausted, remaining experiments exceed the unreserved budget, an indispensable observation is absent, or an unrecoverable dependency blocks progress. The closure report distinguishes these reasons. Every unresolved question names the experiment or observation that could change the conclusion.

## 10. Deliverables from a completed study

- **A reproducible method comparison.** Fixed benchmark results and outer policy results in separate tables, with paired field effects, region weights, sensitivity analyses, repeat behaviour, method identities and cost.
- **A finding for each research question.** Which intervention changed search, following a bend or retaining faint stretches? Which effect survived its matched control? Which result depended on a single region, an area budget or the training sample? Link each finding to the evidence and strongest counterexample.
- **A reader-facing worklist.** For each proposed location retain the original field and coordinates, predicted direction, calibrated transverse samples, rank, competing route where available, repeat correspondence and the reason the point was included. Keep model-derived locations separate from evaluator-only annotations.
- **A precise request for the next reference.** Where evidence cannot distinguish a true interruption from poor visibility or switching interfaces, return the affected locations together with independently sampled comparison stretches. A future reader study would collect identity, visibility and finding separately. Its sampling design must also cover locations that every algorithm missed.

The operational result is a durable account of which changes helped, where they failed, what the agent tried next and why further work stopped. The investigator can replay each decision without trusting the agent’s narrative or rerunning a training job.
