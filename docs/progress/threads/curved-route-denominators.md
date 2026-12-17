# How many curved paths can be compared without seeing which side wins?

[Research map](../research-map.md) · Encoder and learned features · [Open in the dashboard](http://127.0.0.1:8765/research?area=representation&thread=curved-route-denominators)

**Supported** · Original · 255 of 1,658 pairs (15.38%) reached unequal counts. Overlap · 320 of 1,603 pairs (19.96%) reached unequal counts. All ten region and grid combinations have a nonempty denominator. No ranking was tested.

## What would distinguish the explanations?

Every region on each grid contains at least one valid accepted contest with unequal counts of distinct drawn missed sites. Reconcile zero/zero, equal positive, unequal and invalid counts against every accepted inventory.

Keep the original paths. Separate zero contact, equal positive counts and invalid contests.

## Why this comparison was opened

- Original · 955 sites distinguish paths in 62 of 293 spans. There are 1,658 accepted bends.
- Overlap · 1,214 sites distinguish paths in 77 of 283 spans. There are 1,603 accepted bends.
- Different sites can still give a tie in coverage. Keep the identity of the better path sealed.
- No direction, weight, preference score or mask change enters this check.

[Evidence and literature](../maps/route-preference.md) · [Study protocol](../cycles/route-denominators/protocol.md)

[Trial protocol](../experiments/curved-route-denominators/protocol.md) · [Matched inputs](../experiments/curved-route-denominators/registration.json) · [Measurements](../experiments/curved-route-denominators/results.json)

[Score-triggered screening and next intervention](../cycles/route-denominators/denominators/screening.json)

## Observed outcomes

Fields with unequal contact counts over marked fields. Several bends can share the same two tips.

| Grid | Region | Fields | Tip pairs | Bends | No hits | Tied | Invalid | Unequal |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| original | T01 | 3/3 | 138 | 315 | 221 | 7 | 0 | 87 |
| original | T24 | 1/1 | 132 | 394 | 318 | 2 | 0 | 74 |
| original | T28 | 1/1 | 39 | 87 | 65 | 1 | 0 | 21 |
| original | T32 | 1/2 | 161 | 395 | 380 | 4 | 0 | 11 |
| original | T40 | 2/2 | 163 | 467 | 399 | 6 | 0 | 62 |
| overlap | T01 | 3/3 | 147 | 386 | 249 | 12 | 0 | 125 |
| overlap | T24 | 1/1 | 132 | 291 | 245 | 4 | 0 | 42 |
| overlap | T28 | 1/1 | 40 | 75 | 48 | 6 | 0 | 21 |
| overlap | T32 | 2/2 | 121 | 344 | 297 | 4 | 0 | 43 |
| overlap | T40 | 2/2 | 148 | 507 | 401 | 17 | 0 | 89 |

[Source records](../experiments/curved-route-denominators/results.json)

## Next decision

Defer · Before scoring, construct a blinded dependency audit on each grid. Link contests sharing endpoints, overlapping route footprints or the same local drawing fragment using a frozen spatial rule. Report connected-component sizes, largest weight share and effective component count (sum of weights squared in the numerator divided by the sum of squared weights). Treat this as a concentration diagnostic. A distinct test would evaluate whether directional gains survive equal weighting of components and removal of the dominant component, beyond the earlier counts-only assessment.

[Screened literature and proposals](../literature/representation/README.md) · [Screening decisions](../literature/representation/screening.json)

**Trigger absent** · [Does native orientation improve blinded route preference over both intensity contrast and stratified shuffled orientations on identical supported contests? In a separately approved evaluation, exclude each held region from all training and geometry-producing heads, match pixel budgets, weight endpoint pairs equally and report field-level effects on both grids. Require independent anatomical validation before biological interpretation.](../literature/agenda.md#after-curved-route-denominators)

Obtain separate evaluation approval, verify common support and held-out provenance, establish endpoint and drawing-fragment identities, freeze component and shuffle rules, and verify exchangeable blocks and residual informative components after deletion. Establish specimen-level independence before population inference. Existing clean images and drawings permit the proposed audit, but the released counts cannot establish test feasibility. Independent anatomical validation remains necessary.

## Worklog

### How many curved paths can be compared without seeing which side wins?

2026-12-17 · 21:56 UTC · Evidence review · [Full entry](../cycles/journal.md#curved-route-denominators-screening)

Original · 955 sites distinguish paths in 62 of 293 spans. There are 1,658 accepted bends.

### Assess How many curved paths can be compared without seeing which side wins?

2026-12-17 · 21:56 UTC · Investigator · [Full entry](../cycles/journal.md#curved-route-denominators-assignment)

Admit the controlled counts-only comparison. It asks whether frozen alternatives cover unequal numbers of missed sites, a distinct question from the earlier union census. All 18 provenance packets reproduced. The released totals reconcile to 1,658 original and 1,603 overlap contests, with distinguishing sites in only 62/293 and 77/283 bounded spans. Straight directional correction improved longest omission by 0 nm against intensity everywhere. Both methods recovered the same two additional overlap sites over late averaging, with directional recall 0.00067 percentage points lower. Both original T28 residuals exceeded tolerance and T28 abstained twice. These failures justify checking whether informative curved contests exist. Matched bends provide adequate controls for counting. Retain the 18-packet, zero-fit budget and all authentication requirements.

### Check the denominator before training a path scorer

2026-12-17 · 21:56 UTC · Registration · [Full entry](../cycles/journal.md#curved-route-denominators-registration)

Every region on each grid contains at least one valid accepted contest with unequal counts of distinct drawn missed sites. Reconcile zero/zero, equal positive, unequal and invalid counts against every accepted inventory.

### How many curved paths can be compared without seeing which side wins?

2026-12-17 · 22:23 UTC · Measured result · [Full entry](../cycles/journal.md#curved-route-denominators-result)

Original · 255 of 1,658 pairs (15.38%) reached unequal counts.

### How many curved paths can be compared without seeing which side wins?

2026-12-17 · 22:26 UTC · Interpretation · [Full entry](../cycles/journal.md#curved-route-denominators-interpretation)

The signed counts-only precondition passed in all ten region–grid cells. Across 1,658 original contests, 1,383 had zero contacts on both routes, 20 tied positively and 255 were unequal (0.1538). Across 1,603 overlap contests, the corresponding counts were 1,240, 43 and 320 (0.1996). Neither grid had invalid contests. The descriptive difference in unequal fractions was +0.0458. No comparison was missing.

In released regional order, original versus overlap unequal counts were 87/315 versus 125/386, 74/394 versus 42/291, 21/87 versus 21/75, 11/395 versus 43/344 and 62/467 versus 89/507. Distinct endpoint counts were respectively 138/147, 132/132, 39/40, 161/121 and 163/148. Field coverage was 3/3 versus 3/3, 1/1 versus 1/1, 1/1 versus 1/1, 1/2 versus 2/2 and 2/2 versus 2/2.

### Check the denominator before training a path scorer · defer

2026-12-17 · 22:27 UTC · Literature review · [Full entry](../cycles/journal.md#curved-route-denominators-followup)

The next hypothesis is that local orientation alignment improves agreement with observed drawing preferences across independent spatial groups after accounting for shared endpoints and annotation concentration. Orientation context provides a mechanism (27870613), while search complexity and interpolation geometry provide competing explanations (30629496, 18262216, 19757914). The strongest external counterevidence is the shape-dependent reversal of orientation benefits (28144224). Locally, straight directional correction produced no longest-omission gain over intensity, slightly lower recall and two abstentions in one region. One field supplied zero unequal original contests and only two on overlap. Regional opportunity therefore does not establish independent replication.

### Do informative path pairs survive removal of the largest shared group in each field?

2026-12-17 · 22:59 UTC · Evidence review · [Full entry](../cycles/journal.md#curved-route-dependence-screening)

T01 · 87 original and 125 overlap contests.

### Assess Do informative path pairs survive removal of the largest shared group in each field?

2026-12-17 · 23:01 UTC · Investigator · [Full entry](../cycles/journal.md#curved-route-dependence-assignment)

The controlled protocol asks a distinct, zero-fit question about spatial concentration and residual support. The authenticated census, paired alternatives, omission inventories and original chains supply the inputs for the frozen grouping operation. The released totals reconcile on both grids, including 1,383/1,240 zero-contact ties, 20/43 positive ties, 255/320 unequal contests and zero invalid contests. The paired equal-area alternatives provide the relevant competing controls. Dependence among repeated heights and shared spatial features directly motivates this audit. Directional scoring remains deferred.

### Check dependence among unequal route comparisons

2026-12-17 · 23:01 UTC · Registration · [Full entry](../cycles/journal.md#curved-route-dependence-registration)

After removing one largest connected component from every nonempty field, each of the five regions retains at least one unequal contest on each grid.

### Do informative path pairs survive removal of the largest shared group in each field?

2026-12-17 · 23:03 UTC · Measured result · [Full entry](../cycles/journal.md#curved-route-dependence-result)

Every region retained at least one contest on each grid. A scoring decision is still required.

### Do informative path pairs survive removal of the largest shared group in each field?

2026-12-17 · 23:04 UTC · Interpretation · [Full entry](../cycles/journal.md#curved-route-dependence-interpretation)

The forecast held in all five regions on both grids. Removing the largest connected component per nonempty field retained 152/255 (0.5961) original-grid contests and 176/320 (0.5500) overlap-grid contests. Relative to the unpruned denominators, retention changed by −0.4039 and −0.4500, respectively. Overlap retention was 0.0461 lower. Regional residual counts were 49, 43, 13, 7 and 40 on the original grid and 80, 14, 17, 22 and 43 in corresponding regions on the overlap grid. The signed decision permits further design review only.

### Check dependence among unequal route comparisons · propose

2026-12-17 · 23:05 UTC · Literature review · [Full entry](../cycles/journal.md#curved-route-dependence-followup)

The existing clean images and incomplete drawings support a distinct retrospective discrimination experiment in principle. Previous component removal established regional availability of contests. It left the direction of image preference unresolved. The next hypothesis is that native gradient alignment predicts which equal-area route recovers more marked drawing sites after controlling for geometry and shared drawing fragments.

## Related questions

- [Can equally sized bends reach different marked misses?](curved-route-opportunity.md)
- [Where did the paired curved paths come from?](route-provenance.md)
- [Do informative path pairs survive removal of the largest shared group in each field?](curved-route-dependence.md)
