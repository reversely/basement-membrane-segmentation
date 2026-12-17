# How does a score change the next experiment?

[Live dashboard](http://127.0.0.1:8765/) · [Research API](../../RESEARCH_API.md) · [Operating guide](../../handoff/OPERATIONS.md#follow-the-adaptive-study) · [Study controller](../../../src/nomad_harness/study_supervisor.py)

## What is being measured?

For each lung region, exclude it entirely from development. Compare the
segmentation against the drawing in each of the other four regions, training
on the remaining three every time. Use the results to decide which explanation
deserves a controlled test. Freeze one method before training on four regions
and predicting the excluded fifth. Repeat for each exclusion. The central
comparison is the mean of five paired regional Dice changes against W. Keep
precision, recall, per-field measurements and repeat views with that result.

The 48.81% fixed five-region result is exploratory. No previous fixed score,
investigator's preference or challenge ranking enters a private search.
A cached image representation is reusable only under the exact image,
encoder, extraction code, grid and content identities. Predictions, weights,
cutoffs and training coordinates must come from the registered procedure.

## Which component has authority?

```mermaid
flowchart TB
    timing["Measure 17 real operations on a marked image and repeat"] --> estimate{"Can protected work finish within the limits?"}
    estimate -->|No| short["Return the shortfall before any adaptive fits"]
    estimate -->|Yes| reserve["Hold 145 protected fits and divide spare resources equally"]
    reserve --> exclude["Start a private search excluding one region"]
    exclude --> benchmark["L, W, E, W+E across four validation regions"]
    benchmark --> verify["Verify state, calibration, predictions, masks, repeats and field counts"]
    verify --> assess["Compare all four arms on every original drawing"]
    assess --> ask{"Which explanations have measured support?"}
    ask --> direction["D · Remove broad support before comparing orientations"]
    ask --> brightness["B · Local versus global brightness and frozen contrast probe"]
    ask --> sampling["S · Digital sampling before a fixed-pitch refit"]
    ask --> grid["G · Half and whole token shifts before changing the grid"]
    ask --> count["N · Channel capacity only after recurring surviving loss"]
    ask --> placement["M · Smooth then decide whether to separate placement"]
    ask --> trace["T · Recover missing proposals on the original score map"]
    ask --> rank["V · Rerank the same proposals or test an eligible interaction"]
    direction & brightness & sampling & grid & count & placement & trace & rank --> policy["Check signed conditions, matched controls, prerequisites and duplication"]
    policy --> pick{"Eligible and affordable?"}
    pick -->|Cold operation| clock["Grant one field to measure cost only"]
    clock --> policy
    pick -->|Complete comparison| jobs["Reserve every arm and split atomically"]
    jobs --> hosts["Lease one isolated fit, calibration or prediction at a time"]
    hosts --> checked{"Every required output verified?"}
    checked -->|No| retry{"Retry allowance remains?"}
    retry -->|Yes| hosts
    retry -->|No| retire["Record missing evidence and the failed comparison"]
    checked -->|Yes| joint["Close the comparison and retain regional scores and counterexamples"]
    retire & joint --> ask
    pick -->|Closed| choose["Rank eligible intact-image procedures by mean regional Dice"]
    choose --> first{"Does W win or tie?"}
    first -->|Yes| lock["Commit a selection or a documented block"]
    first -->|No| paired["Replay saved build and compare W with the challenger at seed offset 10000"]
    paired --> lock
    lock --> all{"Five private decisions?"}
    all -->|No| exclude
    all -->|Yes| outer["Fit benchmarks and selected methods on the original schedule"]
    outer --> release["Verify every terminal result, replay decisions and report matched changes"]
```

The [policy](study-policy.md) ranks the value of a comparison using its
predeclared predictions. A coding task can implement an authorized feature
with a matched control. It cannot see another search or decide its own
efficacy. The [independent assessment](study-assessment.md) checks saved
products. The [selection contract](study-selection.md) excludes diagnostic
perturbations, artificial mismatches and review-only gains. Missing evidence
never earns a zero score. A failed implementation retains its failure reason.

## Evidence from 17 December 2026

| UTC | Observation | Scope |
|---|---|---|
| Before 15:02 | [The second measurement](study-timing.md) verified 17 roles, including T25 and T26. | Resource estimates only |
| 15:17 | Replaying the T24-excluded development data produced six eligible questions. The first grant was the W+E sampling identity on T17. | An existing study, one timing request, no refit |
| 15:20 | Registration and reopen retained exactly 16 T01 benchmark jobs. An early request for outer authority failed. | Current measured build |
| 15:21 | The selection replay reproduced the historical T01 second-draw E advantage of 19.452 Dice points over W. | Historical controls only |
| 15:22:51 | The attached `lung01` controller bound the measured build and the default built-in operators. | New prospective execution |
| 15:23:38 | E finished its first fit with T01 excluded, T24 held out. The ledger issued prediction on the T25 repeat. | No comparison released |
| 15:33 | Visible Edge showed 13 fits and 12 scored jobs, with the T45 prediction active. The first 46 of 71 planned operations had committed. | Current work and the study page agreed. No individual score or artifact was available before assessment. |
| 15:43:09 | The T01 benchmark assessment committed with zero failures. The only successor was a W+E sampling identity timing on T26 in T24. | All four procedures in four folds, followed by the six field observations and one assessment |
| 15:44–15:52 | The controller measured operation costs before funding the comparison. Sampling and smoothing were timed separately. | Timing grants do not count as scientific improvements |
| 15:53:00 | The controller granted the first 18 sampling calls and leased the coarse encoder check on T26. | First adaptive experiment, no ranking claim |
| 15:58:15 | The six sampling arms finished with zero failed steps. The assessment authorized a smoothing comparison. | First complete adaptive decision in the live study |
| 16:02–16:03 | The attached Overview and visible browser both showed T01 smoothing, training draw 5 and directional prediction. Both earlier failed trial registrations had verified successors. | Two active numerical trials, one adaptive study, zero items needing attention |
| 17:01:47 | T01 completed confirmation and the controller recorded its lock. | 12 assessed batches through confirmation, zero failed batches |
| 17:29:15 | T24 benchmark passed and its adaptive search began. | A new excluded region and independent decision history |
| 18:40:01 | T24 completed confirmation and locked. | 13 assessed batches and no failures |
| 19:07:49 | T28 benchmark passed. The search later admitted overlapping cores for confirmation. | The original, paired and overlap versions share the same evaluation regions. |
| 21:40:05 | T28 completed confirmation and locked. T32 opened its benchmark. | 15 T28 batches and no failures. Three of five regional locks. No released score. |

## Why an earlier failed attempt can still be visible

The worker ledger retains each failed attempt. The [web activity feed](http://127.0.0.1:8765/)
and the attached Trials pane check the trial name **and** registration
digest against the published replacement chain. The [classifier layout repair](../threads/loss-five-nonlinear-head-layout.md)
and [grid measurement repair](../threads/foreground-five-nonlinear-head-grids.md)
supersede the original attempts. A failure without that evidence still
requires attention. Agent activity uses separate turn lifecycle records
and live investigator leases. A launch command for a running study
does not count as another study.

Three attached panes retained old code that could not read the updated
site-control result. Their two-second redraws repeatedly opened the
full research history and every trial ledger. Refreshing the managed
views restored the missing records. They now read only relevant inputs,
reuse publication revisions and recheck live process identity. Over a
40-second observation during a browser check, the Journal and Research
panes each used about 0.7% of one CPU core. These are workstation
observations under concurrent load. The experiment budget comes from
isolated process receipts.

The [study monitor](http://127.0.0.1:8765/monitor?run=lung01) counts
fitting, recalibration, prediction, scoring, field measurement and assessment
as different operations. A benchmark job includes a fit and every prediction
for the split followed by independent scoring. This explains why more
models can be trained than scored at the same time. The five region buttons
open their matched results. The main dashboard counts one study even when
its launch command is also present in the workspace.

The launch manifest digest is
`4500b617ad2bbc8d819fc2fd1cf096c86507559ad4dd774c96277d025216edb9`.
The [measurement receipt](../../../artifacts/reports/measurement/d82a3c178c1446b62b80d216b0804e0735a99b154e1e8c6821b061a4de6dd2be.json)
identifies the resource inputs. The ledger retains individual attempts,
including technical failures. The three completed locks account for
40 assessed batches. The T32 and T40 locks, outer evaluation and
joint release remain open.
