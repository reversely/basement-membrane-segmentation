# Basement membrane research journal

Start with the [research map](research-map.md) to follow one question through
its controls, measurements, counterexamples and next decision. This page keeps
the original chronology. Each entry links back to the relevant threads.
The [controller journal](cycles/journal.md) continues with measured releases,
investigator decisions, repeated draws and five-region assignments. The
[dashboard](http://127.0.0.1:8765/journal) combines both records.

## 2026-12-16 · Original benchmark | Establishing the reference

**Result** · [Wider native support](threads/native.md) · [Benchmark and training draws](threads/reproduction.md) · `native01`

Can a model trace the basal lamina across magnifications without losing the course a reader needs to measure? We evaluate both questions against the same human lung TEM fields. Whole-field Dice, precision and recall quantify overlap with the drawing. Route, placement and review measurements help explain why overlap changed.

### Design

The nine drawn fields belong to five overlap groups. Related images stay together. A held-out region with three drawings has the same weight as a region with one. The evaluator averages fields within each group before averaging groups. Images come from a small, overlapping collection. The five groups do not represent five independent patients.

### First result

The short-range method L uses pixel intensity and local means and standard deviations at 50 and 100 nm. W adds 250 and 500 nm. In native01, broader support raised mean Dice from 9.10% to 16.36%. Precision rose from 4.89% to 10.62%, while recall fell from 83.15% to 38.57%. The wider model removed many extra predictions but also lost marked tissue.

### Evidence

artifacts/reports/native01/results.json contains the field-level counts. Phase 4 defines the exact tied-score training sweep. All test fields use the threshold chosen from the training regions.

## 2026-12-16 · Original benchmark | Adding frozen image features

**Result** · [Frozen features and local context](threads/encoder.md) · `native02`

The next question was whether image features learned before this study could distinguish the membrane from adjacent dark structures. The encoder-only method E reached 40.41% mean Dice. Concatenating W with E reached 41.04%. The 0.63 percentage point mean difference hides two regional reversals.

### What changed

The team held the sampled coordinates and logistic head recipe fixed. The frozen ViT-S/14 operates on reflected tiles of 448 pixels with 224-pixel cores and a 112-pixel border. Only the 18 by 18 token neighborhood needed by each core is cached. This avoids materializing a full-resolution feature vector for each pixel.

### Counterexamples

W+E gained 1.48 points over E in T01, 2.48 in T24 and 1.40 in T40, using the rounded published values. It lost 0.46 in T28 and 1.75 in T32. These released outer results describe the baseline. Follow-ups must be authorized independently within each development search.

### Recovery and cost

The first machine stopped at its disk reserve after three committed fits. The controller resumed from the ledger and finished all 20 fits. The recorded worker total was 285.04 wall seconds and 281.97 CPU seconds, excluding frozen feature extraction. The longest head optimization took 136 iterations.

### Evidence

artifacts/reports/native02/ contains receipts, fitted numeric states, result tables and explanatory summaries. The detailed history is in docs/progress/native02-and-agent-boundary.md. The saved benchmark measures agreement with supplied drawings. It cannot establish a challenge-wide rank.

## 2026-12-16 · 19:59 ET | Moving the experiment to Windows

**Setup** · [Benchmark and training draws](threads/reproduction.md) · `transfer01`

The checkout lacked the original machine’s local data, frozen tokens and full score maps. The first task was to make the same input and model identities verifiable before scoring anything on the new host.

### Problems encountered

Git line-ending conversion changed the working-tree bytes of the original documents and encoder source. Each original was checked against Git and the recorded digests before restoring the exact bytes. Checkout attributes now preserve them. Unix-only file locks and process accounting also prevented test collection on Windows.

### Repairs

The controller now uses OS-owned locks and scopes stale-worker recovery to the study. Python’s HTTPS client failed certificate-chain validation on this machine. The Windows downloader uses the system trust store and still checks every downloaded array or weight file against the pinned digest.

### Evidence

All 22 NeXus files passed verification. The export includes nine drawn fields and four repeat acquisitions. The official checkpoint and nine newly extracted feature caches passed their checks. The local inventory is .nomad/inputs/nomad/verified-inventory.json. Changes 10e9f0e and f165866 preserve checkout bytes and add Windows support.

## 2026-12-16 · 20:03 ET | Reproducing the saved models

**Result** · [Benchmark and training draws](threads/reproduction.md) · `transfer01`

Run transfer01 regenerated 36 field-method predictions from the 20 saved heads. All four mean Dice values matched the original report to two decimal places. The comparison used the saved thresholds and did not spend another fit.

### Reproduction contract

Each receipt must match the method, fold, exact training set, validation set and saved-state digest. The inference path reads the clean native array, computes a finite float32 map, and writes the score artifact before opening its validation drawing. The monitor renders reduced previews. Scores use all 2048 by 2048 pixels.

### What differed

Twenty-four comparisons had identical counts and metrics. Twelve encoder-based results differed slightly. The largest absolute Dice change was about 0.00117 percentage points on T11 with E. We did not isolate the numerical cause. Treat this as a successful aggregate reproduction with small field differences.

### Inspect

Select transfer01 in the monitor, then choose the T01 group and compare E with W+E on T11. Read the original, prediction and error layer side by side. The field differences live in artifacts/reports/transfer01/differences.json. Revision 3fc1f38 adds the reproduction command.

## 2026-12-16 · 20:06 ET | Starting independent regional searches

**Design** · [Benchmark and training draws](threads/reproduction.md) · [Frozen features and local context](threads/encoder.md) · `inner01`

Run inner01 reserves a different outer group in each of five searches. Within each search four folds alternate the validation group. L, W, E and W+E use the other three regions for fitting and threshold calibration. The opening comparison therefore requires 80 real fits.

### A concrete split

With T01 sealed and T24 validating, the held-out field is T26. Training uses T28, T38, T39, T44 and T46. We checked that the four method receipts contain identical training coordinates. The sampling rule draws 4,096 painted and 4,096 unmarked pixels per training field, using the field number as the seed.

### Guardrails

The evaluator rejects missing or foreign fields, incorrect shapes, nonfinite predictions and mismatched partitions. Mechanism analysis checks the receipt and map digests and requires complete paired folds. The worker runs trusted built-in operators. Windows isolation for arbitrary submitted code remains unverified, so the full adaptive launch is still blocked.

### Evidence

Revision 4d10300 introduced the native development controller. The local ledger is .nomad/inner01/ledger.sqlite. Each job key records its phase, sealed group, validation fold, method and seed offset. The development panels omit paired mean changes until all four validation folds are present.

## 2026-12-16 · 20:12 ET | Testing whether smoothing helps

**Design** · [Smoothing and profile placement](threads/smoothing.md) · `inner01`

With T01 sealed, 50 nm smoothing reduced W+E Dice by 2.62 points and faint-site reach by 14.04 points. At 100 nm the Dice loss grew to 7.79 points. Both scales lost recovery. This search gave no support for using either smoothed W+E map to recover more of the marked course.

### Controlled comparison

Gaussian widths are expressed in nanometres and converted using each image’s calibrated pitch. Each transformed map gets its own threshold from training fields only. The unmodified score map is retained. At 2% selected area, recovery measures selected reference skeleton pixels and faint-site reach measures the lowest contrast quarter of eligible profile sites.

### Why Dice alone can mislead

For W, the 50 nm map gained 0.16 Dice points but lost 4.40 recall points, 5.91 faint-site reach points and 7.40 route-preference points. The score improvement coexisted with worse local evidence for review. The placement gate asks whether recovery or faint-site reach improved while placement error increased in at least two regions.

### Evidence

Results are saved by sealed group and parent in .nomad/inner01/smoothing/. Raw profile records retain site IDs. The entry below at 20:20 documents a correction to placement pairing. The Dice and recall figures above were unaffected.

## 2026-12-16 · 20:14 ET | Testing magnification without changing the tissue

**Design** · [Pixel pitch versus information loss](threads/sampling.md) · `inner01`

W+E beat E in three development regions of the T01 search and lost in T32. That sign change opened the digital sampling probe. The question was whether changing pixel pitch on the same image could reproduce the relative loss.

### Intervention and controls

Fine fields at about 3.377 nm per pixel were integrated over output pixel cells at approximately 5.510 nm. The actual pitch follows from the field extent. The model sees either the original input, the coarser grid, or the coarse image mapped back to the original grid. Score maps return to original pixel centres before evaluation. The identity path must reproduce the original map exactly.

### Finding

In the T01 search the W+E advantage over E increased after coarsening in both eligible regions. In the T24 search the relative loss in T40 persisted after returning to the original grid. That observation is consistent with lost image information. Neither search showed two regions with a loss specific to the coarse working grid.

### Evidence

Revision cd18051 adds the probe. Per-field scores, identity checks, realized pitch and fold effects are in .nomad/inner01/sampling/. Digital resampling does not recreate a different microscope acquisition.

## 2026-12-16 · 20:16 ET | Checking the source of recognition gains

**Diagnosis** · [Wider native support](threads/native.md) · [Local brightness on native features](threads/brightness.md) · `inner01`

The evaluator compares low-contrast losses against the same reference normals. A missed location may have a strong response outside the allowed corridor, or the response may have fallen below the area cutoff. Those explanations call for different next experiments.

### Discriminators

The main corridor extends 100 nm to each side. The diagnostic extends 250 nm without changing the original reach score. The evaluator rechecks losses at 1%, 2% and 4% selected area. It also checks bent routes, low-overlap reflections, a shifted partition and straight chords.

### Negative controls

The constant map checks fractional tie handling and route ties. Separate controls use distance from image centre, intensity and low gradient. A half-field shift of the complete map checks spatial dependence. A second control rolls only the encoder contribution of W+E after verifying exact reconstruction of the unshifted prediction.

### Decision

In T01, W lost route preference against L in T32 even after the geometry checks. That is one development region. It did not meet the two-region rule for a directional refit. The records under mechanisms/ and controls/ preserve the competing explanations. Revisions 79396d6 and 3f4d8bd implement these tests.

## 2026-12-16 · 20:20 ET | Correcting the placement comparison

**Correction** · [Smoothing and profile placement](threads/smoothing.md) · `inner01`

The first calculation compared median error on the sites reached by each method separately. That mixed changes in site selection with changes in placement. Phase 5 requires both medians to use exactly the same sites.

### Correction

The analysis was stopped, and the affected results were set aside. The revised evaluator matches site IDs, checks identical reference contrast, keeps jointly reached sites and subtracts the two medians. With no common site, the error is unavailable. The field stays in the denominator policy and no zero is imputed.

### Effect on interpretation

For T01 with W+E at 50 nm, the estimated error change fell from 0.648 to 0.054 contrast units. At 100 nm it fell from 3.249 to 2.398. No placement test was triggered in the first two searches after correction. The corrected reports retain the previous result digest and shared-site counts. Revision 7ad9af8 includes a regression test.

## 2026-12-16 · 20:21 ET | Comparing repeated acquisitions

**Result** · [Repeat-view stability](threads/repeats.md) · `transfer01`

All four translated pairs matched the expected counts of eligible original and reflected routes. W+E reached the same reference sites at substantially different rates across pairs. Separate reporting matters because the image content and registration differ.

### Joint reach

T11 to T13 reached 24 of 238 shared sites. T17 to T18 reached 39 of 270. T26 to T25 reached 316 of 652. T44 to T45 reached 112 of 607. The four eligible route counts were 3, 3, 8 and 9. Each route table distinguishes two original choices, two reflections and every combination involving ties.

### Limits

The four translations span three overlap groups. Registration error contributes to all paired contrast differences. These figures measure repeatability under the registered views and do not diagnose anatomical disruption.

### Evidence

The repeat evaluator reuses each frozen head and threshold. It computes reach on the fixed-area maps. The local score maps and four JSON reports live under .nomad/transfer01/repeats/.

## 2026-12-16 · 20:25 ET | Evaluating ten review positions per field

**Design** · [Finding faint stretches for review](threads/retrieval.md) · `inner01`

Across nine fields the evaluator defined 55 low-contrast target intervals. W+E retrieved 11 of them using contrast order and 11 using score order. A chain-diverse first pass retrieved 10. These are pooled target counts, separate from the field-level Q10 values and the segmentation score.

### How the list is formed

The proposal stage thins pixels strictly above the 2% cutoff, walks chains and samples every 100 nm. It estimates local directions, rejects insufficient support and chooses admitted profile positions. It seals the proposed coordinates, normals, flanks and orderings before the scoring stage reads the drawing.

### What counts

The evaluator matches each proposal to the nearest unused eligible interval within 100 nm of its middle section. A high-contrast match or unmatched proposal still consumes a slot. Prefixes are scored at five, ten and twenty positions. A missed interval cannot be interpreted as an anatomical gap.

### Consequence

The pooled counts give no evidence that contrast sorting alone improved W+E retrieval over score sorting. Determine where targets first disappear before changing tracing or ranking. The development and fixed comparisons are stored separately. Revision d51045f adds the review worklists and deterministic matching.

## 2026-12-16 · 20:28 ET | Completing the 80 development fits

**Result** · [Frozen features and local context](threads/encoder.md) · [Wider native support](threads/native.md) · `inner01`

All five searches completed their four validation folds. W+E led four searches. E alone led the T01 search by just 0.069 percentage points. These are development results, so they cannot establish improvement over the 41.04% held-out benchmark.

### Regional results

With T01 sealed, E scored 36.719% versus 36.651% for W+E. With T24 sealed, W+E scored 35.134% versus 34.628% for E. With T28 sealed, W+E scored 37.280% versus 36.540% for E. With T32 sealed, W+E scored 41.011% versus 40.121% for E. With T40 sealed, W+E scored 37.211% versus 36.767% for E. The group named here is excluded from both training and validation.

### Accounting

The 80 committed first-draw workers used 1,364.37 summed wall seconds and 1,748.19 CPU seconds. These totals exclude preprocessing, control experiments and the second draw. Each worker recorded its training coordinates, fixed threshold, head digest and validation fields. No first-draw failure was recorded. All 144 development field-method results have review lists.

### Where to verify

The complete numerical record is in artifacts/reports/inner01/inner-receipts.json. Compare coordinate digests within a fold. The review export preserves each ordered proposal, both flanks, the predicted orientation, competing matches, exclusions and retrieval prefixes. Raw maps remain local.

## 2026-12-16 · 20:31 ET | Starting a fresh training draw

**Design** · [Benchmark and training draws](threads/reproduction.md) · [Frozen features and local context](threads/encoder.md) · `inner01`

The five searches produced five comparison plans. Each leading challenger is being retrained against W using a second sample of the training pixels. This checks whether the direction of the improvement survives a different draw.

### What advanced

E advanced with T01 sealed. W+E advanced in the four other searches. Both 50 nm and 100 nm smoothing reduced W+E Dice in every search. No grid-specific loss recurred in two development regions of the same search. The T40 search had one such loss in T01, which is insufficient to open a fixed-pitch refit.

### Decision rule

Each pair must cover all four folds. The second seed adds 10,000 to the field number, and W and its challenger must use identical coordinates distinct from the first draw. The frozen first-draw head is replayed on a development image. The challenger needs a strictly positive second mean Dice difference against W. A tie or reversal retains W. Review scores cannot promote a segmentation candidate.

### Limits

The comparisons cover the implemented built-in candidates. This stage does not certify the untrusted coding-agent boundary or every Phase 5 mechanism. A second-draw gain over W is different from beating W+E on an independent test. The monitor keeps outer selection sealed.

## 2026-12-16 · 20:40 ET | Where faint stretches disappear

**Diagnosis** · [Finding faint stretches for review](threads/retrieval.md) · [Orientation on short chains](threads/tracing.md) · `inner01`

With W+E, 80 faint targets were close to a valid proposal but lost to suppression or the ten-position budget. Another 77 had no selected pixel nearby. Changing the ranking alone leaves that second group out of reach.

### How the counts were checked

The 144 development worklists use 55 distinct low-contrast intervals. Each is evaluated in four different training contexts per method. The 220 observations per method overlap and cannot be treated as independent examples. These are counts of interval appearances, separate from the field-level Q10 fraction.

For each appearance the evaluator checked the strict 2% pixel selection and then the full proposal pool within 100 nm of the middle polyline. It continued greedy 500 nm suppression to exhaustion to separate removal by a neighbor from a low rank. Every first twenty had to reproduce the sealed list exactly. The counts of assignments at five, ten and twenty had to reproduce the original evaluator for each ordering.

### What the interventions changed

In contrast order W+E retrieved 45 of 220. Of the other 175, the first loss was search for 77, tracing for 18, suppression for 37 and ranking for 43. None was lost to a competing assignment in the first ten. E alone retrieved 38. Every interval E retrieved and W+E lost was suppressed or ranked outside the budget. None of those reversals implicated tracing.

The chain-diverse first pass retrieved 44 with W+E. It gained no targets on balance in any of the five searches at ten slots. Score order retrieved 47, but the apparent advantage varied sharply. With T01 sealed it retrieved eleven against five in contrast order. With T32 sealed it retrieved seven against eleven. There is no consistent winner here. Review ordering leaves the segmentation map unchanged.

### Evidence and next decision

The per-interval record in artifacts/reports/inner01/retrieval-evidence.json preserves the first surviving rank and assigned rank separately. The paired losses support examining the review budget. They give no evidence for changing the tangent estimator to explain losses from adding W to E. Keep the failed ranking test visible alongside the successful segmentation comparisons.

## 2026-12-16 · 20:44 ET | All five challengers beat W on a fresh sample

**Result** · [Frozen features and local context](threads/encoder.md) · [Benchmark and training draws](threads/reproduction.md) · `inner01`

The 40 confirmation fits finished. Each challenger beat W in each of its four development regions. Mean Dice gains ranged from 19.45 to 24.19 percentage points. The strongest reproduced five-region benchmark remains W+E at 41.04% Dice.

### What was held constant

Each search set one region aside. Within the remaining four, each validation region took its turn while the other three supplied training pixels and threshold calibration. The second draw changed the random seed by 10,000. Training coordinates matched across the two arms of every pair and differed from the original draw. Fields count equally within region, then regions count equally. The twenty comparisons reuse tissue across searches.

### Results by sealed region

T01 sealed · E reached 36.88% Dice against 17.43% for W. Precision reached 32.52% and recall 49.23%. On the first draw E led W+E by only 0.068 percentage points. The second draw compared E with W, so it leaves the narrow head-to-head difference unresolved.

T24 sealed · W+E reached 33.74% Dice against 12.80% for W. Precision reached 32.56% and recall 45.54%. Its smallest regional gain was 13.35 percentage points in T40.

T28 sealed · W+E reached 37.05% Dice against 16.83% for W. Precision reached 32.20% and recall 49.72%. This search had the largest mean recall improvement, 12.13 percentage points.

T32 sealed · W+E reached 42.40% Dice against 18.33% for W. Precision reached 43.37% and recall 46.07%. That 42.40% uses a different set of validation regions from the five-region benchmark. It cannot establish a new record.

T40 sealed · W+E reached 37.93% Dice against 13.74% for W. Precision reached 36.34% and recall 47.53%. The smallest gain across its four regions was 20.45 percentage points in T32.

### What remains open

The saved first-draw model reproduced its prediction exactly on T26 for the T01 search and on T05 for each other search. The portable confirmation receipts and evidence under artifacts/reports/inner01 allow the partitions, coordinate digests, decision rule and regional gains to be checked without the local image store. No adaptive outer score has been released. A claim of improvement over the fixed benchmark still requires a controlled challenger and an independently evaluated, locked procedure.

## 2026-12-16 · 20:48 ET | More review positions crowded out faint targets

**Decision** · [Orientation on short chains](threads/tracing.md) · [Finding faint stretches for review](threads/retrieval.md) · `inner01`

Using the image to estimate direction on short chains added 1,592 eligible proposals across 44 field comparisons. Ten-slot retrieval fell from 55 hits to 49. At twenty slots the total rose from 80 to 83. Keep the original ten-slot method.

### Why this test opened

The earlier E versus W+E comparison found no losses attributable to tracing. A separate Phase 5 question concerns gaps within one method. Can a field yield strong marked stretches while faint ones have selected pixels within 100 nm but no valid proposal there? For this probe a strong stretch meant an interval in the highest quarter by contrast, matched in the original first ten. Eight fields across six search and method combinations met both conditions. Each trial covered all four validation regions of its search.

### What changed

At predicted chain samples with fewer than seven native points within 175 nm, the trial estimated orientation from the clean image. It used 20 nm Gaussian derivatives and 100 nm integration. It rejected tied directions and retained profile boundary checks. A chain with enough points but ambiguous orientation remained excluded. Each original proposal had to survive unchanged in the expanded pool. Both lists used the same score map, contrast order and 500 nm suppression. The expanded list was sealed before scoring against the drawing.

### Why the review budget matters

No trial improved mean Q10. E with T24 sealed, W+E with T28 sealed and E with T40 sealed tied their original scores. With T32 sealed, E fell 6.60 percentage points and W+E fell 6.25. With T40 sealed W+E fell 11.49 points at ten slots yet gained 9.72 at twenty. These changes weight fields equally within region and then regions equally. The raw totals above count repeated observations.

Unmatched positions at ten slots increased from 285 to 302. The observations are compatible with added positions outranking useful ones. An unmatched location has unknown tissue identity. A reader would have to assess those locations before drawing any conclusion about pathology. The score maps and segmentation metrics did not change.

### Inspect the result

In the monitor select inner01, T24 sealed, the inner benchmark and E on T05. Toggle image orientation under Review positions. The pool grows by 46 while the number of low-contrast hits at ten remains zero. The added positions are marked in the ranked list when they enter the chosen budget. The full results are in artifacts/reports/inner01/tangents-evidence.json.

## 2026-12-16 · 21:02 ET | Reopening the recall losses

**Diagnosis** · [Wider native support](threads/native.md) · [Local brightness on native features](threads/brightness.md) · `inner01`

The first investigation flagged higher Dice with lower recall and stopped before tracing those losses. Completing that check opened a brightness comparison in all five searches for W. With T40 sealed the same pattern also recurred for W+E against W.

### How the diagnosis works

The evaluator reproduced all binary mask counts from each training-calibrated threshold, including both smoothing scales. Across 36 validation field evaluations it marked every gain and loss on the drawing. At each eligible reference centre lost by the calibrated mask, it asked if the candidate reached the stretch within 100 nm at a fixed prediction area. A recovered site indicates threshold sensitivity. A site neither arm reached at that area gives no paired evidence for a loss of reach.

When only the parent reached a site, an above-cutoff response within 250 nm but outside the original corridor counts as displacement. Otherwise the site lost rank. For the brightness test the evaluator took the mean fraction due to rank among fields with persistent low-quarter losses at 2% area. It retained the 1% and 4% readings and the exact site positions separately. Each comparison requires at least two qualifying regions in the same search to refit.

### The next comparison

W versus L qualified in two regions per search except with T32 sealed, where three qualified. W+E versus W qualified in T24 and T28 with T40 sealed. E alone has no native branch for this intervention. The test adds one image channel using either local or whole-image standardization, keeping the drawing, folds, pixel draws and head recipe fixed. A smaller penalty under half contrast plus improved faint reach on untouched images would support the brightness explanation. Native Dice, precision and recall determine segmentation performance.

The original confirmation was limited to the candidates already evaluated. These additional development comparisons do not change that historical record. The paired field summaries are in artifacts/reports/inner01/losses-evidence.json.

## 2026-12-16 · 21:15 ET | A small Dice gain with fewer painted pixels recovered

**Result** · [Local brightness on native features](threads/brightness.md) · `inner01`

All 40 native brightness fits finished. Local scaling improved mean development Dice over W in five of five searches. Recall fell in all five. The gain was largest with T01 sealed and smallest with T24 sealed.

### Matched results on untouched images

With T01 sealed, local scaling reached 17.77% Dice, 11.48% precision and 40.08% recall. W had 17.05%, 10.66% and 43.33%. The additional channel traded 3.26 percentage points of recall for a 0.72 point Dice gain.

With T24 sealed, local scaling reached 12.85% Dice against 12.78% for W. With T28 sealed it reached 17.06% against 16.87%. With T32 sealed it reached 18.34% against 18.26%. With T40 sealed it reached 14.03% against 13.65%.

### What global scaling tells us

The same-sized whole-image control reached 17.35%, 11.91%, 16.22%, 17.11% and 12.70% in that order. The local channel beat it throughout. Each comparison held the 4,096 painted and 4,096 unpainted training pixels per field fixed across arms. These searches overlap, so the five results describe transfer across different training splits of the same small collection.

### What would count as an improvement

The native branch still trails W+E. The next trial uses W+E itself as the parent where the original recall loss recurred. It keeps nine native features and all 384 frozen encoder features, adding one standardized channel. Its two arms share both training coordinates and feature identities. The half-contrast check will distinguish resistance to contrast change from a native mask trade-off.

## 2026-12-16 · 21:18 ET | The local channel lost its advantage alongside the encoder

**Result** · [Brightness with the encoder](threads/joint-brightness.md) · `inner01`

In the search with T40 sealed, mean Dice reached 37.175% with local scaling, 37.278% with global scaling and 37.211% with W+E. Local scaling did not improve the strongest parent. The small gain for the matched global control came with 1.35 percentage points less recall.

### Development results

Local scaling changed Dice relative to W+E by −0.015, −0.156, +0.042 and −0.015 percentage points in T01, T24, T28 and T32. It reached 37.11% precision and 46.21% recall. Global scaling changed Dice by +0.021, +0.063, +0.215 and −0.033 points respectively. It reached 37.76% precision and 44.79% recall. W+E had 37.19% precision and 46.14% recall.

### Implementation checks

All eight fits committed. The fit process standardized training rows and calibrated on the three training regions. A separate process received the numeric model and clean validation fields. The controller checked feature-cache identities against W+E and compared training coordinates exactly. The added feature was tested on T26 against a direct calculation. During calibration, dense predictions at all sampled points had to agree with direct model scoring within absolute and relative tolerances of 0.00002. These processes executed trusted built-in code.

### Remaining uncertainty

The observed differences could reflect calibration or the training draw. The same tissue appears in multiple splits. This one development comparison gives no independent evidence of a new benchmark. The original W+E confirmation used a different training draw from these new arms. Keep its outcome separate. The robustness test next reloads the original and changed models, requires exact predictions on the unedited fields and then measures the effect of halving image contrast with all thresholds frozen.

## 2026-12-16 · 21:25 ET | The brightness effect depends on the parent

**Decision** · [Local brightness on native features](threads/brightness.md) · [Brightness with the encoder](threads/joint-brightness.md) · `inner01`

All 43 field comparisons completed. On the native model, local scaling reached more faint sites than global scaling on untouched images in every search. The advantage under reduced contrast varied. With encoder features, the local channel gave no mean gain in faint reach or retention.

### What the contrast check measured

Every saved head had to reproduce its native score array exactly. The evaluator halved contrast about 127.5 grey levels, rounded to the closest 8-bit level, then reused the training threshold and the original reference sites and strata. It re-extracted the frozen encoder features for each changed image. For retention it subtracted the local-versus-global difference on the original from the same difference on the edited image. A positive value means the local method lost less reach or gained more under the edit.

### Results

For W, the local advantage in faint reach was 2.02, 1.45, 3.96, 2.03 and 2.21 percentage points with T01, T24, T28, T32 and T40 sealed. The retention differences were +3.11, −2.15, +3.66, +5.26 and +3.22 points. The T24 case challenges an explanation based solely on improved resistance to contrast changes.

For W+E with T40 sealed, local versus global gave −0.016 points of native faint reach and −0.844 points of retention. Against W+E itself, local scaling lost 0.429 points of native faint reach while global scaling lost 0.413. The small Dice gain for global scaling therefore came with both a recall cost and a loss in this local measurement. Replay reconstructed all six paired plans and their effects.

## 2026-12-16 · 21:28 ET | Did improved reach help a reader?

**Result** · [Finding faint stretches for review](threads/retrieval.md) · [Local brightness on native features](threads/brightness.md) · `inner01`

The review evaluator scored 86 additional field and method combinations. Across the five overlapping searches W retrieved one faint interval appearance in ten slots per field, local scaling two and global scaling four. With the encoder and T40 sealed the corresponding counts were nine, eight and ten. An improvement in reach with a supplied normal does not guarantee a useful review position.

### Failure and recovery

Scoring finished, then Windows denied replacement of the progress file during concurrent reading. The status history had retained the failure. The monitor now reads only complete lines in the append-only event log. The retry checked the existing sealed proposal pools and completed all 230 development traces. No fitting or regeneration of the accepted worklists was necessary.

## 2026-12-16 · 21:29 ET | Separating token alignment from tile context

**Design** · [Patch origin and seam errors](threads/grid.md) · `inner01`

With T01 sealed, W+E gained recovery and faint reach in T40 while retrieval in ten slots fell 12.5 points against W. With T28 sealed, W+E gained both coverage measures in T40 while route preference fell 2.37 points. These are two separate one-region signals. Each permits a frozen within-image probe.

### Why the grid test opened

Both searches lost the coverage advantage when the encoder channels were moved by half a field. The earlier alignment check had considered route loss alone. Including retrieval adds the T01 search. Displacement erased both gains in both searches, leaving no surviving gain to justify the extra-capacity refit there.

### Decision before scoring

Move the core grid forward by seven and fourteen native pixels in both axes. The partial leading core must also use reflection about the original image boundary. Keep the heads, training thresholds and native branch unchanged. Use the union of one-token bands along the internal boundaries of all three grids. A route counts as interior only if both middle sections used for scoring lie wholly outside those bands, including bilinear sampling support.

Compare joint route preference with W within each region. Opposite nonzero signs for the original and seven-pixel interior effects, together with the original sign at fourteen pixels, open averaging of the original and seven-pixel predictions. Lower seam preference than the original at both shifts opens overlapping inference with a 112-pixel stride. Preserve missing subsets. The shifts also change image context, so even a positive result cannot establish token alignment as the sole cause.

## 2026-12-16 · 21:40 ET | Both tile shifts lost seam routes in T32

**Result** · [Patch origin and seam errors](threads/grid.md) · [Overlapping encoder tiles](threads/overlap.md) · `inner01`

With T28 sealed, the seven-pixel shift reduced route preference along seams by 5.56 percentage points in T32. The fourteen-pixel shift reduced it by 1.39 points. This was the only region in either search with losses at both shifts. Neither search produced the interior sign reversal needed to authorize averaging shifted maps.

### What was compared

The inner01 run extracted 18 shifted feature sets in 580 seconds. With T01 and T28 separately sealed, the evaluator tested 14 image appearances in 60 seconds. All 28 unshifted encoder and joint predictions reproduced their original score maps exactly. The evaluator also rechecked the original Dice, precision, recall, recovery, faint reach and route preference before accepting each comparison.

### How much evidence supports the signal

In T32 the drawings supplied nine seam routes in T38 and twelve in T39. The joint advantage over W on the five and eight interior routes was 35.00 points originally, then 22.50 and 28.75 points. With T01 sealed the same images lost 4.17 points at seven pixels and tied at fourteen. A different training partition can change the answer. The observations do not replicate across independent regions.

### Test authorized before scoring

For the T28 search only, keep each original W+E head and use a 112-pixel stride between 224-pixel cores. Average coincident scores on the original image grid. Recalibrate the threshold on that fold’s training fields. Test the frozen intervention across all four validation regions, including the three that did not trigger it. Compare with W+E and with W. Look first for improved seam preference on exactly the original routes in T32, then inspect interior preference, Dice, precision, recall, recovery, faint reach, placement and retrieval. A seam gain with a loss elsewhere would be a trade-off. The shared feature cache may reuse identical inputs across training splits. No T28 image enters this comparison.

## 2026-12-16 · 21:52 ET | Distinguishing narrower masks from lost courses

**Diagnosis** · [Wider native support](threads/native.md) · [Local brightness on native features](threads/brightness.md) · `inner01`

The local brightness channel increased native Dice and reduced recall in all five searches. The next check follows lost painted pixels and sampled sites back to the same locations on the original image. It uses all 43 local-scaling comparisons in inner01, including the separate joint experiment. These are repeated uses of nine fields.

### What the evaluator can distinguish

If a position disappears from the calibrated mask but still has a high-ranking response within 100 nm at equal area, the training threshold may explain the loss. If a previously reached low-contrast position disappears, the evaluator looks within 250 nm along the same normal. A response above the cutoff beyond 100 nm indicates possible displacement. Otherwise it records a rank loss. A nearby structure is an alternative explanation. Record the original component, route and bend alongside the position and compare selection at 1%, 2% and 4% of image area.

### Controls and accounting

Compare local scaling with global scaling and the unmodified parent. In the joint experiment compare with W separately. Reconstruct each review assignment from its original sealed proposal list. For every gained or lost target record where its counterpart stopped. A repeat measurement of an existing score consumes evaluator time and storage. It adds no model fits or prediction passes.

### Verification while extraction runs

For T05, all encoder cores shared with the original 224-pixel grid had identical feature arrays. Directly interpolating the feature channels and applying the saved classifier at corner, edge and interior locations agreed with projecting the channels first and averaging the coincident predictions. On T26, independent evaluation reproduced the W and W+E binary scores and assignments for all three worklist orders.

## 2026-12-16 · 21:55 ET | What happened to the faint sites that left the mask?

**Diagnosis** · [Local brightness on native features](threads/brightness.md) · [Brightness with the encoder](threads/joint-brightness.md) · `inner01`

All 43 field comparisons finished in 156 seconds. Across seven native region comparisons with increased Dice and decreased recall, 91 low-contrast site appearances left the calibrated mask. At both 1% and 2% area, neither W nor the new method had reached any of those sites. At 4%, local scaling reached two. The other 89 stayed outside both methods’ reach.

### How to interpret this

The calibrated masks and the highest-ranked 2% of pixels cover different amounts of tissue. A site leaving the mask need not have lost a previously high-ranking response. The 91 observations do not distinguish a threshold effect from a change in ranking. No additional direction or brightness refit follows from that subset.

### Region-specific failures

With T01 sealed, local scaling improved Dice by 0.72 points, recovered 1.92 more points of faint sites and lost 3.40 points of route preference against W. T32 was the only region with a directional trigger. With T24 sealed only T01 triggered. A single localized observation in each of two separate searches cannot be pooled into a recurring trigger. The joint brightness experiment still showed the original rank problem against W in T24 and T28. The authorized local and global test already addressed it.

## 2026-12-16 · 21:57 ET | Overlapping tiles lifted Dice while losing routes at seams

**Result** · [Overlapping encoder tiles](threads/overlap.md) · [Patch origin and seam errors](threads/grid.md) · [Finding faint stretches for review](threads/retrieval.md) · `inner01`

With T28 sealed, overlapping W+E cores increased four-region mean Dice from 37.28% to 39.35%, precision from 33.76% to 36.48% and recall from 46.68% to 47.97%. The gain in Dice was 2.07 percentage points. This is a development finding on eight images in inner01. No adaptive outer score has been released.

### Where the gains came from

The Dice changes against the same heads at their original stride were −2.00 points in T01, +2.10 in T24, +3.99 in T32 and +4.21 in T40. Recovery increased 4.01 points and low-contrast reach increased 2.66. Whole-route preference fell 1.18 points. On jointly reached sites, the difference in median absolute contrast error averaged +0.159 grey levels across regions. These summaries retain equal weight per field within region and equal weight per region.

### The proposed explanation failed

The prediction was better route preference at seams. T32, the triggering region, lost 1.39 points there. T01 lost 4.88 points. T24 and T40 tied. No region improved at seams. The segmentation gain could instead reflect altered context or calibration. Keep the candidate in the Dice comparison while closing the seam-repair explanation. The strongest counterexample to a general Dice gain is T01.

### Why review got worse

The ten-slot score fell from 35.63% to 32.50%. In T40, T44 gained one target out of four while T46 lost one out of two to suppression. Equal field weighting produces a 12.50-point regional loss. T17 swapped one target for another. Giving each chain a first turn in the ranking changed no five- or ten-slot counts. It lost one hit each in T26 and T38 at twenty slots.

### Cost and decision

Extracting eight overlapping feature sets took 792 seconds. Training-only recalibration, prediction and worklist generation took 57 seconds. Evaluation took 34 seconds. No head was refitted. Replay reconstructed the effects, and the monitor opened T38’s mask and review list directly from the grid comparison. The original second-draw check concerned the fixed methods only. A prospective adaptive study must compare all eligible candidates before its single confirmation.

## 2026-12-16 · 22:04 ET | An accepted revision now has a matched control

**Setup** · [Submitted code to measured results](threads/workers.md) · `inner01`

The first eligible native brightness search, T01 sealed in inner01, supplied a real execution check. The controller issued a brief on the strength of low-contrast rank losses in T32 and T40. The built-in implementation received anonymous split identifiers, the parent, the change allowed, the control and the endpoint. No external model was called.

### Build boundary

The revision binds the whole authorization, submitted source and tests. The controller checked the wide native parent, the new local feature and its global counterpart on centre, edge, rotated and naturally uniform patches from T26. Independent checks compared repeated numerical outputs with the locked feature recipes before running the submitted tests. The build and boundary check took 58 seconds. The accepted revision begins 7747bde62f.

### Why repeat an existing comparison?

The first brightness experiment used trusted implementations. To verify the new execution boundary, reproduce the same eight fits and twelve image predictions using the accepted revision and control. These are additional verification costs. They give no extra weight to that search. A difference in training coordinates, an invalid numeric payload or a missing prediction stops evaluation.

## 2026-12-16 · 22:14 ET | Six of eight isolated jobs have committed

**Progress** · [Submitted code to measured results](threads/workers.md) · `inner01`

The controller has completed both methods in T28, T24 and T40. T32 remains. Each job first trains on three development groups. A new process then receives one unnamed clean image, pitch, fitted state and threshold for each validation prediction. The process that sees training masks has no access to validation images.

### Independent checks

The controller reconstructs the training coordinates and checks the training scaler, score maps, threshold sweep and validation mask. A prediction cannot replace an existing committed result. The execution history saves each accepted part, including the model before starting inference. Tests covered a late worker, an incomplete commit, a changed control contract and extra bytes in a numeric file.

### Evidence barrier

The evaluator must see both methods in all four splits and sealed proposal lists before it opens validation drawings. It scores the received maps separately from the pixel-by-pixel comparison with archived predictions. The subsequent frozen half-contrast check uses the same accepted code in a fresh process for each field. The full suite passed 98 tests during execution. A further targeted check reproduced the registered contrast decision from the earlier measurements.

## 2026-12-16 · 22:17 ET | Completing the review test for smoothed maps

**Design** · [Smoothing and profile placement](threads/smoothing.md) · `inner01`

Three of 80 smoothing and region comparisons gained recovery or faint-site reach. All three involved W evaluated on T01. That region had no faint targets retrieved by W in the first ten slots and no complete shared-site error estimate. The error criterion is unavailable, and retrieval cannot fall below zero.

### Why measure the full worklists?

The existing comparison answered the segmentation and placement-error questions, but omitted retrieval. Score the two smoothing widths on both native and joint parents across all four folds of each search. This gives 144 lists. Reconstruct the same images, original pitch, masks and training thresholds. Keep target identities fixed. Compare Q5, Q10 and Q20 with the original list and count targets gained and lost at each stage.

### Evidence needed for the next action

An increase in recovery or faint reach with higher paired profile error opens a comparison that keeps the smoothed search map and places on the original map. A loss after proposal generation points to ranking. A nearby selected response without a proposal points to tracing. Record an unavailable measurement as such. No placement change is justified from a missing error estimate alone.

## 2026-12-16 · 22:22 ET | The brightness comparison survived independent execution

**Result** · [Submitted code to measured results](threads/workers.md) · [Local brightness on native features](threads/brightness.md) · `inner01`

The accepted implementation in inner01 produced exactly the same 12 score arrays, thresholds and masks as the trusted run. The eight verification fits establish that submitted code can reach the evaluator. They add no independent image evidence to the original 48 brightness fits.

### What the comparison says

With T01 excluded, local standardization improved Dice by 0.43 points over the global control. Precision rose 0.33 points and recall fell 0.96. Local recovered 2.02 points more faint sites on the untouched fields. It retained 3.11 points more faint-site reach when contrast was halved. T24 and T32 supported both predictions, T28 had no original faint-site benefit and T40 gained originally without improved retention.

### Decision

Keep the native effect and its recall cost. Directional losses qualified in only T32. A four-split directional refit requires recurrence in another region. In the parallel smoothing trial all 144 additional lists are complete. None met the paired placement criterion.

## 2026-12-16 · 22:25 ET | Overlap improved seven images on the second training draw

**Result** · [Overlapping encoder tiles](threads/overlap.md) · `inner01`

With T28 excluded from inner01, mean Dice rose from 37.05% to 39.39% on the second draw. The gain was 2.35 percentage points, or 6.33% relative to the original grid. Precision rose 3.63 points and recall rose 0.25. The first draw gained 2.07 points.

### What stayed fixed

Use each W+E head already fitted on the second sample of coordinates. Change the spacing of the 224-pixel cores to 112 pixels and average coincident scores. Recalibrate on the same three training regions in each split. Keeping the old threshold as a diagnostic still gained 2.30 Dice points. Threshold choice alone cannot explain the improvement.

### Counterexample and decision

T24 gained 2.42 points, T32 gained 4.74 and T40 gained 3.84. T01 lost 1.62. Within T01, T05 and T11 improved while T17 lost 7.60 points. Keep the effect for a fixed comparison. Reject the prediction that seam preference would consistently improve. The two draws use the same images, so they measure sensitivity to sampling.

## 2026-12-16 · 22:28 ET | Comparing one grid change across all five regions

**Design** · [Overlapping encoder tiles](threads/overlap.md) · [Benchmark and training draws](threads/reproduction.md) · `overlap01`

The fixed overlap01 comparison applies the same half-stride recipe to all five archived W+E heads. The decision is whether equal-region mean Dice rises over the original grid. Report precision, recall, recovered and lost painted pixels, and predictions added or removed outside the drawing.

### Scope and controls

This exploratory comparison uses previously studied images. It cannot estimate the performance of an autonomous choice or count as replication on new tissue. It supplies no scores to the sealed searches. The original transfer01 run used an older scientific runtime. Regenerate the 20 original score sets from the archived heads and thresholds under the current revision, then freeze all five comparisons before producing any changed score.

### Execution

Read matching image-only encoder features for eight originals and extract every required overlapping tile for T28. Recalibrate each threshold on the four training regions. Save every held-out prediction before opening the evaluation step. Report all nine fields, including losses.

## 2026-12-16 · 22:32 ET | Overlap raised five-region Dice to 43.59%

**Result** · [Overlapping encoder tiles](threads/overlap.md) · `overlap01`

In overlap01 the same five W+E heads went from 41.04% to 43.59% Dice. The increase was 2.55 percentage points, or 6.20% relative. Precision went from 40.07% to 44.64% and recall from 50.17% to 50.74%. Each region receives equal weight.

### Where the masks changed

Seven of nine images and four of five regions improved. The largest regional gain was T40 at 5.10 points. T46 rose 8.04 points. T17 lost 0.33 points. The only image in T24, T26, lost 1.01 Dice points. Its precision rose 4.15 points while recall fell 6.34 points. It gained 6,056 previously missed marked pixels and lost 14,732 previously covered ones.

### Why the result is useful

Across all images the new masks recovered 55,549 marked pixels and lost 44,866. They removed 235,812 predictions outside the drawings and added 135,584 elsewhere outside them. These pixel totals describe the masks. They have a different weighting from the primary mean across five regions. An unmarked location can contain plausible anatomy.

### Decision and scope

Retain overlapping inference as a fixed reference for future comparisons. The earlier seam explanation failed in development. This experiment cannot establish why overlap helped. The same collection already informed the design. Adaptive results remain sealed, and there is no external ranking or independent replication.

## 2026-12-16 · 22:37 ET | Pausing a combination study before training

**Paused** · [Controlled combinations](threads/interactions.md)

The next proposed comparison crosses encoder features and local brightness, with global normalization as a control. Overlapping cores apply only to heads containing the encoder. The planned common parents let us measure what a combined procedure adds over each single change.

### Why pause here?

The existing direct evidence already shows that a brightness gain on W can vanish with W+E. Simply crossing all available methods risks spending time repeating a known result. Before any fitting, identify the unresolved mechanism and find a comparison that would distinguish competing explanations. No job from the draft combination study has run.

### Decision

Keep the two original draws and the idea of a complete factorial contrast. Require a new, literature-supported reason for the next comparison. Freeze its controls and stopping rules before the first fit. Once released, execution should proceed without an investigator supplying the next command at each step.

## 2026-12-16 · 22:41 ET | Researching three distinct failure modes with Valency

**Research** · [Overlapping encoder tiles](threads/overlap.md) · [Local brightness on native features](threads/brightness.md) · [Finding faint stretches for review](threads/retrieval.md) · [Controlled combinations](threads/interactions.md)

Three research workers are screening published evidence separately for encoder context, contrast and physical scale, and the use of masks for continuity and measurement. Each area has its own question, bounded public queries and record of exclusions.

### What each worker must return

Start from the local observation and check what has already been tried. Record the methods, what the authors actually measured, contrary results and differences from human lung TEM. A proposal needs a prediction, comparator, rejection rule and incremental cost. It stays separate from authorization to train. Applying a result from a different organ, imaging modality or supervision scheme requires an explicit transfer argument.

### Traceability

The repository holds the public query arguments, source identifiers, titles, screening reasons and response digests. Raw responses stay in the local research directory. The CLI uses the installed Valency MCP connection. No image arrays, local file names, private results or credentials are included in the queries.

## 2026-12-16 · 22:44 ET | Separating a border artifact from a wrong turn

**Research** · [Patch origin and seam errors](threads/grid.md) · [Overlapping encoder tiles](threads/overlap.md) · `inner01`

The context worker screened 28 Valency IDs from four searches. Six abstracts informed the research map. The first development draw gained 2.04 Dice points in seam bands and 2.05 in the interior. Route preference lost 1.57 points at seams and gained 0.18 inside. Those endpoint differences make it important to ask whether an actual discontinuity follows the grid.

### A cheaper discriminator

Measure changes across old and relocated core boundaries in saved maps. Use parallel lines away from each boundary as controls. A discontinuity that stays with the image would undermine a tile-edge explanation. This question needs no new fitted head. It has yet to be measured.

### Candidate if supported

A windowing study in microscopy compared uniform and nonuniform blends. Its objects and endpoints differ from a thin membrane. A prospective comparison could assign higher weights near core centers and reverse those weights over the same contributors. Keeping contributor count and weights matched would separate position from smoothing. This proposal extends the original uniform overlap action and remains outside the live search.

## 2026-12-16 · 22:48 ET | The brightness trial left the encoder input untouched

**Research** · [Local brightness on native features](threads/brightness.md) · [Brightness with the encoder](threads/joint-brightness.md) · [Pixel pitch versus information loss](threads/sampling.md)

Nine Valency searches returned 97 hits. The robustness worker screened 82 distinct IDs and retained ten abstracts. The original brightness trial added one channel after extraction. It could test redundancy with learned features, but it could not show whether normalizing the input would change those features.

### What would distinguish the explanations?

Compare the original encoder input with training-only histogram alignment and a matched affine transformation. Keep native features and sampling fixed. Papers in adjacent settings report conflicting normalization effects. Changing the tissue mixture can change the histogram without any acquisition shift. The proposed comparison must preserve that alternative explanation.

### Which branch stops?

Only one of twelve eligible region appearances lost relative performance exclusively on the coarser grid. Two lost the advantage even after restoring the original pitch. No search had a recurring grid-specific effect. Keep the controlled pitch refit deferred.

## 2026-12-16 · 22:48 ET | Distinguishing lost course from genuine tissue gaps

**Research** · [Finding faint stretches for review](threads/retrieval.md) · [Repeat-view stability](threads/repeats.md) · [Smoothing and profile placement](threads/smoothing.md)

The morphology worker screened 83 distinct IDs across eight searches and retained sixteen abstracts. Human lung observations describe genuine gaps beneath a continuous epithelial layer. That observation undermines a rule that connects every gap. The current drawings cannot establish whether an individual interruption is biological.

### Two different endpoints

For segmentation, test whether balancing training weights along represented centerline sites improves omissions over both the original fit and within-field permuted positive weights. For measurement, compare apparent edge spacing along alternative normals on registered repeat views with the same mask. The repeat test measures sensitivity to orientation. It cannot establish true thickness.

### Limits of transfer

Several reports measure renal tissue. Two small pilot studies may share cases. Treating every paper as an independent replication would overstate the evidence. All three area reviews rely on the retrieved metadata and abstracts. None of the six proposals has an experimental score.

## 2026-12-16 · 22:50 ET | One attached workspace for research and monitoring

**Setup** · [Submitted code to measured results](threads/workers.md) · [Controlled combinations](threads/interactions.md)

The Windows launcher now uses the installed psmux client. Overview shows the current research decision, the fixed comparison and activity by area. Research shows the number of records screened, Journal shows recent decisions and Monitor serves the dashboard. Reopening the workspace reused the attached client.

### What ran

The harness opened a bounded literature command inside this session and read existing receipts. No new paper query or training task was dispatched. Command output and exit status remain local after that pane closes. Numeric execution remains paused.

## 2026-12-16 · 22:59 ET | Linking the worklog to the masks and evidence

**Result** · [Overlapping encoder tiles](threads/overlap.md) · [Controlled combinations](threads/interactions.md) · `overlap01`

The browser now groups journal entries by question while preserving their time order. Each thread connects a prediction, control and decision to the measured results. The research view exposes exact Valency searches, included records and exclusion reasons. A proposal links to its supporting papers and remains separate from completed results.

### Checking the images

The visible browser displayed the fixed comparison, switched to T46 and loaded all three native-resolution layers. Original and changed masks show agreement and misses. The difference layer separates recovered and lost marked locations from added and removed unmarked predictions. The view starts with the largest Dice loss so a gain cannot hide a counterexample.

## 2026-12-16 · 23:06 ET | The local brightness gain shrank by 0.421 points with the encoder

**Diagnosis** · [Does the encoder change the brightness effect?](threads/interaction.md) · [Brightness with the encoder](threads/joint-brightness.md) · [Controlled combinations](threads/interactions.md) · `inner01`

One existing development search contains all six matched arms. With T40 excluded, W scored 13.647% and local brightness scored 14.032%. W+E scored 37.211% and its local variant scored 37.175%. The relative effect of adding the local channel went from +2.820% to −0.097%. The absolute interaction was −0.421 percentage points.

### Controls and counterexamples

The digest of the sampled coordinates agreed across all six methods in each split. Subtract the change from W to local from the change from W+E to local+E. The interaction was negative in T01, T24 and T32 and slightly positive in T28. The matched whole-image channel lost 0.951 points on W and gained 0.066 points on W+E. That opposite interaction is evidence against a blanket claim about any added channel.

### Decision

The local combination beat the native single change but lost to the encoder single change. It does not clear both controls. This comparison uses the existing predictions only. It was specified retrospectively, applies to one search and supplies no new replication. It removes the need to repeat those same fits. No new training or inference ran.

## 2026-12-16 · 23:14 ET | The attached workspace now records commands after they finish

**Operations** · [Submitted code to measured results](threads/workers.md) · [Controlled combinations](threads/interactions.md)

The operator can leave a finite command in the repository’s psmux session and continue reading evidence. The new Jobs window keeps the command scope, progress, elapsed time and exit status visible when a short-lived job pane closes. The dashboard reads the same status records. Raw arguments and output remain local.

### What ran

The asynchronous morphology request returned to the caller after the pane started. It found eight existing Valency search receipts and completed without a network search. The desktop and phone-width browser checks and fourteen focused tests then ran concurrently in separate windows under one attached client. The browser displayed both local and global brightness interactions. No training was requested.

### What remains

The command record distinguishes starting, running, completed, failed and interrupted processes. An exit code alone cannot establish complete folds, successful matching, improved Dice or authorization for the next trial. The experiment controller must decide those questions from the evidence.

## 2026-12-16 · 23:18 ET | Six literature proposals now have explicit decision criteria

**Review** · [Overlapping encoder tiles](threads/overlap.md) · [Brightness with the encoder](threads/joint-brightness.md) · [Pixel pitch versus information loss](threads/sampling.md) · [Finding faint stretches for review](threads/retrieval.md) · [Repeat-view stability](threads/repeats.md)

The three area reviews yielded 223 hits across 21 Valency searches, 167 distinct source IDs and 31 distinct retained IDs. One topology paper was selected for two questions. It counts as two readings and one source. Each of the 21 original response digests matched before adding the first author and the reported date and precision. No query was repeated. The evidence is at abstract level.

### Context and acquisition

The unresolved context question is whether an edge discontinuity disappeared or moved to the intermediate core boundaries. That can be checked on existing maps. A change in blending requires separate evidence about location, with reversed weights to control for averaging. Encoder input normalization would change a different part of the model from the local native channel. The physical sampling trial lacks a recurring loss within a search.

### Measurement and decision

A training weight tied to represented course length needs evidence of recurring missed length and a matched permutation. It cannot assume that every interruption is a model error. Comparing apparent edge spacing requires paired coverage, a specific edge definition and placement sensitivity. Neither proposal supplies a thickness reference. The research map connects each of the six decisions to its originating thread and cited abstracts. No new fits or inference ran.

## 2026-12-16 · 23:23 ET | Freeze the moving-seam test before measuring the maps

**Registration** · [Did overlap move the seam?](threads/moving-seam.md) · [Overlapping encoder tiles](threads/overlap.md) · [Patch origin and seam errors](threads/grid.md) · `inner01`

Commit 3183043 froze the first context proposal, its input digests, measurement code and competing interpretations. The question came from the discrepancy between better masks and worse seam route preference. The preceding Dice and route measurements were already known. The logit discontinuities were unmeasured at registration.

### Scope

The validator matched all eight original W+E maps with their overlap maps on the first draw with T28 excluded. It checked every fold against the original training groups, saved coordinates, frozen head and output digests. There are eight complete interior periods per axis. Each of the sixteen phases supplies 16,384 adjacent differences per axis and field. The other fourteen phases are the reference for the two joins. The unchanged image is a separate control in grayscale units.

## 2026-12-16 · 23:24 ET | Overlap redistributed a discontinuity in all eight images

**Diagnosis** · [Did overlap move the seam?](threads/moving-seam.md) · [Overlapping encoder tiles](threads/overlap.md) · [Patch origin and seam errors](threads/grid.md) · [Submitted code to measured results](threads/workers.md) · `inner01`

Across the four development regions the excess jump at each original core edge fell from 2.981 to 1.289 logits. At the new join 112 pixels away it rose from −0.007 to 1.299. Their sum fell from 2.974 to 2.588, a 12.98% reduction. The same partial redistribution occurred in all eight fields and in both axis averages. This is a change in score continuity. It contributes no new Dice result.

### Controls and counterexamples

The reduction in combined excess ranged from 4.92% on T17 to 18.67% on T39. The reference-phase jump also fell from 0.205 to 0.177 logits. In the clean image the old and added phase excesses were 0.017 and 0.032 against a reference of 7.601 grayscale levels. Those units are distinct. The first draw still gained 2.07 Dice points while seam route preference fell 1.57 points.

### Decision and next question

Reject the explanation that overlap simply removed the join. A jump in a score is not a measured error against tissue. The next area worker must distinguish unreliable peripheral predictions from general smoothing, including cases in which an apparent seam improvement loses fine boundaries. The observation used sixteen saved maps and eight clean images, with no new fits, inference or drawing reads. A second read reproduced the complete result digest 5656a9ff.

## 2026-12-16 · 23:32 ET | Check which prediction is right before changing the blend

**Review** · [Did overlap move the seam?](threads/moving-seam.md) · [Overlapping encoder tiles](threads/overlap.md) · [Controlled combinations](threads/interactions.md)

The fourteen reference phases lost 13.78% of their average jump. This comparison was made after registration. The 12.98% reduction in the sum of both seam excesses therefore offers little support for attributing the whole improvement to seam repair. A single-pixel comparison of the contributing views can test whether predictions nearer a core center agree more often with the drawing.

### Second context review

The registered worker brief included the measured result and its competing explanation. Five further Valency requests returned 50 hits and 45 distinct IDs. Four matched prior records and one preprint repeated a journal record. Eight of the remaining 40 works informed the decision. Convolutional halo results do not settle the behavior of attention across a crop. Position effects and different visible surroundings remain compatible.

### Controlled test

Compare contributors before averaging with a shared threshold, head and native term. Keep each pair on one axis at the same pixel, record both directions of disagreement for marked and unmarked locations, and separate reflected image edges. A general center advantage would justify testing spatial weights against their reversal and uniform averaging. Preserve a trade-off if a gain on one class costs the other. This is an exploratory study, independent of the locked outer procedure.

## 2026-12-16 · 23:41 ET | Central predictions lost marked coverage in every development region

**Diagnosis** · [Which tile prediction is right?](threads/contributors.md) · [Did overlap move the seam?](threads/moving-seam.md) · [Overlapping encoder tiles](threads/overlap.md) · `inner01`

Commit f2ce46a froze the contributor comparison and conditional weighting branch. The harness projected each stored view, recovered the original uniform logit arrays exactly on all eight images and sealed the views before comparing predictions against the drawings. Every pair shared a pixel, head, original training threshold, orthogonal origin and native feature term.

### Result

The more central prediction lost 2.11 percentage points of marked coverage and avoided 0.27 points of predictions off the drawing. With both input tiles entirely inside the field it lost 2.33 points and avoided 0.30. All four regions had this trade-off in both comparisons. Reflected inputs differed. T01 and T40 improved on both classifications there, while T24 and T32 did not.

### Decision

A more conservative prediction does not establish higher reliability. There was no general center advantage, and directions also disagreed. The controller closed the weighting branch without a new threshold sweep or any fits. The original uniform mask retains its recorded segmentation score.

## 2026-12-16 · 23:44 ET | Start two matched training comparisons

**Training** · [Align intensity before encoding](threads/encoder-alignment.md) · [Recover long missed stretches](threads/course-weighting.md) · [Controlled combinations](threads/interactions.md) · `inner01`

Commit e4d06d6 fixed two exploratory protocols before either trial started. With T40 excluded, compare a training-region histogram reference with affine scaling and unchanged encoder input. The two altered arms require 56 field encodings, eight matched fits and fourteen predictions. Only the frozen encoder sees the intensity change. Clipping and merged gray levels are retained in every transformation record.

### Course and grid

With T28 excluded, the mean longest missed segment increased by 128 nm in T01 and 291 nm in T24 after overlap. The second draw gave increases of 125 and 336 nm. The course trial compares equal mass per represented skeleton location, the same positive weights permuted within a field, and the original uniform weights. Eight altered fits supply both original and overlapping grids. Each grid has its own training-only cutoff.

### What counts as a gain

The histogram arm must beat both controls on equal-region Dice and faint reach. The course arm must improve Dice and shorten the mean longest missed run against both controls. The common grid comparison can reveal a nonadditive effect. Evidence remains private to each comparison until every matched field has been scored. These trials add no adaptive outer decisions.

## 2026-12-16 · 23:53 ET | Course weighting helped on average and lengthened one region's gaps

**Result** · [Recover long missed stretches](threads/course-weighting.md) · [Controlled combinations](threads/interactions.md) · `inner01` · `course-weighting`

With T28 excluded, eight fits completed on the original training draw. On the overlapping grid, Dice rose from 39.354% to 39.780% (+0.425 points, +1.08% relative). The gain over the shuffled weights was 0.635 points. Versus uniform weights, precision fell 0.038 points and recall increased 0.879 points. Mean longest omission fell 15.4 nm relative to uniform weights and 23.1 nm relative to shuffled weights. Both registered checks passed.

### Why this needs a repeat

Dice changed by −0.050, +0.842, +0.996 and −0.086 points in T01, T24, T32 and T40. The longest omission shortened by 94.4 nm in T24 but grew by 74.9 nm in T40, despite higher recall there. The gain over uniform weights was only 0.074 points larger with overlap than without it. The changes suggest an average benefit from the training weights with little evidence for a specific synergy with tiling. This development comparison covers eight images. The fixed five-region score has not changed.

## 2026-12-17 · 00:00 ET | Register three direct tests of the model

**Design** · [Which transformer block follows the drawing?](threads/encoder-depth.md) · [Does nonlinear feature mixing help?](threads/nonlinear-head.md) · [Learning from difficult unmarked tissue](threads/example-selection.md) · `inner01`

Three area workers screened Valency records for separate questions. All three comparisons use the same original W+E heads on the original grid, the same training pixels and four validation regions, excluding T28. Each reserves eight new fits. The fixed five-region overlap score would be an unmatched comparator here.

### Change one part at a time

Read intermediate blocks in one frozen pass and compare with final-layer tokens. For classifier capacity, change only the activation between two identically initialized networks and retain logistic regression as a second control. For example selection, reassign the same distribution of unmarked weights according to training errors or at random. Each comparison has its own rejection criterion and an independent record of validation losses. These registrations are initial assignments. The research controller still has to prove it can commission a successor from a completed result.
