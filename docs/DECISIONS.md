# Decision log

User decisions and corrections, in their words where possible. Newest last.

## 2026-12-17

| Topic | Decision | Consequence |
|---|---|---|
| Orientation | "ignore [agent_log.md] and read the actual repo" | The repository is the source of truth, not the old conversation log |
| Subagents | "Do not start research agents without my explicit permission." Reading needs no permission | No subagents without explicit permission |
| Framing | Gaps were one attempt and "didn't work"; this "isn't uncomfortable", and it is not "an excuse to ship a product that has no meaning to any researcher" | Scope is the researcher's TEM ⇄ SBF-SEM loop ([SCOPE §1](SCOPE.md)) |
| Breadth | Agents misbehave with broad scope, but they should autonomously run "the type of loop that a researcher runs themselves" | Bounded case files ([SCOPE §3](SCOPE.md)) |
| Value | Researchers could "just MCP" the two tools. What does *this* harness bring? | Each crossing is a measured experiment ([SCOPE §2](SCOPE.md)) |
| Case files | No "long and undirected streams of thought"; constraints are needed even when the outcome is unknown | Closed vocabularies, K counterparts, budgets, schema verdicts |
| Workflow | "2d->3d->2d as a workflow ... how people think about it" | The loop definition |
| UI | "clean, visible, and understandable application that activates the harness from a UI on a deployable webpage fetching the data"; "undeniably useful" | Three-pane UI plus class board ([SCOPE §8](SCOPE.md)) |
| Spike | "why would you develop entirely outside of the existing harness?" | Build inside the repository's harness |
| Resolution | "you can't use crops this is literally the whole point of microscopy"; analyse "the source files in the source formats" | Full-resolution NeXus only |
| Consultation | "Talk to me continuously about decisions and consult with me on grey or underspecified features" | Ask on grey items |
| Old harness | "Delete aggressively now"; "isn't practical or usable. Please carve out artifacts that don't need to exist" | Old code removed (git history plus branch `archive/pre-carve-2026-12-17`) |
| Live jobs | "Stop them now" | The lung01 study, dashboard, desk and studio were stopped |
| TEM scope | All 46 fields | Extend the manifest and fetch to 46 fields |
| SBF finding | Seeded native tracking | Ridge tracker across registered planes, checked against 0031 |
| 2D model | "use W+E and also add the protocol for the joint model without keeping the history" | Both models in `src/bmseg/heads.py`; saved heads in `models/` |
| Docs | "move it all into archive"; an `archive/` directory in the repository | `archive/docs`, `archive/README.md`, `archive/AGENTS.md` |
| Local data | Delete after extracting the heads | `.nomad` cut from about 155 GB to about 1.2 GB; inputs, weights and SBF planes kept |
| Port target | "eventually we're actually porting this over there, this is the dev sandbox" | Keep compatibility with the `interplane` repository |
| Core shape | New small package | `src/bmseg` |
| Also delete | web/, artifacts/, studies/; old scripts and tests; investigator adapter | Removed; the coding-agent adapter is an open gap |
| Git | No co-author trailers; commits use the user's identity (GitHub noreply address) | Global git config set; Claude attribution disabled |
| Documentation | "document the exact scope of what we have discussed in new documents, not just ... clean up old files" | This log and [SCOPE.md](SCOPE.md) |
| Contract | Build "diagrams for the new harness contract and apis that both researcher and model can use", customised to how we work | [CONTRACT.md](CONTRACT.md); `src/bmseg/harness` |
| Model runtime | "Claude via MCP server now, potentially openai compatible later" | `python -m bmseg mcp`, `.mcp.json`; `tools --openai` |
| Case bounds | K = 3, all 7 planes | `config/harness.json` |
| Vocabulary | "Is there a standard classification? ... I would like a reference or canonical citation to bind to" | No single standard; terms bound to Vaccaro & Brody 1981, Martinez-Hernandez & Amenta 1983 and Vracko 1974 (awaiting confirmation) |
| Control | Same model, rule off | Evaluator contract |
| Actionability | Classification "isn't super actionable"; fuzziness hurt early runs; "there's a gap" is of limited use except qualitatively | Classes derived from measurements, `indeterminate` below the noise floor, numeric rules; calibration against drawn fields required ([CONTRACT §8](CONTRACT.md)) |
| Archive, not delete | "Why did you delete story.js and the like instead of archiving it? ... Can you restore these?" | All 702 removed tracked files restored byte-for-byte under `archive/`. Retiring something means moving it to `archive/`, not deleting it |
| Interfaces | "Why would you reinvent a UI from scratch ... instead of modifying what works?" Restore studio, presentation and dashboard; the UI "needs to be reenvisioned ... CAREFULLY AUDITED so that every single button has its place, and the presentation remains the presentation and MUST! be built upon" | `web/` and `microscopy/` restored (a8df67a); audit in [UI_AUDIT.md](UI_AUDIT.md); no from-scratch UI |
| Gap-era modes | "DELETE IT IF IT ISN'T CORRECT." | Conditional prediction and virtual sectioning judged on evidence in the audit |
| Local run recovery | "undo the deletes of runs done in this repo" | [Partial local restore](../HANDOFF.md#partial-recovery-of-the-december-17-local-runs) from a Windows shadow copy and the historical fixture checkpoint. Existing bmseg runs preserved. |
| Purpose of recovery | "i just want the interface to look like it did and run for the sake of documentation" | Run the original interface locally. Use recovered records and separately verified previews for documentation. |
| Answer to the brief | The brief: a proof of concept for automated segmentation of basement membranes in TEM and SBF-SEM of human lung, quantifying thickness, continuity, interruptions and irregularities, and possibly revealing unrecognised patterns. The user's tentative answer: "Here Is A Harness You Can Use and It Reliably Helps Correct For Errors." "THAT IS IT." | The deliverable is a usable harness that finds and corrects segmentation and measurement errors and proves each correction against a control. Bias-correction tables, viewer design and Dice gains alone are not the goal |
| Who reads images | "claude is not supposed to be the model reading the diagram" | Image models read pixels; the agent works on their measurements |
| Simple output | "the output should be SIMPLE"; no agent-detected error types. Output per image: segmentation plus thickness, continuity and interruptions. The agent proposes changes; the harness scores each against the version without it and keeps or rejects it. "That's it, and it's autonomous, and the focus is on the reliability and robustness of the harness, and we need screen recordings of it working headed and returning results visible to the viewer" | Autonomous runs. "Headed" means literally visible: "you can fucking watch the agent work". The viewer follows each run live (the field being worked on, each trial's result as it lands), and screen recordings capture real runs |
| Agent scope | "Training too": the agent may change how the per-region models are trained (examples, weights, labels propagated through SBF-SEM planes); the harness retrains each fold and keeps or rejects the change | Training interventions are trial kinds alongside post-processing |
| Run spending | "As much as you want GIVEN THAT YOU SHOW ME WHAT IS GOING ON AND THE INTERFACE IS *BEAUTIFUL* AND IMMEDIATELY DEMO READY. do NOT WASTE MY TIME WITH CORRUPT ARCANE RUNS THAT ARE NOT INTERPRETABLE." | Live runs allowed; each one reported, interpretable and demo-ready |
| Acceptable corrections | "when I say that it 'corrects for errors' it should exclusively do so in ways that are documented to be scientifically acceptable" | The harness accepts only correction kinds in a cited registry, each with the conditions under which it is acceptable; anything else is refused |
| Propagated labels | Propagating the 0031 drawing to neighbouring planes "should be a part of a configuration that can be turned on or off" | A configuration switch, off by default; when on, propagated labels are used for training only, shown for review, and recorded in every header |
