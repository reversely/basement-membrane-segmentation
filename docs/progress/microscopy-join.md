# Virtual section comparisons · 17 December 2026

[Open the released-mask comparison](http://127.0.0.1:8766/?collection=2b46778b35936775efa4d2d1&view=virtual&batch=f92c6294-c852-4e3d-9cee-ee2cf1802e95&trial=0a3abcf7-55e7-4585-b6e1-68722fa1fd5d) · [Open the earlier VLM trial](http://127.0.0.1:8766/?collection=2b46778b35936775efa4d2d1&view=virtual&batch=d85f6da1-0147-4591-a8dd-9a1d8de269dc&trial=042d3afc-645d-4fb4-b845-7268c39803ab) · [Run receipts](microscopy-join.json) · [Synthetic review](microscopy-phantoms.json) · [Browser checks](microscopy-ui.md)

These links use the local lung workspace on port 8766. The collection ID is
`2b46778b35936775efa4d2d1`. A new installation will issue its own trial and
batch IDs. Use the [operating commands](../handoff/OPERATIONS.md#commission-and-audit-a-microscopy-comparison)
and inspect the collection or follow a saved trial link.

**The comparison is sensitive to its source data. There is no demonstrated
gain in interruption review.** All real retrieval methods preserved the
TEM-only review order within each run. No blinded outcomes were available.
The acquired TEM and SBF-SEM data remain spatially unpaired. The masks
estimate visible bands. They do not establish layer identity, true thickness,
a break in basal lamina or continuity of a particular TEM structure.

## Acquired data and computed results

The imported material comprises 13 TEM acquisitions, nine TEM drawings,
seven ordered serial faces 0025–0031 and a drawing on 0031. The code verifies
the native arrays and keeps marks out of inference, retrieval and agent
input. After ranking, drawing contact counts stations with at least one
common pixel in the sampled row. A row with no drawing gives no independent
confirmation. A marked row alone cannot establish the two physical edges.

| Batch and condition | Real targets | Grid trials | First review cases | Mean TEM region Dice |
| --- | ---: | ---: | --- | ---: |
| `d85f6da1-0147-4591-a8dd-9a1d8de269dc` portable W with local contrast, VLM | 13 widths, 10 gaps | 10,350 plus 23 agent cuts | T39, T13 | 9.08% |
| `58fef141-8142-4fce-ac0e-cfa1bd37e592` released W+E, offline validation copy | 13 widths, 11 gaps | 10,800 | T28, T46, T26 | 43.59% |
| `f92c6294-c852-4e3d-9cee-ee2cf1802e95` released W+E, offline, current protocol | 13 widths, 11 gaps | 10,800 | T28, T11, T26 | 43.59% |

The current batch ran unattended in 111.7 s and replay verified 10,800
projections across 18 stored banks. The VLM batch took 539.2 s with cached
segmentation. Cache state and masks differ, so those times cannot isolate
agent cost. The VLM used local Ollama `qwen3-vl:2b` with one constrained
image-conditioned choice for each of 23 targets. It requested eleven
negative and twelve positive half-steps of 2.5°. It never selected the depth
challenge. The worker evaluated each proposed pose. The deterministic policy
wrote the candidate judgment. No follow-up changed the first candidate.
Learned ordering changed one first choice in this run, T18-width from S06 to
S02. The current offline batch had no changes in first choice.

The stronger TEM run used existing held-region W+E maps for the nine marked
fields and released repeat maps for the other four. The loader matches raw
array identity and calibration, verifies the score artifacts and applies
their recorded thresholds. The five-region statistic averages per-field Dice
within each of the five groups before taking their mean. It reuses prior
segmentation work. It is **not an improvement attributable to joining**.
Installations lacking these local artifacts fall back to a W ensemble with
a local contrast heuristic. The stored plan identifies which maps were used.

Serial masks used the portable method in every run. Dice on the sole marked
face 0031 was **9.26%**, precision 5.08% and recall 52.51%. Five patches tracked
seven faces and one tracked five. All six come from one stack. This weak
serial overlap and the unverified z step limit interpretation. In particular,
a TEM shape match cannot validate a serial trace.

### A misleading near-match

The first run's T05-width winner was S04 at +5°, 80 nm assumed slab and
15.610 nm/px. Its median absolute residual was zero across 21 measurable
stations. The middle residual was +31.22 nm. S02 at 0° and zero slab had
15.61 nm median error. The agent's +2.5° follow-up also measured 15.61 nm.
The chosen TEM window contained **zero marked stations**. In the released
run a different T05 interval touched the supplied drawing on 21 of 21 rows.
Its [S05 cut at −5° and zero slab](microscopy-released.png) gave 46.83 nm
median error on 20 stations.
A name like T05-width identifies a sampling role. Use the revision UUID to
distinguish the observed intervals. Across marked fields, the first run had
contact at 85 stations in 16 intervals, the released run at 265 in 17.

In an isolated backup, changing the original +5° angle to −15° increased the
median residual to 124.88 nm. The branch ID was
`76aab957-65e7-4860-9e6f-a8063045c078`. Its parent retained projection digest
`fbe511b2af386652630d8f561e1d8e9d43762350450789cdaa2d2dc9eb29afe3`.
A simulated human rejection stayed with the original evidence. Withholding
S04 made S02 first on T05-width. Expanding S04's contour by 20 nm on face
0028 independently moved S04 to second. That edit also exchanged third and
fourth on T18-width. Both interventions retained the entire review order.
The test edits and decisions are separate from the primary workspace.

### Sampling and interpretation

* Scan up to 800 windows per TEM field, ordered by trace length. Keep the
  first eligible 200 nm width and first bounded interruption at 100 nm stride.
  Use a fixed tangent, 800 nm transverse context and 21 longitudinal stations.
  This is a selected sample. Discovery screened 78 pairs of 13 width profiles.
  None met the exploratory similarity and displacement rule. The rule requires
  median width error within the coarser pitch and at least 35 nm difference
  in central lateral excursion across serial faces.
* Track local connected components after translation alignment. Keep at most
  six patches from separate traces with centres at least 500 nm apart.
  Interpolate signed distance only across supported faces. The 70 nm serial
  increment and 50/80 nm finite slabs are assumptions. A zero slab supplies
  the geometric control. Render −60° through +60° every 5°, integrate at
  steps up to 2 nm, threshold occupancy at 0.5 and retain per-row exclusions.
* Width requires 17 jointly measured rows. Gap comparison requires 17
  supported rows and four joint widths including both flanks. Rank by
  supported gap IoU then width residual, with explicit ties. Count only
  evidence with a projected gap and continuous tracks across adjacent
  measured faces. The current operator checks an eight-connected path inside
  a 35 nm corridor. A missing path gives unknown. Neither method found
  supported discordance among the top three for any acquired gap.
* Review 20% rounded up. The initial runs used summed empty-row extent.
  The current protocol uses Euclidean separation of the two central gap
  flanks measured at intercept centres. This change explains T11 replacing
  T46 in the budget. It preceded retrieval. Shuffling permutes source votes
  within equal eligible counts with seed 107. With zero positive votes this
  control is uninformative.

## Simulation and recovery

The reference 100 nm sheet measured 101, 115 and 201 nm at 0°, 30° and 60°.
The ranker used 192 pairs from 16 procedural parents, three off-grid poses
and mean-width matched negatives. Held-out queries from eight separate
parents gave baseline **24/24** and learned **23/24** top-one retrieval.
Gap and support features had zero variation in the smooth training set and
zero fitted weight. The learned score cannot establish interruption quality.

A separate generator tested six continuous folds and six apertures. It used
35 nm depth, 2.5° queries and −5°, 0°, +5° source cuts. The approximated
surface can lose a rapidly shifting fold between measured faces. At budget
three the target-only, descriptor, learned and shuffled orders all retrieved
P08, P10 and P04, or three of six continuous folds. These are constructed
controls with known parents and a small pose set. Four true apertures also
received a continuous analogue in the baseline top three. An analogue vote
is a reason for review only.

```powershell
uv run --project microscopy --locked python microscopy/virtual_section.py
uv run --project microscopy --locked python -m pytest microscopy/check_science.py microscopy/check_recovery.py microscopy/checks.py -q
uv run --project microscopy --locked python -m microscopy.phantoms
uv run --project microscopy --locked python -m microscopy.check_replay
uv run --project microscopy --locked python -m microscopy.check_browser
```

The 14 numerical, recovery and storage checks passed. A dedicated synthetic
worker died after writing part of an unpublished archive. Resume completed
on a second attempt. A separate real-data check used SQLite backup and hard
links, tested invalid references, duplicate commands, a stale human judgment,
targetless preview, reverse lookup, event catch-up and reopening the branch.
The primary project remained free of test decisions.

The local intervention export in
`.nomad/microscopy-interventions/comparison-with-measurements.zip` passed
ZIP integrity and all 104 product digests. It contains 10,374 cuts including
the test branch, 217,854 station records in `measurements.csv`, and
`manifest.json` with the parent run, proposal, judgment and event receipts.
Products are SHA-256 addressed NumPy NPZ files. Images use y,x and volumes
z,y,x. The local crop pitch is 5 nm. Cut matrices operate on local x,y,z in
nm. Nulls and the row flags preserve unknowns. The archive includes sampled
crops and masks. Keep original acquisitions and SQLite for full native
navigation and separate fork histories. The JSON linked above reports both
interventions and their original IDs.

## Open validation work

Verify the serial step, sheet identity and independent boundary uncertainty.
Measure registration error at held-out membrane landmarks before enabling
cross-scale quantitative transfer. Compare context policies on the same
locations and seek blinded review. Extend the single-action agent to
multi-step inquiry and independent interpretation with matched cost controls.
Concurrent modality scheduling, full controller recovery under sustained
load, remote deployment, calibrated 3D measurements, curated groups and
a portable whole-workspace restore remain unverified. The current worker
processes a collection sequentially. A failed model request has a recorded
unavailable state. Recovery of that state was tested with an injected error.
