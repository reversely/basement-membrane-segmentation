# Adversarial harness review

Reviewed against Phases 4–6 after commit 54eb6c8.

| Severity | Finding | Disposition |
|---|---|---|
| Critical | Isolation of data roles | Training partitions reject sealed groups. OS isolation remains open on Windows. |
| Critical | Failed adaptive folds could select from incomplete evidence; failed outer jobs could still mark completion | Every phase now requires committed children; four complete paired folds required for selection. |
| Critical | Report emitted partial outer scores after decisions locked, including fabricated W zero without scoring | Outer results require complete outer phase and terminal successful state. |
| High | Timeout left worker alive and deleted its staging path before retry | Stop process group with bounded TERM/KILL escalation and reap before cleanup. |
| High | Late failure callback could change a committed job back to queued | Failure transition requires active leased state and matching token. |
| High | Replay trusted edited receipts and corrupted artifacts | Verify artifact hashes and receipt digests before recovery/replay/release. Legacy receipts without hashes are explicitly rejected. |
| High | Inference maps could omit targets, include sealed fields, contain NaNs or wrong grid/dtype | Exact field membership and finite native float32 array contract enforced. |
| High | Challengers bypassed second-draw confirmation | Positive adaptive contenders now require complete W/challenger comparisons with field seed +10000 and strictly positive confirmation gain. |

Recheck closure reservation, resource accounting, caller isolation, recovery
and end-to-end replay before any full study launch. Filesystem hashes detect
accidental corruption. They cannot protect a ledger and artifact store from a
process with write access to both.
