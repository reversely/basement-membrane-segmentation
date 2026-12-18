# Handoff

Updated 2026-12-17. Scope is in [docs/SCOPE.md](docs/SCOPE.md), the harness
contract in [docs/CONTRACT.md](docs/CONTRACT.md) and the user's decisions in
[docs/DECISIONS.md](docs/DECISIONS.md).

## Verified (tested on this machine)

| What | Evidence |
|---|---|
| Source readers | All 13 manifest TEM fields: array SHA-256 and NeXus nm calibration. All 8 SBF-SEM files (0025–0031 plus the 0031 drawing): file SHA-256, 4068 × 4638 at 7 nm |
| Encoder | Final-block tokens bit-identical to the earlier cache (T05). Blocks 6 and 12 extracted in one pass on the stride-112 grid, about 90 s per field on CPU |
| W+E overlap heads | `python -m bmseg reproduce linear`: all 9 fields match the recorded Dice exactly; five-region **43.5856%** |
| Joint centerline heads | `python -m bmseg reproduce joint`: all 9 fields match exactly; five-region **48.8068%** (precision 54.61%, recall 53.23%) |
| Harness contract | `tests/test_harness.py`: roles, order, budgets, request → approve, dispute and discovery consultations, indeterminate closure, numeric-rule validation, freezing, ledger hash chain, MCP listing and errors |
| Triage | Runs on full fields with held-out joint segmentation; profiles at native pitch ([CONTRACT §8](docs/CONTRACT.md) for results) |

## Not yet working or not yet verified

1. **Calibrating the classes (blocks actionable cases).** The uncalibrated
   criteria give mostly `multilaminated` or `unclassified` at fine pitch and
   `indeterminate` at coarse pitch. To fix this, scale the profile window and
   smoothing to the segmented membrane width in nm, then calibrate thresholds
   per pitch on training-region drawings.
2. **3D engine:** SBF-SEM plane registration (traces drift 10–20 px per plane),
   SBF segmentation, counterpart search and a seeded ridge tracker checked
   against the 0031 drawing. `counterparts` and `step` currently return *not
   available*.
3. **Rule application and evaluation:** rules are validated and frozen, but
   applying a tracer prior, label rule or flag and scoring it against the
   control (same model, rule off, held-out region) is not built.
4. **46-field TEM manifest:** extend `config/nomad_inputs.json` with the 33
   unannotated fields (hash and calibration checked) and run the held-out heads
   on them.
5. **`refit joint`** is implemented, but it has not been run end to end
   against the reference.
6. **MCP server:** dispatch is unit-tested; a live Claude Code session through
   `.mcp.json` has not been exercised.
7. **UI:** the presentation, research dashboard, microscopy workspace and studio are
   restored from `archive/` (a8df67a) and are under a control-by-control audit
   ([docs/UI_AUDIT.md](docs/UI_AUDIT.md)). They will be adapted to the loop, not rebuilt.
8. **CI:** the rewritten workflow has not run on GitHub yet.

## Commands

```sh
uv sync --locked
uv run python -m bmseg fetch --sbf          # verify or download sources and encoder weights
uv run python -m bmseg encode               # tokens for the 9 marked fields
uv run python -m bmseg reproduce joint      # exact reproduction check
uv run python -m bmseg mcp                  # model verbs over MCP (used by .mcp.json)
uv run python -m bmseg pending              # researcher: open consultations and requests
uv run python -m bmseg case answer '{"consultation":"q-…","choice":"fused","note":"…"}'
uv run pytest -q
python scripts/check_docs.py
```

## Local state (`.nomad/`, git-ignored)

`inputs/nomad/` (TEM_nxs_files, SEM_nxs_files), `weights/`, `tokens/` (about
360 MB per field), `runs/` (score maps and refits), `harness/ledger.sqlite`
(the case ledger). `features/` holds the earlier stride-224 cache and is no
longer needed, since `tokens/` supersedes it.

## History

Everything the earlier harness tracked is kept byte-for-byte under `archive/`
(the interfaces `web/` and `microscopy/` have since been restored to active use),
at its original relative paths: `docs/`, `src/nomad_harness`, `src/interplane`,
`artifacts/`,
`studies/`, `scripts/` and `tests/`. Work that was uncommitted when the carve
started is on the branch `archive/pre-carve-2026-12-17`.

### Local interface for documentation

Open the [dashboard](http://127.0.0.1:8768/), [run monitor](http://127.0.0.1:8768/monitor?run=inner01),
[presentation](http://127.0.0.1:8768/presentation/), [microscopy workspace](http://127.0.0.1:8766/)
or [studio](http://127.0.0.1:8767/?workspace=reconstruction).
On this machine, restart with `.\.nomad\interface-documentation\start.ps1`
from the repository root. The local launcher, scores and screenshots are
Git-ignored. They depend on the adjacent `bms-ui-reference` worktree at
`1081c7f` and its Python environments.

The original web files are unchanged. Directory junctions give the dashboard
access to the recovered records. The documentation server on port 8768 also
serves the missing best-candidate overlays. The nine maps in
`.nomad/interface-documentation/reproduced/` were regenerated from the saved
joint heads. Head hashes, thresholds and whole-field counts for drawn, predicted
and intersecting pixels match the archived publication. The original trial
ledger is still missing. Use these views as historical UI documentation only.

### Partial recovery of the December 17 local runs

The cleanup removed untracked run data after the fitted heads were extracted.
A Windows shadow copy on this machine preserved state through about 03:05
Toronto time on December 17. The restore under `.nomad/` totals 8,694 files
(44.85 GB), including the separate Git fixture below. Each file was checked
by SHA-256 against its source. The existing bmseg scores and ledger were left
in place. The recovered files remain local and Git ignores them.

- `inner01`, `overlap01` and `transfer01` have complete ledgers. All 208
  committed jobs have their referenced objects.
- `trials/` has 22 complete ledgers. The snapshot caught `cofi-lung`,
  `foreground-five-nonlinear-head` and `fusion-encoder-depth-repeat` running,
  and `loss-five-nonlinear-head` blocked. These are historical states. No jobs
  were resumed. The two `contour-nonlinear-head` directories held only locks.
  Checks covered 1,647 committed trial receipts and 3,069 output files.
- Other recovered material includes `cycles/`, `desk/`, `observations/`,
  `literature/`, the dashboard JSON snapshot and both CoFi checkpoints.
  The synthetic `monitored02` fixture came separately from the checksum-verified
  Git archive in `9573f24`. All 33 recovered SQLite databases passed
  `PRAGMA integrity_check`.

No copy of `lung01`, the original microscopy workspace, later trial work,
story screenshots or evidence ZIPs was found. The 55 published results in
[`archive/docs/progress/experiments/`](archive/docs/progress/experiments/)
passed registration and result digest checks. Of those, 31 lack a recovered
trial ledger and two have only a partial ledger. Replay has not been tested.
