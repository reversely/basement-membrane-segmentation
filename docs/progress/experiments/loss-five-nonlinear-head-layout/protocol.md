# Reproduce checkpoint layout after numeric transport

[Original scientific protocol](../loss-five-nonlinear-head/protocol.md) · [Failure and fit receipts](transport.json)

Prediction stopped on T11 before evaluation. First failed comparison by grid · original 1 logits (largest change 5.68434e-14), overlap 0 logits (largest change 0).
All trained parameter values in the zero-weight heads matched. The isolated process transmits only C-contiguous arrays. The original first affine map uses a transposed weight matrix. Different strides can change floating-point reduction order.

Keep all fits and attempts under the original registration. Restore the exact parameter layout from the trained architecture on both arms without changing any parameter bytes in logical order. Verify the control checkpoint hash in every fold. Recompute all calibration maps and predictions for both arms. Require exact parent thresholds and raw map hashes before evaluation on both grids. Apply the original controls, endpoints and decision.

Original work consumed 1514.12 CPU seconds over 1423.32 elapsed job seconds. This registration charges all additional work separately and permits zero fits.
