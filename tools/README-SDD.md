# SDD tooling index

Mechanical gate: `./tools/run_sdd_mechanical.sh` (alias for `skills/spec-organize/tests/run_mechanical.sh`; see `skills/spec-organize/tests/README.md`).

**Scope:** Improve skills, tools, tests, and derived HTML only — not committed feature spec under `docs/features/` unless the user explicitly approves (document-standard / DSGN-N frozen).

**This table is a manifest, not only an index.** The judge script (judge_claude) reads the script names written in backticks in this file to decide which tools belong to the corpus it judges. Adding or removing a row changes that corpus, and the judge-freshness test (and with it the SDD mechanical gate in CI) fails until the judge is run again, which asks Claude Haiku through the `claude` CLI (ARD-DG). Scripts in `tools/` that are left out on purpose: the skill checker (check_skills, skill-factory tooling), build_version, check_spec_ticket_fixture, claude_cli (the model call the judge uses), ww_folder (where walter-worker keeps its files), run_judged_cases (TST-F, TST-S, TST-P), compare_review_report (TST-G; `--finish` checks a finished review report) and the five modules of the tracker script (sdd_tracker_docs, sdd_tracker_handoff, sdd_tracker_issues, sdd_tracker_open, sdd_tracker_store). The site builder (build_sdd_site; `--check` names stale pages) and the eval harness are excluded inside the judge script itself.

| Script | Role |
|---|---|
| `run_spec_checks.py` | Lint `docs/features/` of the repository it is run in, or the given path (`--summary`, `--help`; tree checks when path under `docs/features/`). `--ready <feature folder>` says instead what is missing before the test-plan and the impl-plan can be written |
| `spec.py` | Writes the parts of a spec that have a fixed form: `new`, `index`, `id`, `cite`, `log`, `mark`, `decide` (document-standard [DSGN-P](../docs/features/spec-driven-development/features/document-standard/design/document-standard-design.md#dsgn-p--写固定格式的脚本)) |
| `sdd_tracker.py` | The fixed steps on the tracker, GitHub or local files: `claim`, `done`, `add`, `next`, `open`, `handoff`, `resume` ([spec-ticket design](../docs/features/skill-factory/features/spec-ticket/design/spec-ticket-design.md) DSGN-P). Tested with a fake `gh` and `ww` only |
| `run_gold_ref.py` | TST-T external gold; skips when the source checkout is absent |
| `tst_g_real_tree.py` | TST-G finding counts vs `tst_g_baselines.txt` |
| `run_neg_fixtures.py` / `run_pos_fixtures.py` | TST-B fixture gates |
| `run_readability.py` | TST-V readability (IMPL-Q); `--dry-run` uses a fake model |
| `check_l1_delta.py` | TST-X L1 content must not shrink between versions (IMPL-T) |
| `test_gold_annotations.py` | Gold `annotations.yaml` schema (TST-D) |
| `check_neg_fixture_catalog.py` | `neg/*` dirs ↔ runner `CASES` |
| `check_pos_fixture_catalog.py` | `pos/*` ↔ `fixtures/README.md` |
| `check_review_case_catalog.py` | spec-review `cases/*` ↔ `cases/README.md`; `semantic:` blocks well formed |
| `must_registry_coverage.py` | Registry vs checker mapping |
| `tst_a_anchor_check.py` | Registry source line anchors |
| `check_commit_gates.py` | Commit gates for spec docs: `Tracker:` line (ARD-CT) and `Spec-Review:` line (ARD-CQ), and a warning for decisions that rest on a changed one (ARD-DO); called by `tools/git-hooks/commit-msg` |
| `enable_commit_hook.sh` | Run by the user in another repository: switches the `commit-msg` hook on there (ARD-DU) |
| `tst_a_registry_stats.py` | Registry vs scan candidate counts |
| `tst_a_scan_must_registry.py` | Draft registry from `SPEC-STANDARD.md` and the designs (destructive with `--write`) |
| `tag_must_registry_checks.py` | Heuristic `method`/`check` tags |
| `build_sdd_reader.py` | Regenerate `docs/book/html/<parent>/<parent>-reader.html` (`--check-sources`) |
| `build_spec_skills.py` | Stamp SDD `SKILL.md` from parent PRD `version` and copy `SPEC-STANDARD.md` into spec-organize (`--check` for CI) |
| `verify_sdd_skills_map.py` | `SDD-DELIVERABLES.md` links exist |
| `validate_sdd_reader.py` | Reader smoke test |
| `check_site_reachable.py` | Every site page reachable from `docs/book/html/index.html` (ARD-BG) |
| `eval_preflight.py` | Gold v1 asset check before TST-C |
| `check_gold_run_scaffold.py` | Gold runs template + TST-C runbook present |
| `check_eval_config.py` | `eval.yaml` keys for TST-J matrix |
| `check_eval_reports.py` | TST-K HTML template markers |
| `eval_report_template.html` | Copy base for `reports/<run_id>.html` |
| `eval_next_steps.py` | Preflight + printed TST-C+ checklist (no API) |
| `verify_sdd_tools_manifest.py` | README-SDD tool files exist |
| `skills/spec-review/tests/run_case_checks.py` | TST-H mechanical cases |
| `skills/spec-review/tests/run_semantic_cases.py` | TST-H and TST-I semantic cases: runs spec-review 3 times a case and judges each report (how a case and the suite pass: `skills/spec-review/tests/README.md`); `--clean` reviews the clean sample three times (TST-BI); started by a person, never by CI |

CI: `.github/workflows/sdd-mechanical.yml`.
