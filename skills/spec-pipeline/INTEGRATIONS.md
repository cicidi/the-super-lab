# spec-pipeline — pluggable skill interfaces

**Norm (frozen):** `${CLAUDE_PLUGIN_ROOT}/docs/features/spec-driven-development/features/pipeline/design/pipeline-design.md` (**PIPE-G**). This file is **operational** — update when repo skills change.

## Phase → skill routing

| Phase | Intent | Skill / tool | Required | Notes |
|---|---|---|---|---|
| **Map** | After the human confirms name and split | walter-worker **feature create** | MUST | Peer or sub-feature: see [SKILL.md](SKILL.md#step-2-map-when-splitting-or-unknowns), the split rule |
| **Create** | Background context | **research** (`${CLAUDE_PLUGIN_ROOT}/skills/research/`) | optional | Put summaries in the wayfinder map issue, not raw as PRD (PIPE-C) |
| **Map** | Explore splits / unknowns | **wayfinder** (`${CLAUDE_PLUGIN_ROOT}/import-skills/wayfinder/`) | optional | Interview first; wayfinder **cannot** replace human Map |
| **Map** | Adversarial unknowns | **research** (interview method, until you agree) | optional | When user wants stress-test before Converge |
| **Converge** | Edit committed prose | **spec-write** | MUST if editing | ≤10 lines / 200 chars per edit (parent HLD §4) |
| **Converge** | Paths, Lint, INDEX | **spec-organize** | MUST after move/create | Modes A–D; oracle `SPEC-STANDARD.md` |
| **Any** | Before commit | **spec-review** | ask (PIPE-A-D) | Mechanical MUST + semantic; suggest only |
| **Downstream** | impl-plan / test-plan | **spec-write** + **spec-organize** | MUST | Parallel, both from design 篇 |
| **Any** | Human reader HTML | **SPEC-HTML-STANDARD** + `tools/build_sdd_reader.py` | optional | No spec edits; derived HTML only |
| **Any** | Reader smoke test | `tools/validate_sdd_reader.py` | optional | After build; panel ids + Mermaid CDN |
| **Any** | Mechanical MUST (TST-B) | `python3 "${CLAUDE_PLUGIN_ROOT}/tools/run_spec_checks.py" docs/features/<f>/` | MUST after a document was created, moved or merged (PIPE-G); optional otherwise | Tree: collision, INDEX, `no_commit`; see [SEQUENCE.md](SEQUENCE.md#mechanical-lint-before-review), the lint diagram |
| **Any** | Registry vs checkers (TST-A) | `python3 tools/must_registry_coverage.py` | optional | After editing `must_registry.yaml` or checkers |
| **Downstream** | Gold eval preflight | `python3 tools/eval_preflight.py` | optional | Before TST-C; configure `eval.yaml` locally |
| **Downstream** | Gold run scaffold | `python3 tools/check_gold_run_scaffold.py` | optional | Runbook + `runs/_template`; see **`gold/v1/TST-C-RUNBOOK.md`** |

## Recap payload (PIPE-A-E)

When user asks recap, emit:

1. **phase** — Create | Map | Converge | Downstream  
2. **state location** — the map issue or parent ticket in the tracker (PIPE-H, ARD-CT)  
3. **last actions** — from state + recent git/log if user allows  
4. **open_items** — blocking decisions, missing parent five-doc (if reviewing parent)  
5. **next skill** — one row from table above  

## External patterns (reference only)

Full Spec Kit phase map: [EXTERNAL-SDD-MAP.md](EXTERNAL-SDD-MAP.md).

- **Doc creation order** by change size (PRD → design → plan): see e.g. documentation-criteria workflows — map to **Converge → Downstream**, not new artifact types.  
- **Decision log + ADR split**: executive table + deep appendix — matches our **decision-history** + Evidence Appendix; IDs stay **ARD-*** per frozen document-standard.
- **Spec-first / “spec kit” loops** (e.g. constitution → specify → plan → tasks): treat as **Map/Converge** inspiration only — our committed types stay the six of `${CLAUDE_PLUGIN_ROOT}/skills/spec-organize/SPEC-STANDARD.md`, Committed types (document-standard **DSGN-B**); do not add parallel markdown schemas under `docs/features/`. Which phase and which committed artifacts each Spec Kit step maps to, **tasks** included: see [EXTERNAL-SDD-MAP.md](EXTERNAL-SDD-MAP.md), the table.
- **Human-readable bundle**: one HTML reader per parent (our **SPEC-HTML-STANDARD** + `build_sdd_reader.py`) vs wiki/PDF exports — same rule: derived artifact, `.md` stays canonical.
- **Contract-first APIs** (OpenAPI / protobuf / etc.): authoritative for wire format per **spec-organize** authority table — map to **design** + contract artifacts in Converge, not a sixth committed “spec type.”
