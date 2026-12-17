# Research API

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
.\nomad.cmd operator-build --id inner01 --search T01
.\nomad.cmd operator-fit --id inner01 --search T01
.\nomad.cmd operator-score --id inner01 --search T01
.\nomad.cmd operator-probe --id inner01 --search T01
.\nomad.cmd operator-probe --id inner01 --search T01 --replay
```

Under `.nomad/inner01/`, `ledger.sqlite` holds 168 scientific fits.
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

The [overview record](http://127.0.0.1:8765/api/overview) includes
`commands` with local job ID, scoped label, timestamps, status and exit
code. The local command history and the scientific ledger answer different
questions. An exited command may have contributed no additional evidence.

## Where autonomy ends

[The built-in submission](../src/nomad_harness/operator_build.py) uses a
known implementation. No external coding model authored this run.
[Dispatch](../src/nomad_harness/role_dispatch.py) handles the numeric
workers. [Evaluation](../src/nomad_harness/operator_evidence.py) and
[the contrast probe](../src/nomad_harness/operator_probe.py) consume their
outputs. The external coding adapter has yet to complete an end-to-end
submission. The full five-search controller still needs complete family
coverage, resource charging, immutable decisions and joint release of the
outer comparison. See [open work](handoff/NEXT.md).
