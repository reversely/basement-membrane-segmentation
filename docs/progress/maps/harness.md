# How an observation becomes a controlled experiment

[All areas](README.md) · [Trial operation](../../handoff/OPERATIONS.md) · [Python and HTTP interfaces](../../RESEARCH_API.md) · [Journal](../research-journal.md)

**The unit of work is a complete comparison.** The operator can submit it
once, leave the desk and return to the results. A single fit, image or
exit code cannot settle the question. The current exploratory path uses
trusted local implementations. The original adaptive study has separate
isolation and release requirements.

## Decisions and responsibilities

```mermaid
flowchart TD
    O["Measured failure in a named thread"] --> H{"Already answered on these inputs?"}
    H -->|Yes| X["Reuse the comparison and keep its limits"]
    H -->|No| Q["Define the missing observation"]
    Q --> L["Area worker registers a bounded Valency review"]
    L --> S["Screen each ID and compare contradictory findings"]
    S --> D{"What would distinguish the explanations?"}
    D -->|No distinct prediction| P["Close or record the missing evidence"]
    D -->|Existing evidence| A["Measure saved maps or reconstruct a contrast"]
    D -->|New intervention| M["Specify parent, both controls and costs"]
    A --> B{"What changed?"}
    B -->|Explanation ruled out| O
    B -->|Recurrence supports a test| M
    M --> C["Freeze procedure, study scope and decision rule"]
    C --> W["Run all paired stages in psmux"]
    W --> E["Independent scoring logic on complete predictions"]
    E --> F["Publish losses, gains and unresolved mechanisms"]
    F -->|Unanswered failure| O
    F -->|Supported independent changes| I["Check interaction on matched draws"]
    F -->|No new question| X
```

The review worker chooses public scientific search terms and reads the
records. The controller binds the question to the evidence and stops
duplicates. The numeric stages run without conversational supervision.
An investigator still has to interpret new mechanisms and define new
operators. The trial runner cannot grant itself permission to rewrite the
sealed scientific procedure.

## How a promising combination reaches the common score

```mermaid
flowchart TD
    A["Matched development matrix · every factor subset"] --> B["Verify Dice from native counts"]
    B --> C{"Above strongest single and every one-factor removal?"}
    C -->|No| D["Keep full result and rejection reason"]
    C -->|Yes| E["Admit every qualifying cell"]
    E --> F["Select primary by largest minimum gain"]
    F --> G["Assign the combination investigator a forecast and falsifier"]
    G --> H{"All fixed controls complete and identical where shared?"}
    H -->|Missing| I["Wait for registered single-method studies"]
    I --> H
    H -->|Conflict| J["Record block and preserve receipts"]
    H -->|Verified| K["Reserve union of new subsets across five folds"]
    K --> L["Verify training rows, labels, weights and initialization"]
    L --> M["Fit, calibrate on training fields and seal both grids"]
    M --> N["Score every region, control and original-grid contrast"]
    N --> O{"Above archive, refit, all singles and immediate subsets?"}
    O -->|Yes| P["Rank by overlap Dice"]
    O -->|No| Q["Record tied or losing control"]
    P --> R["Publish full table and assign interpretation"]
    Q --> R
```

The [admission policy](../cycles/model-investigations/transfer.md) precedes
the first matrix release. The [score table](../five-region.md) uses only
complete fixed cases. A new score cannot change which development contrast
was primary. Shared subsets carry the same row and threshold identities
in every comparison that uses them.

## Evidence across the research areas

| Observation | Alternative explanations | Discriminating comparison | Evidence record |
|---|---|---|---|
| Intermediate block 6 beat the final block on the original grid | A shared representation change, missing fine detail or selection of an unusually helpful depth | Hold feature width, input, downstream classifier and training pixels fixed. Compare against blocks 9 and 12 and recheck every coincident view. | [Depth](../threads/encoder-depth.md) and [all regions](../threads/five-encoder-depth.md) |
| A nonlinear classifier gained much more against logistic regression than against identity | Activation or a shared effect of optimizer, parameterization and training schedule | Pair initialized identity and tanh networks, include a fresh logistic fit and cross each with grid spacing. | [Classifier](../threads/nonlinear-head.md) and [all regions](../threads/five-nonlinear-head.md) |
| Difficult unmarked rows gained Dice but lost review targets | Better specificity, simple mask contraction or damage to unlabeled tissue | Keep the same training rows, class mass and active control with permuted weights. | [Examples](../threads/example-selection.md) and [all regions](../threads/five-example-selection.md) |
| Better masks but worse seam routes | New discontinuities, smoothing everywhere, unreliable edges | Check all token phases, then match individual contributors at the same pixel | [Join profiles](../experiments/moving-seam/README.md) and [paired outcomes](../threads/contributors.md) |
| Local brightness helps W but loses to W+E | Redundant native channel, missing information before encoding, tissue mixture | Hold the native branch fixed and compare histogram alignment, affine scaling and unchanged input | [Interaction](../threads/interaction.md) and [training design](../experiments/encoder-alignment/protocol.md) |
| Higher Dice with longer omissions | Positive training rows concentrate on wide paint, location is irrelevant, grid alters continuity | Change only the positive weights and compare their within-field permutation on both grids | [Observed lengths](../literature/morphology/rounds/missed-course/README.md) and [training design](../experiments/course-weighting/protocol.md) |

## What the literature worker receives and returns

```mermaid
flowchart LR
    T["One thread"] --> B["Brief with prior results, unresolved question and limits"]
    B --> R["Worker supplies protocol and exact public queries"]
    R --> V{"Fresh queries within budget?"}
    V -->|No| M["Explain duplicate or missing condition"]
    V -->|Yes| F["Freeze brief, protocol and query digests"]
    F --> C["Codex CLI calls Valency MCP"]
    C --> A["Local response with abstracts"]
    C --> G["Git receipts with titles, dates, IDs and hashes"]
    A --> S["Screen and resolve duplicates"]
    G --> S
    S --> N{"Evidence retained?"}
    N -->|No| Z["Preserve exclusion or background reason"]
    N -->|Yes| E["Record method, finding, limits and primary link"]
    E --> P["Compare with earlier work and propose a control"]
```

**Worked example.** The [edge brief](../literature/context/rounds/edge-reliability/brief.json)
references the completed seam measurement. The [protocol](../literature/context/rounds/edge-reliability/protocol.md)
separates sensitivity to crop location from a general reduction in variation.
Five [registered searches](../literature/context/rounds/edge-reliability/registration.json)
returned 50 hits. Four IDs had already appeared in the context review. A
further preprint matched a journal record. Eight abstracts informed the
[matched test](../experiments/unblended-core-errors/protocol.md).

These briefs describe retrospective research. They are distinct from the
scoped implementation leases used in a sealed search. The local API never
passes a study record to the literature provider as a search argument.

## Dispatch and recovery

```mermaid
flowchart TD
    A["One finite trial command"] --> Q["Attach one psmux desk and create a named job window"]
    Q --> W["Acquire the trial writer lock"]
    W --> R{"Registration matches code, design and parent?"}
    R -->|No| B["Block with a reason"]
    R -->|Yes| L["Open the trial ledger and reconcile stale leases"]
    L --> S{"Next registered stage"}
    S -->|Has work| J["Reserve the matched job set"]
    J --> K{"Existing committed artifact?"}
    K -->|Yes| D["Verify receipt and product hashes"]
    K -->|No| V["Lease an attempt and write its own products"]
    V -->|Failure| I["Record attempt and cost, then stop the command"]
    I -->|Resume within allowance| L
    I -->|Exhausted| B
    V -->|Complete| U["Commit hash, receipt and token atomically"]
    U --> D
    D -->|Invalid| B
    D -->|Complete group of jobs| S
    S -->|Terminal| E["Reconstruct the comparison and write one result"]
```

The [trial ledger](../../../src/nomad_harness/trial_control.py) records job
counts, attempts, identities and costs. A failed command is visible in
Jobs. Resume by submitting the same registered command. The runner never
silently drops a difficult field. Replay validates artifacts and rebuilds
the summary from stored measurements. The separate saved-map diagnostic
also supports reading every original array again.

## What happens inside a training comparison

```mermaid
flowchart TD
    P["Original W+E receipt for each fold"] --> K["Verify training fields, pixels and archived predictions"]
    K --> A{"Intervention"}
    A -->|Input| I["Fit an intensity reference on training images"]
    I --> J["Encode affine and histogram inputs independently"]
    A -->|Location| G["Use original features and matched positive weights"]
    G --> H["Permute the same weights within each training field"]
    J --> F["Fit both arms on identical sampled rows"]
    G --> F
    H --> F
    F --> C["Calibrate each output grid on training drawings"]
    C --> T{"All eight heads verified?"}
    T -->|No| B["Keep the comparison incomplete"]
    T -->|Yes| M["Predict validation images and generate review proposals"]
    M --> O{"Parent and all new maps sealed?"}
    O -->|No| B
    O -->|Yes| E["Evaluate on clean images with the original drawings"]
    E --> D["Dice, precision and recall by field and region"]
    E --> Z["Recovery, routes, placement, faint sites and worklists"]
    D --> V["Keep effect and explanatory prediction separate"]
    Z --> V
```

Every training recipe preserves the native grid, paired coordinates,
classifier family and split membership. The intensity trial produces 14
validation outputs. The course trial produces 16 validation jobs, each
with original and overlapping maps. The unmodified controls are verified
against existing predictions. Reuse does not add an independent sample.

## What qualifies as a combination

The [current matrix](../experiments/joint-t28-0/README.md) contains every subset
of the four compatible positive changes. All four beat both controls together
in three of the four development regions on the original grid. The controller
reserved 44 new fits for the eleven missing combinations. One area investigator
proposed two Valency queries and a second screened twelve source IDs. Three
abstracts informed their forecast. The [binding policy](../experiments/joint-t28-0/authority.json)
keeps suggestions about specimen-level inference outside the acceptance rule.

```mermaid
flowchart LR
    P["Common parent"] -->|Change A| A["A only"]
    P -->|Change B| B["B only"]
    A -->|Add B| AB["A and B"]
    B -->|Add A| AB
    P -->|Matched negative control| C["Control only"]
    C -->|Add B| CB["Control and B"]
    A --> E["Effect of A on parent"]
    P --> E
    AB --> F["Effect of A after B"]
    B --> F
    E --> I["Interaction is the second effect minus the first"]
    F --> I
    CB --> J["Does a matched control explain the gain?"]
    AB --> J
```

A prospective grid interaction uses the course weights for A, overlapping
cores for B and the identical weights permuted across sampled positives
for the control. All six arms share one population and matched training
draws. The earlier [brightness by encoder contrast](../threads/interaction.md)
uses the same logic retrospectively. A negative interaction can coexist
with a useful combination. Always compare the combined method with both
single changes and the common parent. Never combine gains from different
held-out searches arithmetically.

## What remains separate

| Capability | Observed | Still required for the original study |
|---|---|---|
| Literature | Scoped Valency retrieval and independent area reviews | Continued interpretation of actual failures and relevance |
| Research API | Built-in brightness operators and two external objective revisions passed independent checks and completed training | Apply the same contract to prospective private searches |
| Trial execution | Paired stages, verified archives, conditional branch closure and terminal reports | General policy-driven dispatch across all eight families and all five independent searches |
| Isolation | Specific operator jobs ran under separate fit and inference boundaries | Enforce the same boundary throughout the complete adaptive scheduler |
| Accounting | Trials track attempts, job time, CPU use and artifact size | Full closure reservations and hard limits across scientific and coding work |
| Release | Complete exploratory comparisons can be published | Lock or explicitly block all five searches before any adaptive outer score |

See the [research API](../../RESEARCH_API.md), [operating commands](../../handoff/OPERATIONS.md),
[original decision policy](../../NOMAD_Phase_5.md) and [remaining requirements](../../handoff/NEXT.md).
