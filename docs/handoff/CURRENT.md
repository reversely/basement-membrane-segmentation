# Current state

16 December 2026, Toronto. Windows transfer01 regenerated 36 field-method
outputs from 20 saved heads. [Reproduction and UI evidence](../progress/windows-reproduction.md).
Real development run inner01 committed all 80 first-draw fits. Each search
used identical training coordinates across L, W, E and W+E within each fold.
The trusted controller runs the inner comparisons without releasing outer scores.
The separate smoothing analysis recalibrates changed maps on training fields.
All 40 second-draw fits committed. E advanced with T01 sealed and W+E with
each other region sealed. All 20 regional Dice effects against W were positive.
These are development results. There are no adaptive outer locks or scores.
The subsequent recall diagnosis opened 40 further fits against W and eight
against W+E. All 168 fits are committed. The local brightness channel improved
native Dice in all five searches and fell 0.036 percentage points short of
W+E in its one qualifying joint search. The paired global control gained 0.066
points with lower recall. All 43 field comparisons in the contrast probe ran.
The review trace now covers 230 image worklists. Replay reconstructed the two
eligible grid probes from paired coverage, route and retrieval evidence.
[Grid evidence](../../artifacts/reports/inner01/grid-evidence.json) records
all 14 validation appearances. Only T32 with T28 sealed lost seam preference
at both grid shifts. [Overlapping inference](../../artifacts/reports/inner01/grid-interventions.json)
improved four-region Dice from 37.28% to 39.35% with T28 sealed. Seam preference
declined in T01 and T32 and tied elsewhere. The original prediction failed.
Neither result changes the fixed confirmation. The [brightness diagnoses](../../artifacts/reports/inner01/assessment-evidence.json)
cover 43 appearances. Both new measurement branches passed replay.
The full agent-directed research loop remains incomplete.

## Results that actually ran

`native02` used the audited real TEM export, native 2048×2048 grids, training-only
threshold calibration, and five held-out overlap groups. All 20 fixed fits
committed. The maximum head iteration count was 136. These are fixed benchmark
results, not results from an adaptive selection procedure.

| Region | L Dice | W Dice | E Dice | W+E Dice |
|---|---:|---:|---:|---:|
| T01 | 4.10% | 4.72% | 27.30% | 28.78% |
| T24 | 12.48% | 29.08% | 56.45% | 58.93% |
| T28 | 12.98% | 17.40% | 46.92% | 46.46% |
| T32 | 3.95% | 7.92% | 32.13% | 30.38% |
| T40 | 12.00% | 22.68% | 39.25% | 40.65% |
| Equal-region mean | **9.10%** | **16.36%** | **40.41%** | **41.04%** |

W+E improves on W in every region. Adding W to E helps three regions and hurts
two. Substantial visible errors remain. Scores measure agreement with the
supplied drawings; disease classification was neither trained nor validated.

The numeric models, receipts, scores and source identities are traceable in
[`artifacts/reports/native02/`](../../artifacts/reports/native02/).
Full score arrays and detailed site/route records are local under `.nomad/native02/`.
See [run details](../progress/native02-and-agent-boundary.md) for timings and the
disk-reserve stop/resume. No fitted result was lost.

## Implemented and verified

- Private repo; root commit `03c3452` is `initial commit` and contains only the
  unzipped handoff in `docs/`. Original document hashes are enforced.
- All 22 public input files downloaded and verified: clean arrays, drawings,
  dimensions, pixel calibration, counts and repeat offsets.
- Official frozen DINOv2 ViT-S/14 source, checkpoint and runtime pins. Compact
  float32 token caching, E/W+E fitting and restored numeric head state. [Implementation details](../progress/frozen-encoder.md).
- Exact tied-score threshold calibration using equally weighted regions.
- Explanatory equal-area recovery, route preference, profile reach, placement
  error, bias identity, continuity and distance records. Real route inventories
  reproduce 510/238/105/213. Repeat scoring covers four acquisitions in transfer01.
  Retrieval traces cover 144 development and 36 benchmark field-method lists.
  Each list has three orderings and three review budgets. See the
  [journal](../progress/research-journal.md) and [evidence](../../artifacts/reports/inner01/).
- Scoped implementation-agent calls in `research.py`; independent candidate
  array validation in `candidate_build.py`; tested macOS numeric isolation in
  `isolation.py`. Tests reject foreign/sealed evidence, forbidden edits, stale
  leases, semantic no-ops, forged success, tampered NumPy and forbidden file reads.
- Dashboard: image overlays and per-image scores, four-method region comparison,
  and a new implementation-agent activity panel. It accurately shows blocked
  integration attempts rather than invented agent progress.

## Exact unfinished point

`coding_agent.py` and `scripts/check_coding_agent.py` are a **prototype**, not a
working end-to-end research backend. Four bounded Codex integration attempts were
made. No candidate was successfully submitted or fitted:

1. `agentcheck01` and `02`: startup failed at managed-preference synchronization.
2. `agentcheck03`: preference access worked; shell PTY creation and file edits
   failed. The final recorded block also exposed an undersized token reservation.
3. `agentcheck04`: private Git workspace and PTY grants were added. Shell creation
   and file edits still failed. No patch was produced. The API's final “Patch
   exceeds the authorized module scope” is a misleading symptom of the empty
   submission; inspect the saved tool failure instead.

After attempt 04, slave-terminal ioctl and same-sandbox process/signal grants were
added. **Those final grant additions have not been exercised in another live
Codex turn.** Do not assume they solve the integration. Copied authentication files
were removed; zero retained copies were found at wind-down.

The research API now consumes accepted feature revisions through separate
AppContainer fit and single-image prediction processes. The verification run
on inner01 with T01 sealed is recorded in the journal. This is a check against
existing development data. The complete scientific scheduler, remaining
operators, resource charging and prospective study replay still need integration.
The study CLI continues to reject a full adaptive launch.

## Verification and history

Windows with pinned PyTorch 2.9.1 CPU passed all 87 tests at the first frozen
grid checkpoint. The research and isolation suite passed all 12 tests
using a capability-free AppContainer, including the six previously skipped on
Windows. The probe verified an output grant, private read/write denial, source
write denial and failure to connect to a reachable loopback listener. The
candidate build now uses measured crops of a permitted real micrograph.
Full study dispatch and the coding backend still require end-to-end verification.
