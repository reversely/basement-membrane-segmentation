# Continued monitoring on the current machine

The move is deferred until the user explicitly requests it. `monitored03` ran the alternate fixture configuration (seed 43) to completion: 138 committed fits, five locked searches, no blocked jobs. This complements the seed-42 `monitored02` history. Neither is a real lung-data study.

The dashboard now discovers new runs every 15 seconds and provides per-image Dice changes against the matched W baseline. Adaptive cells use the same-search inner W receipt; confirmation cells use the second-draw W receipt. Browser checks during the active run verified zero W self-differences and no early outer cells.

The frozen geometry module now contains only the reference's pure thinning, chain, route, sampling and tie functions; tests compare it directly with the original source. It is not yet wired into study receipts. Historical pilot and focal-edit code are excluded.

Fitted-state persistence now stores bounded numeric scaler/head arrays, training coordinates and the exact fixture rebuild error. Every worker reloads its saved state and requires identical scores on a held-out fixture image before submission. The controller binds the fitted-state hash to the receipt; recovery and replay verify it. No pickle is used.

New launches also record source-file hashes, package lock/input manifest hashes, Python/package versions and platform. The supervisor and workers reject source/runtime changes during execution. Completed older receipts remain replayable, but old unpinned studies cannot resume computation under the new implementation.

The old NumPy 2.2.6 build emitted spurious Accelerate matrix-multiply warnings on this host. A finite random-matrix probe reproduced the warnings with maximum difference 1.78e-15 from explicit multiplication/summation. NumPy documents the M4 warning fix in [2.3.1 release notes](https://numpy.org/doc/stable/release/2.3.1-notes.html). The runtime is now pinned to that version; all 32 tests pass without warnings. This change occurred after monitored03 completed.

Next run: monitored04, alternate seed 43, with runtime identity, fitted-state persistence and controlled worker interruption. Its completion and integrity evidence will be recorded after the run.
