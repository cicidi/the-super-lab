# spec-pipeline — operations (commands)

Norm: `pipeline-design.md` (**PIPE-***). Routing table: [INTEGRATIONS.md](INTEGRATIONS.md#phase--skill-routing). Checklists: [PHASE-CHECKLISTS.md](PHASE-CHECKLISTS.md).

## Phase → commands

| Phase | When | Command / skill | Pass signal |
|---|---|---|---|
| **Create** | New `<f>` | Working name only, no directory | Working name in the map issue |
| **Create** | Context only | Notes in the wayfinder map issue (PIPE-C, ARD-CT) | No silent `docs/features/` tree |
| **Map** | After interview | Optional **wayfinder** / **research** (interview method) | Human OK before paths |
| **Map** | After the human confirms name and split | walter-worker feature create | Directory exists at the agreed place |
| **Converge** | Edit prose | **spec-write** | ≤10 lines / 200 chars per edit |
| **Converge** | Moves / INDEX | **spec-organize** | `run_spec_checks.py` → 0 findings |
| **Any** | Before commit | **spec-review** (offer) | User accept or decline recorded |
| **Downstream** | After the three conditions of [Step 3](SKILL.md#step-3-converge) hold (PIPE-E) | **spec-write** impl + test plans | Both from design 篇 |
| **Any** | Initiative gate | `./tools/run_sdd_mechanical.sh` | pytest + catalogs green |
| **Any** | Real tree (TST-G) | `python3 tools/tst_g_real_tree.py` | baselines match `--summary` counts |
| **Any** | Registry drift | `python3 tools/must_registry_coverage.py` | no unmapped python MUST |
| **Any** | Reader | `build_sdd_reader.py` → `validate_sdd_reader.py` | validate exit 0 |
| **Any** | Gold prep | `eval_preflight.py` + `check_gold_run_scaffold.py` | ok lines |

No pass signal → fix what the check reports and run it again. If you cannot, stop and report; do not start the next phase.

## Recap command bundle

When user asks “where am I on spec?”:

1. Read state: the map issue or parent ticket in the tracker and its latest `## Handoff` comment (PIPE-H, ARD-CT).
2. Emit the sections of [RECAP-TEMPLATE.md](RECAP-TEMPLATE.md).
3. Lint: `python3 "${CLAUDE_PLUGIN_ROOT}/tools/run_spec_checks.py" docs/features/<f>/ --summary`. When this lint is required and when it is optional: see [SKILL.md](SKILL.md#recap-on-request).

## Eval (optional, local models)

See **`${CLAUDE_PLUGIN_ROOT}/skills/spec-organize/tests/gold/v1/TST-C-RUNBOOK.md`**. Pipeline does not invoke models; the interview is the Map step of [SKILL.md](SKILL.md#step-2-map-when-splitting-or-unknowns) (PIPE-D), not a **spec-organize** mode.

## External samples

Adopt patterns only into **`INTEGRATIONS.md`** / skills — not new committed spec types under `docs/features/`.
