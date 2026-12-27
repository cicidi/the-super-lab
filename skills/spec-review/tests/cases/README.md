# spec-review cases (TST-H, TST-I)

| Case | Intent |
|---|---|
| `mechanical-clean-pos` | `max_findings: 0` on valid test-plan tree |
| `mechanical-missing-test-cases` | Missing required `## Test Cases` |
| `mechanical-bad-ids` | Forbidden numeric-style ID |
| `mechanical-missing-frontmatter` | No YAML frontmatter block |
| `mechanical-bad-change-log` | Change Log not last `##` section |
| `mechanical-parent-incomplete` | Parent missing five-doc directories (`tree:` block) |
| `mechanical-bad-decision-log` | Decision Log table shape |
| `mechanical-bad-open-questions` | Open-question tracker shape (`QUES-A`, owner, blocking) |
| `mechanical-unanchored-citation` | `file:line` citation without a commit |
| `mechanical-impl-task-no-done` | `IMPL-*` task without a done line |
| `mechanical-bad-size` | Document over its hard line cap |
| `mechanical-bad-frontmatter-key` | Frontmatter key the standard does not allow |
| `semantic-documents-disagree` | PRD and design give different numbers for the same fact |
| `semantic-code-disagrees` | The design says the code already does something it does not do |
| `semantic-old-decision-in-body` | The design still follows a superseded decision |
| `semantic-step-order` | A task removes what the next task has to read |
| `semantic-unreadable-section` | A clause made of arrows and unexplained abbreviations |
| `semantic-repeat-in-old-text` | An old design copies a requirement word for word instead of linking it (SDD ARD-EB) |
| `semantic-decision-reason-gone` | The reason of a decision no longer holds; the fix is a question to the human (SDD ARD-EC) |

Run: `python3 skills/spec-review/tests/run_case_checks.py` (expect **19**: 11 planted-defect cases, `mechanical-clean-pos`, and the 7 semantic cases, whose input must be mechanically clean). CI runs this.

The planted problem of a `semantic-*` case can only be found by reading. `python3 skills/spec-review/tests/run_semantic_cases.py` runs spec-review on them and has a model judge the report. A person starts it; CI only checks that the `semantic:` blocks are well formed (`tools/check_review_case_catalog.py`). Fields: **`../EXPECTED-YAML.md`**.
