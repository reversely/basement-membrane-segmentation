# Basement-membrane segmentation: TEM ⇄ SBF-SEM

Human-lung basal lamina from the NOMAD upload
[`NE1mfyAZTMGXYMzBg_bhCQ`](https://nomad.physik.hu-berlin.de/projects/NE1mfyAZTMGXYMzBg_bhCQ)
(Charité / HU Berlin): 46 TEM fields (9 with drawings) and 7 serial SBF-SEM
planes at 7 nm (one with a drawing).

The goal is a harness in which agents run the researcher's **2D → 3D → 2D**
loop. An agent observes an appearance in TEM, steps through SBF-SEM planes to
explain it in 3D, and applies what it learns back to 2D segmentation. The
harness measures each step independently.

- [Scope](docs/SCOPE.md): the agreed loop, constraints, requirements and open questions
- [Decisions](docs/DECISIONS.md): the user's decisions and corrections
- [Handoff](HANDOFF.md): verified state, remaining work, commands
- [AGENTS.md](AGENTS.md): working rules

## Layout

| Path | Contents |
|---|---|
| `src/bmseg/` | Source readers, frozen encoder, W+E and joint heads, benchmark |
| `models/` | Fitted heads with their manifest (hashes, splits, thresholds, reference scores) |
| `config/` | NOMAD input manifest and encoder pin |
| `third_party/dinov2` | Vendored, hash-checked DINOv2 source |
| `archive/` | The earlier harness, byte-for-byte: documents, Phase 1–6 handoff, code, web UI, reports and studies |

Local state (git-ignored) lives in `.nomad/`: `inputs/nomad/` mirrors the
upload's `raw/` tree, plus `weights/`, `tokens/` and `runs/`.

## Commands

```sh
uv sync --locked
uv run python -m bmseg fetch --sbf        # download + verify source NeXus files
uv run python -m bmseg encode             # frozen tokens for the marked fields
uv run python -m bmseg reproduce joint    # score saved heads against recorded Dice
uv run python -m bmseg refit joint        # retrain from source files
uv run pytest -q
```

The NOMAD upload is marked unpublished. Do not rehost its images without
the data owners' confirmation.
