# Fixture run evidence · 16 December 2026

Command: `./nomad start --profile fixture --id smoke`

This host had no tmux, so the detached subprocess launcher was exercised. A second `start` reconnected. `pause` drained active work and reached `paused`; `resume` restarted the queue. The supervisor finished with `complete`, reason `fixture queue exhausted`. The run committed 80 initial inner fits, 20 adaptive fixture fits, 20 fixed outer benchmark fits and four selected-method outer refits: 124 unique logical fits in total. All five choices locked before outer fits were enqueued. The stored receipt replay rebuilt the five selected methods and matched the ledger.

The synthetic fixture selected W-no500 in four searches and W in one. One paired B-local trial gave a negative mean Dice change and the W fallback was retained. These are fixture control-loop results, not NOMAD data results.

Local artifacts:

- Ledger: `.nomad/smoke/ledger.sqlite`
- Content-addressed score maps: `.nomad/smoke/objects/`
- Machine-readable result: `.nomad/smoke/results.json`
- Human-readable report: `.nomad/smoke/report.md`
- Supervisor log: `.nomad/smoke/supervisor.log`

Recovery check: a separate `recovery` controller was killed while a worker lease existed. Resume fenced that lease, retried its logical job with attempt 2 and committed it once. An operator stop then drained its active job, recorded `stopped`, and left no live study process. This disposable run was intentionally stopped before report generation.

Checks: `python3 scripts/check_docs.py` passed all original handoff digests; `PYTHONPATH=src uv run --locked --python 3.13 pytest -q` passed 2 tests. Real-export preflight could not verify arrays because the export is absent. A preflight against a nonexistent root listed each missing path and the missing encoder/isolation requirements. The scientific and isolation gaps are tracked in [the harness status](../HARNESS_STATUS.md).
