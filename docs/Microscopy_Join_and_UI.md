# Challenge 1.12 | Implement the TEM–SBF-SEM join in the existing application

**Can AI learn how basement membrane morphology is expressed across different electron microscopy techniques, and use that relationship to improve the automated quantification and discovery of structural variations?**

Work in the existing [research repository](https://github.com/reversely/basement-membrane-segmentation). Change the working application and its second harness in place. This brief supersedes prior start-screen, demo and build-order instructions. Preserve existing projects, revisions, source data, operator code and functional interactions. Deliver running software with browser tests and scientific results.

## First deliverable | One replayable comparison

Start from the screen currently headed “Does apparent widening persist across views?”. Follow the route from its default selection to the API, worker and stored artifacts. Find where the app chooses T11, T17, 0026, line endpoints and plot data. Remove those startup choices. Keep the working ability to inspect any of those fields. Preserve existing user-saved comparisons as reopenable records.

**The primary selection is one TEM membrane interval and the search performed for it.** Every linked view resolves through that search. A user must be able to tell which serial contours produced the geometry, which cut produced the prediction, why that cut was selected over another, and what the comparison changed. Implement this before general workspace refinements.

Run the analysis once on import when explicitly commissioned. Segment both collections, reconstruct local surfaces and generate the candidate comparisons unattended. On return restore the user's exact selection. On first open after a completed run select the first pending interval in the saved review order. At an empty project offer import. Before processing offer Run morphology analysis. During processing let the user open completed objects. With zero matches keep the real interval visible and show the search exclusions. Never substitute an unrelated image to fill a slot.

### Replace the behaviour of the supplied screen

| Existing element | Required working behaviour |
|---|---|
| Investigation heading and Save revision | Show actual specimen, TEM interval, run and revision. Show the actor who selected the current trial. Put any research question in protocol details. Save trial commits a preview as a branch. |
| T11 field and arbitrary green line | Pin the acquired TEM crop. Show the segmented trace, selected interval and measured intercept at the active sample. Press and hold Raw to hide overlays. Selecting another interval loads its own saved search. |
| Second TEM field | Give the largest viewport to the selected SBF-SEM surface in physical coordinates. Show the acquired contours, local axes, intersecting slab and intersection boundary. A click on a contour opens the source pixels at that position. Retain TEM-to-TEM under Compare magnifications in the TEM workspace. |
| Independent SBF-SEM image | Display the projected morphology calculated from the selected surface and slab. Match the TEM scale and trace direction. Switch between occupancy, predicted mask and mask differences. Label the output Virtual section. Show a difference only in the common local measurement frame with unsupported areas hatched. |
| Seven overview thumbnails | Show serial crops from the actual source patch. Mark the contributing contour on each acquired face. Selecting a face highlights its physical plane in 3D. A separate command aligns the virtual plane to that face. |
| T11 and T17 intensity graph | Plot acquired and projected apparent width in nm against distance along the interval in nm. Show gaps, exclusions and residuals. Scrubbing a sample highlights both intercepts and the corresponding ray through the candidate geometry. Keep raw intensity profiles in the source inspector. |
| History | Open the active interval's candidate rankings, trial sequence, decisions and effect on review. Each entry reopens immutable evidence. |

Keep the three views visible together on a wide display. Give the central geometry roughly half the width. Place a compact candidate list and the paired profile immediately beneath the views. At laptop widths pin the geometry and switch the companion between acquired and predicted with one keystroke. Put serial detail and history in expandable drawers. Keep the active candidate, cut settings and review outcome visible during manipulation.

### The agent's work must be legible

For the active interval show the source patch, baseline rank, learned rank, agent selection, current human disposition and downstream review position as distinct values. A row expands to the contributing faces, input revisions, best cut, competing poses, score components, number of supported samples and exclusions. A ranked result produced by a numerical worker carries that attribution. An agent proposal requires an actual recorded agent decision.

Provide **Why this match?** Select the nearest competing geometry by default. Compare both at the same physical window. Show the per-feature differences that determined their order, any extra cut the agent requested, its expected distinction, observed outcome and whether the ordering or judgment changed. Include the strongest contradictory trial. Render from stored numerical receipts and cited proposals. A user can replay this with the model offline.

Provide **What changed?** Show the original TEM measurement, TEM-only review position, review position after retrieval, and the exact evidence behind any movement. Use a visible unchanged outcome when appropriate. Click a rank change to open the responsible trial. Keep geometric compatibility, serial evidence and the researcher's decision independently visible.

### One transaction for every displayed cut

Bind all derived views to (workspace, target revision, search run, source patch revision, trial ID, preview generation). A candidate click restores the geometry, source planes, slab pose, sampling, projection, profile and score together. Ignore late responses for earlier generations. Camera orbit changes only the view matrix. Plane translation or rotation changes the sampling transform. Dragging previews a local cut. Release computes full resolution. Saving appends a trial. Escape restores the saved trial. A human preview never silently changes a committed ranking.

Expose rotation and translation handles and numeric inputs for angles, physical position, slab thickness and output sampling. The agent and browser call the same renderer and measurement engine. Record the full local-to-volume transform and cut matrix. Display pixel pitch separately from slab thickness. Never infer the latter from pixel pitch.

### First vertical slice and scope

First make a real TEM interval retrieve an actual serial patch, show a computed projection, allow a second cut and replay both. Start with deterministic retrieval. Then run the learned ranker, bounded agent follow-up and review comparison on the same frozen pool. Use the analytic sheet fixture below for geometry tests. Keep the real-data path visible if the fixture passes first. Complete this loop before expanding the other workspace features. All numerical defaults below are initial protocol choices and must be saved with the run.


## Implement this join

1. Run the existing automated segmenters independently over every TEM field and the aligned SBF stack. Persist raw acquisition hashes, calibration, transforms, masks, code and model revisions. Store TEM intervals as source image plus trace ID and arc-length bounds in nm. Store SBF patches as volume plus contributing section IDs, source polygons, contour revisions and local-to-volume transform. Freeze the candidate pool before ranking. Record failed extractions as well.
2. Start with 200 nm intervals at 100 nm stride along traces. Centre each local coordinate frame on its trace midpoint, with y tangent and x transverse. Retain tangent sign or test both directions. Use at least 800 nm transverse context and sufficient source margin for rotated cuts. For SBF, anchor on the middle acquired plane, track the same sheet in adjacent sections, and preserve physical z spacing. Interpolate signed distances between successive supported contours only. An unsupported interval stays unknown. If only centre lines are available, test assumed sheet thicknesses explicitly as model parameters and keep them separate from measured widths.
3. Use virtual_section.py as the reference geometry operator. Evaluate each eligible SBF patch at −60 through +60 degrees in 5 degree steps about its tangent. Start with zero slab thickness as a geometric control. Use recorded TEM section thickness for the finite slab, or run 50 and 80 nm as explicitly assumed sensitivity cases when unknown. Compare projected fractional occupancy at a fixed 0.5 threshold with the acquired TEM mask at its calibrated sampling. This is a geometric projection proxy. Do not synthesize EM texture or train on annotation colours.
4. Compute a transparent baseline on every candidate. Resample both width curves to 21 fixed longitudinal positions at 10 nm spacing. Compute median absolute width difference in nm on jointly measurable positions, require at least 17 of 21, and retain the full coverage vector. Compare missing segments separately by longitudinal overlap of supported empty rows. A row crossing a crop boundary, multiple profiles or invalid support is unknown. Keep the raw per-position differences. Rank width by median difference and break ties by coverage then stable ID. Keep each geometry's best pose and all tied poses. Show the top three distinct geometries and all alternatives on demand. The Python compare function is a single-patch check. Implement common longitudinal sampling and cross-patch ranking in the harness.
    For interruption retrieval, use a separate eligibility rule. Require 17 supported positions including empty rows, at least four jointly measured flanking widths and one on each side of the gap. Rank by gap overlap (intersection over union of empty positions on common support) then flanking width difference. A gap is an interior empty run bounded by measured membrane. Preserve rejected candidates and reasons.

5. Add a learned retrieval experiment. Generate paired examples by rendering virtual sections from each known parent surface and pairing them to the same parent's serial representation. Train a regularized logistic ranker on absolute differences in width profiles, gap occupancy, centreline turning angles and support fractions. For each query cut, compare against candidate cuts from the search grid, using a separate off-grid query pose. Select the best baseline pose per parent before extracting pair features. Use same-parent pairs as positives and other surfaces matched for mean width as hard negatives. Split by independent parent geometry before generating any cuts. Keep overlapping real patches together. If the real stack lacks independent groups, train and test on separate procedurally generated sheet families and report simulation performance separately. Freeze weights before real TEM retrieval. Store each feature contribution and score. Use scores for ordering only. Save the deterministic baseline alongside the learned ordering.
6. Give the investigative agent typed actions to inspect candidates, request additional cuts, compare alternatives, challenge a link and commit an interpretation. The agent can spend up to 12 extra cuts per interval refining poses or testing competing geometries. Every call must name its parent candidate, competing explanation, requested parameters and expected discriminating observation before execution. The numerical worker writes the actual result. The agent cannot edit scores, declare same-site correspondence or silently replace the candidate pool. Run the same procedure unattended across the acquisition collection.


### Fix the definition of a candidate

A candidate is one source surface patch. A trial is one cut of that patch. Cluster overlapping windows on the same physical trace before taking the top three, and identify the parent volume in every result. Never count nearby windows as independent specimens. Use a fixed annotated or estimated path through an interruption and retain its flanking anchors. For the initial gap protocol centre the 200 nm window on the gap midpoint. If the flanks fall outside the window, record the exclusion. Do not bridge the gap in the segmentation.

For serial support, back-project the gap's local bounds into the candidate volume. Inspect where the projected region overlaps consecutive measured contours. Require a tracked continuous path between the two flanking anchors on at least two adjacent acquired faces to record supporting evidence. Report the face IDs and trace paths. If coverage, identity or a flank is missing, return unknown. Count tied poses with conflicting support as unresolved. Keep the target's anatomy separate from the candidate's anatomy.

For the first review experiment, order TEM gap candidates by descending measured endpoint separation with stable ID tie-breaks. Promote targets with at least one supported discordant source to the front, retaining baseline order inside both groups. Record both ranks. Use the same rule for baseline retrieval, learned retrieval and agent-refined retrieval. Define the shuffled control by permuting source evidence across targets within the same eligibility group using a saved seed. Freeze the review budget at the top 20 percent of eligible targets rounded up. Report counts, case identities and disagreements even for a small run. Assess improvement only against independent outcomes.


## The persisted scientific object is a comparison between observations

Use the existing SQLite workspace. Create immutable rows with UUID keys and content-addressed arrays. Implement these exact logical records. Keep scientific records separate from the current viewport.

| Record | Required fields |
|---|---|
| observation_revision | stable observation ID, revision ID, modality, acquisition hashes, native ROI, physical frame, calibration, alignment and mask revisions, measured features, validity mask |
| search_run | workspace, target revision, frozen candidate manifest hash, eligibility rules, baseline and learned model hashes, feature schema, protocol version, seeds, budget |
| trial | run, source patch revision, parent trial, requested by, reason, pose matrix, slab, sampling, projection hash, per-feature residuals, coverage, baseline score, learned contributions, exclusion reason |
| link_revision | stable link ID for target and source, revision ID, run, trial IDs, relation, rank, previous revision, actor, time, reason |
| judgment | target, cited link revisions and trial IDs, competing alternatives, scientific claim, disposition, author, time, supersedes, reason |
| effect | judgment, endpoint, target-only result, result using retrieved evidence, units, difference, evaluation reference, downstream artifact IDs |
| workspace_event | workspace, sequence, command ID, actor, event type, payload hash, previous event, timestamp |

Use one transactional writer and unique command IDs. Each commit appends events and updates a derived current-state index under an expected revision check. Concurrent stale writes create a branch. Reopening a workspace restores its selected branch and exact trial. Replay reads stored artifacts and versioned parameters without invoking a language model.

### Decide how judgments change

- Every eligible comparison begins as a candidate. Computed rank and reviewer disposition are separate fields. No eligible trials yields unresolved.
- The agent may propose a link, preserve alternatives or mark a question unresolved. It must cite the trials that motivated its decision. Ties remain visible. Human review can accept a comparison for a named use, reject it or leave it unresolved. Acceptance applies to the named use only.
- A new trial appends evidence. A new ranking records previous and current positions. An agent may supersede its own proposal. Only a human can supersede a human review. Conflicting judgments remain visible together.
- Changing a source contour, target mask, calibration or transform marks dependent comparisons and judgments stale in the current view. Recompute affected trials, rerank the entire affected candidate set and append a new proposal. A changed ranking triggers review of prior human selections. Historical runs retain their original inputs and decisions.
- The observed TEM width always remains available. The first downstream use is prioritizing review of apparent interruptions. For each target, report how many of its top three distinct eligible geometries show continuous traced support across adjacent acquired faces despite an apparent gap in a virtual cut. Count each geometry once. Record unknowns and ties separately. Route discordant examples to review. Never turn this vote into a diagnosis or a corrected biological width.

## Prove that joining changes something

Run TEM-only, descriptor retrieval, learned retrieval and shuffled-source controls on identical targets. Measure retrieval of known parents on held-out virtual cuts. For interruption review, compare recall at equal review budget against independently labelled targets, using known geometry on phantoms and blinded review of real TEM appearance separately. On real unpaired data report retrieval, changes in review order and disagreements. For discovery, save recurring groups of similar TEM profiles associated with divergent serial geometries, with source examples and counterexamples. Keep any unsupported improvement claim out of the results.


### Capture and restore a decision

Use an append-only event sequence per workspace. Atomic writes append the full ranking snapshot, cited trials, judgment revision and downstream effect under the expected parent revision. Keep personal viewport and drafts separate. A new search using changed inputs forks the evidence chain. On reopening a past judgment resolve its stored trial and artifact hashes, including its contemporaneous alternative and review order. Offer Compare with current to show changed evidence and decisions. Expose rejected and superseded alternatives through history. Never use a chat transcript as the record of a scientific operation.

## 1. Scientific outputs

The organisers ask whether AI can recognise basement membranes, automatically quantify structural changes and reveal previously unrecognised morphological patterns across organs. Deliver automated segmentation and quantitative results for thickness, continuity and morphology. The initial organ is human lung. Keep organ, tissue compartment, preparation, specimen and acquisition as distinct metadata so another organ can enter the same protocol later.

Deliver an unattended analysis that writes its results before anybody opens the UI. Deliver a shared instrument interface in which a human and a pretrained vision-language agent can each initiate, inspect, revise and extend investigations. Implement both a deterministic observation policy and a tool-using agent. No LLM training is required.

## 2. Start with the data and establish permissible comparisons

Inspect the release README, biological background, TEM metadata, example notebook, original images, annotations and NeXus axes. Record versions, checksums, units, cropping, axis order, image polarity and any discrepancies. Identify duplicate exports so TIFF, NeXus and a painted copy of one acquisition count once. Keep annotation pixels out of raw image inputs. Inspect whether each drawing represents a region, a pen stroke, a boundary or a partial trace. Establish what a manual mark can support before measuring it.

Use the following as leads to verify against the current files.

| Lead | Action |
|---|---|
| Marked TEM fields T05, T11, T17, T26, T28, T38, T39, T44, T46 | Read per-image calibration. Prior inspection found approximately 15.61, 5.51 and 3.38 nm/px across fields. Check the footer and effective image area. |
| T11↔T13, T17↔T18, T26↔T25, T44↔T45 | Check overlapping acquisitions at the same nominal sampling. Use these to estimate how much measurements vary between views. |
| T05↔T11, T05↔T13, T11↔T17, T11↔T18, T13↔T17, T13↔T18 | Reproduce candidate cross-scale matches from raw images. Prioritise T11↔T17 because both have drawings. Validate overlap on the membrane itself. Search the remaining fields for additional correspondence. |
| SBF-SEM 0025–0031 | Verify order, missing planes, voxel calibration and drift. Nominal sampling is 7 nm in-plane and approximately 70 nm per cut. Seven planes span six intervals, about 420 nm between first and last. Identify the supplied drawing on 0031. |
| Relationship between TEM and SBF-SEM | Start as unpaired. Look for specimen and block identifiers, section order, landmarks and documented transformations. Record exactly what is known. Keep unknown identities null. |

Build a graph of available observations. Each edge must carry a relation, source and target IDs, support region, evidence, quality and any transformation with its valid domain. Distinguish same-plane overlap, cross-magnification overlap, serial neighbour, documented cross-modal correspondence, morphological analogue and synthetic derivation. A serial neighbour denotes another physical plane. An analogue supports comparison by morphology only. A synthetic view points to its parent geometry.

Fit registrations using raw-image landmarks. Check scale against metadata, field boundaries, local residuals on withheld landmarks and overlay consistency. Express uncertainty in nm relative to the quantity being measured. A fit adequate for locating a vessel may be too coarse to compare membrane edges. Allow separate eligibility for navigation and quantitative comparison. Avoid warping away the width or curvature under investigation. Measure on the native grid wherever possible. Retain failed matches and rejection reasons.

**Control invariant.** A TEM point can open a corresponding higher-magnification acquisition only inside verified overlap. It can open an explicitly labelled SBF-SEM analogue in a separate comparison view. Spatially linked cross-modal cursors require validated correspondence. A gap in the available data must remain visible in the interface and in the tool response.

## 3. Implement two autonomous analysis paths

### 3A. TEM | Measurement across magnification

- Run automated segmentation on original TEM fields. Produce probability maps, masks, connected traces and, where identifiable, paired edges. Separate a visible basal lamina from the broader basement membrane complex. State which layer each measurement addresses.
- Define a physical sampling protocol along each trace. Record sampling interval, smoothing scale, local tangent, normal, candidate edge locations and intensity profile. Estimate apparent width in nm where the two edges can be resolved. Record alternative intersections and ambiguous landmarks. A centreline or painted stroke alone cannot supply biological thickness.
- Quantify observed trace length, longest uninterrupted stretch, candidate gap lengths, curvature, tortuosity and width variation over explicit physical windows. Define endpoints at crop edges separately. Specify the underlying path or anatomical reference for any continuity fraction. When the missing course is unknown, report observed lengths and endpoint separations.
- For each verified overlap, map sampling anchors into both native fields. Recompute measurements independently, then report paired differences, eligibility changes, boundary uncertainty and which traces were recovered in only one view. Show results for all attempted locations alongside the subset measurable in both. Compare same-scale repeat variation with cross-scale changes.
- Separate a real acquisition at higher magnification from display enlargement or resampling. Include resampling as a controlled experiment. Treat differences in staining, focus, exposure, drift and local registration as possible contributors. Log the largest counterexamples.

**TEM harness and UI.** Persist the source field, target field, transform revision, overlap polygon, matched anchors, uncertainty and physical window for each pair. A field selector should show the acquisition footprint on its wider view. Let the researcher pick a point in T11 and immediately see whether T17 covers it. If eligible, open the corresponding crop at the same physical width, then allow native pixel inspection. Display both raw profiles in nm on the same axis, with independently editable intercepts. A rejected correspondence opens its residual map and excluded locations. Let the user return to the paired measurement table without losing filters or selection.

Checkpoint registration separately from each field's segmentation and each pair's measurement. Correcting a T17 edge recomputes its affected intercepts, paired differences and dependent findings while preserving the original comparison. A transform revision invalidates mapped anchors. It leaves the native source images and independent segmentation intact. Verify both cases.

### 3B. SBF-SEM | Measurement through depth

- Retain raw and aligned planes. Estimate acquisition drift using surrounding landmarks. Document every transform and inspect its effect on the membrane. Preserve lateral displacement that can reflect genuine surface orientation.
- Establish a single-plane segmentation and morphometry result for each slice before adding neighbouring evidence. Evaluate a serial method independently, such as correspondence of traces with local image evidence, propagation with correction or a small model using neighbouring slices. Keep any use of the 0031 annotation explicit. Reserve separate runs for annotation-seeded propagation and fully automatic inference.
- Link membrane profiles across planes using position, orientation, appearance and local anatomical context. Allow one-to-many matches, uncertain correspondence and termination. Preserve competing paths where needed. Generate a local surface only on supported intervals. Visually distinguish sampled contours, interpolated geometry and missing data.
- Report per-plane widths, trace displacement, local orientation, depth persistence, boundary divergence and the evolution of candidate gaps. Report how many planes support each quantity. Distinguish an unresolved edge, a segmentation omission, an observed absence of signal and a confirmed anatomical opening. Adjacent planes supply context for the original observation. They cannot by themselves determine what occupied a missing boundary in the original plane.
- Estimate surface-normal thickness only with two supported interfaces, reliable orientation and an uncertainty analysis accounting for anisotropic sampling. Otherwise retain apparent section width and the reason the 3D measure was withheld. Mark observations truncated by the stack limits. A surface mesh must never automatically seal candidate openings.

**SBF-SEM harness and UI.** Open the selected source face and display its stack in physical order. Pin a trace and offer two distinct interactions. “Hold position” samples the same aligned coordinates. “Follow trace” moves the crop along an estimated correspondence and displays displacement in nm. Let the researcher toggle original and aligned frames, step one cut, inspect a rejected link and see a depth plot of the lateral positions and widths. Mark the real planes on the orthogonal view. Show gaps in the rendering where correspondence is unresolved. Keep the original target-plane estimate beside the serial estimate.

Checkpoint native predictions per plane, registration per transform, links per plane pair and reconstruction per patch. Rejecting a 0028–0029 link should revise the dependent surface, depth measurements and interpretation while retaining the old reconstruction. Verify that a resumed sweep cannot silently bridge the rejected interval. Report where a nominal 70 nm step is assumed.

### 3C. Required outputs from both paths

Write a per-location table with units, measurement method, eligibility, uncertainty source and evidence pointers. Aggregate by acquisition, distinct tissue region and specimen when identifiers exist. Include attempted, measurable and unresolved counts. Avoid counting overlapped tissue twice or treating pixels, intercepts and adjacent slices as independent biological samples. Preserve modality-specific estimands in separate columns. Expose the raw distributions behind every summary.

Begin with explicit measurements. Treat candidate pattern discovery as a search over these measurements, supported by image evidence. Explore associations, repeated configurations and exceptions. Predefine the first analysis, label subsequent searches exploratory, and preserve a record of all comparisons tried. Known patterns, unexpected candidates and established biological discoveries require different evidence. Report what remains to be replicated.

## 4. Develop the digital twin as a falsifiable observation model

Give the twin one underlying geometry and two distinct forward models. Make the geometry addressable by the user, agent and evaluator. Clearly separate experimental images, reconstructed surfaces, analytic phantoms and rendered predictions. State the calibration achieved for each component and call an uncalibrated component a simulation.

| Component | Implementation and calibration |
|---|---|
| Geometry | Start with a uniform curved sheet, a locally thickened sheet and a sheet containing an aperture. Vary orientation, thickness, curvature and aperture dimensions independently. Add adjacent or folded sheets when needed. Support importing a locally reconstructed SBF-SEM patch with explicit support bounds and uncertainty. |
| TEM forward model | Intersect geometry with a finite slab, integrate a stated contrast proxy through depth, then apply sampling, blur and noise. Vary section thickness and orientation separately from lateral sampling. Estimate empirical appearance and repeatability from matched TEM regions. Record unmeasured parameters as assumptions. |
| SBF-SEM forward model | Sample successive exposed faces with adjustable cutting interval, lateral grid, depth sensitivity, contrast, drift and noise. Use measured metadata where available. Treat the cutting interval and electron interaction depth as separate parameters. |
| Inverse comparison | Apply the same measurement code to rendered and real views. Compare widths, profiles, apparent gaps, displacement and orientation sensitivity. Return plausible alternatives and residuals. Multiple geometries may remain compatible. |
| Evaluation | Keep phantom truth and hidden views inaccessible to the investigating policy. Use separate geometry families or parameter ranges for fitting and evaluation. Compare predictions with withheld real observations wherever available. Record which aspects remain untested. |

A virtual section through a reconstructed surface is a geometric prediction. A TEM-like intensity image additionally requires an explicit signal model. Keep these outputs distinguishable and inspectable. Preserve the native anisotropy when reslicing. Restrict oblique views to the acquired support. Show sampling planes and unsupported regions.

### A controlled experiment joining both observation models

Implement one reproducible experiment with a geometry ID, two renderer versions and explicit parameter sets. Begin with a flat thick sheet and a thinner inclined sheet that have the same apparent width in an ideal plane. Define inclination θ between the local sheet normal and the imaging plane. In the ideal thin-plane limit the apparent width is t / cos θ. A 100 nm sheet inclined by 60° and a 200 nm sheet at 0° both yield 200 nm. Across a 70 nm depth step the first profile shifts laterally by about 121 nm along its in-plane normal and the second stays fixed. Use this as a unit test before adding slab integration, finite sampling, imperfect alignment and noise. Plot the resulting deviations from the ideal case.

Give the investigator a fixed initial observation, then reveal additional views in a recorded sequence. Measure whether finer sampling resolves the edges and whether neighbouring planes distinguish the hypotheses. Include a case that stays ambiguous. The controlled experiment can compare the two actions on one object. On the real collection, estimate their usefulness in separate matched TEM and serial SBF-SEM experiments.

**Twin UI and persistence.** Show the sheet, the TEM slab and the positions of the sampled block faces in one geometric view. Select a face to open the predicted serial profile. Change the slab angle to update the TEM prediction. Lock geometry while changing one acquisition parameter. Preview before committing, then retain the parent geometry, model parameters, raw predictions, measured profiles, seeds and residuals. Fork a run, reload it and reproduce both outputs. Keep a persistent acquired/reconstructed/simulated label beside each image and exported record.


## 5. Make responsibility and autonomy explicit

| Actor | Inputs and authority | Output |
|---|---|---|
| Analysis engine | Receives a complete collection once. Runs both segmentation and measurement paths, registration, statistics and configured experiments unattended. | Versioned scientific results and coverage reports. |
| Deterministic routing policy | Reads current measurement quality, available actions and budget. Chooses the next eligible stored view, calculation or stop action using documented rules. | Replayable action sequence and decision criteria. |
| Pretrained VLM investigation agent | Receives an objective, current evidence, available tool schemas and limits. Independently requests views, initiates comparisons and tests hypotheses. | Tool calls, linked observations, explicit alternatives and a stopping reason. |
| Human researcher | Can inspect any result, initiate the same operations, amend a trace, pause a run, revise assumptions or commission a follow-up. | Attributed revisions and new investigations. |
| Independent evaluator | Has exclusive access to held-out labels, withheld outcomes and simulation truth during evaluation. | Comparisons against controls, errors and resource use. |

The implementation agent building software has a separate role from all runtime actors. Acquisition has already occurred. Select stored images autonomously and simulate explicitly requested conditions. Limit the action space to what the application can execute. No live microscope control is assumed.

Support unattended, researcher-directed and concurrent use. In unattended mode, missing evidence ends the affected decision as unresolved and the run continues. Optional expert review creates a separate revision. The human never needs to feed the next slide. In concurrent use, keep the researcher's viewport independent by default. Offer “Follow agent” and “Return to my view”. An agent can investigate another region while the human is working. Protect human edits with revision checks and preserve competing results.

### Observation selection and uncertainty

Keep four quantities distinct in the implementation and UI.

- **Segmentation evidence** includes raw scores, disagreement and calibration status.
- **Measurement uncertainty** includes boundary localisation, registration and geometric sensitivity, in physical units where applicable.
- **Expected benefit of an action** estimates how much another view could reduce a specified error at a specified cost.
- **Interpretation status** records whether evidence supports a candidate, contradicts it or leaves it unresolved.

Begin with explicit routing rules. For example, select a registered finer TEM field for an unresolved edge, a wider field for ambiguous anatomical context, or an adjacent SBF-SEM plane for uncertain trace continuation. Record the trigger, alternatives, action cost and stopping condition. When coverage runs out, abstain. Never promote a heuristic priority score or a VLM confidence statement to a calibrated probability.

Evaluate adaptive selection by hiding unrequested views behind the observation service. Keep the unrestricted batch analysis in a separate run inaccessible to the policy. Expose only authorised metadata, current evidence and legal actions. Account for previews, registration and preprocessing. Report how much full-image processing was already performed. If all images are processed up front, measure subsequent review cost separately. With seven frames, exhaustive review may win.

## 6. Build one shared scientific application

Carry forward the dashboard principle that a researcher can trace a result to its evidence, understand what prompted the next experiment, and intervene without losing the history. Build the application around the specimen and active experiment. Use the supplied AFM example as a reference for parameter controls, live results, linked profiles, explicit units and an inspectable run state.


### Working environments

- **TEM** opens a native image with trace selection and directly linked measurements. Investigate in 3D opens the selected interval's comparison or dispatches its search. Compare magnifications remains optional.
- **SBF-SEM** opens a synchronized section and reconstructed geometry. Create virtual section opens that patch in the same cutting tool. Find TEM analogues searches the measured TEM collection for that cut and preserves the reverse direction in its record.
- **Virtual sectioning** opens the comparison defined at the start of this brief. Its source links return to the two native environments without losing the original search. Preserve independent viewport state per environment.
- **Collection results** are accessible from both source workspaces. Select points in quantitative distributions to retrieve their images and open the corresponding joins. Save groups of similar profiles with divergent compatible surfaces and the converse. Show the denominator and competing examples.


- **Profiles and results.** Synchronise distance along the membrane with transverse intensity, width, curvature, gap events and measurement eligibility. Selecting a table row restores its exact source location, overlays, settings and revision. Let users compare two runs, hide masks, inspect unmodified pixels and export underlying values.
- **Investigation history.** Show objective, owner, operation, input views, evidence returned, concise reason for the next step, failures, elapsed time, cost and result. Include pending, running, paused, partial, completed, cancelled and failed states. Keep observations accessible after reload. Show negative and unresolved outcomes with the same prominence as favourable ones.

### Shared operation contract

The researcher uses the browser UI. The deterministic policy and VLM run as backend clients of the same typed scientific operations. They can finish investigations with the browser closed. Use one operation registry and validation path in the application service. A browser client can subscribe to progress and inspect results, while a local worker calls operations directly through a scoped session. Support independent human and agent viewports with optional “Follow agent” and “Return to my view”. Resolve every selection to immutable source coordinates before execution.

| Operation family | Minimum capabilities |
|---|---|
| Workspace | List acquisitions, inspect state and revisions, resolve coordinates, enumerate legal views, get run events, pause, resume and cancel. |
| TEM | Register fields, find corresponding crops, segment a field, inspect edges, sample intercepts, compare real magnifications. |
| SBF-SEM | Register stack, inspect a plane or sweep, link profiles, inspect a correspondence, reconstruct a patch, reslice and measure depth persistence. |
| Twin | Create a candidate geometry, set parameters, render either modality, predict discriminating observations, compare with evidence. |
| Research record | Query observations, record a hypothesis, run a comparison, attach counterevidence, submit a trace revision, review and export. |


Extend the typed operation registry with start_search, list_candidates, get_trial, preview_cut, commit_trial, compare_trials, propose_link, review_link, get_effect and replay_judgment. Validate actors and parents on writes. Preview is cancellable. Repeated commit requests with the same idempotency key return the original receipt.

Use stable IDs, explicit units, input revision, actor, request ID and idempotency key for mutations. Long operations return a run ID immediately. Validate requested coordinate systems, coverage, revision and cost before execution. Return machine-readable errors such as outside_overlap, unpaired_acquisitions, insufficient_depth or stale_revision. Repeating a request after reconnecting must not duplicate experiments.

### Engineering contract for the second harness

Inspect the current checkout and run the existing desk where possible. Use the following concrete references to recover the operating behaviour. Preserve the prior workspace. Give this harness its own study plans, database, locks, queues, budgets, artifacts and instance identity.

| Inspect | Implement for TEM and SBF-SEM |
|---|---|
| `nomad.cmd`, `nomad`, `src/nomad_harness/desk.py`, `desk_view.py`, `launch.py` | Locked uv runtime, stable repository-scoped desk, Windows psmux and Unix tmux attach, foreground mode, browser launch and retained job output. Reopening attaches once and dispatches nothing. |
| `ledger.py`, `supervision.py`, `capacity_control.py`, `attempt_usage.py`, `provenance.py` | Single-writer SQLite WAL ledger, worker identity, finite leases and retries, heartbeat, resource reservations, validated immutable products and replay. |
| `research.py`, `coding_agent.py`, `investigator.py`, `role_dispatch.py`, `cycle_runner.py` | Scoped research briefs, source-linked decisions, independent evaluation and controlled follow-ups. Keep the coding agent that develops a missing numerical operator separate from the VLM inspecting a specimen. |
| `dashboard.py`, `web/overview.js`, `web/research.js`, `web/app.js` | Return to a specimen from Overview, follow a question in Research, inspect decisions in Journal, see active work and recover failed jobs in Monitor. Every entry must open the relevant target, candidate and trial, or the originating native view. |
| `docs/handoff/OPERATIONS.md`, `scripts/check_research_ui.py`, `scripts/check_figures.py` | Test the real browser application, numerical figures, operating instructions and recovery procedure. State which behaviours were observed locally. |

Use a Python controller with h5py and numerical workers, a typed local API, and a browser client with a tiled native-pixel viewer. Pin dependencies. Persist raw data references, transforms, masks, geometry and derived arrays as versioned artifacts. SQLite stores records, dependency edges, commands and ordered events. Separate personal view state, drafts and scientific revisions. Document actual executable equivalents for desk, import, submit, status, pause, resume, cancel, replay, export and browser checks under one microscopy command namespace.

**Research loop.** Freeze the question, eligible views, estimand, comparator, tolerances, source revisions, allowed interventions, budget and stop rule before each comparison. On release, the investigator receives the measurement, counterexample and earlier decisions. It proposes the next discriminating test with evidence IDs. The controller checks scope, duplicates, cost and eligibility. Workers perform it. The independent evaluator records the result, including negative or unresolved outcomes. A failed TEM registration can commission a landmark diagnostic. A suspected serial displacement can commission an alignment sensitivity test. Demonstrate both branches with a stopping condition. Support built-in operators and a configurable coding adapter that receives a scoped parent implementation, tests and isolated workspace. Validate submitted code independently before using it on study inputs.

**Durable execution.** Use deterministic job keys built from inputs, transforms, procedure, model, code, seed and configuration. Admit bounded numerical and agent work. Store worker start identity, attempt token and lease expiry. Write temporary products, validate axes, units and content, publish by digest and commit the receipt and event together. Reject expired writes. Resume from verified dependencies after a crash. Prevent a second controller from owning the queue. Pause drains active jobs and blocks new work. Record memory, time, device and model usage, partial readings and missing cost data. Keep recorded replay independent of fresh inference.

**Durable interaction.** Load a workspace snapshot and resume ordered events after its cursor. Preserve the chosen plane, magnification, physical footprint, layers, pinned profiles, selected trace, draft and table position across updates. Keep drafts locally recoverable and checkpoint them on the server. Never let an agent's navigation interrupt a drag. A researcher editing a revision while an agent runs retains both outcomes. The earlier receipt remains bound to its original revision. A stale write must surface the conflict and let the researcher compare or fork.

**Performance and use.** Fetch visible tiles first and prefetch neighbouring planes. Decode and mesh off the UI thread. Cancel obsolete requests, prevent late pixels from acquiring a new label, bound caches and preserve full-resolution measurements. Provide pointer-centred zoom, keyboard plane stepping, raw/overlay toggle, pinned comparisons, undo and direct links to exact evidence. On laptop displays favour a readable primary field with A/B switching. Test wide and laptop layouts, high DPI and concurrent workers. Measure p95 interaction latency, cached plane switching, restart time and memory during a 30-minute session. Report cold starts separately. Profile and fix stalls.

## 7. Make the observation the durable unit of scientific work

Use a queryable store with schema validation and immutable result revisions. Keep image arrays and large geometry in referenced artifacts. Preserve the distinction between an acquisition, anatomical candidate, measured quantity, observation, interpretation, hypothesis, experiment and review. Allow one observation to support multiple hypotheses and one experiment to contradict a previous interpretation.

Each measurement must resolve to its raw data hash, native coordinates, pixel calibration, region or trace revision, method and parameters, code and model versions, run, time, and uncertainty or reason it could not be estimated. Store numeric values through the measurement engine. Agents can attach interpretations to measurement IDs. Require explicit provenance for manually entered values. Preserve nulls with reason codes and distinguish missing, excluded, unresolved and measured zero.


Reject invented evidence references and incompatible measurements. A new contour revision must flag dependent results for recomputation while retaining the prior run. Reopening a record should restore the exact views used. Export structured observations as JSON, measurements as CSV or Parquet, masks and surfaces in documented scientific formats, and a readable report with links to evidence. Preserve transformations and units during round-trip export.

## 8. Verify scientific usefulness and software behaviour

Predeclare inclusion rules, sampling windows, tolerances, budgets, data splits and failure criteria before comparing methods. Derive tolerances from instrument sampling and localisation tests. Document assumptions that lack calibration. Keep all overlapping fields together when separating development and evaluation. Treat one short serial stack as one source of evidence. Reserve manual checks for independently evaluating otherwise unlabelled stretches. Clearly identify how each reference was produced.

| Test | Required evidence |
|---|---|
| TEM correspondence | Overlays and local residuals for accepted and rejected matches, valid overlap, paired thickness differences and changes in observable coverage. |
| SBF-SEM context | The same locations analysed in isolation, with fixed neighbours and with all available planes. Document whether the trace or estimated measurement changed. Use independent tracing where available to evaluate correctness. |
| Geometry | Known-width sheets, folds and apertures. Check pixel-to-nm conversion, orientation effects, anisotropic spacing, incomplete surfaces and boundary truncation. Test on withheld configurations. |
| Routing | Compare first view, fixed sequence, exhaustive processing, deterministic selection and a frozen VLM using the same tools and evidence rules. Include equal-budget comparisons. Report accepted error where references exist, coverage, abstentions, processed area, latency and calls. |
| Pattern analysis | Report sampling denominators, repeated observations, uncertainty and counterexamples. Test whether a candidate survives changes in scale, registration, segmentation and geometry assumptions. |
| Shared state | A human starts a measurement, an agent follows up and a human revises the trace. Replay both revisions. Test a stale write, duplicate request, cancelled job, reconnect and independent viewports. |
| Evidence integrity | Attempt an unregistered cross-modal jump, fabricated measurement, phantom truth query, missing annotation and unsupported surface. Verify rejection or a clearly marked partial result. |

Compare performance on the same eligible locations and disclose selection effects. If references are absent, report consistency, repeatability and coverage as such. Do not treat agreement between models as biological truth. The system must allow the conclusion that additional views did not help.


## 9. Implementation and release tests

1. **Replace the existing startup path.** Test fresh, processed and returning workspaces. Assert that a selection follows the returned run manifest even when input order, specimen name and image IDs change. A prior saved TEM pair remains accessible.
2. **Verify the microscope interaction in the running application.** Record a target hash, projection hash and pose. Orbit the camera and verify all three stay fixed. Rotate the slab on an asymmetric fixture. Assert that the computed projection and at least one measured value change while the target stays fixed. Select another patch. Its contours, projection, score and profile must all resolve to the new trial. Delay a previous request and verify it cannot overwrite the selection.
3. **Test the join under intervention.** Withhold the leading source and rerun retrieval. Verify that the source disappears and the next eligible candidate or unresolved result replaces it. Compare ranks and review effects before and after. Test a tie, missing support, zero eligible candidates and a human disagreement with the agent.
4. **Run on acquired data.**

Run the Python checks. Then process one actual TEM interval against the actual SBF stack. Open the highest-ranked candidate and a competing cut. Explain the ranking from recorded features. Move the plane, save a branch, correct a source contour, recompute and show which links, ranks and downstream decisions changed. Restart and reopen the earlier judgment with its original geometry and projection intact. Export a self-contained manifest with the evidence chain. Report real, synthetic and unavailable results separately. Do not spend this iteration on a new dashboard.

5. **Measure both modalities unattended.** Close the browser while both paths run. Kill one numerical worker during an artifact write. Verify that the other branch completes, the failed stage resumes within budget and results open at the native pixels. Demonstrate complete, partial and unmeasurable locations.

6. **Investigate together.** Execute a deterministic review and a pretrained VLM investigation with the same allowed views. Let the human edit a contour while one run is live. Demonstrate revision conflicts, remeasurement, a counterexample and a reasoned follow-up. Verify that the agent can resume from stored scientific records in a new session.
7. **Recover and reproduce.** Interrupt the controller, reconnect two clients after a missed event range, inject a stale worker result, test a broken input path and restore a backup in a clean workspace. Verify digests, coordinate round trips, costs, journal links and both scientific outcomes. Test a missing model through an explicit unavailable state. Identify live and simulated tests separately.

Return the code changes, launch command, tests and receipts. Capture the same real target before and after manipulating its cut, then after reopening the old trial. Include the source contour view and decision history. State which results came from acquired, reconstructed and simulated data. Do not declare completion based on a screenshot or a UI-only demonstration.

### Research references to inspect during implementation

- [Challenge and source data](https://nomad.physik.hu-berlin.de/projects/NE1mfyAZTMGXYMzBg_bhCQ) — confirm the target, drawings, acquisition metadata and folder layout.
- [Schneider et al., On the Topological Complexity of Human Alveolar Epithelial Type 1 Cells](https://academic.oup.com/ajrccm/article/199/9/1153/8498012) — inspect the manual tracing intervals and Figure 2 for how serial evidence changes object identity.
- [Ochs, Timm et al., Collapse induration of alveoli is an ultrastructural finding in a COVID-19 patient](https://publications.ersnet.org/content/erj/57/5/2004165.full) — distinguish an exposed basal lamina from an interrupted one and inspect the importance of infoldings.
- [Timm, Lettau et al., The unremarkable alveolar epithelial glycocalyx](https://pmc.ncbi.nlm.nih.gov/articles/PMC10387119/) — examine sampling and exclusion decisions for a different biological layer. Derive and justify basal lamina criteria separately.
- [Volume electron microscopy — analyzing the lung](https://link.springer.com/article/10.1007/s00418-020-01916-3) — inspect alignment, manual tracing and interpretation limitations.
- [Schierz et al., Distribution and volume of mitochondria in alveolar epithelial type 1 cells in infant and adult human lungs](https://pmc.ncbi.nlm.nih.gov/articles/PMC11573795/) — examine how a serial observation motivated an independent quantitative investigation.
- [Russell et al., 3D correlative light and electron microscopy of cultured cells using serial blockface scanning electron microscopy](https://pmc.ncbi.nlm.nih.gov/articles/PMC5394779/) — inspect Figures 6 and 8 for what physical correspondence requires.
- [MoBIE correlative microscopy example](https://mobie.github.io/use-cases/clem.html) and [collection tables](https://mobie.github.io/tutorials/mobie_collection_table.html) — inspect how independent sources, transformations and saved views are represented.
- [Guo et al., Rethinking Connectome Proofreading](https://arxiv.org/abs/2612.10489) — inspect the preprint’s fixed-view, tool and evidence protocol comparisons. Adapt the experimental design to pulmonary morphology.
- [Covert et al., Learning to Maximize Mutual Information for Dynamic Feature Selection](https://proceedings.mlr.press/v202/covert23a) — use as a reference if implementing a learned acquisition policy after verifying the deterministic baseline.

## Appendix | Reference operator and executable checks

Extract the following into virtual_section.py if absent. This NumPy/SciPy reference handles the local single-sheet, one-axis check. Extend the production implementation to general pose matrices, explicit validity support, separate gap logic and the shared longitudinal grid specified above. Use a triangulated surface or equivalent calibrated field for interactive 3D rendering. The comparison helper is only a fixture. Run the checks with Python.

```python
"""Virtual section reference operator. numpy, scipy. All lengths in nm. Run directly for checks."""
import numpy as np
from scipy.ndimage import map_coordinates, distance_transform_edt

def reconstruct(masks, spacing, valid=None):
    """Aligned local SBF masks z,y,x; valid marks supported voxels. Crop with margin."""
    a=np.asarray(masks,bool)
    if a.ndim!=3 or len(a)<2: raise ValueError("need serial zyx masks")
    support=np.ones_like(a) if valid is None else np.asarray(valid,bool)
    if support.shape!=a.shape: raise ValueError("support shape")
    fields=[]
    for m,v in zip(a,support):
        if not (m & v).any() or not (~m & v).any():
            fields.append(np.full(m.shape,np.nan))
            continue
        d=distance_transform_edt(~m,sampling=spacing[1:])-distance_transform_edt(m,sampling=spacing[1:])
        d[~v]=np.nan
        fields.append(d)
    return np.stack(fields)

def section(field,spacing,center,angle,pixel,slab=0,shape=(129,129),step=2):
    """center in local physical zyx. Rotate about local y. Output occupancy and support.
    Orient patch in xy so y follows trace. Slab uses midpoint quadrature.
    """
    if pixel<=0 or step<=0 or slab<0 or np.min(spacing)<=0: raise ValueError('invalid sampling')
    y,x=[(np.arange(n)-(n-1)/2)*pixel for n in shape]
    Y,X=np.meshgrid(y,x,indexing='ij')
    s,c=np.sin(np.radians(angle)),np.cos(np.radians(angle))
    n=max(1,int(np.ceil(slab/step)))
    out=np.zeros(shape); ok=np.ones(shape,bool)
    for w in ((np.arange(n)+.5)/n-.5)*slab:
        q=[(u+offset)/pitch for u,offset,pitch in zip(
            (X*s+w*c,Y,X*c-w*s),center,spacing)]
        v=map_coordinates(field,q,order=1,mode='constant',cval=np.nan)
        ok &= np.isfinite(v)
        out += v<=0
    return np.where(ok,out/n,np.nan),ok

def widths(mask,pixel):
    """Width along x of single interior run on each fully supported row. NaN = excluded."""
    a=np.asarray(mask,float)
    m=a>=.5
    k=np.count_nonzero(np.diff(m.astype(int),axis=1)==1,axis=1)
    eligible=np.isfinite(a).all(axis=1)&~m[:,0]&~m[:,-1]&(k==1)
    return np.where(eligible,m.sum(axis=1)*pixel,np.nan)

def compare(field,spacing,center,tem_mask,pixel,slab,angles=range(-60,61,5)):
    """TEM patch aligned to local tangent. Common rows for all scoreable angles."""
    t=widths(tem_mask,pixel)
    rows=[]
    for angle in angles:
        a,_=section(field,spacing,center,angle,pixel,slab,tem_mask.shape)
        w=widths(a,pixel)
        rows.append((angle,w))
    use=np.isfinite(t)
    for _,w in rows:
        if np.any(np.isfinite(t+w)): use &= np.isfinite(w)
    for angle,w in rows:
        good=use & np.isfinite(w)
        yield dict(angle_deg=int(angle),rows=int(good.sum()),
                   median_abs_delta_nm=float(np.median(np.abs(w[good]-t[good]))) if good.any() else None)

if __name__=='__main__':
    pitch=(70,2,2); origin=(210,100,400)
    m=np.zeros((7,101,401),bool); m[:,:,176:226]=True
    f=reconstruct(m,pitch)
    def cut(theta,slab=0): return section(f,pitch,origin,theta,1,slab,(51,321))[0]
    for theta in [0,30,60]:
        measured=np.median(widths(cut(theta),1))
        assert abs(measured-100/np.cos(np.radians(theta)))<=2
        print(theta,measured)
    assert np.any((cut(30,60)>0)&(cut(30,60)<1))
    assert np.isnan(section(f,pitch,(0,100,400),45,2)[0]).any()
    assert not np.isfinite(widths([[0,1,0,1,0],[1,1,0,0,0]],2)).any()
    result=list(compare(f,pitch,origin,cut(30,60),1,60))
    assert len(result)==25 and result[6]['median_abs_delta_nm']==result[18]['median_abs_delta_nm']==0
    print('25 angles, symmetric solutions, finite slab, clipping and exclusion checks passed')

```
