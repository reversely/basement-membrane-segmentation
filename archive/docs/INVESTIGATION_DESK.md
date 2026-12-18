# Investigation desk

Start the separate human and agent workspace from the repository root. It uses
the microscopy lockfile and its own loopback server. The main research
controller and the original microscopy viewer can run alongside it.

```powershell
.\interplane.cmd microscopy studio --open
```

On Unix use `./interplane microscopy studio --open`. Reopen
[the running desk](http://127.0.0.1:8767/) in a browser. Use `--port` to
change the port or `--root` to select a different storage directory. Keep
the server running when closing the browser. Stop the foreground server
with Ctrl+C. An OS lock prevents a second controller on the same store.

## Reconstruction and TEM

[Open Reconstruction](http://127.0.0.1:8767/?workspace=reconstruction) in
the running desk. The dashboard and microscopy viewer link to this default
port. Drag the registered S25–S31 stack, adjust opacity or switch the
drawing-guided surface off. Click the XY, XZ or YZ slices. The depth
slider distinguishes observed and interpolated planes. The 161 × 161
pixel field uses S28 coordinates. Registration and reslicing include all
seven planes. These are inspection views.

**Simulate TEM at S28** uses the fixed centre of that field, independent
of the inspection crosshairs or edited contours. Starting the local agent
from a fresh reconstruction records this exposure and compares spacings
and beam paths. The shared activity log records operations. Rotation,
opacity and crosshair navigation stay local. Open **TEM simulation** to
change the phantom, phase, spacing, tilt and beam. **Validation results**
shows the aperture sweep and experimental tilt scores. See the
[methods and measured limits](progress/validation/README.md).

Both researchers and Claude can call the same operator. For example,

```json
{"action":"operation","id":"<id>","request_id":"example-tem-1","actor":"Reviewer","revision":0,"op":"simulate_tem","args":{"specimen":"perforated","spacing":"50","beam":"helical","tilt":0,"diameter_nm":40,"phase_pct":50},"reason":"Test a missed 40 nm opening"}
```

Results include simulated rasters, profiles and camera settings. Claude
receives the numerical results and source preview. Rasters remain local.
The changed operator fingerprint preserves older records for inspection.
Create a new investigation to run the new operator on earlier work.

## Work together

1. Choose **New investigation**, give the question and researcher name,
   and select a starting field. Share its local URL with another browser on
   this computer. Names identify contributions and confer no permissions.
2. Choose **Operations** to inspect the parameters and agent access for
   each tool. Click a location and use **Inference** to compute a new mask.
   Use **Compare** to inspect the released TEM mask against the drawing.
   **Line profile** samples horizontal native intensities. Select a serial
   station near the trace and choose **Follow trace**. Compare two cuts by
   omitting a face in **Virtual section**.
3. **Start agent** reserves a finite number of turns. The offline policy
   checks the starting crop, computes native W inference, measures a
   candidate profile, follows a serial station and varies the cut according
   to the measured displacement. It uses fixed rules. Use Claude for a
   free-text question. The worker continues independently of the browser.
4. **Follow agent** tracks its operations. **Return to my view** restores
   your selection. Select any entry to see the recorded result and its
   settings. **Operation details** exposes the complete receipt. Use the
   activity filter to include individual agent turn starts.
5. Attach a note to a selected event or choose **Guide Claude** to redirect
   subsequent decisions. To revise a contour, first click near the desired
   station, choose **Edit**, click the new position and give a reason.
   A new revision invalidates pending agent decisions. An ordinary note
   enters the next decision without interrupting one in progress.
6. **Pause** and **Stop** invalidate outstanding work. An HTTP request already
   sent can still incur charges. Resume a paused or failed run within its
   remaining allowance. Branch at any event to copy the trace edits up to
   that revision and link the parent evidence, including a brief history
   of up to six findings. Earlier results remain available in the parent.
7. **Export** downloads the investigation as JSON or verifies the journal
   and replays its numerical operations. Replay makes no agent calls.

## Connect Claude

Use **Agent settings → Claude API** and paste an Anthropic API key into
the password field, or supply `ANTHROPIC_API_KEY` to the server process.
Choose the model ID and turn allowance. Settings apply to the next
investigation in this tab. A run keeps its configured model and limit.
The UI does not validate credentials until the first request.

**Use this on a trusted local computer.** The server holds the key in
memory. Every local client with access to this service can use the
connected account. Disconnect it in agent settings or exit the server.
An environment key will be loaded again at restart. Never paste a key
into notes or objectives. The journal and browser drafts persist.

A Claude run requires explicit consent. Each turn sends the objective,
crop metadata, the recent record (up to 16 relevant events), current
guidance, edited points, an image preview with applicable overlays and
the allowed tool schemas to Anthropic. Use only data approved for that
destination. Each response must contain one authorized tool call. The
controller validates it and runs the local operator. The default model is
`claude-sonnet-4-6`. See the [Messages API](https://platform.claude.com/docs/en/api/messages)
and [tool use](https://platform.claude.com/docs/en/agents-and-tools/tool-use/parallel-tool-use).
An unavailable model, missing key or invalid action cannot trigger a silent
switch to the local policy.

One worker services investigations in queue order. Each agent turn reserves
one of 1–30 calls before dispatch. Responses allow 600 output tokens.
The ledger records reported input and output tokens, model, response ID,
decision duration and operation time. A connection failure or process loss
can leave token usage unknown. The turn stays spent. This is a turn bound,
not a hard monetary limit. An interrupted decision pauses on restart.
A queued run can continue if its source and backend are available.

## Operation contract

[GET /api/contract](http://127.0.0.1:8767/api/contract) describes the
commands, views, crop origins, units, tool schemas and agent subset.
The researcher and the two backends call [the same registry](../microscopy/studio/operations.py).
The controller owns attribution, run control, admission and persistence.
Claude cannot move contour points, invent numerical results, run code,
open a filesystem path or change its budget through this registry.
A finding is an attributed interpretation. The API exposes exploratory
records only. It has no interface to private search or held-out evaluation.

Use JSON POSTs to `/api/command` with header
`X-Interplane: interplane.studio.v1`. A local client can start with this
request, changing the request ID for each distinct command.

```json
{"action":"create","request_id":"example-create-1","actor":"Reviewer","objective":"Inspect the bend in T44","view":"bend"}
```

Use the returned ID, current revision and a fresh request ID to measure.

```json
{"action":"operation","id":"<id>","request_id":"example-infer-1","actor":"Reviewer","revision":0,"op":"infer","args":{"view":"bend","x":500,"y":380,"size":192},"reason":"Inspect the centre of the bend"}
```

A duplicate ID and identical body return the original receipt. Changed
bodies or stale revisions return HTTP 409. Use `GET /api/runs/{id}?after=0`
to retrieve the plan and ordered events. Pass the last cursor to reconnect.
Every operation is bound to a source manifest, actor, parameters, revision,
reason and result. Hashes link each event to its predecessor. The default
store is `.nomad/microscopy/studio/investigations.sqlite`. Back up SQLite
with its backup API or copy the store after stopping the service.

## Preloaded data and inference

The [instrument provider](../microscopy/studio/preloaded.py) reads native
regions of four released TEM crops and seven SBF-SEM crops from the
[committed image set](../web/presentation/data). Crop coordinates count
columns and rows from zero. Native coordinates add the crop origin.
The [exporter](../scripts/export_presentation.py) records calibration and
tracks the 0031 drawing backwards by optical flow. Serial traces are
drawing-guided. The modalities are unpaired. Depth spacing is an explicit
assumption for each cut. The cut interpolates matched stations across
adjacent faces and reports unique intersections. Missing faces break support.

The [DTMicroscope reference](https://github.com/pycroscopy/DTMicroscope/blob/main/DTMicroscope/base/stem.py#L214-L217)
returns a stored HAADF image in preloaded mode. Here image selection and
inference have separate responsibilities. No DTMicroscope installation
or simulated acquisition is required. The local provider reads a selected
square of 64–256 pixels plus the model's 500 nm context. The original
[W operator](../microscopy/acquire.py) uses the stored head and training
threshold excluding the TEM overlap group. Serial faces use majority
vote of all five thresholded heads as an exploratory transfer. The receipt
identifies boundary reflection, native coordinates, calibration, score
digest and lossless mask runs. Violet marks fresh inference. The teal
archived TEM mask is a separate [overlap01 product](../scripts/export_presentation_evidence.py).
The current desk accepts the bundled sources. Arbitrary acquisitions,
new fitted models and protected evaluation require separate adapters.

## Verification

```powershell
uv run --project microscopy --locked python -m pytest -q microscopy/check_studio.py microscopy/checks.py microscopy/check_science.py microscopy/check_recovery.py microscopy/check_interplane.py microscopy/validation
uv run --project microscopy --locked python -m microscopy.check_studio_browser
```

The browser test uses two independent clients on a disposable store and
reopens it after server restart. The backend tests include simulated Claude
messages, stale actions, duplicate submissions, restricted calls, recovery,
replay, budget exhaustion and pixel comparison with full-crop W inference.
No Anthropic key or paid request is required for these tests.
