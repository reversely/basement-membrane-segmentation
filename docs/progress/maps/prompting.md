# Where can a prompt lose the membrane?

[All research areas](README.md) · [Source review](../literature/prompting/README.md) · [Study contract](../cycles/model-investigations/references.md)

A point can be missing because the coarse network did not recognize the membrane, the eligibility test removed the region, or the point sampler never reached it. A point that survived every step can still lead to the wrong interface. Keep each transition visible.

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
