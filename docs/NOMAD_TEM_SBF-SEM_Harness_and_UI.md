# NOMAD 1.12 | TEM and SBF-SEM research harness and shared instrument UI

Build a second independently runnable harness in the [research repository](https://github.com/reversely/basement-membrane-segmentation) and its working interface. Use the human lung acquisitions in [Charité’s NOMAD release](https://nomad.physik.hu-berlin.de/projects/NE1mfyAZTMGXYMzBg_bhCQ). Implement, run and verify the work on the actual files.

**The first working screen should already be a microscopy experiment.** Open two real TEM fields at their native calibrations beside a serial SBF-SEM strip. Let the researcher pin a membrane on the TEM pair and independently pin a profile in the serial stack. Save both selections under one scientific question. Reopen them after restarting the application. Carry both experiments through every subsequent milestone.

The central comparison is how a change of view affects a measurement. In TEM, vary the acquisition scale over verified common tissue. In SBF-SEM, hold a target plane fixed and vary the depth available to interpret it. In the twin, hold the underlying surface fixed and vary both observation models independently. Only the controlled case gives both views of the same known geometry by construction. Keep those three evidence sources visible together.

## 1. Scientific objective

The organisers ask whether AI can recognise basement membranes, automatically quantify structural changes and reveal previously unrecognised morphological patterns across organs. Deliver automated segmentation and quantitative results for thickness, continuity and morphology. The initial organ is human lung. Keep organ, tissue compartment, preparation, specimen and acquisition as distinct metadata so another organ can enter the same protocol later.

Investigate this methodological question first.

**When a membrane appears thicker, irregular or interrupted, what can we learn by changing magnification, following the structure through depth, or testing alternative geometries under virtual sectioning?**

Conventional transmission electron microscopy (TEM) and serial block-face scanning electron microscopy (SBF-SEM) supply different experimental evidence. Track their distinct physical meanings throughout ingestion, measurement, inference, visualisation and export. The scientific contribution is a method for relating those observations and testing when a different view changes an interpretation. A null result is useful. Leave the underlying biological explanation open to the evidence.

Design around three scientific operations.

1. **Observe at different scales.** Revisit the same tissue in overlapping TEM acquisitions. Measure how boundary visibility, apparent thickness and continuity change.
2. **Observe through depth.** Follow local membrane profiles through consecutive SBF-SEM planes. Measure how a single-section interpretation changes with serial context.
3. **Predict and compare.** Construct candidate 3D geometries, generate controlled 2D and serial observations, then evaluate which morphological signatures survive the observation process. Compare real modalities at the strongest level their provenance permits.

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

**SBF-SEM harness and UI.** Begin with 0028 selected and display all seven planes in physical order. Pin a trace and offer two distinct interactions. “Hold position” samples the same aligned coordinates. “Follow trace” moves the crop along an estimated correspondence and displays displacement in nm. Let the researcher toggle original and aligned frames, step one cut, inspect a rejected link and see a depth plot of the lateral positions and widths. Mark the real planes on the orthogonal view. Show gaps in the rendering where correspondence is unresolved. Keep the original target-plane estimate beside the serial estimate.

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

### First end-to-end investigation

Investigate whether apparent local thickening around bends persists with additional evidence. This is a proposed experiment. Let the data determine whether the association exists.

1. Measure apparent width and curvature at predefined physical scales across eligible TEM traces. Include straight comparison stretches and account for position in the field. Examine paired locations at multiple magnifications, starting with T11↔T17 if registration passes. Show how the estimated relationship changes when ambiguous sites are included as unresolved.
2. In the SBF-SEM volume, compute the same in-plane descriptors independently. Use adjacent planes to estimate how much a trace moves through depth. Quantify how often width changes coincide with local inclination. Preserve the distinction between in-plane curvature and out-of-plane inclination.
3. Render a uniform sheet at multiple inclinations and a genuinely thickened sheet producing a similar initial apparent width. Predict what distinguishes the two in later views. Hold out planes when assessing predictive agreement. If a geometry was fitted on all seven planes, label reslicing on those planes as reconstruction inspection.
4. Compare the empirical and simulated signatures by modality. Report any residual association, contradictory observations, coverage and sensitivity to assumptions. Keep the two acquired tissue populations separate. If they cannot support a shared comparison, record exactly which evidence is missing.
5. Repeat the machinery for apparent interruptions, testing how often additional magnification reveals a faint course and how often neighbouring sections change the interpretation. If there are no evaluable real cases, return that result and demonstrate the controlled case separately.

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

### Workspace behaviour

- **TEM panel.** Show the field footprint, acquisition scale, raw image, masks, edges, intercepts and registered alternative fields. Distinguish screen zoom from opening another acquisition. A linked selection displays its transformation error and valid overlap.
- **SBF-SEM panel.** Show the original planes, aligned sweep, orthogonal cuts, z spacing, local surface and the selected trace through depth. Let the researcher inspect either side of a proposed correspondence and reject it.
- **Cross-modal experiment panel.** Show the candidate surface, intersecting plane or slab, two forward predictions, parameter controls and residuals alongside observed data. Label a morphological analogue wherever two unpaired fields are compared. Provide a native sampling view.
- **Profiles and results.** Synchronise distance along the membrane with transverse intensity, width, curvature, gap events and measurement eligibility. Selecting a table row restores its exact source location, overlays, settings and revision. Let users compare two runs, hide masks, inspect unmodified pixels and export underlying values.
- **Investigation history.** Show objective, owner, operation, input views, evidence returned, concise reason for the next step, failures, elapsed time, cost and result. Include pending, running, paused, partial, completed, cancelled and failed states. Keep observations accessible after reload. Show negative and unresolved outcomes with the same prominence as favourable ones.

Open on the most recent real analysis or a clear import/run state. An unattended run must remain inspectable with no agent connected. Avoid defaulting to a chat screen. Provide direct navigation from aggregate results to individual measurements and back.

### Shared operation contract

The researcher uses the browser UI. The deterministic policy and VLM run as backend clients of the same typed scientific operations. They can finish investigations with the browser closed. Use one operation registry and validation path in the application service. A browser client can subscribe to progress and inspect results, while a local worker calls operations directly through a scoped session. Support independent human and agent viewports with optional “Follow agent” and “Return to my view”. Resolve every selection to immutable source coordinates before execution.

| Operation family | Minimum capabilities |
|---|---|
| Workspace | List acquisitions, inspect state and revisions, resolve coordinates, enumerate legal views, get run events, pause, resume and cancel. |
| TEM | Register fields, find corresponding crops, segment a field, inspect edges, sample intercepts, compare real magnifications. |
| SBF-SEM | Register stack, inspect a plane or sweep, link profiles, inspect a correspondence, reconstruct a patch, reslice and measure depth persistence. |
| Twin | Create a candidate geometry, set parameters, render either modality, predict discriminating observations, compare with evidence. |
| Research record | Query observations, record a hypothesis, run a comparison, attach counterevidence, submit a trace revision, review and export. |

Use stable IDs, explicit units, input revision, actor, request ID and idempotency key for mutations. Long operations return a run ID immediately. Validate requested coordinate systems, coverage, revision and cost before execution. Return machine-readable errors such as outside_overlap, unpaired_acquisitions, insufficient_depth or stale_revision. Repeating a request after reconnecting must not duplicate experiments.

### Engineering contract for the second harness

Inspect the current checkout and run the existing desk where possible. Use the following concrete references to recover the operating behaviour. Preserve the prior workspace. Give this harness its own study plans, database, locks, queues, budgets, artifacts and instance identity.

| Inspect | Implement for TEM and SBF-SEM |
|---|---|
| `nomad.cmd`, `nomad`, `src/nomad_harness/desk.py`, `desk_view.py`, `launch.py` | Locked uv runtime, stable repository-scoped desk, Windows psmux and Unix tmux attach, foreground mode, browser launch and retained job output. Reopening attaches once and dispatches nothing. |
| `ledger.py`, `supervision.py`, `capacity_control.py`, `attempt_usage.py`, `provenance.py` | Single-writer SQLite WAL ledger, worker identity, finite leases and retries, heartbeat, resource reservations, validated immutable products and replay. |
| `research.py`, `coding_agent.py`, `investigator.py`, `role_dispatch.py`, `cycle_runner.py` | Scoped research briefs, source-linked decisions, independent evaluation and controlled follow-ups. Keep the coding agent that develops a missing numerical operator separate from the VLM inspecting a specimen. |
| `dashboard.py`, `web/overview.js`, `web/research.js`, `web/app.js` | Return to a specimen from Overview, follow a question in Research, inspect decisions in Journal, see active work and recover failed jobs in Monitor. Every entry must open the relevant TEM pair, serial patch or twin run. |
| `docs/handoff/OPERATIONS.md`, `scripts/check_research_ui.py`, `scripts/check_figures.py` | Test the real browser application, numerical figures, operating instructions and recovery procedure. State which behaviours were observed locally. |

Use a Python controller with h5py and numerical workers, a typed local API, and a browser client with a tiled native-pixel viewer. Pin dependencies. Persist raw data references, transforms, masks, geometry and derived arrays as versioned artifacts. SQLite stores records, dependency edges, commands and ordered events. Separate personal view state, drafts and scientific revisions. Document actual executable equivalents for desk, import, submit, status, pause, resume, cancel, replay, export and browser checks under one microscopy command namespace.

**Research loop.** Freeze the question, eligible views, estimand, comparator, tolerances, source revisions, allowed interventions, budget and stop rule before each comparison. On release, the investigator receives the measurement, counterexample and earlier decisions. It proposes the next discriminating test with evidence IDs. The controller checks scope, duplicates, cost and eligibility. Workers perform it. The independent evaluator records the result, including negative or unresolved outcomes. A failed TEM registration can commission a landmark diagnostic. A suspected serial displacement can commission an alignment sensitivity test. Demonstrate both branches with a stopping condition. Support built-in operators and a configurable coding adapter that receives a scoped parent implementation, tests and isolated workspace. Validate submitted code independently before using it on study inputs.

**Durable execution.** Use deterministic job keys built from inputs, transforms, procedure, model, code, seed and configuration. Admit bounded numerical and agent work. Store worker start identity, attempt token and lease expiry. Write temporary products, validate axes, units and content, publish by digest and commit the receipt and event together. Reject expired writes. Resume from verified dependencies after a crash. Prevent a second controller from owning the queue. Pause drains active jobs and blocks new work. Record memory, time, device and model usage, partial readings and missing cost data. Keep recorded replay independent of fresh inference.

**Durable interaction.** Load a workspace snapshot and resume ordered events after its cursor. Preserve the chosen plane, magnification, physical footprint, layers, pinned profiles, selected trace, draft and table position across updates. Keep drafts locally recoverable and checkpoint them on the server. Never let an agent's navigation interrupt a drag. A researcher editing a revision while an agent runs retains both outcomes. The earlier receipt remains bound to its original revision. A stale write must surface the conflict and let the researcher compare or fork.

**Performance and use.** Fetch visible tiles first and prefetch neighbouring planes. Decode and mesh off the UI thread. Cancel obsolete requests, prevent late pixels from acquiring a new label, bound caches and preserve full-resolution measurements. Provide pointer-centred zoom, keyboard plane stepping, raw/overlay toggle, pinned comparisons, undo and direct links to exact evidence. On laptop displays favour a readable primary field with A/B switching. Test wide and laptop layouts, high DPI and concurrent workers. Measure p95 interaction latency, cached plane switching, restart time and memory during a 30-minute session. Report cold starts separately. Profile and fix stalls.

## 7. Make the observation the durable unit of scientific work

Use a queryable store with schema validation and immutable result revisions. Keep image arrays and large geometry in referenced artifacts. Preserve the distinction between an acquisition, anatomical candidate, measured quantity, observation, interpretation, hypothesis, experiment and review. Allow one observation to support multiple hypotheses and one experiment to contradict a previous interpretation.

Each measurement must resolve to its raw data hash, native coordinates, pixel calibration, region or trace revision, method and parameters, code and model versions, run, time, and uncertainty or reason it could not be estimated. Store numeric values through the measurement engine. Agents can attach interpretations to measurement IDs. Require explicit provenance for manually entered values. Preserve nulls with reason codes and distinguish missing, excluded, unresolved and measured zero.

Example of an **illustrative** observation payload. All IDs are placeholders. The referenced records carry the numerical results and full provenance.

```json
{
  "schema_version": 1,
  "observation_id": "example-obs-042",
  "revision": 1,
  "actor": {"kind": "vlm", "run_id": "example-run-08"},
  "target": {"trace_id": "example-trace-14", "revision": 3, "arc_nm": [1450, 1980]},
  "question": "Does apparent widening persist at finer sampling?",
  "evidence": [
    {"source": "T11", "kind": "acquired_tem", "measurement_id": "example-m1"},
    {"source": "T17", "kind": "acquired_tem", "measurement_id": "example-m2"}
  ],
  "relationship_id": "example-registration-03",
  "comparison_id": "example-comparison-17",
  "status": "unresolved",
  "reason_codes": ["registration_error_exceeds_width_tolerance"],
  "supersedes": null
}
```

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

## 9. Build order and release demonstration

Deliver each increment with real data, an executable command, a working browser interaction, a saved result, tests and restart behaviour. Keep a running handover of verified behaviour, unresolved gaps and exact next actions.

1. **Reopen a real experiment.** Launch the desk twice and verify a single owner. Pin a real TEM overlap and a 0028 profile. Move through the stack, close the browser mid-edit and restore both views and the draft. Demonstrate valid and rejected correspondence.
2. **Measure both modalities unattended.** Close the browser while both paths run. Kill one numerical worker during an artifact write. Verify that the other branch completes, the failed stage resumes within budget and results open at the native pixels. Demonstrate complete, partial and unmeasurable locations.
3. **Join through a controlled prediction.** Show the two candidate sheets, TEM profiles and SBF-SEM displacement under one frozen geometry experiment. Compare with real observations under their respective eligibility rules. Let a researcher fork the model parameters and revisit the earlier predictions.
4. **Investigate together.** Execute a deterministic review and a pretrained VLM investigation with the same allowed views. Let the human edit a contour while one run is live. Demonstrate revision conflicts, remeasurement, a counterexample and a reasoned follow-up. Verify that the agent can resume from stored scientific records in a new session.
5. **Recover and reproduce.** Interrupt the controller, reconnect two clients after a missed event range, inject a stale worker result, test a broken input path and restore a backup in a clean workspace. Verify digests, coordinate round trips, costs, journal links and both scientific outcomes. Test a missing model through an explicit unavailable state. Identify live and simulated tests separately.

Provide exact setup and recovery commands, the locked runtime, tested platforms, schema migrations, a small deterministic fixture, real-data verification receipts and a concise operator guide. Lead the demonstration with an observed membrane feature. Show what the TEM experiment measured, what serial evidence could resolve independently, how the twin predicted the observations and what remains uncertain. Report how to reproduce each view and decision.

### Research references to inspect during implementation

- [NOMAD challenge and source data](https://nomad.physik.hu-berlin.de/projects/NE1mfyAZTMGXYMzBg_bhCQ) — confirm the target, drawings, acquisition metadata and folder layout.
- [Schneider et al., On the Topological Complexity of Human Alveolar Epithelial Type 1 Cells](https://academic.oup.com/ajrccm/article/199/9/1153/8498012) — inspect the manual tracing intervals and Figure 2 for how serial evidence changes object identity.
- [Ochs, Timm et al., Collapse induration of alveoli is an ultrastructural finding in a COVID-19 patient](https://publications.ersnet.org/content/erj/57/5/2004165.full) — distinguish an exposed basal lamina from an interrupted one and inspect the importance of infoldings.
- [Timm, Lettau et al., The unremarkable alveolar epithelial glycocalyx](https://pmc.ncbi.nlm.nih.gov/articles/PMC10387119/) — examine sampling and exclusion decisions for a different biological layer. Derive and justify basal lamina criteria separately.
- [Volume electron microscopy — analyzing the lung](https://link.springer.com/article/10.1007/s00418-020-01916-3) — inspect alignment, manual tracing and interpretation limitations.
- [Schierz et al., Distribution and volume of mitochondria in alveolar epithelial type 1 cells in infant and adult human lungs](https://pmc.ncbi.nlm.nih.gov/articles/PMC11573795/) — examine how a serial observation motivated an independent quantitative investigation.
- [Russell et al., 3D correlative light and electron microscopy of cultured cells using serial blockface scanning electron microscopy](https://pmc.ncbi.nlm.nih.gov/articles/PMC5394779/) — inspect Figures 6 and 8 for what physical correspondence requires.
- [MoBIE correlative microscopy example](https://mobie.github.io/use-cases/clem.html) and [collection tables](https://mobie.github.io/tutorials/mobie_collection_table.html) — inspect how independent sources, transformations and saved views are represented.
- [Guo et al., Rethinking Connectome Proofreading](https://arxiv.org/abs/2612.10489) — inspect the preprint’s fixed-view, tool and evidence protocol comparisons. Adapt the experimental design to pulmonary morphology.
- [Covert et al., Learning to Maximize Mutual Information for Dynamic Feature Selection](https://proceedings.mlr.press/v202/covert23a) — use as a reference if implementing a learned acquisition policy after verifying the deterministic baseline.
