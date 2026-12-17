# What does one protected comparison cost?

[Research map](README.md) · [Admission policy](study-policy.md) · [Measurement code](../../../src/nomad_harness/study_meter.py) · [Timing receipt](../../../artifacts/reports/measurement/4f8a215953cf06299cac7600e09599f100168b8d3eeafbb248633fd2b8d79b39.json) · [Projection checks](../../../tests/test_study_meter.py)

## The observed workload

The first attached run on 17 December 2026 used all four benchmark methods. It excluded T28, trained on the seven marked fields outside T28 and T24, and held out the T24 pair. T26 has the drawing. T25 is a registered repeat view. The meter chooses the largest training partition with one marked target and a repeat, breaking ties by stable region identifiers. It never chooses a field on the basis of model quality.

The 17 measured roles used 427.58 elapsed seconds and 531.13 CPU seconds in total. Provisioning took another 5.06 seconds. The first encoder inference on T25 included extraction of previously uncached tokens. The four masks, repeat comparisons, mechanism diagnostics and review products remain in the local timing ledger. Only timings, content identities and resource counters enter the projection. No timing prediction can enter selection.

| Measured operation | Invocations | Highest wall seconds | Highest CPU seconds | Highest new storage, MB |
|---|---:|---:|---:|---:|
| Fit and training-only calibration | 4 | 59.52 | 61.73 | 117.47 |
| One plane, including cold extraction when needed | 8 | 81.80 | 221.86 | 37.76 |
| Score a marked field and a repeat | 4 | 7.28 | 6.38 | 15.68 |
| Compare four methods and their worklists | 1 | 31.50 | 29.33 | 5.23 |

## From observation to a protected budget

```mermaid
flowchart TD
    A["Read-only input, checkpoint and source checks"] --> B["Measure one complete marked and repeat pair"]
    B --> C{"All 17 results verified?"}
    C -->|No| D["Keep failed attempts and withhold forecast"]
    C -->|Yes| E["Take each role's largest observation per resource"]
    E --> F["Price every split by training size and actual target counts"]
    F --> G["Include worklist assessment and verification of a saved build"]
    G --> H["Reserve the highest cost per phase over all scopes"]
    H --> I{"Do the 145 protected fits fit?"}
    I -->|No| J["List each shortfall before admission"]
    I -->|Yes| K["Divide discretionary capacity equally across searches"]
    K --> L["For each new operation, measure a bounded field before extrapolating"]
    L --> M{"Can the whole matched contrast run?"}
    M -->|Yes| N["Reserve and record actual costs"]
    M -->|No| O["Keep unanswered contrast and reason"]
```

The forecast uses the most expensive measured role in each dimension, includes runtime provisioning per logical fit, charges each repeat as a separate prediction and scales training upward when the training set grows. Each inner fit carries a quarter of the four-method comparison per marked field. The confirmation allocation includes a further inference for saved-build verification. The maximum is taken over the partitions applicable to each phase.

| Protected phase | Fit ceiling | Wall seconds per fit | CPU seconds per fit |
|---|---:|---:|---:|
| Inner benchmarks | 80 | 519.03 | 1,215.92 |
| Paired confirmation | 40 | 577.20 | 1,415.78 |
| Outer benchmarks | 20 | 495.40 | 1,193.92 |
| Additional locked procedures | 5 | 495.40 | 1,193.92 |

This first projection reserved **21.39 elapsed hours, 51.04 CPU hours and 53.06 GB**. All measured operations ran on CPU with built-in code. Each search retained up to 24 new fits, 12 map-only comparisons and 200,000 agent tokens under the checked configuration.

These observed maxima are planning estimates. Contention, cache state, verification, storage growth and new interventions can change actual requirements. A changed runtime needs a matching local measurement. The controller must retain each attempt, including failures, and stop on exhausted resources. A measured budget by itself proves neither the performance of the adaptive policy nor a completed study.
