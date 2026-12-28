# TST-B fixtures

| Dir | Role |
|---|---|
| `neg/<name>/` | Must trigger checker `{name}` (see `tools/run_neg_fixtures.py`) |
| `pos/<name>/` | Must pass all per-file checkers (`tools/run_pos_fixtures.py`) |

Neg folders are the `CASES` list in `tools/run_neg_fixtures.py`, including the 2026-11-07 checkers (`paired-html-stale`, `bad-audience`, `bad-open-questions`, `bad-open-questions-table`, `bad-decision-log-order`, `dead-anchor`, `unanchored-citation`, `impl-task-no-done`, `impl-blocks-one-way`, `translation-no-banner`, `stale-section-ref`, `bad-tracker-counts`, `stale-question-status`, `stale-question-status-table`, `diagram-step-mismatch`), the uncited stale-slug case (`stale-slug-no-frontmatter`: no `type:`, not linked, so not a DSGN-B supporting file), the figure checkers (`figures/missing`, `figures/badname`, `figures/script`, `figures/orphan`), the Change Log versions (`bad-change-log-version`, ARD-DN), the Chinese word for spec (`bad-wording`, ARD-DN), the dependents of a struck decision (`decision-deps`, ARD-DO; reminders, not failures), and the REF ids (`ref-two-homes`: one id with two homes; `ref-bare-id`: an id that is not the label of a link; `ref-link-into-skill`: a spec that links into a skill's files; ARD-EF), and the checks of whole features: `id-defined-twice`, `id-defined-nowhere` (reminder), `requirement-not-in-design`, `struck-decision-link`, `struck-body-text`, `unknown-owner` (an owner the `子问题归属` table does not know), `wrong-type-folder` and `answer-without-mark` (reminder).

Pos folders: `clean-feature`, `valid-test-plan`, `valid-decision-history`, `figures`, `research-feature` (a research-type feature: proposal, synthesis, judgment-log with an evidence file, monitoring-plan, verification; negative cases are inline in `test_research_checks.py`).
