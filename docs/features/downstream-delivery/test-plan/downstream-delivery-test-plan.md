---
feature: downstream-delivery
type: test-plan
state: draft
final_date: 2026-11-04
health: active
owner: cicidi
last_verified: 2026-11-04
---

# Downstream Delivery — Test Plan

## Test Cases

`Result` is the last real run and its date; `not run` means nobody has run the case.

| ID | Requirement | Case | How to run | Expected | Result |
|---|---|---|---|---|---|
| **TST-A** | PRD-A, PRD-N1 | Spec documents follow SPEC-STANDARD in path, name and format. The sample is every feature under `docs/features/` of this repository | `for d in docs/features/*/; do python3 tools/run_spec_checks.py "$d"; done` | 0 findings for every feature | pass 2026-12-25 |
| **TST-B** | PRD-F3 | implement ends with one full test run and a code review | By hand: read DSGN-D, steps 7 and 8, in the [skill-chain part](../design/downstream-delivery-design-skill-chain.md) against `import-skills/implement/SKILL.md` | The skill has both steps, in that order | pass 2026-12-25 |
| **TST-C** | PRD-F2 | spec-ticket opens one ticket per open IMPL | By hand: run spec-ticket on `skills/spec-ticket/tests/fixtures/basic` with the local tracker, then `python3 tools/check_spec_ticket_fixture.py <issues dir> skills/spec-ticket/tests/fixtures/basic/expected.txt` | exit code 0 | not run |
| **TST-D** | PRD-A, PRD-F1 | spec-ingest sorts a file into document types | By hand: run spec-ingest on `skills/spec-ingest/tests/fixture-notes.md` and compare its sort table with `expected-routing.md` in the same folder | Every item goes to the expected document type | not run |
| **TST-E** | PRD-B | implement works from one ticket, which stands for one `IMPL-*`, and writes the task's state back to the impl-plan | By hand: run implement on one ticket made by TST-C | Only that task is built; its state line in the impl-plan has the date | not run |

## Test Execution Order

1. TST-A: automated, also in CI.
2. TST-B: read after a change to implement.
3. TST-C, then TST-E on a ticket it made; TST-D: by hand, when the skill changes.

## Expected Pass Threshold

TST-A and TST-B pass. TST-C to TST-E do not block a release while they are `not run`.

## Traceability

| Requirement | Cases |
|---|---|
| PRD-A | TST-A, TST-D |
| PRD-B | TST-E |
| PRD-F1 | TST-D |
| PRD-F2 | TST-C |
| PRD-F3 | TST-B |
| PRD-N1 | TST-A |

## Change Log

| Version | Date | Description |
|---|---|---|
| 0.1 | 2026-11-04 | Initial |
| 0.2 | 2026-11-24 | TST-A, TST-C name spec-write, spec-ticket |
| 0.3 | 2026-12-25 | TST-B follows the new PRD-F3, step 2 names DSGN-E (design QUES-B, QUES-D). Chosen by the agent |
| 0.4 | 2026-12-25 | Requirement, how to run and result for each case; TST-A names its sample; new TST-D, TST-E and Traceability (impl-plan IMPL-G). Chosen by the agent |
