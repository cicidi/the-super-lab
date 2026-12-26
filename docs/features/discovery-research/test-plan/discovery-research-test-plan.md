---
feature: discovery-research
type: test-plan
state: draft
final_date: 2026-11-04
health: active
owner: cicidi
last_verified: 2026-11-04
---

# Discovery & Research — Test Plan

## Test Cases

`Result` is the last real run and its date; `not run` means nobody has run the case.

| ID | Requirement | Case | How to run | Expected | Result |
|---|---|---|---|---|---|
| **TST-A** | PRD-A, PRD-N1 | Every skill has valid frontmatter, and every path it cites is inside its own package | `python3 tools/check_skills.py` | 0 findings | pass 2026-12-25 |
| **TST-B** | PRD-F3 | The interview method of research is text that can be added to a gold run (`--grill`); the run itself calls a model and is not part of this case | `python3 -m pytest -q tests/test_run_gold_eval_grill.py` | all pass | pass 2026-12-25 |
| **TST-C** | PRD-A | wayfinder, research and domain-modeling list their triggers | `grep -L '^  triggers:' import-skills/wayfinder/SKILL.md skills/research/SKILL.md import-skills/domain-modeling/SKILL.md` | no output | pass 2026-12-25 |
| **TST-D** | PRD-B, PRD-F1 | wayfinder says where the map is kept, when it asks before a commit, and that settled decisions go to spec-write | `python3 -m pytest -q skills/spec-organize/tests/test_tst_aa_wayfinder.py` | all pass | pass 2026-12-25 |
| **TST-E** | PRD-F2 | research answers a question from an outside source | By hand: ask research one question about a library's documented behavior | The answer names the source and its link; what was not found is `UNKNOWN` | not run |
| **TST-F** | PRD-F4 | domain-modeling writes a settled term into `CONTEXT.md` | By hand: in an empty test repository, settle one term with domain-modeling | `CONTEXT.md` has the term and its meaning | not run |

## Test Execution Order

1. TST-A to TST-D: automated; run them after any change to these skills.
2. TST-E and TST-F: by hand, when research or domain-modeling changes what it writes.

Installing the skills into another project (the other half of PRD-N1) is tested by TST-H, TST-I and TST-S of the [skill-factory test plan](../../skill-factory/test-plan/skill-factory-test-plan.md).

## Expected Pass Threshold

TST-A to TST-D pass. TST-E and TST-F do not block a release while they are `not run`.

## Traceability

| Requirement | Cases |
|---|---|
| PRD-A | TST-A, TST-C |
| PRD-B | TST-D |
| PRD-F1 | TST-D |
| PRD-F2 | TST-E |
| PRD-F3 | TST-B |
| PRD-F4 | TST-F |
| PRD-N1 | TST-A; installation: skill-factory TST-H, TST-I, TST-S |

## Change Log

| Version | Date | Description |
|---|---|---|
| 0.1 | 2026-11-04 | Initial |
| 0.2 | 2026-12-25 | Requirement, how to run and result for each case; new TST-D to TST-F and Traceability; TST-B no longer names grill as a skill (impl-plan IMPL-F). Chosen by the agent |
