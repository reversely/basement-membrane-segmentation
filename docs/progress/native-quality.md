# Real-image quality, native01

Ten fixed L/W fits finished on the real, audited lung TEM data. Each of five tissue regions was held out in turn. Whole-field Dice, averaged equally across fields within regions and then equally across regions, was **9.10% for L** and **16.36% for W**, a **7.26 percentage-point improvement**. W improved every regional mean, but both baselines have poor agreement with the drawings.

| Region | L Dice | W Dice |
|---|---:|---:|
| T01 | 4.10% | 4.72% |
| T24 | 12.48% | 29.08% |
| T28 | 12.98% | 17.40% |
| T32 | 3.95% | 7.92% |
| T40 | 12.00% | 22.68% |

The T05-W overlay visibly predicts extensive unpainted image structures and misses most painted course. Its precision is 0.99%, recall 5.92%, Dice 1.70%. These observations explain why completion of the software run does not imply useful segmentation. Other fields improve substantially with wider support, but there is no high-quality segmentation result here yet.

Verification: all 22 input arrays match their hashes and calibrated axes; all nine drawings match painted counts. Reference route totals are 510 / 238 / 105 / 213 for the declared interval variants. Signed repeat translations produce the declared 3 / 3 / 8 / 9 eligible intervals. An independent count-based check of the T01-W threshold reproduced training Dice 0.1916304 and found no better cutoff among 775 alternatives. The saved T26-W model reproduced its committed full-resolution score map exactly. All ten fits converged (maximum 37 iterations), with no failures. Summed worker CPU time was 150.5 seconds; summed worker wall time was 151.3 seconds.

Artifacts are in `artifacts/reports/native01/`: machine-readable field/region results, human-readable report, input/geometry/calibration audits, numeric fitted models and their receipts. Full native score maps remain in `.nomad/native01/objects/`. The dashboard at http://127.0.0.1:8765/?run=native01 displays real images, prediction masks and errors. The operator can retrieve the source export again with `scripts/fetch_nomad_inputs.py`.

Scope: these are the two native Phase 4 baselines. There is no encoder result, adaptive-search result, pathology finding, or independent patient-level validation. The remaining harness requirements remain open. Native benchmark outputs must not be used to silently retune the locked scientific policy.
