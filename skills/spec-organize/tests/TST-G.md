# TST-G — real tree lint

**Goal:** Lint on committed `docs/features/` trees matches the harness (`checks/` + exemptions in `run_spec_checks.py`).

## Baselines

`tst_g_baselines.txt` lists `path<TAB>expected_findings`. Update only when spec changes are user-approved and lint expectations shift.

## Command

```bash
python3 tools/tst_g_real_tree.py
```

External repos (eval): point `eval.yaml` → `target.repo`, then run `python3 tools/run_spec_checks.py <external>/docs/features/<feature>/` and add a local baseline row (do not commit secrets or private paths).

## Against a spec-review report

In a throwaway copy of the repo, run spec-review through the `claude` CLI on one feature, then compare its report with the checker:

```bash
python3 tools/run_spec_checks.py docs/features/<f>/ > lint.txt
python3 tools/compare_review_report.py docs/features/<f>/raw/review/<report>.md lint.txt
```

Load the skill with `--plugin-dir` from a second copy that holds a `.claude-plugin/plugin.json`: Claude Code refuses to write into the folder a plugin was loaded from. Plant a few defects first; on a clean tree both sides are empty and prove little.
