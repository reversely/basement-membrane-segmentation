# Real benchmark and independent candidate checks

`native02` completed all 20 fixed fits on the audited real TEM fields. There were
no failed fits, and the maximum head iteration count was 136. The equal-region
mean Dice was L 9.10%, W 16.36%, E 40.41%, W+E 41.04%. Adding W to E helped three
regions and hurt two. This is baseline evidence; it does not complete the
adaptive investigation described in the supplied conversation.

Fitting, training-only calibration and validation took 285.04 summed worker wall
seconds and 281.97 CPU seconds, separately from the frozen feature extraction.
The run stopped at its disk reserve after three committed fits and resumed from
those receipts. Identical stored artifacts were deduplicated, the obsolete timing
cache removed, and the optional PyTorch extraction installation reclaimed after
all feature caches were verified. No image, fitted model or committed result was
discarded. Further extraction reinstalls the locked optional dependency with
`./interplane prepare-encoder`.

Portable reports, per-field results, fitted numeric states, receipts, cache
inventory and explanatory summaries are in `artifacts/reports/native02/`.
Full score maps and detailed compressed site/route tables remain under
`.nomad/native02/`. The explanatory evaluation took 44 seconds and reproduced all
four route inventories: 510, 238, 105 and 213. Constant-map, exact-area, strict/tied
reach, placement and bias-identity tests accompany this evaluator. Review
retrieval and repeat-view evaluation are still outstanding.

The dashboard now shows all four methods by region and their equally weighted
mean, as well as per-image Dice/precision/recall and differences from W. Browser
checks at 360 and 1280 pixels found no layout failures or console errors. Both
screenshots were inspected. The Harbor live-reference comparison remains open;
the earlier inspection covered its source, not a running Harbor viewer.

The research interface now implements scoped `lease_next`, `inspect`, `submit`
and `report_blocker` calls. Leases reserve complete matched comparisons; stale
submissions, foreign/sealed evidence, forbidden paths, no-op source patches and
oversized estimates are rejected. A submission stages code. Trusted acceptance
atomically creates all comparison jobs. These calls are not yet connected to the
scientific scheduler or a live coding-agent backend.

Candidate contract execution is now separate from contract evaluation. Parent
and candidate execute in different processes and return bounded numeric arrays.
The controller checks shape, dtype, finiteness, determinism and meaningful change
without importing candidate code. Candidate-reported success is not trusted;
an acceptance test exits successfully while printing forged success and is
rejected for missing valid artifacts. Cosmetic no-ops and a direct attempt to
read a sealed file are also rejected.

On this Mac, a deny-by-default `sandbox-exec` boundary has been exercised with
the pinned numeric runtime. Explicit probes confirm denied secret reads, writes
and network connections. The numeric worker can read its authorized source and
runtime and write only its output directory. This verifies the candidate-build
boundary; it does not yet establish complete study or coding-agent isolation.

The agent log is user-supplied context and remains unmodified. The intent/gap
record distinguishes the final user corrections from superseded assistant
proposals in that history. The six original handoff documents remain immutable.
