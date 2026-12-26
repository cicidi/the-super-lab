# spec-review case `expected.yaml` blocks

The `mechanical:` and `tree:` blocks of `cases/*/expected.yaml` drive **`run_case_checks.py`**.

## `mechanical:` (active)

```yaml
mechanical:
  max_findings: 0
  checks:
    - sections
  message_contains: optional substring
```

## `tree:` (active)

```yaml
tree:
  feature_root: input
  min_findings: 1
  checks:
    - parent_complete
```

## `semantic:` (active, TST-H / TST-I)

Run by `run_semantic_cases.py`, which a person starts because it asks a model. `run_case_checks.py` skips the block; `tools/check_review_case_catalog.py` checks its form in CI.

```yaml
semantic:
  finding_id: REV-SEM-A       # unique among the cases
  severity: 3                 # 3 to 5: the lowest level the report may give the finding
  planted: What is wrong in the input, with the clause ids
  rubric: The rule it breaks, in one sentence
  expected_fix: What a correct fix does
```

The reviewer never sees this file. The judge gets `planted`, `rubric`, `expected_fix` and the report.
