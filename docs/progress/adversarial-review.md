# Adversarial harness review

Reviewed against Phases 4–6 after commit 54eb6c8. The earlier smoke result demonstrates execution only; it does not establish Phase 6 acceptance.

| Severity | Finding | Disposition |
|---|---|---|
| Critical | Real study isolation and real encoder absent; fixture generator exposes labels within worker | Study remains blocked, including internal supervisor entry. Fixture partitions now reject sealed training groups and generate only authorized fields. OS isolation remains open. |
| Critical | Failed adaptive folds could select from incomplete evidence; failed outer jobs could still mark completion | Every phase now requires committed children; four complete paired folds required for selection. |
| Critical | Report emitted partial outer scores after decisions locked, including fabricated W zero without scoring | Outer results require complete outer phase and terminal successful state. |
| High | Timeout left worker alive and deleted its staging path before retry | Stop process group with bounded TERM/KILL escalation and reap before cleanup. |
| High | Late failure callback could change a committed job back to queued | Failure transition requires active leased state and matching token. |
| High | Replay trusted edited receipts and corrupted artifacts | Verify artifact hashes and receipt digests before recovery/replay/release. Legacy receipts without hashes are explicitly rejected. |
| High | Inference maps could omit targets, include sealed fields, contain NaNs or wrong grid/dtype | Exact field membership and finite native float32 array contract enforced. |
| High | Challengers bypassed second-draw confirmation | Positive adaptive contenders now require complete W/challenger comparisons with field seed +10000 and strictly positive confirmation gain. |
| High | Adaptive work could spend the fixed outer allocation | Fixture reserves the conservative 165-fit maximum before adaptive dispatch; insufficient discretionary capacity locks W with explicit reservation reason. |
| Medium | Repeated lock wrote conflicting decision events | Identical lock is idempotent; different locked decision is rejected. |
| Medium | Requested agent backend silently ignored | Unsupported backend rejected in preflight. |
| Medium | Threshold sweep repeatedly evaluated every threshold and field in Python | Vectorized tied-score cumulative updates; brute-force unequal-region tests added. |

Remaining required work includes all eight scientific trigger families, isolated agent patch adapter, reference geometry and review evaluator, CPU/storage/token accounting for every attempt, fitted-state persistence, code/environment pinning, tmux selection, attempt history, full process lifecycle race testing and study data calibration verification. The fixture sign rule is not Phase 5's scientific policy. Filesystem hashes detect accidental corruption, not a malicious process with write access to both ledger and artifact store.

Verification at this checkpoint: 18 targeted tests pass, including real child-process termination, sealed partition rejection, malformed maps, stale callbacks, corrupt evidence, incomplete comparisons, confirmation reversal and paired budget fallback. A new end-to-end run must use a new study ID because the previous smoke receipts lack integrity digests and confirmation evidence.
