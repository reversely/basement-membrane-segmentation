# Few-shot segmentation and automatic prompts

[Decision tree](../../maps/prompting.md) · [Controller journal](../../cycles/journal.md) · [Audit protocol](../../cycles/model-investigations/references.md)

The [original review](../../../NOMAD_Phase_2.md) includes two ways of placing points. [GBMSeg](https://papers.miccai.org/miccai-2024/paper/1841_paper.pdf) uses a reference image. [CoFi](https://arxiv.org/html/2508.11469v1) learns a coarse segmentation from three examples. A shared decoder cannot repair every error in those upstream choices. The [conversation](../../../agent_log.md) records an earlier application of the CoFi eligibility rules to T05, T11 and T17. It never established a lung score for the complete network.

## Read the implementation alongside the manuscript

I checked [the released repository](https://github.com/ddrrnn123/CoFi/tree/136d5dc55759c81c490de66b3ace0c97dc0ca27e) at the revision and file digests in the [source manifest](../../../../studies/cofi/reference.json). The following observations come from that code.

| Stage | Executable behavior | Consequence for a comparison |
|---|---|---|
| [Training](https://github.com/ddrrnn123/CoFi/blob/136d5dc55759c81c490de66b3ace0c97dc0ca27e/model.py) | The wrapper loads pretrained DeepLabV3 ResNet-50 and replaces the first convolution and last classifier layer. The training loop freezes batch normalization, uses Adam at 0.0001 for 60 epochs and mixes 70% binary cross entropy with 30% soft Dice. | The script trains on the files supplied to it. The three-example sampling rule must be recorded separately. No trained checkpoint or exact support list is present. |
| [Inference](https://github.com/ddrrnn123/CoFi/blob/136d5dc55759c81c490de66b3ace0c97dc0ca27e/inference.py) | Convert to grayscale, resize to 512 square, normalize, predict, sigmoid, restore probabilities by bilinear resize. | The geometric cutoffs act on the restored field. They correspond to different distances and areas at each native pitch. |
| Components | Above 0.5, keep regions of at least 1,000 pixels. Relabel above 0.8. Keep a region if width **or** height reaches 275 pixels. | The helper default of 300 is overridden by the caller. Its extent docstring says both axes. The executable condition accepts either. |
| Points | Removed pixels become zero. Positive candidates reach 0.9. Negative candidates are at most 1 minus 0.9. Sample up to 200 candidates per class, then choose up to 20 farthest-first with a random first point. | A removed foreground site becomes eligible for a negative prompt. Measure this on sealed predictions. It is a hypothesis about harm. |
| Decoder | The README describes SAM 2. The implementation uses the original Segment Anything registry, ViT-H and one output mask. | The upstream implementation is the primary source for executable behavior. Record model identity with every result. |

The quoted renal Dice of 74.54% has a different organ, support and evaluation population. It cannot be used to calculate percentage improvement on these lung fields. Future evidence must identify the decoder, same-image control, region exclusions and the actual realized prompts.

## Evidence collection

The controller reads the two original reviews, the highest supported individual five-region result with a recurrent spatial loss, and the audit. Its investigator authors two bounded Valency searches, screens each returned ID, identifies adverse evidence and decides whether to propose a five-region controlled comparison. Each recommendation is linked to its own response and auditable trigger. A literature decision is never a numerical result.
