# INTERPLANE implementation brief

**Build a shared microscopy investigation from the first marked region to a replayable SEM–TEM comparison.**

Prepared for the repository agent · 17 December 2026 · [Repository snapshot](https://github.com/reversely/basement-membrane-segmentation/tree/1af492c4e4dccd4c0c5754f079b3fea8730051d2) · [NOMAD 1.12 project and acquisition notes](https://nomad.physik.hu-berlin.de/projects/NE1mfyAZTMGXYMzBg_bhCQ)

[Existing interfaces](#2-preserve-the-existing-interfaces) · [Workflow](#4-implement-the-investigation-in-six-stages) · [Worked example](#5-worked-investigation-using-the-committed-serial-crops) · [Revision contract](#6-shared-investigation-and-revision-contract) · [Agent decisions](#7-ground-the-autonomous-research-process) · [References](#8-literature-and-implementation-references) · [Acceptance tests](#9-verification-and-delivery)

## 1. Assignment

Extend the existing INTERPLANE application so a microscopist and an LLM can investigate how three-dimensional basal lamina geometry appears in a two-dimensional transmission electron micrograph. The researcher can initiate an investigation on an image, inspect the agent’s measurements, follow its experiments, correct its geometry, pursue a different explanation and return to either version. The agent can use algorithms to propose and test corrections, select the next observation from evidence, and resume after human intervention.

The deliverable is a working research environment. A well-supported unresolved question is a valid outcome. A gain in segmentation accuracy, a novel biological finding or a photorealistic rendering is unnecessary for acceptance. Demonstrate the complete workflow on real released acquisitions and verify the numerical methods on controlled specimens.

**Design rule.** Develop every capability through both the instrument and the interface. A researcher must be able to locate the evidence for an agent action, inspect the parameters and result, repeat it manually and see what depended on it. A human correction must change the inputs available to the next agent decision.

### First complete demonstration

1. Open a released TEM field, mark an apparent interruption and choose **Investigate in 3D**. Preserve the selection, scale, image layers and research question.
2. Let the agent propose several explanations, then watch it inspect a serial reference, compare registration methods and trace alternative boundaries.
3. Turn off **Follow agent**. Inspect a different face while the agent continues. Select a proposed path, correct a short segment and attach an explanation to that segment.
4. See the affected reconstruction, virtual cuts, width profiles and TEM comparisons marked for recomputation. Compare the original and revised results at the same pose. Inspect the source pixels behind a changed measurement.
5. Let the agent choose a discriminating follow-up. Branch, revisit a past observation, restart the service and replay the numerical work without a model call.

Build this path early. Develop each subsequent algorithm through it. Preserve existing routes, styling, instruments, saved sessions and keyboard or pointer interactions. Read the current checkout and reconcile ongoing changes before editing. Links below pin the reviewed version `1af492c` for reference. New commands and schemas in this brief are proposals.

## 2. Preserve the existing interfaces

Use the **Microscopy** workspace for the specimen and bring the **Investigation Desk** controls into its views. Retain the standalone desk as an entry point. Both should reopen the same investigation. A researcher who opens a contour from a saved trial should return to that trial with the original camera, pose, comparison and selection intact.

| Existing surface and code | Preserve | Extend within that surface |
|---|---|---|
| [Dashboard](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/web/overview.html), [activity and worklog](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/web/overview.js) | Current work, recent outputs, attention queue, filtered history | Open the exact interrupted investigation, disputed contour or requested review from an activity item. |
| [Collection and viewer](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/web/index.html), [application state](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/web/app.js), [navigation](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/web/viewer.js) | Import, calibrated navigation, display layers, draft recovery, revision history | Bind each selection to a collection, field, coordinate frame, investigator and branch. Preserve unsaved drafts across navigation. |
| [Native inspection](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/web/native.js), [profiles](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/web/profiles.js) | Native pixels, overlays, profile placement, magnification comparison and face navigation | Anchor a question or a correction to a region, point, path, face, intercept or profile station. |
| [Virtual sectioning](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/web/workbench.js), [3D geometry](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/web/geometry.js), [plots](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/web/plots.js) | Surface and plane controls, draggable handles, acquired and computed views, linked plots, Candidates, Experiments and Judgments | Load alternative geometry versions, compare identical cuts, show coverage and identify the faces behind each measurement. |
| [Conditional prediction](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/web/prediction.js) | Acquired image, selected surface, prediction, station cursor, disagreement list, saved cuts and review history | Distinguish frozen predictions from later explorations. Show alternative explanations and which observations distinguish them. |
| [Studio layout](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/studio/web/index.html), [desk controls](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/studio/web/desk.js), [view snapshots](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/studio/web/views.js) | Follow agent, Return to my view, guidance, notes, pause, resume, stop, branch, operation details, export and verification | Make these controls available throughout Microscopy. Let a researcher toggle an activity rail without covering the measurement under review. |
| [Research map](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/web/research.js), [run monitor](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/web/index.html), [monitor logic](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/web/app.js) | Evidence relationships, method comparisons, decisions, jobs and exceptions | Link local ambiguities to follow-up experiments, literature and operator changes. Link results back to the source region. |
| [Presentation](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/web/presentation/index.html), [story](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/web/presentation/story.js), [volume](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/web/presentation/volume.js) | Guided comparison of TEM, the serial stack, profile, cut and prediction | Let a saved investigation supply a curated sequence of replayable views with provenance and clear limitations. |

Use these existing screenshots as visual regression references. Preserve the inspection density, panel relationships and color conventions. Keep text and line styles available for distinguishing layers without color.

| Native inspection | Virtual experimentation |
|---|---|
| [TEM measurement stations](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/docs/progress/microscopy-ui/tem.png) · [Serial reconstruction and source crop](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/docs/progress/microscopy-ui/serial.png) | [Tilt and slab controls](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/docs/progress/microscopy-ui/tilt.png) · [Source contour](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/docs/progress/microscopy-ui/contour.png) |
| [Conditional prediction and linked width graph](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/docs/progress/microscopy-interplane/prediction.png) · [Selected cut](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/docs/progress/microscopy-interplane/cut.png) | [Trial replay and judgments](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/docs/progress/microscopy-ui/replay.png) · [Study evidence](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/docs/progress/microscopy-interplane/evidence.png) |

### The integration problem

The [desk guide](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/docs/INVESTIGATION_DESK.md) describes a provider for four released TEM crops and seven serial crops. Studio’s `track` reads a precomputed trace. Its `cut` intersects linearly connected stations with a plane through 0028. Its direct point edit is researcher-only. The full workbench separately reconstructs signed-distance fields and renders finite slabs. The conditional study builds a separate serial reference bank. These paths do not yet share one revisable specimen.

Start by making **one contour edit flow all the way through the real renderer into an updated comparison**. The desk’s line intersection remains useful as a quick preview. Label it accordingly. A saved volumetric experiment must resolve the actual geometry version, field, calibration and renderer that produced it.

## 3. Scientific constraints the UI must expose

| Evidence | Implementation consequence |
|---|---|
| The seven SBF-SEM faces are numbered 0025–0031. Only 0031 has a supplied drawing. | Distinguish drawing-seeded, automatically detected, propagated, researcher-edited and unsupported segments. Show the origin of each segment. A seed cannot serve as independent validation of itself. |
| The TEM and serial acquisitions lack a verified spatial registration to one another. | Link them as morphological analogues. A selected TEM pixel has no known homologous SEM pixel. Link views by comparison ID and local measurement station. Show spatial correspondence only inside a verified coordinate frame. |
| The [field manifest](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/docs/reference/nomad_inputs.json) lists 13 TEM fields in the pinned study subset, nine annotated, with pitches near 3.377, 5.510 and 15.610 nm/px. SEM sampling is 7 nm/px laterally. | Read each axis from the acquisition. Preserve native pixels alongside resampled data. Never treat a 5 nm computation grid as acquired resolution or count duplicate native samples twice. |
| [The importer](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/nomad_data.py) records approximately 70 nm in the README and a 50 nm sample entry on 0028. The physical serial cut increment remains unverified. | Store SEM step and TEM slab thickness separately. Use 50 and 70 nm as explicit **sensitivity scenarios** for serial spacing. Seven faces span six intervals, giving 300 or 420 nm between outer face centers. Display the active assumption on every affected measurement. |
| Drawing width, image-derived edge separation, projected width and physical thickness are different measurements. | Label each quantity, estimator, orientation, units and coverage. A missing drawing or unsupported section cannot establish a biological opening. Distinguish a single apparent band from demonstrated anatomical fusion. |

Keep the [original methodology](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/docs/INTERPLANE.md), [conditional study record](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/docs/progress/microscopy-interplane.md) and [virtual section comparisons](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/docs/progress/microscopy-join.md) available from the relevant views. In the original automatic study, none of the four tracks reaching 0031 touched its drawing. Require a visible source-identity review before treating a candidate as a basal lamina reference. Retain rejected and uncertain tracks for inspection.

## 4. Implement the investigation in six stages

### Stage 1 — Open the question on the image

**Researcher experience.** Select a membrane interval with the existing Region or Profile tool. Offer **Investigate in 3D** and **Ask about selection**. Show the objective, selected field, scale, acquisition type and relevant overlays. A question such as “Why did you follow this membrane?” carries the selected contour segment and revision automatically. The researcher can start from an SEM face as well as a TEM observation.

**Instrument and agent.** Adapt [Studio’s provider](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/studio/preloaded.py) to resolve [stored acquisitions](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/images.py) through [the collection registry](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/store.py) and [verified NOMAD import](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/nomad_data.py). Retain the bundled provider for offline exercises. Extract display-to-native transforms from the viewer. Give the agent a calibrated crop, overview with position marker, selection geometry, acquisition provenance, visibility permissions and previous findings. Send only permitted material to the chosen backend.

**Acceptance.** Select a zoomed crop, place a point near its edge, change magnification, open another view and return. The point maps back to the same native sample. Two clients can see the same question and different local views. An agent action cannot overwrite either client’s unsaved draft.

### Stage 2 — Investigate the serial anatomy

**Researcher experience.** On SBF-SEM, step between faces with **Hold aligned position**. Toggle raw, aligned, traced and alternative contours. Selecting a displacement peak highlights its station on adjacent faces and the 3D reconstruction. Show local registration quality, transformations, missing support and which structure the algorithm followed. Provide a direct path back to the selected TEM question.

**Instrument and agent.** Reuse [acquisition, drift and sampling](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/acquire.py), [component tracking](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/patches.py) and the seed and optical-flow logic in [the presentation exporter](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/scripts/export_presentation.py). Extract reusable functions with inputs for the native ROI and anchor. Keep the original exporter reproducible. Add `register_faces`, `seed_contour`, `propagate_contour`, `check_tracking` and `compare_contours` to the shared registry.

- Compare raw coordinates, global translation and a local alternative. Preserve forward and inverse transforms with coordinate conventions. Check registration against surrounding tissue outside the candidate membrane where possible.
- Propagate the 0031 seed backwards and compare with an independently initialized automatic track. Track forward again to measure cycle consistency. Report failures and potential switches to an adjacent cell membrane or collagen fiber.
- Where the path bends, bifurcates or disappears, inspect every available intervening face. Increase local tracing density where warranted. Preserve an unsupported interval when the evidence runs out.
- Ask the agent to distinguish image translation, actual surface curvature and tracking error before revising a path. Reject the practice of selecting the smoothest reconstruction by default.

**Acceptance.** A reviewer can identify the source of each station, toggle registration without mutating raw coordinates, inspect the residual displacement and reproduce the registration example in §5. A failed track remains visible with a reason.

### Stage 3 — Correct geometry and retain alternatives

**Researcher experience.** Turn **Source contours** into an editable inspection view. Preserve the source-coordinate readout and raw image. Display the original and alternative paths as individually selectable layers. Show linked edge profiles, adjacent observations and a 3D preview. Provide **Accept on this branch**, **Reject**, **Keep both**, **Edit points** and **Ask agent to investigate**. Display a concise preview of downstream cuts and comparisons a change would affect.

**Instrument and agent.** Adapt [native paired-edge fitting](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/src/interplane/boundary.py), [flank alignment](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/src/interplane/flank_alignment.py) and [matched curved routes](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/src/interplane/curved_routes.py). Their current evaluation scopes and field assumptions matter. Extract numerical kernels or use a versioned adapter. The curved-route census tests reachability and does not select an anatomically correct path. Preserve the [original feasibility study](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/docs/progress/maps/curved-routes-result.md).

Add profile sampling along local normals. Generate competing edge pairs and routes with a constrained optimizer such as dynamic programming. Score native gradient support, continuity, displacement and neighbouring-face consistency separately. Include an unresolved or interrupted path. Compare an alternative route that leaves the old mask against the existing overlap-constrained refinement. Preserve genuine changes in orientation and branching.

The agent may request a bounded optimization and adopt a candidate on its own working branch. Keep unrestricted point editing under researcher control. A raw human correction persists until explicitly superseded. The following is a proposed operation, with illustrative bounds.

```json
{
  "op": "optimize_contour",
  "branch": "registration-review",
  "base_geometry_revision": 6,
  "selection": {"face": "0028", "stations": [110, 145]},
  "method": "paired_gradient_dynamic_programming",
  "constraints": {
    "maximum_displacement_nm": 70,
    "preserve_endpoints": true,
    "allow_interruption": true
  },
  "compare_against": "current_revision",
  "reason": "The propagated route and the native edge pair diverge here."
}
```

Convert an accepted centerline and its supported boundaries into a versioned ribbon or mask before volume reconstruction. Where only a centerline exists, permit a line intersection or show an explicit width assumption. Keep every contour’s support and boundary provenance. Reuse [signed-distance reconstruction](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/virtual_section.py) and [surface display](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/surfaces.py). Compare it with a station-correspondence surface on rapidly moving folds. A missing face and a confidently empty region require different representations.

**Acceptance.** A direct human edit and an algorithmic proposal traverse the same provenance and dependency path. Correcting face 0028 changes the appropriate geometry product. A controlled example produces a measurable change in a dependent cut. A nonintersecting control remains unchanged. A result arriving from a stale agent decision cannot silently replace the correction.

### Stage 4 — Acquire a virtual section

**Researcher experience.** Preserve the current 3D workbench, gold cutting handles, view rotation, plane toggles, acquired comparator, computed section, measurement graph and trial tabs. Let the agent operate the same calibrated controls. Offer a linked A/B view with **Same pose, different geometry** and **Same geometry, different pose**. Keep the camera independent from the specimen-to-section transform. Show a hatched unsupported region, named contributing faces, active assumptions and the difference from the reference cut.

**Instrument and agent.** Reuse [pose, transform, render, measure and compare](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/sectioning.py), [candidate search](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/search.py), [trial operations](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/join_api.py) and [evidence resolution](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/evidence.py). Retain the original angle and slab sweep for replay. Add a new version for other poses and thicknesses. Render previews during dragging, cancel superseded previews and save full-resolution products only on explicit experiment commitment. Store the transformation matrix, integration step, actual support, per-sample contributions, renderer version and result digest.

| Model selectable in the UI | Implement and expose | Verification before use |
|---|---|---|
| Geometric occupancy | Integrate supported material through a finite slab. Display occupancy, intersections, empty rows, multiple bands and boundary exclusions. | Analytic sheet and tilted slab tests, convergence with integration step, support at volume edges. |
| Approximate stained-tissue projection | Preserve raw serial intensities. Model contrast polarity, depth response and inferred stain density separately. Project an effective attenuation field along rays, then apply documented blur, sampling and noise. Show the inferred field and assumptions. | Uniform phantom, monotonic attenuation, reproducible noise, sensitivity to the SEM depth model and stain mapping. |
| Physical TEM simulation | Add a replaceable backend for potential-based electron propagation. Record potential model, units, section preparation, voltage, optical parameters and detector response. Show a configuration or validation gap when inputs are unavailable. | Compare with known potentials and reference simulations. Report which components have experimental calibration. Treat physical fidelity as a separate claim. |

Implement geometric acquisition first, then the approximate model. Keep a documented physical backend contract. Raw SEM intensities are instrument observations. A conversion to specimen potential requires a defensible specimen model. An interpolated voxel does not recover unobserved sub-slice structure.

```json
{
  "op": "acquire_virtual_tem",
  "geometry_revision": 7,
  "serial_step_nm": 70,
  "step_status": "assumed",
  "pose": {"angle_deg": 25, "tilt_deg": 10, "depth_nm": 35},
  "slab_nm": 70,
  "pixel_pitch_from": "T11",
  "renderer": "geometric_occupancy",
  "compare_with": "same_pose_parent_revision"
}
```

**Acceptance.** A saved agent cut reopens with the same planes, angles, slab, projected array and coverage as the numerical operation. Selecting a disputed station opens contributing SEM contours. Dropping a face exposes lost support. An independent researcher can change the cut on another branch without moving the agent’s working pose.

### Stage 5 — Compare the projection with acquired TEM

**Researcher experience.** Keep the acquired image, 3D candidate, projection and linked width plot in the existing Conditional prediction layout. Use Candidates for alternatives, Experiments for saved observations and Judgments for attributed interpretations. Include controls for raw pixels, original segmentation, predicted morphology and revised boundaries. Hovering a station highlights the corresponding local coordinates in the comparison. Display all candidate poses and an explicit “Unpaired acquisitions” indicator.

**Instrument and agent.** Reuse [censored contexts and reference banks](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/interplane_inputs.py), [context-only prediction](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/conditional.py), [study locking and verification](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/interplane.py), [reveal and refinement](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/interplane_eval.py) and [review and export](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/interplane_api.py). Pass the selected geometry revision into a new reference-bank builder. Record the exact source surface, pose and registration for every retrieved section.

Offer two clearly separated workflows.

- **Exploratory investigation.** Permit image inspection, new cuts, correction and branching. Compare width profiles, curvature, band separation, gaps, edge evidence and anatomy. Return multiple compatible explanations and a reason each survived. A researcher-selected visible site stays exploratory.
- **Locked prediction.** Retain the historical censoring, excluded overlap groups, one winning pose per parent, distinct-parent weighting and original controls. Before the lock, keep withheld pixels, drawings, uncensored thumbnails, prior revealed judgments and target-derived features out of the model packet and the researcher’s blinded view. An independent evaluator owns reveal. Changes made after reveal create exploratory descendants.

Compare the original image, interpolation, other-region TEM references and serial geometry on common support. Record actual changes in routes, eligible rows, ties, exclusions, coverage and whether a proposed revision could influence the outcome. Keep the previous conservative `guidance()` as a control. It preserves gaps and rejects different routes. Test a divergent route in its own versioned comparison. A similar projection supports morphological compatibility only.

**Acceptance.** Invert hidden intensities and check that admissible site selection, agent inputs, rankings, weights and locked predictions are unchanged. Changing an exploratory contour updates its derived reference projections while all prior locked predictions remain byte-identical. The reviewer can reopen both.

### Stage 6 — Review, resume and commission follow-ups

**Researcher experience.** Keep an expandable activity panel showing the objective, current observation, competing explanations, evidence for and against each, current operation, proposed next test and remaining allowance. Each entry opens the exact image, pose, relevant plot and evidence. Distinguish **Add note** from **Guide agent**. A researcher can interrupt, branch from any event, restore an earlier revision or return to the current one.

**Instrument and agent.** Combine [Studio’s decision interface](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/studio/agent.py), [operation registry](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/studio/operations.py) and [ledger](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/studio/ledger.py) with the [research controller](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/src/nomad_harness/cycle_runner.py), [investigator](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/src/nomad_harness/investigator.py) and [bounded literature process](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/src/nomad_harness/cycle_literature.py). Use the [research API guide](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/docs/RESEARCH_API.md) to preserve existing permissions and independent evaluation.

When similar tracking failures recur, the agent should be able to collect counterexamples, open a methodological question on the research map and propose an operator comparison with controls. Link it to the run monitor. Keep code development and evaluation in their existing isolated processes. A newly verified operator becomes available as a new version. Invite the researcher to replay affected cases on a branch.

**Acceptance.** A researcher can start at a dashboard alert, reach an exact disputed measurement, inspect the supporting study, redirect the agent, close the browser and resume after restart. The worklog and presentation can reopen the same evidence. An exhausted budget saves the outstanding question and proposed next step.

## 5. Worked investigation using the committed serial crops

**Question.** Face 0027 appears displaced relative to its neighbours. How much of that displacement survives image-based registration, and does the difference alter the predicted section?

Use the seven [committed crops](https://github.com/reversely/basement-membrane-segmentation/tree/1af492c4e4dccd4c0c5754f079b3fea8730051d2/web/presentation/data) and [corresponding trace stations](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/web/presentation/data/study.json). These are drawing-seeded optical-flow tracks. The following read-only calculation was reproduced on the pinned snapshot. It provides an interface and numerical regression fixture. It does not establish the true anatomical route.

| Intermediate face | Median midpoint deviation in raw coordinates, nm | After global registration, nm |
|---|---:|---:|
| 0026 | 75.53 | 16.82 |
| 0027 | 145.08 | 16.63 |
| 0028 | 85.62 | 8.24 |
| 0029 | 86.74 | 22.31 |
| 0030 | 92.54 | 24.94 |

**Reproduction.** Reverse the stored trace order into 0025 through 0031. Retain all 284 corresponding stations. For each intermediate face, compute the median Euclidean distance between each station and the midpoint of its two neighbouring stations. Convert pixels to nanometres at 7 nm/px. For the registered version, subtract a 12 px Gaussian blur from each full-resolution grayscale crop, cross-correlate adjacent images using the unnormalized FFT product, wrap the integer peak into signed displacement and accumulate translations relative to 0025. Add these translations to the raw points before recomputing the metric.

```python
# Run from the repository root with NumPy, SciPy and Pillow available.
from pathlib import Path
import json
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

root = Path("web/presentation/data")
points = np.asarray(json.loads((root / "study.json").read_text())["traces"])[::-1]
frames = np.stack([np.asarray(Image.open(root / f"{i}.png").convert("L"))
                   for i in range(25, 32)]).astype(np.float32)
frames -= gaussian_filter(frames, (0, 12, 12))

def translation(a, b):
    corr = np.fft.ifft2(np.fft.fft2(a) * np.fft.fft2(b).conj()).real
    peak = np.array(np.unravel_index(corr.argmax(), corr.shape))
    size = np.array(corr.shape)
    return np.where(peak > size / 2, peak - size, peak)[::-1]

def deviation(p):
    residual = p[1:-1] - (p[:-2] + p[2:]) / 2
    return 7 * np.median(np.linalg.norm(residual, axis=2), axis=1)

shifts = np.cumsum([[0, 0]] + [translation(a, b)
                   for a, b in zip(frames, frames[1:])], axis=0)
print(np.column_stack((deviation(points), deviation(points + shifts[:, None]))).round(2))
```

The expected cumulative offsets in native x,y pixels are `[(0,0),(-1,-1),(13,10),(-5,-2),(0,-7),(3,13),(1,6)]`. The repository’s existing `acquire.drift()` uses downsampled inputs. Keep both variants identifiable and compare them on common support.

**What the agent does next.** Open the largest residual in the serial viewer. Check background registration away from the membrane, inspect a neighbouring strand and compare forward and backward flow. Save a fixed world-space plane through the chosen region. Apply the same coordinate convention to both reconstructions and the plane. Measure how registration affects the section profile, support and candidate ranking. A uniform change of coordinate origin alone must not change the physical prediction.

Display the comparison in Experiments. Let the researcher select the residual, edit a suspect interval and replay the fixed pose. A reduction in midpoint deviation shows sensitivity to registration. It cannot distinguish true biological displacement from tracking error by itself. The consequence for virtual sections remains an open experiment.

## 6. Shared investigation and revision contract

Use one stable investigation ID across the current services. Keep the existing [scientific records](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/records.py), [workspace store](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/store.py) and [Studio journal](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/studio/ledger.py). Introduce an adapter linking their IDs and immutable products. Maintain one authoritative writer for each record type. Avoid parallel copies of contour state whose relationship can drift.

| State | Minimum contents | Ownership |
|---|---|---|
| Investigation | Objective, collection and source hashes, mode, branch, parent event, current geometry, active alternatives, open questions, allowed operations, budget and status | Controller, persisted |
| Spatial anchor | Native acquisition and crop origin, coordinate frame, points or station range, local-to-native transform, calibration, registration version, geometry and optional plot or trial ID | Shared evidence |
| Geometry revision | Parent revisions, per-face paths, boundary and support masks, provenance by interval, transforms, method and version, constraints, operator, reason and manual overrides | Immutable product with branch pointer |
| Observation | Input product IDs, operation version, arguments, actor, units, numerical outputs, exclusions, support, elapsed time, cost, result digest and references | Append-only event |
| Working view | Active tab, field, cursor, zoom, pan, camera, overlays, profile, section pose, selected event and pending draft | Per client, saved independently |
| Evidence view | Reopenable snapshot of the relevant working view attached to an observation, with immutable scientific product references | Shared, read-only until branched |

A collection display revision, a geometry revision, an investigation event number and a locked study are different identities. Expose them in Operation details. Extend `snapshot()`, `restore()` and `show()` so historical actions reconstruct the state at the original event. A link must open a specific observation even after the current branch advances.

### How an edit propagates

```mermaid
flowchart TD
    A["Face 0028 correction"] --> B["New contour revision"]
    B --> C["Rebuild affected surface"]
    C --> D["Render dependent sections"]
    D --> E["Remeasure profiles and coverage"]
    E --> F["Update exploratory comparisons"]
    F --> G["Compare with parent at fixed pose"]
    G --> H["Choose next observation"]
    G --> I["Retain competing explanations"]
```

- Record which faces, stations, interpolation neighbours and transforms contributed to each product. A change in registration can affect a wider area than a single point edit. Recompute conservatively where the dependency extent is unknown.
- Mark affected descendants stale immediately. Display **Previous revision**, **Recomputing**, **Current** or **Failed**. Retain older products for comparison. Reuse unchanged products by input and operator digest. Never replace a historical result in place.
- Validate the base revision and request ID at dispatch and publication. A correction invalidates pending decisions based on superseded evidence. Log late results with their original revision. Offer a branch when edits conflict. Do not discard a local draft.
- Preserve **Follow agent** as opt-in. Snapshot the researcher’s state before following. Restore it on **Return to my view**. If the evidence changed while the researcher was away, show what changed and let them reopen the prior version.
- Make profile dragging and camera motion responsive while numerical jobs run. Coalesce slider previews. Sequence responses so older previews cannot overwrite newer ones. Provide numeric input, keyboard control, reset and explicit save alongside direct manipulation.
- Separate ordinary observations from instructions. Guidance redirects the next decision. A geometry correction changes the scientific state. Pause and stop invalidate outstanding turns. Resuming after a crash must not silently repeat a paid model request.

## 7. Ground the autonomous research process

### An inner loop for the region

At each turn, provide the agent with the active question, authorized images and measurements, current geometry, competing explanations, relevant literature entries, latest human guidance, counterevidence, available tools and remaining allowance. Preserve important facts across turns even when the recent transcript is truncated. The existing agent packet omits large arrays. Supply bounded plots, linked crops and on-demand numerical summaries so the agent can inspect a disputed profile or cut.

Require an observable decision record. Store a concise scientific rationale, the evidence IDs used, a testable expectation and what observation would change the interpretation. Validate referenced IDs and parameters in the controller. Keep one authorized operation per turn. The controller computes the result and records the receipt.

```json
{
  "question": "Does a fold explain the apparent interruption?",
  "hypotheses": ["continuous_fold", "aperture", "overlap", "tracking_error"],
  "evidence_refs": ["event-41", "event-44"],
  "counterevidence_refs": ["event-47"],
  "geometry_revisions": [6, 7],
  "unresolved": ["depth increment", "identity of the adjacent strand"],
  "method_refs": ["L1", "L3"],
  "next_test": {
    "op": "compare_fixed_pose",
    "vary": "geometry_revision",
    "hold_fixed": ["world_plane", "slab_nm", "sampling", "renderer"],
    "expectation": "A tracking-dependent interruption changes when the route changes.",
    "decision_rule": "Inspect the disputed source contour if only one revision shows the gap."
  }
}
```

This example uses illustrative identifiers. The interface should display each reference as a link to evidence. The model can request a correction, run a controlled experiment, inspect evidence, record a judgment or ask for a specific human decision. Preserve the offline policy as a reproducible baseline. Keep backend selection explicit, retain the current remote-sharing consent, and provide a local inspection and replay path.

| Observation | Productive next operation | What the researcher should see |
|---|---|---|
| Several stations shift together | Compare global and local registration using surrounding tissue | Raw and aligned positions with residual vectors |
| A path could switch to a neighbouring structure | Trace alternatives with identical endpoints and inspect native normal profiles | Two labelled contours, gradients and anatomical context |
| Apparent width increases | Hold geometry fixed and vary angle, then slab thickness separately | Linked section, width curve and supported range |
| One band replaces two nearby bands | Compare two separated sheets, a fold and a shared layer | Candidate surfaces with projected band separations and ambiguities |
| An apparent interruption depends on one face | Omit that face, then test explicit interpolation variants | Lost support distinguished from a persistent gap |
| Several models fit equally well | Choose the next available observation on which their predictions differ most | Expected differences, control, cost and observed outcome |
| No remaining observation separates them | Record unresolved alternatives and the additional acquisition required | Saved evidence, limitations and resumable next step |

Prioritize tests that distinguish live explanations, expose a fragile assumption or check a contradiction within the remaining budget. Avoid repeating an identical operation unless replication is the purpose. A virtual recut tests consequences of a model. It cannot supply independent experimental anatomy.

### An outer loop for improving methods

Use [the existing literature map](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/docs/progress/maps/interplane-literature.md), research map and controller for recurring problems. A sequence of wrong-strand corrections can commission a comparison of tracking algorithms. Preserve source cases, matched controls, failure criteria, held regions and resource accounting. Report outcomes back to the originating investigations. A new method must identify what it changes and which prior cases can be rerun.

For every literature entry, retain citation, method or figure, modality, tissue, specimen preparation, applicable observation, proposed operation, assumptions, counterexample and limits of transfer. Display **Why this test?** next to the agent action with direct access to the relevant passage or figure. Separate a published finding from a method proposed by the agent. If evidence is insufficient, log a targeted research question and retain uncertainty.

## 8. Literature and implementation references

### Primary microscopy references

| ID and source | What to read and implement | Limit of transfer |
|---|---|---|
| L1 · Sirianni et al. (2006), [Alteration of Fibroblast Architecture and Loss of Basal Lamina Apertures in Human Emphysematous Lung](https://pmc.ncbi.nlm.nih.gov/articles/PMC2662946/) | Reconstruction results, Figures 1–4 and Table 1. Separate measured 2D gaps from 3D apertures. Include slit geometry and adjacent cellular processes. | Published aperture dimensions can inform phantoms. They are not labels for NOMAD. |
| L2 · Schneider et al. (2020), [The Three-Dimensional Ultrastructure of the Human Alveolar Epithelium Revealed by Focused Ion Beam Electron Microscopy](https://pmc.ncbi.nlm.nih.gov/articles/PMC7038159/) | §4.3 and the reconstructed cell contacts. Increase tracing density in complex regions and retain the surrounding anatomy. | Their FIB-SEM acquisition has much denser axial coverage. |
| L3 · Lettau et al. (2022), [The ultrastructural heterogeneity of lung surfactant revealed by serial section electron tomography](https://doi.org/10.1152/ajplung.00020.2022) · [PubMed](https://pubmed.ncbi.nlm.nih.gov/35438000/) | Inspect the conventional TEM comparisons and 3D reconstructions. Ask whether alternative orientations of a common architecture explain distinct 2D appearances. | The specimen is surfactant and the instrument is electron tomography. Borrow the investigative logic. |
| L4 · Wan et al. (2017), [Electron tomography simulator with realistic 3D phantom for evaluation of acquisition, alignment and reconstruction methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC5773259/) | §§2.1–2.2 and 5–6. Study SBF-derived phantoms, intensity mapping, attenuation, acquisition geometry and independent validation. | A functional simulation can verify a reconstruction algorithm without establishing physical agreement with a matched TEM image. |
| L5 · He et al. (2018), [Biological serial block face scanning electron microscopy at improved z-resolution based on Monte Carlo model](https://pmc.ncbi.nlm.nih.gov/articles/PMC6113311/) | Figures 1–3 and dual-energy experiments. Model how backscatter integrates stain over depth and depends on beam energy. | Dual-energy recovery requires additional acquisition information. Their depth response cannot be assigned directly to these images. |
| L6 · Deng et al. (2020), [Isotropic Reconstruction of 3D EM Images with Unsupervised Degradation Learning](https://xueyangfu.github.io/paper/2020/MICCAI.pdf) | Tables 1–3. Compare reconstruction under matched and mismatched degradation assumptions. | Simulated axial downsampling is a useful control for model mismatch. It does not establish TEM contrast fidelity. |

### Preserve the repository’s eight-study map

Retain the [full screening notes and controlled tests](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/docs/progress/maps/interplane-literature.md). Preserve their evidence levels, including entries supported only by abstracts. Connect the relevant entry to each operation.

1. [Kamenetsky, Rangayyan and Benediktsson](https://pmc.ncbi.nlm.nih.gov/articles/PMC3046663/) — localization and native edge measurement.
2. [González-Marfil, Gómez-de-Mariscal and Arganda-Carreras, DINOSim](https://pubmed.ncbi.nlm.nih.gov/42952137/) — reference-based recognition.
3. [Qiu et al.](https://arxiv.org/abs/2404.00667) — sparse supervision and annotation refinement across EM domains.
4. [Bhardwaj et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC13060279/) — multimodal training and transfer controls.
5. [Coupé et al.](https://pubmed.ncbi.nlm.nih.gov/20851199/) — context-based reference selection.
6. [Jia et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC12998695/) — distinguish prediction from image-conditioned correction.
7. [Sirianni et al.](https://pubmed.ncbi.nlm.nih.gov/16415275/) — preserve interruptions and investigate apertures.
8. [Jensen, Gundersen and Østerby](https://pubmed.ncbi.nlm.nih.gov/423237/) — distinguish apparent intercepts from thickness distributions.

### Optional instrument backends

[DTMicroscope’s preloaded STEM implementation](https://github.com/pycroscopy/DTMicroscope/blob/main/DTMicroscope/base/stem.py) is a reference for replay and tool access. The repo already supplies preloaded images. Keep that path operational. Evaluate [TEM-Simulator](https://tem-simulator.sourceforge.net/) and [abTEM PotentialArray](https://github.com/abTEM/abTEM/blob/main/abtem/potentials/iam.py#L2476) against explicit specimen input requirements before adopting either. [ASTRA](https://astra-toolbox.com/) is an option for volume projection. Record backend, version, units and any conversion assumptions in the saved trial.

## 9. Verification and delivery

### Acceptance matrix

| Capability | Numerical or controller check | Browser evidence |
|---|---|---|
| Reconstruction | Extend [the phantom fixtures](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/phantoms.py) with flat and tapered sheets, a continuous fold, an aperture, two nearby sheets and a partial volume. Define truth before sampling. | Compare truth, sampled observations, inferred surface and uncertainty at a selected station. |
| Registration and correction | Inject known shifts and wrong-strand edits. Check transform direction, change recovery, untouched controls and preserved gaps. | One click links a residual peak to source pixels and the before/after cut. |
| Withheld-face prediction | Remove an intermediate image **before** registration, optical flow, tracing and fitting. Rebuild from permitted inputs. Score native image evidence or independently supplied contours. | Mark the held face and show the prediction before reveal. Distinguish this experiment from dropping a face from an already fitted surface. |
| Cross-modal assessment | Compare common-support errors, supported lengths, gap status, edge evidence, route changes and abstentions. Report fields and overlap groups. | Toggle the original, interpolation, TEM-only and serial alternatives at identical stations. Show exclusions and denominators. |
| Agent contribution | Compare the agent, fixed local workflow and budget-matched random legal actions on known and deliberately ambiguous cases. Count useful discriminations, wrong edits, appropriate abstentions, interventions and cost. | Inspect a decision and counterexample, with the cited source and next action. |
| Human collaboration | Two browser clients, simultaneous navigation, an edit during an agent turn, stale response rejection, branch isolation and recovery. | Follow, return, edit, pause, resume, compare branches and restore independent zoom, profile and camera. |
| Reproducibility | Replay receipts without the LLM. Verify input and product hashes for deterministic operations. Declare tolerances for floating-point backend differences. | Reopen an exported case after restart. Show unavailable assets explicitly and never substitute another image. |

### Existing checks to extend

Run from the repository root in the appropriate environment. Keep existing studies and personal workspaces intact. Use disposable fixtures or isolated copies for writing tests.

```sh
uv run --project microscopy --locked python -m pytest -q microscopy/check_studio.py microscopy/checks.py microscopy/check_science.py microscopy/check_recovery.py microscopy/check_interplane.py
uv run --project microscopy --locked python -m microscopy.check_studio_browser
```

Read [the two-client Studio exercise](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/check_studio_browser.py), [controller checks](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/check_studio.py), [science checks](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/check_science.py), [prediction leakage tests](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/check_interplane.py) and [recovery test](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/check_recovery.py). Extend them instead of replacing existing assertions. Preserve checks at desktop and narrow widths. Include screenshots for native inspection, contour editing, alternate geometry, lost support, human intervention and replay.

The following real-data checks use an installed collection with completed analysis, stored products and a completed conditional study. The browser checks require a graphical browser environment. Read [workbench checks](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/check_browser.py), [prediction checks](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/check_prediction_browser.py) and [trial replay](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/microscopy/check_replay.py) for fixture requirements.

```sh
uv run --project microscopy --locked python -m microscopy.check_browser
uv run --project microscopy --locked python -m microscopy.check_prediction_browser
uv run --project microscopy --locked python -m microscopy.check_replay
```

For changes to the study kernels, also run the relevant root tests for [geometry](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/tests/test_geometry.py), [native boundaries](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/tests/test_interplane_boundary.py), [curved routes](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/tests/test_curved_routes.py) and [serial recognition](https://github.com/reversely/basement-membrane-segmentation/blob/1af492c4e4dccd4c0c5754f079b3fea8730051d2/tests/test_serial_recognition.py) in the root environment. Report checks actually run, missing fixtures and reproducible commands for any remaining checks.

### Delivery sequence

1. **Shared investigation.** Connect the existing controls to the full viewer. Demonstrate spatial questions, independent views, activity navigation, follow and return.
2. **Editable serial specimen.** Deliver the registration walkthrough, alternative contours, provenance and controlled human and agent corrections.
3. **Recomputed experiment.** Carry a real correction into the signed-distance volume, linked fixed-pose comparison and revised morphology. Preserve the old trial.
4. **Cross-modal inquiry.** Integrate candidate comparisons, explicit uncertainty, frozen predictions, exploratory branches, the approximate image model and the physical backend contract.
5. **Evidence-driven autonomy.** Demonstrate different actions for drift, an ambiguous route and a probable gap. Link the literature and a researcher correction to the agent’s next decision. Surface method-level follow-ups through the research map.
6. **Release evidence.** Deliver the replayable real-data investigation, synthetic controls, browser regression results, updated operating guide, source-linked methodology and a presentation sequence generated from saved observations.

**Definition of done.** A researcher can open a suspected interruption, watch the agent investigate it, dispute a specific contour, observe exactly which virtual observations change, compare competing explanations and reopen the entire investigation later. The implementation must preserve the reasoning behind a judgment through measured evidence, explicit assumptions, experimental controls and attributed decisions. No part of this demonstration should require the researcher to reconstruct context from console logs or manually transfer coordinates between tools.
