# Current state

Checkpoint: 16 December 2026, Toronto time. The user requested wind-down.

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
  float32 token caching, E/W+E fitting and restored numeric head state. No fixture
  substitute is used for real E. [Implementation details](../progress/frozen-encoder.md).
- Exact tied-score threshold calibration using equally weighted regions.
- Explanatory equal-area recovery, route preference, profile reach, placement
  error, bias identity, continuity and distance records. Real route inventories
  reproduce 510/238/105/213. Review retrieval and repeat scoring remain absent.
- Fixture supervision, fenced leases, artifact verification, confirmation,
  release barriers and recovery tests. `monitored04` has 138 committed fixture
  fits, including a successfully retried interrupted worker. Fixture policy is
  still a simplified demonstration, not Phase 5's scientific policy.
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

The new research API is not wired into the old fixture controller. The scientific
scheduler, complete intervention operators, isolated fit/inference path, actual
resource charging and full study replay still need integration. The study CLI
continues to reject a full adaptive launch.

## Verification and history

Latest full local test result before wind-down: **50 passed, 1 skipped**. The skip
is the optional full-PyTorch interpolation check because PyTorch was reclaimed
after extraction to recover disk; it passed when installed. macOS isolation and
candidate-build integration checks passed locally. GitHub Linux CI passes but
skips macOS-specific isolation tests; it does not prove that boundary.

Useful commits: `faf70d6` adds the real encoder; `d4e705c` records the real
four-method benchmark and explanatory evidence; `693ecef` adds scoped calls and
independent candidate checks. Later wind-down commits preserve the prototype and
handover. Use `git log -5 --oneline` for the final checkpoint revision.

Detailed older progress notes are historical evidence. Where their status text
conflicts with this file, use this file and verify the referenced code/results.
