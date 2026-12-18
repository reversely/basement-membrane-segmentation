# INTERPLANE documentation

**[Document of record](INTERPLANE.md)** · [Evidence map](progress/maps/interplane.md) · [Literature and controls](progress/maps/interplane-literature.md)

*Automated basement membrane segmentation and cross-modal morphometry through virtual sectioning.*

The document of record sets the question, method, evidence requirements
and interface. Follow the [whole-profile study](progress/microscopy-join.md)
through the [first hidden-interval test](progress/microscopy-interplane.md)
and the [frozen recognition comparison](progress/cycles/serial-recognition/protocol.md).
The latter addresses a failure to establish anatomical identity on the
only marked serial face.

Start with the [research map](progress/research-map.md), [area literature
reviews](progress/literature/README.md) and [research API](RESEARCH_API.md).
The [handover](handoff/README.md) describes live operation and outstanding work.

## Original study design and implementation

The six phases define the acquisition audit, baseline, controls and
research loop. Apply them within the current methodology. [Original digests](SHA256SUMS)
preserve the handoff from commit `03c3452`.

| File | Role |
|---|---|
| [Phase 1](NOMAD_Phase_1.md) | Data, provenance, groups and units |
| [Phase 2](NOMAD_Phase_2.md) | Scientific rationale and earlier checks |
| [Phase 3](NOMAD_Phase_3.md) | Objective and hypotheses |
| [Phase 4](NOMAD_Phase_4.md) | Fixed benchmark and metrics |
| [Phase 5](NOMAD_Phase_5.md) | Search, controls and release rules |
| [Phase 6](NOMAD_Phase_6_Prompt.md) | Harness implementation brief |
| [Input manifest](reference/nomad_inputs.json) | Audited arrays and repeat offsets |
| [Geometry reference](reference/nomad_design_checks.py) | Frozen pure geometry design checks |
| [Harness status](HARNESS_STATUS.md) | Implemented scope and tracked gaps |
| [Original conversation](agent_log.md) | Complete user-supplied intent history, preserved unchanged; includes user corrections and superseded assistant proposals |
| [Current handover](handoff/README.md) | Current state, next work and operating instructions |

Keep the eight original handoff files byte-for-byte intact. Add operator and progress documents beside this index; put implementation under `src/`, configurations under `config/`, and tests under `tests/`. Run `python3 scripts/check_docs.py` before a commit.
