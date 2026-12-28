# spec-review tests (TST-H, TST-I)

Cases: `cases/<slug>/input/` + `expected.yaml`. Shares gold annotations from `../spec-organize/tests/gold/`.

Mechanical half: `python3 skills/spec-review/tests/run_case_checks.py` (TST-H input trees vs `expected.yaml` `mechanical:` block). Semantic half: `python3 skills/spec-review/tests/run_semantic_cases.py` runs spec-review on the semantic cases and judges the report; it asks a model, so a person starts it. A model's answers vary, so each case runs 3 times from scratch (`--runs`) and passes when 2 runs find the planted problem; a run that ends in an error counts as not found. The suite passes when at least 85 percent of the cases pass, which below 7 cases is all of them. Fewer than 3 runs is a trial, not a result. Case catalog: `cases/README.md`.

The clean sample for false alarms is `../../spec-organize/tests/gold/v1/exemplar/`. Its dates count as of 2026-11-01, so the reviewer is told to take that day as today. `run_semantic_cases.py --clean --keep DIR` reviews it three times and lists the serious findings; you compare each one with the sample and `context.md` (TST-BI).
