# Basement membrane research map

The common question is how well a predicted lung basal lamina mask follows the supplied drawing. Every segmentation is evaluated by whole-field Dice, precision and recall. Measurements on the same stretches help explain the errors.

**41.04% → 43.59% Dice** (+2.55 pp, +6.20% relative) in the [five-region overlap comparison](../../artifacts/reports/overlap01/report.md). These fields already informed the design. The adaptive procedure has no released score.

[Open the map](http://127.0.0.1:8765/research) · [Chronological journal](research-journal.md) · [Experiment proposals](literature/agenda.md) · [Papers by area](literature/papers.md) · [Research API](../RESEARCH_API.md)

## How the investigation moves

```mermaid
flowchart TD
    observation["Paired observation and error stage"] --> review["Check existing threads and prior evidence"]
    review --> area["Area worker screens Valency records"]
    area --> idea["Prediction, alternative and matched control"]
    idea --> decision{"New information and eligible under the protocol?"}
    decision -->|No| hold["Close or defer with the reason"]
    decision -->|New scientific family| proposal["Investigator proposal for a future protocol"]
    decision -->|Yes| plan["Reserve every arm and fold, then freeze the design"]
    plan --> work["Fit, calibrate and seal clean-field predictions"]
    work --> gate{"All matched results complete?"}
    gate -->|No| fix["Recover a failed job or document a block"]
    fix -->|Within allowance| work
    gate -->|Yes| result["Evaluate, report gains and losses, update thread"]
    result -->|New failure| observation
    result -->|Two supported changes| cross["Require parent, A, B and A+B on matched splits"]
    cross --> decision
    result -->|Search closes| close["Confirm once, lock all five decisions, release together"]
```

This is the intended loop. The current implementation and the outstanding transitions are separated below.

## Image context and tiling

Why does more context improve overlap while some traces leave the marked course?

| Thread | Decision | Evidence |
| --- | --- | --- |
| [Overlapping encoder tiles](threads/overlap.md) | Retain | Keep the mask improvement. Reject the explanation that it came from better seam routing. Interior Dice improved about as much as seam Dice, and seam route preference fell. |
| [Did overlap move the seam?](threads/moving-seam.md) | Mixed | The old jump fell and a new jump appeared halfway between the original joins. Their combined excess declined 12.98%. Every validation field showed partial redistribution. The simple seam-repair explanation failed. |
| [Patch origin and seam errors](threads/grid.md) | Mixed | Only T32 with T28 excluded lost seam preference under both translations. This opened the overlap test. The evidence did not support averaging the half-token shift. |
| [Frozen features and local context](threads/encoder.md) | Retain | The encoder supplied most of the improvement. Adding W to E helped three fixed regions and hurt two. The original development leaders beat W on a second draw. |
| [Wider native support](threads/native.md) | Mixed | W improved Dice and precision while losing marked pixels. It remains the common comparator. The directional refit criterion was not met. |

[Area review](literature/context/README.md) · 9 searches · 69 distinct IDs · 14 retained abstracts · [2 open proposals](literature/agenda.md#context)

## Contrast and physical scale

Which changes recover faint stretches across different brightness and sampling conditions?

| Thread | Decision | Evidence |
| --- | --- | --- |
| [Local brightness on native features](threads/brightness.md) | Mixed | Local scaling improved mean Dice over W in all five searches, with lower recall in every search. Faint-site retention varied by region. Keep the native result separate from its encoder extension. |
| [Brightness with the encoder](threads/joint-brightness.md) | Discard | Local scaling lost to both W+E and the matched global addition. The native result did not transfer to this parent in the one eligible search. |
| [Does the encoder change the brightness effect?](threads/interaction.md) | Mixed | With T40 excluded, the local gain shrank by 0.421 percentage points after adding the encoder. The global control reversed in the opposite direction. The local combination lost to W+E. This is a retrospective contrast in one search, with no causal claim. |
| [Pixel pitch versus information loss](threads/sampling.md) | Inconclusive | A grid-specific loss did not recur across two regions within a search. The probe did not authorize fixed-pitch training. |

[Area review](literature/robustness/README.md) · 13 searches · 82 distinct IDs · 10 retained abstracts · [2 open proposals](literature/agenda.md#robustness)

## Continuity and measurement

When does a better mask preserve the same course and the image evidence a reader would measure?

| Thread | Decision | Evidence |
| --- | --- | --- |
| [Finding faint stretches for review](threads/retrieval.md) | Mixed | Changing order could not recover sites absent from the selected pixels. Chain diversity produced no net ten-slot improvement in any search. Overlap also lost a suppressed target on T46. |
| [Orientation on short chains](threads/tracing.md) | Discard | The larger proposal pool reduced ten-slot hits from 55 to 49. Twenty-slot hits rose from 80 to 83. Keep the original rule at the ten-slot budget. |
| [Smoothing and profile placement](threads/smoothing.md) | Discard | No region met the joint placement criteria. Three comparisons improved recovery or faint reach. Their shared-site error was unavailable and raw ten-slot retrieval was already zero. |
| [Repeat-view stability](threads/repeats.md) | Inconclusive | Reach varied by pair. The original drawings do not independently mark the repeat images or supply true anatomical thickness. |

[Area review](literature/morphology/README.md) · 12 searches · 83 distinct IDs · 16 retained abstracts · [2 open proposals](literature/agenda.md#morphology)

## Experiment design and execution

Can a result lead to a distinct, controlled investigation without manual dispatch between jobs?

| Thread | Decision | Evidence |
| --- | --- | --- |
| [Controlled combinations](threads/interactions.md) | Paused | The proposed matrix is paused for literature review. Earlier single-change gains do not by themselves authorize a new experiment. There are no new training results. |
| [Submitted code to measured results](threads/workers.md) | Verified | Eight isolated fits and twelve fresh predictions reproduced every score and threshold. This verifies built-in execution. The external coding adapter remains unproven. |
| [Benchmark and training draws](threads/reproduction.md) | Verified | The four-method benchmark and its Windows reconstruction are recorded. The adaptive evaluation is still sealed. |

## What runs today

| Step | Owner | Output | Status |
| --- | --- | --- | --- |
| Locate the failure | Evaluator | A specific open question | Measured examples include seam errors, lost faint sites and suppression of review targets. |
| Search the literature | Area research worker | A screened evidence map | Three workers completed the first review. The CLI can collect additional registered queries. Screening requires scientific review. |
| Propose a discriminator | Investigator | A testable proposal | Proposals are documented. A paper or an agent recommendation cannot release a training job. |
| Register the experiment | Controller | A complete funded experiment brief | Partial support exists for specific interventions. The proposed factorial study is paused. |
| Run the whole comparison | Numeric workers | Maps, fitted heads and cost records | The accepted brightness implementation completed all eight matched fits and twelve predictions. General scheduling remains incomplete. |
| Decide and update the thread | Evaluator and controller | Evidence for a decision or a new question | The map reads completed comparisons and screening records. End-to-end automatic selection and adaptive release remain open. |

## Decision rules

### A method improves the mask but its explanation fails

Keep the useful result and close the contradicted prediction separately. For overlap, investigate context and weighting before changing the procedure.

### A result is negative or incomplete

Preserve negative results. Repair an invalid implementation separately. Do not advance an incomplete comparison or count missing evidence as zero.

### Two changes are supported for the same parent

Check that the second failure persists after the first change. Register the parent, each single change and their combination on matched splits. Compare against each single and report the interaction.

### A search closes

Rank complete eligible methods by mean development Dice. Confirm once under the fixed rule. Release adaptive outcomes only after all searches lock or record a block.

## Maintenance

Edit [thread definitions](research-areas.json), the [journal](research-journal.md) and the corresponding evidence files. Run `python scripts/publish_research.py` to refresh this map and the thread pages. The dashboard reads the same sources.
