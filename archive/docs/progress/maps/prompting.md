# Where can a prompt lose the membrane?

[All research areas](README.md) · [Source review](../literature/prompting/README.md) · [Study contract](../cycles/model-investigations/references.md)

A point can be missing because the coarse network did not recognize the membrane, the eligibility test removed the region, or the point sampler never reached it. A point that survived every step can still lead to the wrong interface. Keep each transition visible.

## What happened in lung tissue?

The [lung transfer](../threads/cofi-lung.md) used three training images
per held-out region and one support draw. Each row below averages fields
within region and then weights the five regions equally. Changes in Dice
compare with the same archived overlap masks (43.59%). These are native
mask comparisons. The original renal study used a different organ and task.

| Stage | Dice | Precision | Recall | Dice change | Relative |
| --- | ---: | ---: | ---: | ---: | ---: |
| Coarse DeepLabV3 | 11.17% | 20.10% | 10.32% | −32.42 pp | −74.37% |
| Minimum area | 11.13% | 20.16% | 10.20% | −32.46 pp | −74.47% |
| Area and extent | 4.73% | Undefined | 2.85% | −38.86 pp | −89.15% |
| Unpruned SAM | 15.10% | 10.06% | 42.71% | −28.49 pp | −65.35% |
| Source SAM | 7.29% | 4.99% | 16.40% | −36.30 pp | −83.28% |
| Protected SAM | 7.09% | 5.40% | 16.27% | −36.50 pp | −83.74% |

Every row lost in all five regions. Extent filtering left some masks
empty, so their precision and the aggregate precision are undefined.
Three fields lost all positive prompts. [Protection](../cycles/model-investigations/references/cofi/interpretation.json)
kept rejected foreground out of the negative sampling pool. No source
negative occupied a rejected marked site. The gain in omission length
against source prompts depended on a single group. Against unpruned
decoding the protected proposals added 1,478.6 nm of mean longest omission.

The [follow-up screening](../cycles/model-investigations/references/cofi/followup/review.json)
asks whether aligning shallow, intermediate and deep maps improves
recognition compared with a matched three-branch head using only the
deepest map. That proposal calls for repeated support draws, explicit
negative supervision, paired initialization and both decoding paths.
Unmarked tissue has no separate negative adjudication in this export.

## Where the comparison branches

```mermaid
flowchart TD
    image["Clean held-out lung TEM field"] --> coarse["CoFi · three training drawings teach DeepLabV3"]
    support["Three support images outside the validation group"] --> coarse
    support --> match["GBMSeg · reference matching"]
    image --> match
    match --> exemplar["Candidate locations transferred from an example"]
    coarse --> raw["Resize probabilities to native resolution"]
    raw --> before["Record raw foreground at 0.5"]
    raw --> area["Above 0.5 · keep at least 1,000 pixels"]
    area --> extent["Above 0.8 · width or height at least 275 pixels"]
    area --> removed["Removed probabilities become zero"]
    extent --> removed
    extent --> keep["Retained foreground"]
    keep --> positive["At least 0.9 · positive pool"]
    removed --> negative["At most 1 minus 0.9 · negative pool"]
    raw --> unfiltered["Same sampler on unfiltered probabilities"]
    positive --> fps["Pool then farthest-first selection"]
    negative --> fps
    fps --> spots["Realized points, counts and spread"]
    unfiltered --> control["No-pruning prompts"]
    spots --> sam["Original SAM ViT-H · one mask"]
    control --> sam
    image --> sam
    before --> seal["Seal every held-out prediction"]
    sam --> seal
    seal --> score["Equal-region Dice, precision and recall"]
    seal --> omissions["Measure misses, wrong route and prompt coverage"]
    drawings["Native drawings for a filter-only audit"] --> audit["Component attrition by pitch and stage"]
    audit --> eligibility["Evidence about gates only"]
```

| Branch | Matched observation | Remaining uncertainty |
|---|---|---|
| Reference matching | Compare locations before any mask decoding | Which details of a renal support image transfer to a lung field? |
| Dense learning | Save the raw probability map and binary mask on the same support draw | Can three examples recognize the faint course? |
| Area and extent | Compare both gates to the input, keeping resolution fixed | What survives when the input is an actual prediction? |
| Prompt construction | Inspect the two pools, realized counts and negative labels at marked sites | Does pruning help the decoder despite excluding some course? |
| Decoding | Compare coarse, unpruned prompts and published prompts on the identical image | Do improvements recur across support draws and acquisition groups? |
| Measurement | Compare omission length and placement on common sites | Without a second anatomical boundary or independent adjudication no thickness claim follows. |

The drawing audit is a separate diagnostic. No arrow sends the validation drawing to a prompt, fit or model selection step. The diagram distinguishes candidate comparisons from measured results. Follow the controller journal for actual outcomes.
