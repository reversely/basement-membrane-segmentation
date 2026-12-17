# Operations and storage

## Local runtime

```sh
cd /Users/slee/Repos/basement-membrane-segmentation
uv sync --locked --python 3.13
PYTHONPATH=src uv run --locked --python 3.13 pytest -q
python3 scripts/check_docs.py
```

Python 3.13 is deliberately selected. Core numerical versions are locked in
`uv.lock`. Torch 2.9.1 is optional and is not installed at wind-down. To perform
encoder extraction or its full interpolation check:

```sh
uv sync --locked --extra encoder --python 3.13
./nomad prepare-encoder
```

The input fetcher is `scripts/fetch_nomad_inputs.py`. Public raw files are fetched
and verified without NOMAD login. Checkpoint URL/digest are in
`config/encoder.json`; upstream source and license are in `third_party/dinov2/`.

## Inspect or restart the monitor

```sh
./nomad status --id native02 --json
PYTHONPATH=src uv run --locked --python 3.13 python -m nomad_harness.dashboard --port 8765
```

Open `http://127.0.0.1:8765/?run=native02`. The monitor is read-only. Its process
is stopped at wind-down. No native fit, extraction, coding-agent turn or research
supervisor should remain active.

Fixture replay was verified for current-format fixtures. Do not use fixture
replay output as proof of native/adaptive replay. `smoke` has old receipts without
the later integrity fields; rejection is expected.

## Run inventory

| Local run | State and meaning |
|---|---|
| `native02` | Complete, 20 real L/W/E/W+E fits; principal quality checkpoint |
| `native01` | Complete, 10 real L/W fits; earlier baseline |
| `monitored04` | Complete, 138 synthetic fits; saved state and interrupted-worker recovery |
| `monitored03` | Complete, 138 synthetic fits |
| `monitored02` | Complete, 147 synthetic fits; portable tracked checkpoint |
| `reviewed01` | Complete historical fixture; confirmation sample issue later corrected |
| `smoke` | Complete legacy fixture; do not treat its receipts as current |
| `recovery` | Explicitly stopped disposable fixture; 3 committed, 77 queued |
| `agentcheck01`–`04` | Blocked coding integration checks; no accepted candidate or scientific fit |

## What is in Git and what must move separately

Git contains code, environment locks, original phases, handover, tests, fixed
benchmark reports, fitted head states and receipts. It also contains a portable
`monitored02` fixture checkpoint with a verified restore script.

These paths are **local, not in Git**:

| Path | Contents / recovery |
|---|---|
| `.nomad/inputs/nomad/` | Audited source data; copy or refetch with verification |
| `.nomad/weights/` | Official encoder weights; copy or fetch from pinned config |
| `.nomad/features/` | Frozen tokens; copy or regenerate with `prepare-encoder` |
| `.nomad/native01/`, `.nomad/native02/` | Complete ledgers, score maps, detailed evidence and logs; copy to preserve the exact local runs |
| `.nomad/monitored04/` | Latest fixture recovery evidence; copy if retaining full local fixture history |
| `.nomad/agentcheck*/` | Private integration logs/workspaces; preserve for diagnosis, excluding `agent-runtime/` and temporary directories |
| `docs/agent_log.md` | User-supplied original conversation; unmodified and untracked. Copy explicitly if moving |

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
