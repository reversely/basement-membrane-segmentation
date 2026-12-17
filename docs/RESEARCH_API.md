# INTERPLANE research API

`$state` refers to the directory returned by `.\interplane.cmd paths state`.

[Document of record](INTERPLANE.md) · [Evidence map](progress/maps/interplane.md) · [Live research map](http://127.0.0.1:8765/research)

This page covers the original score-driven localization loop. Its outputs
can supply image evidence for virtual sectioning. The loop scores agreement
with human drawings. The cross-modal question requires separate predictions
on withheld intervals and native evidence for any boundary revision.

## What owns the next step?

The [scored research controller](../src/nomad_harness/cycle_runner.py)
consumes completed development comparisons. It supervises one bounded
investigator at a time. A numeric trial is a separate process with a
registered job set. The [implementation API](#what-happens-on-a-real-image)
below accepts code changes for a particular authorized experiment.

For example, [the first classifier comparison](progress/threads/nonlinear-head.md)
gained 3.201 points over the logistic model and 0.488 over its active
control. These are the records the controller used next.

| Record | Action | Authority |
|---|---|---|
| [Matched scores](progress/experiments/nonlinear-head/results.json) | The evaluator releases all fields together. | The investigator cannot score or edit a field. |
| [Investigator decision](progress/cycles/model-investigations/decisions/nonlinear-head.json) | Compare both controls and a field counterexample. The agent selected a second draw. | The controller validates exact evidence pointers, paper IDs and available actions before admitting work. |
| [Repeat](progress/experiments/nonlinear-head-repeat/registration.json) | Reserve both arms on the same regions using the second archived training draw. | The operator receives the original acceptance criteria. |
| [Five-region assignment](progress/cycles/model-investigations/assignments/nonlinear-head.json) | Independently apply the positive-against-both Dice rule and assign the same area a fixed score study. | An area worker records a forecast and controls. It cannot waive a qualifying comparison. |
| [Common benchmark](progress/experiments/five-nonlinear-head/protocol.md) | Fit on four of five groups, rotate the fifth, seal every map and compare against both recorded grids. | A separate investigator interprets fixed outcomes. The development packet contains no fixed outcomes. |

The [cycle plan](progress/cycles/model-investigations/plan.json) bounds turns,
simultaneous trials, token reservations, time, searches and fits. JSON records
under `docs/progress/cycles/` contain public decisions. Machine-specific state
under `$state/cycles/` retains requests, lease history, status and usage.
The controller reuses a signed answer after restarting. The CLI provides
token usage at the end of a turn. It can enforce time and process limits
during a call, then reject a response that exceeds its reservation.

The [live research record](http://127.0.0.1:8765/api/research) exposes
`cycles` with decisions and assignments, `cycle_status` with the current
investigator and budgets, and `trials` with numeric stage counts. Follow
`areas[].threads[].prior` from a repeat or fixed comparison back to its
source. The same records generate the [controller journal](progress/cycles/journal.md).

The [censored-ranking example](progress/cycles/context-ranking/protocol.md)
uses this contract without any fit. The [screening](progress/cycles/context-ranking/selection/screening.json)
reproduces both the whole-image gain and the sparse window yield. An
[investigator](progress/cycles/context-ranking/selection/assignment.json)
records a counterexample and a rejection rule. The controller binds that
decision to the [model identities, censored sites and group partitions](progress/experiments/censored-tem-ranking/registration.json).
Only the [evaluator](../src/interplane/selector_assessment.py) opens new
outcomes, once every ordering is sealed. The resulting hit rate has a
different denominator from the five-region segmentation score.

### Which evidence can I inspect?

| Read-only request | Response |
|---|---|
| [Live work](http://127.0.0.1:8765/api/live-work) | Active steps, queued assignments, available slots and revision. Live counts remain available while the scientific record rebuilds. |
| [Verified overview](http://127.0.0.1:8765/api/overview) | Journal entries, linked topics and released scores. Match its revision to live work before showing a decision. |
| [Agent activity](http://127.0.0.1:8765/api/agent-activity) | Workspace turns, including finished turns. An agent waiting for a numeric comparison occupies no training slot. |
| [Native T26 gap overlay](http://127.0.0.1:8765/api/trial-image?trial=five-directional-gaps&field=T26&arm=overlap-directional) | The deployed score map at its training cutoff. Use `overlap-intensity` and `overlap-late` to see the two controls. |
| [Review windows in T26](http://127.0.0.1:8765/api/ranking-windows?trial=censored-tem-ranking&field=T26) | After release, the 16 original crops and four orderings for this field. Before release, the server returns HTTP 403. |

The [ranking inspector](../src/interplane/selector_inspector.py) verifies
the full prediction and evaluation lock, reranks the requested field from
the four local maps and checks the native measurements. Every window
retains its original coordinates, visible and censored rows, exact target
columns, equal-score ties and selection under each method. A repeat-only
acquisition has no drawing, target hit or role in the efficacy denominator.
The [dashboard](http://127.0.0.1:8765/research?area=representation&thread=censored-tem-ranking#selectionEvidence)
uses the same response for inspection and export.

The [orientation decision](progress/cycles/axis-exchange/orientation/assignment.json)
is a five-region localization comparison. The [curved-route decision](progress/cycles/route-opportunity/opportunity/assignment.json)
is a prerequisite check. Reaching a missing mark with one candidate
leaves the question of which candidate to choose open. Its measurement
cannot promote a model.

## How do I inspect a prediction?

The Monitor builds a single verified publication for the browser and
the attached psmux views. [The terminal report](http://127.0.0.1:8765/api/desk-publication)
returns a publication revision, the compact journal and research summary,
and the superseded trial identities. Each replacement includes the old
trial, its exact registration digest and its successor. A null revision
means that an input changed during verification. The panes keep polling
live ledgers during that interval, withhold the previous summary and
verify historical failures before assigning a status.

The [alignment reader](http://127.0.0.1:8765/research?area=representation&thread=visible-flank-profiles#flankEvidence)
joins the released visible strips to the window study by registration
and result digest. Select a field, offset and window. The address
records all three choices. When no field is specified, the initial field
has the largest absolute rate difference from the shifted control.
The table compares the aligned and shifted
slots with the original final-layer ranking. The two plots use the same
pixel columns. A field without a drawing still has profiles and ranks.
It has no hit rate. The displayed mean averages all nonzero shifts for
the selected field.

`GET /api/trial-image` takes `trial`, `field`, a complete `arm` such as
`overlap-spatial`, and `policy`. Add `preview=1` for the dashboard size.
The full-resolution PNG and its preview use the same recorded cutoff.
Green indicates a selected marked pixel, orange a missed mark and pink
a selection outside the drawing. None of these classes measures true
physical thickness.

| Comparison | Cutoff policies | Interpretation |
| --- | --- | --- |
| `five-axis-exchange` | `deployed`, `shared` | Each view's training cutoff or the acquired orientation's cutoff for every arm |
| `five-spatial-head` | `deployed`, `matched` | Best training Dice or a match to late averaging's training recall |
| `five-field-centering` | `deployed` | Best training Dice on each transformed score scale |

Each study requires its own published local ledger. Requests before
publication, for a foreign arm or for an incompatible policy return
HTTP 403. The spatial reader checks the original timed fold separately.
It verifies calibration and learned state against that fold's receipts.
The server recomputes marked, selected and intersecting counts from the
verified map and the drawing before rendering.

## How does the common score change?

The controller screens each first draw against both controls. A positive
Dice change over each control commissions an independent five-region
assignment. The job refits on four complete regions per fold, calibrates
on their images only and seals every held-out map on both grids before
evaluation. The area investigator then receives the complete matched
report, including regional losses and longer omissions.

The [comparison table](progress/five-region.md) and live API share one
calculation. `fixed_results` contains each completed registered overlap
candidate. `controls` gives its unrounded Dice change against each required
arm. `best_fixed` is the highest-scoring eligible row that passed its
registered criteria, or null until a candidate qualifies. A comparison
can beat its Dice controls and fail a coverage guard. Each row identifies its `trial` and exact
`arm`, as well as reference, candidate, differences, diagnostic changes,
region scores, wins and completion time. All rates are fractions. Only
display values are rounded. The original grid remains a separate comparison.
The [nonlinear classifier](progress/threads/five-nonlinear-head.md)
reached 45.79% across five regions. Its [centerline penalty](progress/threads/loss-five-nonlinear-head-layout.md)
reached 46.78%. Follow the exact `trial` and `arm` together. Both loss trials
use the arm name `overlap-penalty`. A single field score can differ substantially.
The thread's `omissions.region_mean` weights the five regions equally.
`omissions.field_mean` weights the nine fields equally.

The [interaction study](progress/experiments/joint-t28-0/README.md) uses
the original grid and one development split. The controller groups compatible
factors by input identity, commissions an investigator to search Valency,
then tests all subsets. Its development scores cannot enter the fixed ranking.

## How does a worker submit code?

The API lets an implementation worker propose a code change for **one
experiment**. A separate controller decides what may run and a trusted
evaluator measures the resulting predictions. The API is a local Python
library backed by SQLite. The browser reads progress over HTTP.

## What happens on a real image?

In `inner01`, with T01 excluded, the question was whether local brightness
normalization recovers more faint sites than whole-image normalization.
The controller supplied the native feature module, an allowed edit, a
separate global control, the evidence and a cost limit.

| Stage | What ran | What it established |
|---|---|---|
| Submit | The built-in worker submitted a changed module and tests | A source revision existed. A submitted patch has no score. |
| Accept | Independent checks exercised parent, local and global operators on real crops | Two arms were approved for each of four training splits. |
| Fit and predict | Eight isolated fits and 12 fresh, single-image predictions ran on Windows | All 12 score arrays and thresholds matched the earlier trusted execution exactly. Zero mask pixels differed. |
| Measure | The evaluator opened the drawings after predictions and review lists were sealed | Local beat global by 0.43 percentage points of mean Dice, with recall down 0.96 points. |
| Follow up | The same fitted heads scored the frozen half-contrast probe | Local gained 2.02 points of faint-site reach on unchanged images and retained 3.11 points more under reduced contrast. The directional follow-up had evidence in only one region, so it did not authorize training. |

The agreement measures reproducibility. The effect compares two brightness
operators on the same fields. Neither establishes a new challenge record.
See the [measurements and probe](../artifacts/reports/inner01/operator-evidence.json).

## Four calls available to an implementation worker

The controller creates an [AgentSession](../src/nomad_harness/research.py)
for one search. An untrusted worker needs a restricted process boundary.
An in-process Python object alone cannot prevent access to the filesystem.

| Python call | Contract |
|---|---|
| `lease_next(search_id, lease_seconds=600)` | Claim the first affordable authorized brief by priority and ID. Returns the brief, lease and remaining reservation, or a terminal reason. The maximum lease is two hours. |
| `inspect(evidence_id)` | Read a development record within this search and its digest. Cross-search and sealed evidence are denied. |
| `submit(lease, patch, tests, estimate)` | Supply changed UTF-8 Python source by authorized path, tests under `tests/test_` and costs within the reservation. Returns a revision awaiting independent validation. |
| `report_blocker(lease, cause, evidence)` | Close a blocked attempt with a concrete reason and accessible evidence IDs. A blocked implementation has no efficacy result. |

The controller owns evidence publication, reservations, independent
validation and acceptance. A brief moves from ready to leased to submitted
to accepted. Acceptance queues separate fit jobs. An expired lease cannot
publish a revision. Costs reserved at lease time are distinct from measured
CPU, storage and model usage.

## Inspect or replay

Open [implementation activity](http://127.0.0.1:8765/monitor?run=inner01#agents)
or read [the activity feed](http://127.0.0.1:8765/api/agents). These are
read-only views. From the repository root on the machine holding the study,
the following commands exercise the recorded workflow in order.

```powershell
.\interplane.cmd operator-build --id inner01 --search T01
.\interplane.cmd operator-fit --id inner01 --search T01
.\interplane.cmd operator-score --id inner01 --search T01
.\interplane.cmd operator-probe --id inner01 --search T01
.\interplane.cmd operator-probe --id inner01 --search T01 --replay
```

Under `$state/inner01/`, `ledger.sqlite` holds 168 scientific fits.
`research.sqlite` records the implementation briefs, submissions and eight
verification fits. Counting the latter as new scientific experiments would
count the same comparison twice. Detailed verification records live under
`verification/T01/`.

## How the UI reads the investigation

The read-only [research record](http://127.0.0.1:8765/api/research) is also
the input to `scripts/publish_research.py`. Its top-level `review` counts
hits, distinct source IDs, included IDs and readings across areas.
`areas[].threads[].proposals` lists IDs in that area's
`literature.proposals`. Each includes `stage`, `stage_label`, `reason`,
`requires`, `depends_on` and `threads`. An ID in `sources` identifies a
screened record in `literature.papers`. The initial review and each
extension have a separate entry in `literature.rounds`. A paper can have
multiple `readings`, including disagreements about relevance.
On completion, an observation moves from `literature.proposals` to
`literature.completed`. Its `result_thread` contains the full
`measurement`, grid, per-axis profiles, grouped outcomes and source hashes.
Where available, `first_available`
includes the date, precision and basis reported by Valency. `also_included`
identifies another area that selected the same paper.

The [live work feed](http://127.0.0.1:8765/api/live-work) reads active
commands, leases, registered queue positions and stage counts independently
of the journal. Use [agent activity](http://127.0.0.1:8765/api/agent-activity)
to distinguish an investigator turn from a numerical run. Historical
stops awaiting a successor check have the status `verifying`. Display
published findings only after the overview and live work agree on
`revision` and the trial registration matches the ledger. A null revision
means the publication changed during the read.

The [overview record](http://127.0.0.1:8765/api/overview) includes
`commands` with local job ID, scoped label, timestamps, status and exit
code. The local command history and the scientific ledger answer different
questions. An exited command may have contributed no additional evidence.

## Which steps run without an agent?

The [trial controller](../src/nomad_harness/trial_control.py) reads a frozen
exploratory design. The caller starts one finite comparison with
`.\interplane.cmd submit trial --id course-weighting execute`. It returns after
startup. The controller owns stage dispatch, receipts, resume, matched
scoring and the final summary. The contributor trial also implements its
own conditional successor. A failure before the comparison is complete
leaves an operational status and no proposed improvement.

Both HTTP records expose `trials[]` with each local trial's stage counts,
attempts, fold and elapsed time. Registered questions move to
`literature.registered`. Completed or withheld decisions move to
`literature.completed`. A completed thread can include `outcome` with a
verified result, its cost and the source registration. Operator code,
labels and mutable controller state stay outside the HTTP interface.

## Where autonomy ends

[The built-in submission](../src/nomad_harness/operator_build.py) uses a
known implementation. No external coding model authored this run.
[Dispatch](../src/nomad_harness/role_dispatch.py) handles the numeric
workers. [Evaluation](../src/nomad_harness/operator_evidence.py) and
[the contrast probe](../src/nomad_harness/operator_probe.py) consume their
outputs. Two external agents have since completed scoped Windows submissions
for the fixed comparative studies below.

## How does the private study advance without a prompt?

The [live study](progress/maps/live-study.md) started with the registered
built-in backend. Each search excludes one region from every development
lease. A bounded implementation submission, when configured and available,
has access only to its signed brief and aliased observations.

| Call | Input | Durable result |
|---|---|---|
| [Choose work](../src/nomad_harness/study_actions.py) | One search's released evidence, past charges and open questions | Ordered comparisons, reasons for exclusions and at most one reservation |
| [Admit](../src/nomad_harness/study_queue.py) | Exact control receipts, builds, folds and costs | One timing grant or all jobs of a matched comparison |
| [Supervise](../src/nomad_harness/study_supervisor.py) | Fenced lease for a single role | Measured usage and verified artifacts, including failed attempts |
| [Assess](../src/nomad_harness/study_results.py) | Sealed products for every eligible field | Per-region effects, technical failures and conditions that changed |
| [Advance](../src/nomad_harness/study_program.py) | Previous and current evidence from that search | A successor, a confirmation request or an immutable decision |
| [Replay](../src/nomad_harness/study_release.py) | Signed records and measured costs | Rebuilt policy decisions and, after the joint barrier, the matched outer comparison |

For example, the T24-excluded replay exposed six questions. The first
reservation timed a sampling identity on T17. It provided no efficacy
estimate. A real comparison must still reserve all affected folds, measure
the same controls and account for the work. The [selection rules](progress/maps/study-selection.md)
give no credit toward Dice for review-only improvements.

## How a measured loss becomes code

The tanh readout raised five-region Dice, but its longest missed stretches grew.
The responsible investigator compared training recall before deciding whether
to retain a new objective. The following chain is replayable from the repository.

| Stage | Evidence and action |
|---|---|
| Identify a recurring miss | [Screening](progress/cycles/model-investigations/continuations/five-nonlinear-head/screening.json) ties the comparison to the exact field measurements. A gain must beat all three controls. |
| Ask the investigator | [Two Valency searches and screening](progress/cycles/model-investigations/continuations/five-nonlinear-head/review.json) separate a change to the cutoff from a change to training. |
| Test the simple alternative | [Matched recall](progress/threads/match-five-nonlinear-head.md) uses the original logits. The investigator retains the objective after comparing omissions and route choice. |
| Authorize one change | [Assignment](progress/cycles/model-investigations/implementations/five-nonlinear-head/assignment.json) binds the source IDs, proposed mechanism, operator, risk and matched control. |
| Lease and submit | [The coding agent](../src/nomad_harness/coding_agent.py) receives the authorized source and observations. Its [response](progress/cycles/model-investigations/implementations/five-nonlinear-head/submission.json) contains the module, tests, scope, revision, budget and token charge. No local path, shell, weights or raw drawings enter the prompt. |
| Independently validate | [The receipt](progress/cycles/model-investigations/implementations/five-nonlinear-head/validation.json) records separate protected processes for submitted tests, unchanged behavior and the new function. The controller compares values and derivatives against independent calculations. |
| Train and score | [Registration](progress/experiments/loss-five-nonlinear-head/registration.json) reserves five paired fits. Every worker can receive only its own training inputs and authorized source. The trusted scorer reconstructs both grids. The investigator receives the results after all predictions have been sealed. |

The separate [middle-layer comparison](progress/threads/loss-five-encoder-depth.md)
uses a different revision and optimizer. The [course study](progress/threads/match-five-course-weighting.md)
had no retained proposal. It received no implementation lease. A successful
build is evidence of executable code. The actual effect belongs to the
released comparison and its registered hypothesis.
