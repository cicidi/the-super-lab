# TST-J — grill.skills matrix

Configure in `skills/spec-organize/tests/eval.yaml`. Each row is one eval run → one TST-K report.

| Run label | `grill.skills` | Phase emphasis |
|---|---|---|
| baseline | `[]` | Map interview only (default gold v1) |
| lookup | `[research/LOOKUP]` | Look-ups before Converge |
| interview | `[research/INTERVIEW]` | Adversarial unknowns before Converge |
| both | `[research/LOOKUP, research/INTERVIEW]` | Combined (order: interview → lookup → grill) |

A value names what is injected: `name` is the whole `skills/<name>/SKILL.md`, `name/METHOD` is one method file `skills/<name>/<METHOD>.md`. The root file of `research` is only an entry, so its method files are injected. A name that cannot be read stops the run.

wayfinder is a deliverable (parent ARD-CH), so it runs in every configuration; it is not a `grill.skills` option.

**Rules:** Baseline first; compare score 1/2 within same `gold.version`. No pass/fail threshold in harness — report only.

Preflight: `python3 tools/check_eval_config.py` · Procedure: `gold/v1/TST-C-RUNBOOK.md`.
