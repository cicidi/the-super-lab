# TST-B fixtures

| Dir | Role |
|---|---|
| `neg/<name>/` | Must trigger checker `{name}` (see `tools/run_neg_fixtures.py`) |
| `pos/<name>/` | Must pass all per-file checkers (`tools/run_pos_fixtures.py`) |

Neg folders are the `CASES` list in `tools/run_neg_fixtures.py`, including the 2026-11-07 checkers (`paired-html-stale`, `bad-audience`, `bad-open-questions`, `bad-open-questions-table`, `bad-decision-log-order`, `dead-anchor`, `unanchored-citation`, `impl-task-no-done`, `impl-blocks-one-way`, `translation-no-banner`, `stale-section-ref`, `bad-tracker-counts`, `stale-question-status`, `diagram-step-mismatch`), the uncited stale-slug case (`stale-slug-no-frontmatter`: no `type:`, not linked, so not a DSGN-B supporting file), and the figure checkers (`figures/missing`, `figures/badname`, `figures/script`, `figures/orphan`).

Pos folders: `clean-feature`, `valid-test-plan`, `valid-decision-history`, `figures`, `research-feature` (a research-type feature: proposal, synthesis, judgment-log with an evidence file, monitoring-plan, verification; negative cases are inline in `test_research_checks.py`).
