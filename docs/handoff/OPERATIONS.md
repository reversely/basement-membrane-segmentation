# INTERPLANE · Operations and storage

Start with the [research method](../INTERPLANE.md) and [evidence map](../progress/maps/interplane.md).
The [dashboard](http://127.0.0.1:8765/) follows the scored research loop.
The [microscopy workspace](http://127.0.0.1:8765/microscopy) opens the
acquisitions, profiles and virtual sections. A completed profile search
does not qualify as a withheld prediction.

Run `.\interplane.cmd microscopy studio --open` for the separate
[reconstruction desk](http://127.0.0.1:8767/?workspace=reconstruction).
See [TEM replay and data requirements](../progress/validation/README.md).
Only the offline experiments need external volumes.

## Verify a release before a push

After the document digest check and local commit, run
`.\interplane.cmd submit verify-release --push` from Windows. Omit
`--push` for a read-only check of the commit. Follow both systems in
the same Jobs window. The command needs Git, Python 3.13 on Windows,
Ubuntu under WSL with Python 3.12 or later, and uv on each platform.
For a non-default Ubuntu distribution set `INTERPLANE_WSL_DISTRO` or
pass `--distribution` with its name. Linux uv can live on the search
path or in `~/.local/bin`. Use the same uv version on both systems.
[The project](../../pyproject.toml) requires the installer used for the
registered tensor runtime. [The installer lock](../../scripts/verify-installer.txt)
pins its two x86-64 wheels. In a Python environment on the executable
search path run `python -m pip install --require-hashes --only-binary=:all: --no-deps -r scripts/verify-installer.txt`.
The release check verifies the active version against both pins.

[Verify 188](https://github.com/reversely/basement-membrane-segmentation/actions/runs/50178564660)
exposed installer drift. Windows went from uv 0.13.17 to 0.14.0
between hosted runs on the same runner image. An isolated Windows
reproduction with the same project lock found the eight transitive
tensor dependencies each lost one empty `REQUESTED` metadata entry.
The torch manifest itself matched. Five hosted tests refused the
changed installation. Keep the native manifest checks intact. Before
an installer upgrade, compare the full registered distribution files
in a clean environment and run both verification targets. A changed
runtime requires a separate scientific registration for new work.

[Verify 189](https://github.com/reversely/basement-membrane-segmentation/actions/runs/50180187116)
failed before creating a job. The installer option ended with a colon
and a space in a plain YAML scalar. Use a block scalar for the command.
[The workflow check](../../scripts/verification/check_workflows.py) uses its own
locked project to preserve the study's original `uv.lock`. It parses the actual
workflow, checks both operating systems, verifies the installer arguments
and checks that the hosted job calls the same release gate.

Each system checks out the exact commit separately with its own Git
index, line endings and dependencies. It verifies the original documents,
checks Python's symbol tables for unbound global names even in code
that needs private images, then runs the same locked encoder tests
as GitHub. The scope check cannot prove that a conditional assignment
executed or that a measurement is valid. The project
cache, private images and uncommitted edits remain outside each checkout.
The two logs and receipt live under `.nomad/verification/<commit>/`.
Only a successful pair with unchanged local main can reach the ordinary
non-forced push. Verify the subsequent GitHub run as well.

## Recover a review with missing evidence

The investigator must assess the registered design. A proposal can be
distinct from earlier work and still match the protocol exactly. A
contradictory admission stays charged and does not authorize execution.
The harness permits a clarified packet only within the original review
allowance. Each attempt keeps its original prompt digest and usage.

Valency tool discovery precedes search charging. An earlier startup
failure can reuse a reservation once when the ledger directly records
failed tool discovery for that exact query and no dispatch. A call
whose outcome is unknown stays charged. The controller cannot repeat
that call as a connection retry.

The [field-transfer review](../progress/cycles/verified-field-calibration/plan.json)
preserves the first deferral. To reconsider a missing projection bank,
bind the signed decision, unchanged protocol and all the original
controls to a separate review. The controller checks both supplier
ledgers and every product before asking the reviewer. It rechecks
them on execution. Neither review can overwrite a registration or
reopen a measured intervention.

The paired training check verifies repeatable seeds, iteration counts and
all epoch permutations on both systems. The Windows wheel that produced
the signed initialization must reproduce it exactly. A foreign wheel
must fail the parent runtime check before any byte replay.

## Diagnose a slow dashboard

Compare the [current leases](http://127.0.0.1:8765/api/live-work) with
[verified outcomes](http://127.0.0.1:8765/api/overview). The first request
keeps updating while the journal rebuilds. The second adds the decisions,
scores and verified replacements for stopped jobs. Use
`./interplane.cmd submit profile-journal` to see which functions account
for the reconstruction time. The headed `submit check-ui` check holds
the real journal request, inspects live counts, selects Outputs, resumes
the request and checks that both the result revision and control position
remain correct. Research page checks wait for the actual HTTP response
and verify its status before checking the rendered document. A slow
publication and a missing UI control now fail at distinct steps.

## Inspect censored windows

Open the [window gallery](http://127.0.0.1:8765/research?area=representation&thread=censored-tem-ranking#selectionEvidence).
Before publication, verify that the panel is sealed. After publication,
select a field, then change the ranking. The selected window keeps its
location while its rank changes. Switch between raw pixels, sampling
geometry and the drawing. Only marked fields offer the last option.
Expand the sampling bounds to download that field's evidence. The
[API record](../RESEARCH_API.md#which-evidence-can-i-inspect) describes
the verification and the two denominators.

The [positional follow-up](http://127.0.0.1:8765/research?area=representation&thread=visible-flank-profiles)
uses the existing censored final-layer files. The original supervisor
checks the [eligibility evidence](../progress/maps/flank-alignment.md)
and asks a separate investigator before commissioning anything. After
release, replay all 13 rankings and 9 native evaluations in the desk.

```powershell
.\interplane.cmd submit trial --id visible-flank-profiles replay
```

The shifted count is a mean across all offsets in one field. Positions
are more densely sampled in high-resolution fields. Pooling the shifts
across fields would give those fields extra votes.

Use the [profile comparison](http://127.0.0.1:8765/research?area=representation&thread=visible-flank-profiles#flankEvidence)
to inspect the two visible strips and compare a specific offset with
the mean over all shifts. Select a window in any ranking to save the
selection in the link. Unmarked acquisitions have no entry in the hit
summary.

## Inspect the frozen-depth training decision

Open the [timed training fold](http://127.0.0.1:8765/research?area=representation&thread=spatial-head-cost).
The [plan](../progress/cycles/spatial-readout/plan.json) has two
admissions under the shared supervisor. The first uses eight training
fields, two isolated fits, twelve grid and arm calibrations, and one
cost receipt. No evaluation drawing is scored. The supervisor compares
the forecast with all four limits before requesting the second review.

Only after admission, the four remaining folds contribute 28 training
projections, eight fits and 48 calibrations. The harness restores the
first fold's two learned states and their original cutoffs. It then
seals all nine field predictions and runs 18 assessments. Read the
matched and deployed results separately. Replays require the actual
published results and local ledgers.

The [spatial comparison](http://127.0.0.1:8765/research?area=representation&thread=five-spatial-head#readoutEvidence)
and [field calibration comparison](http://127.0.0.1:8765/research?area=robustness&thread=five-field-centering#readoutEvidence)
activate after the respective admissions and releases. Compare T28 and
T38 at the same grid and read the selected-to-marked ratio along with
precision and recall. The [reader contract](../RESEARCH_API.md#how-do-i-inspect-a-prediction)
lists valid cutoff policies and image provenance.

```powershell
.\interplane.cmd submit test -q -rs tests/test_spatial_design.py tests/test_spatial_fit.py tests/test_spatial_assessment.py
.\interplane.cmd submit trial --id spatial-head-cost replay
.\interplane.cmd submit trial --id five-spatial-head replay
```

## Distinguish a planned method from queued work

The home page lists questions waiting for scientific evidence as
**Planned**. Follow one to the corresponding proposals page to inspect
the upstream studies, their protocols and the evidence map. These
questions have no running job or reserved trial slot. A **Queued**
experiment already holds an individual registration and waits for
capacity. Active numeric jobs report their current stage separately.

The [field calibration question](http://127.0.0.1:8765/research?area=robustness&view=proposals#plan-five-field-centering)
requires both releases from the spatial study. The supervisor obtains
an independent decision only when the projection bank is available.
If admitted, the comparison runs 40 training sweeps, 9 predictions
and 18 evaluations. After publication, verify it in the attached desk.

```powershell
.\interplane.cmd submit trial --id five-field-centering replay
```

## Recover a journal export after a completed decision

Open the [route provenance record](http://127.0.0.1:8765/research?area=representation&thread=route-provenance)
for an example. The original record names the earlier deferral.
The follow-up lists the 18 field and grid bindings and the review.
An export failure can follow a completed scientific operation. Inspect
the publication error in the supervisor log and repair its cause.
When the supervisor resumes, it retries each affected journal once,
including completed children. The scientific receipts and investigator
budgets stay unchanged. A repeated failure stays visible until fixed.
The [replay test](../../tests/test_route_provenance.py) verifies the
public commitments and compares the native packets on a workstation
with the original artifacts.

Follow the [counts-only review](http://127.0.0.1:8765/research?area=representation&thread=curved-route-denominators).
The released counts contain no per-pair winners. One atomic job
checks the geometry, inventory and sparse measurements across both
grids before publishing the aggregate. After release, replay the
three committed sources in the attached workspace.

```powershell
.\interplane.cmd submit trial --id curved-route-denominators replay
```

## Inspect the orientation and curved-route decisions

The supervisor reads the [orientation](../progress/cycles/axis-exchange/plan.json)
and [route opportunity](../progress/cycles/route-opportunity/plan.json)
plans on startup. The dashboard reports a capacity wait while the three
numeric slots are occupied. Keep the running supervisor attached.
Opening a second dispatcher would duplicate ownership of the same jobs.

The [orientation panel](http://127.0.0.1:8765/research?area=representation&thread=five-axis-exchange)
uses nine label-free feature banks, five regional calibration jobs,
nine sealed predictions and 18 assessments. The [route census](http://127.0.0.1:8765/research?area=representation&thread=curved-route-opportunity)
seals 18 geometry records before the 18 corresponding coverage checks.
It retains endpoint pairs, rejected choices and contacts in the local
compressed records. The public results count distinct marks.

After release, open [two-view recognition](http://127.0.0.1:8765/research?area=representation&thread=five-axis-exchange&field=T28&grid=overlap&control=transpose&policy=shared#orientationEvidence)
to compare the mean against one constituent view. Switch between the
acquired cutoff for all arms and each arm's own training cutoff. The
four membership rows partition the native field. The images use
`/api/trial-image` with the exact grid, arm and policy. Click a preview
for the full-resolution overlay.

In [competing routes](http://127.0.0.1:8765/research?area=representation&thread=curved-route-opportunity&field=T28&grid=overlap#routeEvidence),
toggle the drawing, original mask, internal misses and proposed paths.
The link retains the selected field, grid and zero-based pair number.
`/api/route-choices` verifies the two local records, the original late
map and the drawing before it returns a crop. Both paths use the same
endpoints and area. Contact means a missed centerline pixel could be
reached. It does not establish which bend should be selected.
Both APIs deny unreleased evidence.

Run the first command against the source releases. The replay commands
require the respective study to have finished.

```powershell
.\interplane.cmd submit test -q -rs tests/test_orientation.py tests/test_route_census.py tests/test_curved_routes.py tests/test_evidence_cycles.py tests/test_orientation_preview.py tests/test_route_inspector.py
.\interplane.cmd submit trial --id five-axis-exchange replay
.\interplane.cmd submit trial --id curved-route-opportunity replay
```

## Inspect the registered interruption comparison

The [study](../progress/cycles/late-correction/protocol.md) follows the
[assignment review](../progress/cycles/omission-check/assessment.json).
The shared supervisor handles admission, reservation of five training
fits, dispatch and reassessment. A capacity wait is visible in the
overview queue. Avoid dispatching another copy. The stages contain five
strength fits, nine field predictions and eighteen grid assessments.
The entire set of field predictions must be committed before opening
the held drawings for assessment.

```powershell
.\interplane.cmd submit test -q -rs tests/test_interruption_design.py tests/test_directional_gaps.py tests/test_interruption_fit.py tests/test_interruption_assessment.py
.\interplane.cmd submit trial --id five-directional-gaps replay
```

Use the second command after publication. Each prediction directory
holds two compressed evidence files and six score and proposal pairs.
The evidence files contain predicted tips, local chords, profile
measurements, exclusions and both selections. The published record
retains their hashes, fit curve identity, calibration residuals, a
common prediction digest and the evaluation receipt for each field
and grid. Revisit the [research map](../progress/maps/directional-gaps.md)
before interpreting a bounded mark as evidence of an anatomical gap.

In the [field comparison](http://127.0.0.1:8765/research?area=representation&thread=five-directional-gaps#gapEvidence)
choose T26, overlap and frozen averaging to inspect the two recovered
pixels. Switch to intensity alone to see the shared recovery. T28
explains why both corrections abstained. Select an overlay to open the
native grid. Run `.\interplane.cmd submit check-ui` in the visible
workspace to exercise both grids and each published arm.

## Validate reference and profile inputs

Use the attached desk. The first command checks training exclusions,
projection and rank fusion. The second selects the locked microscopy
environment for the original gradient operator.

```powershell
.\interplane.cmd submit test -q -rs tests/test_reference_projection.py tests/test_reference_maps.py
.\interplane.cmd submit test-microscopy -q -rs -s tests/test_interplane_boundary.py
```

The [boundary check](../../tests/test_interplane_boundary.py) reads the
released station inventory and original calibrated TEM rows. It prints
the archived and current operator digests and checks both decisions at
all 52 sites. Different source digests require behavioral verification.
The numerical replay requires a released trial and compares every
prediction and outcome. An unavailable local input is reported as a
skip. See [the study design](../progress/maps/native-boundary-evidence.md)
for the limitations of this cohort.

### Inspect released predictions

Use the [station inspector](http://127.0.0.1:8765/research?area=morphology&thread=native-flank-boundaries#nativeProfiles)
to change the estimator or open an abstention. The curve shows measured
grey levels, the two context rows, the reserved row and the fitted edges.
Expand the prediction record to download the calibrated values.
In the [reference inspector](http://127.0.0.1:8765/research?area=representation&thread=five-local-references#trainingReferences)
select a query pixel, training field, sample class and contributing core.
The URL retains the selection. The trace export includes every signed
term, the native scores and thresholds. Both readers verify the released
ledger and source arrays. The regional tables remain available without
private pixels.

```powershell
.\interplane.cmd submit trial --id five-local-references replay
.\interplane.cmd submit test -q -rs tests/test_reference_inspector.py tests/test_profile_inspector.py
.\interplane.cmd submit check-ui
```

## Follow score-triggered comparisons

The Trials pane and dashboard separate waiting comparisons from active
numeric ledgers. A queue entry requires a running supervisor, a matching
public registration and the controller's recorded capacity decision.
Use the `trial_queue` field in `/api/overview` or `/api/research` to inspect
those entries. Each identifies its cycle, trial, registration, current
occupancy and limit. A completed or superseded job never consumes a slot.
The original queue and dispatch events remain in each local cycle record.

The [paired depth study](../progress/cycles/depth-pairing/protocol.md)
is a child of the same supervisor. The pilot must reproduce the released
training projections, optimized cutoffs and independently matched operating
points. The supervisor owns admission, dispatch and post-release review.
The following commands check state and the public comparison contract.

```powershell
.\interplane.cmd cycle --id depth-pairing status
.\interplane.cmd submit test -q -rs tests/test_depth_pairing.py tests/test_paired_heads.py tests/test_paired_scoring.py tests/test_paired_assessment.py
```

After publication use `submit trial --id depth-pair-cost replay` for
the rehearsal. The full comparison has its own ledger under
`five-depth-pairing`. Its mandatory barriers are 100 fits, 25 paired
calibrations, 45 held projections and 90 independent assessments.
Each job reopens its own signed data on resume. A partially completed
block cannot contribute a published score.

The same attached supervisor runs [reference recognition](../progress/cycles/training-references/protocol.md)
and [flank prediction](../progress/cycles/flank-boundaries/protocol.md).
Use `cycle --id model-investigations` for the parent, including when
its own allocation is complete. A pause stops admission and preserves
numeric jobs already dispatched. Resume discovers registered child plans
and rechecks receipts without adding attempts, fits or research turns.
Each plan permits one investigator, a review after release and two public
literature searches. The investigator records the next controlled question
or a reason to defer or close. Proposals do not authorize unregistered fits.

After an experiment cycle completes, the supervisor checks each proposed
successor under the original investigator allowance. An independent reader
quotes the sources required by the intervention, controls and prerequisites.
The [input rule](../../src/interplane/successor.py) excludes invented
observations and defers missing or unverifiable inputs. The signed decision
lives beside the review as `followup/inputs.json`. An eligible decision
permits feasibility assessment only. A deferred decision needs new
evidence before reconsideration. A rejected source cannot proceed to
execution. Source decisions remain separate from measured scores.

```powershell
.\interplane.cmd cycle --id model-investigations pause
.\interplane.cmd submit cycle --id model-investigations resume
.\interplane.cmd submit test -q -rs tests/test_evidence_cycles.py tests/test_reference_previews.py
```

Run the pause and resume pair only to reconnect or load changed plans.
The [research map](http://127.0.0.1:8765/research) exposes eligibility,
source studies, live jobs and the release. Corresponding public documents
are generated from the cycle records. Training and held maps remain in
the local trial ledger. A six-field timing check can be rerun with
`.\interplane.cmd submit test -q -s tests/test_reference_study.py`.

## Visual presentation

Choose **Open presentation** on the dashboard or open
[Basement membrane segmentation](http://127.0.0.1:8765/presentation).
The Three.js viewer uses WebGL 2. Select a section or use **Previous** and
**Next** to move at your own pace. Press F for full screen. Drag to rotate.
In **TEM**, move **Sample column** to inspect 360 native grey values in T11.
**Segmentation** pairs four TEM examples with pixel agreement maps for the
fixed overlap01 W+E masks. **Hide drawings** reveals the original pixels and
leaves the comparisons visible. In [SBF-SEM](http://127.0.0.1:8765/presentation#sbf-sem),
the stack and single face share one **Block face** slider. **Hide contours**
clears both views. **Show contours** traces the selection once. Reduced motion
shows the completed trace immediately. **Virtual sectioning** compares each
tilt with a fixed 0° profile. **Protocol** shows the archived T38-1 example
and pooled results for 36 windows from the [automatic development study](../progress/microscopy-interplane.md).
The source panel explains the evidence limits.

The page ships with local assets. To present away from the dashboard, run
`python scripts/package_presentation.py` and open
`$state/Tracing-the-basement-membrane.html` in a WebGL 2 browser.
The browser check runs against the desk by default and accepts a file URL.

```powershell
.\interplane.cmd submit check-presentation
```

To reproduce the lossless crops and display geometry from the verified
NeXus sources, run
`uv run --project microscopy --locked python -m scripts.export_presentation`.
TEM crop origins and pitches are in `web/presentation/data/study.json`.
The SBF-SEM crop begins at column 2160, row 0 on each face. The exporter tracks
the 0031 drawing centre back through 0025 with iterative Lucas–Kanade optical
flow. This demonstration is separate from model training and scoring.

To regenerate the comparison masks and protocol figure, run
`$env:PYTHONPATH='src;.'` and
`uv run --project microscopy --locked python -m scripts.export_presentation_evidence`
from the repository root. This reads verified scores in `.nomad/overlap01`
and the automatic study archive in `.nomad/microscopy` named by the
[receipt](../progress/microscopy-interplane.json). The dashboard and offline
copy use the exported assets directly.

## Microscopy workspace

For the independent [investigation desk](../INVESTIGATION_DESK.md), run
`.\interplane.cmd microscopy studio --open`. Revisit
[port 8767](http://127.0.0.1:8767/) while the process runs.
The guide covers Claude credentials, the shared API, inference,
storage, restart and browser tests. The earlier viewer runs separately.

Run `.\interplane.cmd paths` to see the absolute storage locations for this checkout.
Use `.\interplane.cmd paths state` for the research root and `paths data` for the lung files.
Paths below beginning with `$state` are relative to that research root.

The research desk serves the [organizers’ brief](http://127.0.0.1:8765/challenge)
from the source Markdown and figure in `$state`. The input fetcher checks both
against [the recorded upload](../../config/challenge.json). The browser renders
them offline with the [pinned renderer](../../third_party/markdown-it/SOURCE.json).
Its [study inputs](http://127.0.0.1:8765/challenge#study) use the NeXus axes for
each of the 13 TEM fields, including the four unmarked repeat views.

From the repository root, use uv, Python 3.13 and curl. The first command
reads available NeXus inputs and fetches missing lung files from the original release.
Repeat it to check the pinned sources and repair damaged array copies.
The desktop app also accepts imports on an empty workspace.

```powershell
.\interplane.cmd microscopy import-lung
.\interplane.cmd microscopy verify
.\interplane.cmd microscopy desk --open
```

Use [the microscopy desk](http://127.0.0.1:8766/) in the browser. **Microscopy ↗**
in the [research dashboard](http://127.0.0.1:8765/) finds the live local desk
for this checkout, including a custom port. It lists the addresses when
multiple desks are running. **Compare profiles** beside the dashboard field
selector opens the latest released profile comparison. It keeps the selected
field when the comparison includes it. Ctrl+C stops the microscopy foreground
server. On Unix the equivalent prefix is `./interplane microscopy`.
The runtime is pinned in `microscopy/uv.lock`. Keep the directory returned by
`.\interplane.cmd paths microscopy` on persistent local storage or set
`MICROSCOPY_ROOT` for every command. Back up the directory while stopped.
Restore it under the same root and run `verify` before reopening the desk.

For a web installation run `uv run --project microscopy --locked --no-dev python -m microscopy desk --host 127.0.0.1 --port 8766`
under a process manager. Route a dedicated HTTPS origin through an
authenticated reverse proxy to this Waitress service, including the site
root, /assets and /api. Allow uploads up to 256 MiB. Users with access share
one collection store and revision history. Authentication belongs to the proxy.
The local browser uses a generated ID to recover drafts.

Choose **Import** for unsigned 8/16-bit greyscale PNG or TIFF, including
multipage TIFF. Check file order and enter both pixel sizes in nm. Add a
different calibration or another modality by copying the first collection
in the next import. Each collection supports one serial stack. Keep original
uploads separately. The store retains pixel arrays, filenames and hashes.

Open a raw acquisition or a completed interval in **Collection**.
**Run morphology analysis** explicitly commissions collection processing.
The status control opens run history, pause, resume, cancel and ZIP export.
**Profile** draws a sampling line. **Region** draws an editable rectangle.
**Save revision** records native views and notes. **History** reopens or
exports a revision. The intensity graph exports CSV.

Select **Investigate in 3D** from a TEM interval or **Create virtual section**
from a tracked serial patch. Drag the geometry to orbit and the gold handles
to adjust the slab. Escape restores the saved cut. **Save trial** branches
a comparison. **Judgments** shows cited trials and decisions. Use
**Correct intercept** to commission a revised run from a completed one.
Open that run and choose **Compare revisions** to inspect earlier evidence.

Back up older installations before first launch. The [migration record](../progress/microscopy-ui.md)
explains the separate recovery archive. Run the browser check after a
completed mixed analysis with multiple eligible patches. The browser test uses an isolated temporary database and hard
links on the same volume. Windows uses installed Edge. Unix requires
Playwright Chromium and remains untested.

```powershell
uv run --project microscopy --locked python -m pytest microscopy/checks.py -q
uv run --project microscopy --locked python -m microscopy.check_browser
```

## Verify an isolated study split

Use `.\interplane.cmd submit test -q -s -rs --tb=short tests/test_study_roles.py`.
The [replay](../progress/maps/study-roles.md) needs the original inner01
ledger, audited export, score objects and frozen encoder cache. It uses
real training partitions and fresh numeric processes, so allow several
minutes on Windows. The original study stays read-only. Keep the recorded
BLAS count fixed through fitting, calibration, inference and replay.

## Monitor a scored investigation

Use `.\interplane.cmd desk --open` and check Trials. The controller owns the queue.
It can run up to three numeric comparisons and one investigator concurrently.
The [plan](../progress/cycles/model-investigations/plan.json) and
[admission rule](../progress/cycles/model-investigations/five-region.md)
are the inputs. Do not launch a second writer for the same queue.

| Command | Effect |
|---|---|
| `.\interplane.cmd cycle --id model-investigations status` | Inspect the local durable record. Check the live Jobs pane for the supervising process. |
| `.\interplane.cmd cofi verify` | Resolve the locked study environment, verify the reviewed upstream Git blobs and check the model definitions. |
| `.\interplane.cmd cofi prepare` | Download missing pretrained models from the official hosts. Verify lengths and SHA-256 against the [checkpoint record](../../studies/cofi/checkpoints.json). |
| `.\interplane.cmd submit cycle --id model-investigations run` | Start the finite registered queue in the attached workspace. The launcher returns after process startup. |
| `.\interplane.cmd cycle --id model-investigations pause` | Pause admission at the next controller boundary. Existing numeric trials can finish. |
| `.\interplane.cmd submit cycle --id model-investigations resume` | Acquire the exclusive lock, reuse prior responses and products, and recheck blocked transitions within existing limits. |

The queue consumes released comparisons, assigns an area investigator,
validates its citations and records the decision. A repeat uses the second
archived training draw. The five-region worker separately repeats promising
interventions on the common benchmark. Both register before fitting. The
queue stops when every transition finishes, time runs out or no authorized
work remains. Review `errors`, `five.errors`, `matrix.errors`, `transfer.errors`,
`continuations.errors`, `references.errors`, `implementation.errors`,
`prompting.errors`, `refinements.errors`, `spatial.errors`, `specificity.errors`,
`objective-matrix.errors`, `fusion-controls.errors` and
`publication_error` for a blocked branch. The Overview pane follows
`best_fixed` in the [research feed](http://127.0.0.1:8765/api/research).
Compare with the [published table](../progress/five-region.md) after
the next publication event.

The attached controller also supervises child investigations. Use
`.\interplane.cmd cycle --id shared-readouts status` for the
[joint classifier comparisons](../progress/cycles/shared-readouts/protocol.md).
Read `readouts` for each branch's reservation, registration and disposition.
The parent may have finished its own comparisons while its process
continues to supervise children. Check Jobs before resuming the parent.
Use `.\interplane.cmd submit trial --id five-split-depth replay` only after its
release. Replay verifies the registered measurements without new training.

Use `.\interplane.cmd cycle --id serial-recognition status` for the
[frozen recognition study](../progress/cycles/serial-recognition/protocol.md).
The same parent owns the admission lock. The controller screens the
published TEM comparison, records the investigator's decision and verifies
the local source heads and clean microscopy stack. In the attached workspace
open **Trials** for plane progress or **Jobs** for encoder view counts.
The [live thread](http://127.0.0.1:8765/research?area=representation&thread=serial-frozen-depth#serialQuestion)
shows the registration and then the independent outcome. After release,
`.\interplane.cmd submit trial --id serial-frozen-depth replay` checks all
native products, reconstructs the fold votes and recomputes the marked-face
scores. It needs the private source heads and microscopy workspace.

In the [serial inspector](http://127.0.0.1:8765/research?area=representation&thread=serial-frozen-depth#serialEvidence)
choose the face, readout and layer. **Inspect selection** goes to a
majority-positive pixel. On 0031, **Lost** and **Recovered** use the
earlier serial detector as the comparator. Each shortcut opens the middle
matching native pixel in row order. Click the overview or enter a column
and row to inspect the original 512 × 512 samples. Coordinates do not
track a contour between planes. The six unmarked faces have no scores.
The read-only `/api/serial-face` validates all seven receipts, the
published evaluation, the requested native image, fold votes and mask.
Use `trial`, `plane`, `arm` and optionally `x` and `y` together.

### Context ranking

For the [context comparison](../progress/cycles/context-ranking/protocol.md),
follow `./interplane.cmd cycle --id context-ranking status`. The shared
supervisor owns its admission, dispatch, interpretation and literature
review. An explicit zero fit allowance is valid for frozen comparisons.
The scoring environment and the microscopy environment use separate locks.
The latter returns only censored pixels, W scores and candidate geometry.
Its CPU time is charged separately from the in-process projection.
After release, `./interplane.cmd submit trial --id censored-tem-ranking replay`
recomputes each order from the four saved score maps, reopens the original
drawings once the full barrier passes and verifies the paired decision.
Use `./interplane.cmd submit test -q -s tests/test_selector_sources.py` to
reproduce all historical review slots and check training exclusions.

### Returning after an interrupted Windows session

If `psmux list-sessions` has no server and localhost is down, use
`.\interplane.cmd desk --open` first. Check Jobs for the cycle process. An old
state file can say “running” after the process exited. When the controller
is absent, use the cycle resume command above. It reacquires the writer
lock, checks committed products and dispatches outstanding trials under
their original attempt limits. Never launch a replacement fit by hand.

The Trials pane and `/api/research` expose `cost_coverage`. A final event
includes the attempt's measured time. A partial event reports only time
observed through its last sample. A missing event identifies an attempt
that ended before a final event or a usable sample was recorded. Treat
totals with partial or missing attempts as lower bounds. The observer
samples process and child CPU every two seconds on newly launched trials.
Final timings supersede samples. The observer keeps its records outside
the sealed products and leaves the registered scientific results intact.

The 17 December recovery found expired leases on CoFi's T32 fit, the
T40 foreground fit and the second fusion draw's T32 gate for T44. The
ledger retained three prior coarse fits and four foreground fits, plus
completed fusion features and gates. Each interrupted job used its second
attempt. There was no pre-interruption timing sample for those three
attempts. The lost CPU time cannot be reconstructed from elapsed downtime.

The [site comparison](../progress/cycles/model-investigations/specificity.md)
uses the same controller and investigator slot. Its allowance is two Valency
queries, six turns including retries and five fits. The `sample` stage records
one support set per training field and fold. All copies of a drawing must
agree across eligible folds. The previous fit receipts verify the skeleton
counts, original training rows and feature digests. The new trial records
both the isolated worker output and decoded head before training-only
calibration. Predictions on both grids must finish before any evaluation.
The public report checks mean omission with equal region weights and shows
the sensitivity to removing each region.

If the original site job exhausts dispatches, the controller can authorize
[reassessment](../progress/experiments/foreground-five-nonlinear-head-grids/protocol.md)
only for a complete sealed ledger with the verified grid-pairing failure.
The original job, resource coverage and product hashes stay in the
[provenance record](../progress/experiments/foreground-five-nonlinear-head-grids/provenance.json).
The measurement ledger checks both grids against the original field records.
Any discrepancy blocks publication. Inspect `specificity.entries` for the
retired trial and active registration. Never reset the original ledger.

The [objective matrix](../progress/cycles/model-investigations/objective-matrix.md)
reads the signed joint and objective reviews. Each support type requires
its own screening. The controller reserves the union of eligible cells
and their controls under `objective-matrix`. Inspect `support`, `fit`,
`calibrate`, `predict` and `evaluate` in that order. The signed training
code only receives grouped logits from training drawings. Model fitting
runs with a separate restricted identity per invocation. Replays reopen
the receipts without allocating any fresh fits. The two grids and every
control must agree on repeated field measurements for publication.

The [adjacent block review](../progress/cycles/model-investigations/fusion-controls.md)
checks both previous fusion and single-block trials before reserving
the two draws together. Look for the accepted investigator turn, both
searches and the paired order in `fusion-controls`. The registered
controls use new training fits. The gated map belongs to the earlier
draw. Its image link validates both ledgers, the specific source
receipt and the published thresholds. Both native and recall-matched
decisions are required before five-region consideration.

The workspace controller checks eligible child plans on each pass. After
the parent closes it continues serving unfinished children under the same
writer lock. One investigator can review at a time. The three numeric
slots include active adaptive studies. The [profile test](../progress/cycles/profile-localization/protocol.md)
uses only the frozen maps and has no fit allowance. Inspect
`profile-localization` with `.\interplane.cmd cycle --id profile-localization status`
after its screen opens. Pause and resume the workspace through
`model-investigations` to keep the child plans together. A required
input failure leaves the evidence and spent attempts intact.

The Trials pane shows the separate research allowance for follow-up
questions. Its leases use the same single investigator slot. Inspect
`continuations.errors` in local state or `cycle_status[].allocations` in
the API. [Continuation criteria](../progress/cycles/model-investigations/continuations.md)
link recurring field losses, public Valency searches and threshold diagnostics.
The [agenda](../progress/literature/agenda.md) includes the resulting
method proposals. Extra labels and controls mentioned in suggestions
remain outside the registered measurement.

The [paired development queue](../progress/cycles/model-investigations/refinements.md)
operates on signed repeat decisions and Valency reviews. Each
`refinements.entries` item links a regional screen, an investigator
assignment and two registrations. Look in the matching
`docs/progress/cycles/model-investigations/refinements/` directory for
the full record. A deferred item carries its reason. Check the two
independent mask decisions together before reading the transfer decision.
The controller records mechanistic failures separately.
The [common score assignment](../progress/cycles/model-investigations/spatial-transfer.md)
reconstructs every required comparison from field counts before
allocating work. `spatial.entries` records the disposition of each pair.

The [transfer policy](../progress/cycles/model-investigations/transfer.md)
applies to completed factorial studies. Look under `transfer.entries` for
the admitted cells, waiting controls, new job identity and report. A
screening with no accepted cells closes that branch. The investigator
can explain a forecast or loss, and the controller determines admission
from the unrounded evidence. Labeled validation images are never supplied
to the reviewer. The [flowchart](../progress/maps/harness.md) covers both outcomes.

Inspect `$state/cycles/model-investigations/state.json` for agent activity,
reservations and events. `turns/<task>/<attempt>/` holds the scoped packet,
lifecycle and returned JSON. Numeric ledgers remain in `$state/trials/<id>/`.
Public results and investigator decisions are in `docs/progress/experiments/`
and `docs/progress/cycles/`. The controller publishes pages after a release
or decision. After editing the publication code, republish the linked pages with
`python scripts/publish_research.py`, then verify with `--check`.

## One visible research workspace

From the repository root run `.\interplane.cmd desk --open` on Windows.
This needs Windows Terminal, psmux, and the pinned uv runtime. The launcher
looks up psmux on both the process PATH and the current Windows user PATH.
It derives a stable session name from the repository path and prints it.
Reopen with `.\interplane.cmd desk` or the printed `psmux attach -t` command.
Use Ctrl+B then W to choose a window and Ctrl+B then D to detach.

| Window | What to read |
|---|---|
| Overview | Current activity, five-region metrics and review counts |
| Research | Records screened and proposals by area |
| Journal | Latest decisions in Toronto time |
| Monitor | The dashboard process and requests for pages |
| Jobs | Command history, duration, status and the latest output |
| Trials | Comparison stages, finished jobs, current fold or field and CPU time |

The [overview](http://127.0.0.1:8765/), [research map](http://127.0.0.1:8765/research),
[journal](http://127.0.0.1:8765/journal) and [monitor](http://127.0.0.1:8765/monitor)
share the same loopback server. A quantitative or literature command started
with `.\interplane.cmd` runs in a named job window. The calling shell receives its
output and exit status. The pane closes when the command ends. Its request,
output and exit status are under `$state/desk/commands/<id>/`.

For asynchronous execution, prefix the command with `submit`, for example
`.\interplane.cmd submit literature --area morphology`. It waits for the command
pane to confirm startup. An immediate zero means that the job started or
already finished successfully. Read the final outcome in Jobs or run
`.\interplane.cmd desk --jobs` for the full history as JSON. The dashboard shows
the command name, scope, times and status. Arguments and output stay on disk.
The launcher only starts the command you supply. It never promotes a proposal
or interprets a zero exit code as a research finding.

The overview counts active workspace agents, numeric trials and other tasks
separately. A scoped investigator appears during its matching cycle lease while
the recorded process and creation time still agree. A turn without a recent
signal or an end event moves to Activity history after 15 minutes. If a verified
registration replaces a blocked trial, history links the original attempt to
the replacement. The original ledger retains its failure. A blocker without a
verified replacement stays under Needs attention.

Reopening the desk does not dispatch any jobs. Use
`.\interplane.cmd desk --refresh Monitor` after server code changes.
All browser checks use the locked microscopy environment and a visible
browser. In Windows the attached workspace records the progress and exit
status. Run one at a time to reuse the screen.

| Command | What to inspect |
| --- | --- |
| `.\interplane.cmd submit check-ui` | Desktop and phone research views, method diagrams, challenge brief and current measurements |
| `.\interplane.cmd submit check-figures` | Published measurement charts |
| `.\interplane.cmd submit check-presentation` | Evidence attribution, navigation, overlays and sectioning |
| `.\interplane.cmd submit check-microscopy` | Acquisitions, saved work and repeatable section views on a private copy |
| `.\interplane.cmd submit check-prediction` | Hidden intervals, locked evidence and investigation history on a private copy |

Unix has a separate `./interplane desk` entry point. Windows psmux is the
tested environment for this workflow.

## Dispatch a whole comparison

Each [exploratory design](../progress/experiments/) freezes the proposal,
scientific sources, eligible fields, parent receipts, matched arms and
decision before running. Use the same commands if a trial is interrupted.
For example, the first course-weighting trial used

```powershell
.\interplane.cmd trial --id course-weighting register
.\interplane.cmd submit trial --id course-weighting execute
```

Use `encoder-alignment` for the training-only intensity reference or
`unblended-core-errors` for the contributor comparison. Open Trials in
psmux to see active work and stage counts. The SQLite ledger and
per-attempt artifacts live under `$state/trials/<id>/`. The harness
resumes only when the registration matches. A completed phase requires
verified artifacts from every expected child. The final result joins
the registration under `docs/progress/experiments/<id>/`.

`.\interplane.cmd trial --id course-weighting replay` verifies the completed
artifacts and recomputes the summary from saved measurements. It does
not repeat fitting. The exploratory controller uses trusted operators on
this machine. It does not provide the full five-search isolation or
release guarantees required for the adaptive score.

The [paired replication](../progress/cycles/paired-draws/protocol.md)
shares the exclusive controller with `model-investigations`. It admits at
most two draws and respects the three-trial workspace limit. Inspect its
receipts with `.\interplane.cmd cycle --id paired-draws status`. During joint
operation use `.\interplane.cmd cycle --id model-investigations pause` and
`.\interplane.cmd submit cycle --id model-investigations resume` to pause
admission and then recheck both plans. Numeric work in flight continues.
Each plan retains its own start time, resource limits and attempt counts.
An explicit pause on the second plan stays in force. Once the first plan
finishes, the same controller follows the remaining draws to assessment.

A transient Windows sharing violation during replacement of a timing sample
interrupted admission while draws 1 and 2 kept running. The scheduler now
reads only command identity and lifecycle. The cost view retries the sample
read for up to half a second and reports a persistent failure. Resuming the
controller preserved both original dispatches and admitted 3 and 4 when the
slots freed. Check dispatch counts before interpreting a restart as a refit.

## Measure the protected study roles

Use the verified lung inputs and pinned encoder from this workspace.

```powershell
.\interplane.cmd submit measure --profile study --data-root (.\interplane.cmd paths data)
.\interplane.cmd plan --profile study --data-root (.\interplane.cmd paths data)
```

The first command fits four benchmarks in an independent timing scope,
measures repeat-view and review work, and stores a receipt in
`$state/measurements/<identity>/timing.json`. A second invocation on a
completed identical build verifies its existing evidence. The plan command
lists 100 fixed jobs, 45 protected conditional fits, the per-search
allocation and any unresolved prerequisites without fitting. See the
[resource projection](../progress/maps/study-timing.md) before interpreting
the estimated costs.

## Follow the adaptive study

The first attached study is `lung01`. The supervisor runs through the
psmux command pane. The registered default backend is `builtin`.

```powershell
.\interplane.cmd status --id lung01 --json
.\interplane.cmd logs --id lung01
.\interplane.cmd submit replay --id lung01
```

The first launch on this machine used
`.\interplane.cmd submit start --profile study --id lung01 --data-root (.\interplane.cmd paths data)`.
Before a fresh launch, measure and plan with the intended configuration
and choose a new study ID. A second launch with an active owner reports
the existing status. For a deliberate pause, run
`.\interplane.cmd pause --id lung01`. It drains the current role. Resume
with `.\interplane.cmd submit resume --id lung01` to reacquire the exclusive
lock, check the measurement, audit committed outputs and fence interrupted
attempts. `stop` is terminal. Do not change the scientific sources or
the numerical environment of a registered run.

To test an external implementation channel use the same preflight with
`--agent-backend codex`. The [capability check](../progress/maps/study-backend.md)
on CLI 0.178.0 found additional model tools. A refused backend has no
assignment and cannot silently switch implementation.

The private records are in `$state/lung01/ledger.sqlite`. The
[decision map](../progress/maps/live-study.md) describes each transition.
The compact log gives operation IDs. Attempt files retain the worker
receipts. Compressed assessments under `reports/<search>` carry the
complete evidence, private choice set and successor registration.
Replay checks completed decisions without a refit. It reports incomplete
until the ledger has released the joint comparison.

## Observe existing measurements

The [moving seam protocol](../progress/experiments/moving-seam/protocol.md)
uses the archived first-draw development maps. Run each command from
the repository root with the original local study objects available.

```powershell
.\interplane.cmd diagnose --id moving-seam register
.\interplane.cmd submit diagnose --id moving-seam execute
.\interplane.cmd desk --jobs
```

Registration binds the screened proposal and design to the exact paired
input archives and measurement code. It performs no measurements. Execution
reads the existing predictions and clean arrays without refitting or accessing
drawings. Checkpoints live in `$state/observations/<id>/<registration>/`.
The same execution command can continue a partial measurement. A complete
run writes `results.json` beside its registration only after each field
and both axes are present. Use `.\interplane.cmd diagnose --id moving-seam replay`
to compare a fresh read of the same inputs to the complete measurements.
Field timings cover the individual reads and calculations. Jobs shows
total command time. This workflow cannot dispatch training.

## Update research by area

1. Follow the [map](../progress/research-map.md) to the affected thread.
   Record what has already been tried and the specific missing evidence.
2. For a literature extension, use the [Valency protocol](../progress/literature/README.md).
   Keep the search, screening and proposal records together under the area.
3. Edit [research-areas.json](../progress/research-areas.json) for decisions.
   Append a dated entry in [the journal](../progress/research-journal.md).
   The metadata line gives a bold stage, links to thread pages, and any run IDs
   in backticks. Entries can belong to more than one thread.
4. Run `python scripts/publish_research.py` and review the Markdown diffs.
   Use `python scripts/publish_research.py --check` to verify synchronization.
   These commands read the saved results. They never train a model.

## GitHub verification

[Verify](../../.github/workflows/verify.yml) runs the documentation integrity
check and the full test collection on Windows and Ubuntu with Python 3.13
and the locked encoder extra. Both jobs report independently. Pushing a
newer revision supersedes the previous run for that ref. Workflow failures
still produce a failed check.

To diagnose a failure, inspect the first failing step on each platform.
For a source digest error compare the checkout bytes with the recorded
hash and [line-ending rules](../../.gitattributes). Seven original operators
have a final CRLF that forms part of their published identity. Preserve the
bytes and the published hashes. For a tensor failure inspect the installed
package manifest. The [runtime tests](../../tests/conftest.py) validate
the recorded source, version and receipt on both systems. Windows must
reproduce the native build. A different Linux wheel must trigger the
recorded refusal. Ubuntu tests that refusal explicitly.

For the full local suite use `.\interplane.cmd submit test -q -rs` in the
attached workspace. GitHub lacks the private microscopy collection,
fitted heads and running ledgers. Tests requiring those inputs report their
skip reasons. A green hosted run alone cannot verify a local result release.

## Windows runtime

The numeric build uses Windows AppContainer. It creates a unique disposable
profile with no network capabilities, grants read access only to copied
runtime and input files and modify access to the output directory. It validates
the token before resuming the worker in a one-process job. Verify on the target
host with `.venv\Scripts\python -m pytest tests/test_isolation.py tests/test_research.py -q`.
The real acquisition is required for build-contract tests. No administrator
change to the installed Python or repository permissions is required.

See [reproduction commands](../progress/windows-reproduction.md).
The [journal source](../progress/research-journal.md) is ordered oldest first.
Append dated entries with a concrete observation, interpretation, next action
and evidence path. The page refreshes from disk without rebuilding.

After preparing the frozen cache, ` .\interplane.cmd investigate --id lung_dev01`
sequences trusted built-in development, mechanism analysis, alignment controls,
resampling, smoothing, worklists, retrieval diagnostics, conditional tracing,
confirmation and decision replay in the attached workspace.
It requires the default input, weight and cache paths. Workflow status
is in workflow.jsonl in the run directory. This entry point does not launch any
untrusted candidate or release outer scores. The original inner01 run invoked
these components separately. For individual steps use the order below.

The accepted-revision verification uses an existing qualifying development
comparison. Run these commands from the workspace. The build uses the
four-call agent interface with the built-in backend. Code and numeric outputs
are stored under `$state/inner01/verification/T01/`. The source bindings,
leases, costs and outcome digests are in `$state/inner01/research.sqlite`.

```powershell
.\interplane.cmd operator-build --id inner01 --search T01
.\interplane.cmd operator-fit --id inner01 --search T01
.\interplane.cmd operator-score --id inner01 --search T01
.\interplane.cmd operator-probe --id inner01 --search T01
.\interplane.cmd operator-probe --id inner01 --search T01 --replay
```

On the completed inner01 ledger the visible investigation ran through replay
successfully before the tracing experiment was added. It skipped the completed confirmation, reconstructed the five
decisions and regenerated identical interval traces. All 120 fits remained at
one attempt each. A new ID running the whole sequence from scratch is untested.

```powershell
.\interplane.cmd develop --id inner01
.\interplane.cmd mechanisms --id inner01
.\interplane.cmd controls --id inner01
.\interplane.cmd sampling --id inner01
.\interplane.cmd smoothing --id inner01
.\interplane.cmd losses --id inner01
.\interplane.cmd brightness --id inner01
.\interplane.cmd brightness --id inner01 --parent W+E
.\interplane.cmd contrast --id inner01
.\interplane.cmd review --id inner01
.\interplane.cmd trace --id inner01
.\interplane.cmd assess --id inner01
.\interplane.cmd grid-features --id inner01
.\interplane.cmd grid --id inner01
.\interplane.cmd grid-prepare --id inner01
.\interplane.cmd grid-infer --id inner01
.\interplane.cmd grid-score --id inner01
.\interplane.cmd tangents --id inner01
.\interplane.cmd confirm --id inner01
.\interplane.cmd replay --id inner01
.\interplane.cmd status --id inner01 --json
```

The grid commands read the original review records. Run them in the listed
order. They record split eligibility, frozen shift results, and the released
map experiments in grid and grid-actions. The monitor lists every compared
region, the route denominators by image and both signed tests. Inference
seals validation scores and worklists across all four splits. Only then can
the measurement command open validation drawings and publish results. Fit
counts exclude map interventions. The assessment command reuses the brightness
maps and records losses, diagnostics, site and worklist evidence in assessment.

Select a development score under Image scores. Review positions shows where
faint intervals were lost for the chosen order and budget. For a field included
in the tracing experiment, toggle **Use image orientation on short chains**.
This holds ranking at lowest contrast. Added positions are labeled in the list.
Use T24 sealed, E, field T05 for a checked example. Original and expanded lists
share the same prediction. The tracing experiment can change retrieval only.

Use the same develop command to resume a paused run on the unchanged runtime.
For an interrupted brightness comparison, use `.\interplane.cmd resume --id inner01`.
The controller binds the recurring regions and hashes of the original score maps
and site records in `$state/inner01/trials/W-brightness.json`. It reserves both
arms for every qualifying search before fitting. The browser lists the triggering
regions and shows changes only after all four validation regions have scores.
Choose Adaptive comparisons in Image scores to see committed fields sooner.
The W+E comparison uses separate built-in fit and clean-image inference processes.
The contrast probe reloads all heads, requires exact identity on the untouched
image and retains the original thresholds and reference locations. Check
`$state/inner01/operations/` for timed analysis records.
The smoothing analysis waits for four matched folds. Its comparison records
are under `$state/inner01/smoothing/<sealed group>/<parent>/`. Each record
retains the parent digests and all field, region and mean differences. These
are development scores only. No outer decision is released by these commands.

For a regenerated benchmark, ` .\interplane.cmd repeats --id transfer01` evaluates
all four translated acquisitions. ` .\interplane.cmd review --id transfer01` seals
and scores proposals on the nine drawn fields. Export portable records with
`$env:PYTHONPATH='src'` and
`uv run --locked --extra encoder --python 3.13 python scripts/export_development.py --id inner01`.
The exporter also accepts transfer01. It verifies committed artifacts and
proposal hashes and excludes machine paths, raw images and authentication data.

## macOS runtime

```sh
cd /Users/slee/Repos/basement-membrane-segmentation
uv sync --locked --extra encoder --python 3.13
PYTHONPATH=src uv run --locked --extra encoder --python 3.13 pytest -q
python3 scripts/check_docs.py
```

Python 3.13 is deliberately selected. Core numerical versions are locked in
`uv.lock`. Torch 2.9.1 is required for frozen feature preparation. To perform
encoder extraction or its full interpolation check:

```sh
uv sync --locked --extra encoder --python 3.13
./interplane prepare-encoder
```

The input fetcher is `scripts/fetch_inputs.py`. Public raw files are fetched
and verified without a login. Checkpoint URL/digest are in
`config/encoder.json`; upstream source and license are in `third_party/dinov2/`.

## Inspect or restart the monitor

```sh
./interplane status --id native02 --json
./interplane monitor --port 8765
```

Open `http://127.0.0.1:8765/?run=native02`. The monitor is read-only. Use the run selector to switch between local runs.

## Original macOS run inventory

| Local run | State and meaning |
|---|---|
| `native02` | Complete, 20 real L/W/E/W+E fits; principal quality checkpoint |
| `native01` | Complete, 10 real L/W fits; earlier baseline |
| `agentcheck01`–`04` | Blocked coding integration checks; no accepted candidate or scientific fit |

## What is in Git and what must move separately

Git contains code, environment locks, original phases, handover, tests, fixed
benchmark reports, fitted head states, receipts and the complete original
`docs/agent_log.md` conversation.

The following paths are local. Use `.\interplane.cmd paths` for their absolute locations.

| Path | Contents / recovery |
|---|---|
| `paths data` | Audited source data; copy or refetch with verification |
| `$state/weights/` | Official encoder weights; copy or fetch from pinned config |
| `$state/features/` | Frozen tokens; copy or regenerate with `prepare-encoder` |
| `$state/native01/`, `$state/native02/` | Complete ledgers, score maps, detailed evidence and logs; copy to preserve the exact local runs |
| `$state/agentcheck*/` | Private integration logs/workspaces; preserve for diagnosis, excluding `agent-runtime/` and temporary directories |

Do not archive copied authentication/runtime directories. Zero copied `auth.json`
files remained when checked. Do not copy `.venv`; recreate it from the lock.

Copying completed run directories does not make their absolute paths or runtime
identities portable for resumed computation. Preserve original receipts and
manifests. Use a new run ID for computation on a changed runtime and explicitly
configure the new data/cache paths. The saved numeric states and thresholds can
support later score regeneration without refitting; a turnkey native-run restore
command is not implemented yet.

This machine has 8 GB RAM and limited free disk. The benchmark safely stopped at
its reserve once and resumed after task-owned storage was reclaimed. Check free
space before installing Torch, regenerating caches or starting further runs.

## Coding integration diagnostics

`scripts/check_coding_agent.py --id <new-id>` is a bounded **acceptance check**,
not a study command. It invokes the authenticated local Codex CLI and can consume
model tokens. Use it only after diagnosing the remaining shell/file permissions.
Never overwrite the existing four attempts.

References used for the macOS integration diagnosis:
[managed-preference IPC requirements](https://github.com/microsoft/mxc/issues/1802),
[Codex terminal sandbox rules](https://github.com/openai/codex/blob/main/codex-rs/sandboxing/src/seatbelt_base_policy.sbpl).
These explain platform requirements; successful numeric-worker tests alone do
not prove a working coding-agent boundary.

## Commission and audit a microscopy comparison

Use the collection ID returned by import and the batch ID returned by
submit. The [join record](../progress/microscopy-join.md) includes tested
IDs, export format, evidence limits and recovery checks.

```powershell
.\interplane.cmd microscopy submit --collection $collection --offline
.\interplane.cmd microscopy status --collection $collection --batch $batch
.\interplane.cmd microscopy replay --collection $collection --batch $batch
.\interplane.cmd microscopy report --collection $collection --batch $batch
.\interplane.cmd microscopy export --collection $collection --batch $batch
```

Use `pause`, `resume` or `cancel` with the same two IDs. Resume a lost worker
on the same code and data. Omit `--offline` to request local Ollama
`qwen3-vl:2b` proposals. The desk and numerical replay work offline.
Use `--portable` for the W and local contrast control. By default, available
released TEM predictions are verified before use. Check the stored plan for
the actual mapping. Keep the workspace, source archives and model receipts
together when moving installations.

## Conditional prediction

Open **Conditional prediction** on a completed segmentation run. Select
the physical extent and choose **Run prediction**. Use **Study evidence**
for counts, exclusions and hashes. Select a disagreement, compare the
locked prediction with either 2D control, and use **Save exploration** for
post-reveal cuts. The [pilot](../progress/microscopy-interplane.md) links
the original and reference-guided studies. Browser runs persist outside
the browser. The CLI runs in the foreground and prints the new study ID.

```powershell
$collection = '2b46778b35936775efa4d2d1'
$batch = 'f92c6294-c852-4e3d-9cee-ee2cf1802e95'
$study = 'fe6bf521-70cb-46d5-8cd3-721ff23631f4'
.\interplane.cmd microscopy desk --open
# In a second terminal, use the corresponding local IDs.
.\interplane.cmd microscopy audit-prediction --collection $collection --study $study
.\interplane.cmd microscopy export-prediction --collection $collection --study $study --output "$study-review.zip"
.\interplane.cmd microscopy predict --collection $collection --batch $batch --extent 100
```

Use `--reference-study $study` with `predict` to repeat the exploratory
selection using the one available serial drawing. This requires the
original batch and extent. The export includes immutable JSON, an intercept
CSV and hashed NumPy products. Keep the original acquisitions with the
workspace. The project IDs above describe this installation.

```powershell
uv run --project microscopy --locked python -m pytest microscopy/checks.py microscopy/check_science.py microscopy/check_recovery.py microscopy/check_interplane.py -q
.\interplane.cmd submit check-prediction
```

The browser test requires a completed mixed study with a competing patch
and a serial audit. It operates on a disposable copy.
