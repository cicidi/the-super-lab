"""TST-G: a spec-review report and the checker output are compared by (check id, file)."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from compare_review_report import compare  # noqa: E402

LINT = (
    "ids\tdocs/features/demo/prd/demo-prd.md\tnumeric id PRD-1\n"
    "ids\tdocs/features/demo/prd/demo-prd.md\tnumeric id PRD-2\n"
    "nice\tcounts\tdocs/features/demo/design/demo-design.md\tcount differs\n"
    "\n# findings: 2\n# nice: 1\n"
)
KNOWN = {"ids", "sections", "counts"}


def test_the_same_findings_leave_nothing_over():
    report = "| 1 | Numeric id | `ids` docs/features/demo/prd/demo-prd.md | use PRD-A |"
    assert compare(report, LINT, KNOWN) == ([], [])


def test_a_finding_the_report_does_not_cite_is_missed():
    missed, invented = compare("The document looks fine.", LINT, KNOWN)
    assert missed == [("ids", "demo-prd.md")] and invented == []


def test_a_cited_finding_the_checkers_do_not_have_is_invented():
    report = "`ids` demo-prd.md\n| 2 | `sections` | demo-design.md | add the section |"
    assert compare(report, LINT, KNOWN) == ([], [("sections", "demo-design.md")])


def test_a_check_named_without_a_file_or_a_reminder_is_no_finding():
    report = "`ids` demo-prd.md\n`sections`: 0 findings\n`counts` demo-design.md (NICE, skipped)"
    assert compare(report, LINT, KNOWN) == ([], [])


def test_a_finding_printed_with_its_line_is_the_same_finding():
    lint = "wording\tdocs/features/demo/prd/demo-prd.md:12\twrite spec\n"
    assert compare("`wording` docs/features/demo/prd/demo-prd.md:12", lint, {"wording"}) == ([], [])


def test_a_finding_about_a_directory_needs_only_its_check_id():
    lint = "parent_complete\tdocs/features/demo\tmissing directory `test-plan/`\nindex_book\tdocs/INDEX.md\tdead link\n"
    report = "The test-plan is missing (`parent_complete`, plus the `index_book` dead link in docs/INDEX.md)."
    assert compare(report, lint, {"parent_complete", "index_book"}) == ([], [])


GAP = """# Gap Report — demo

## Summary
- 2 findings: 0 critical, 1 important, 1 worth discussing
- 0 skipped (level 1-2)
- Verdict: NEEDS WORK

## Critical (5)
None.

## Important (4)
| # | Finding | Section | Evidence | Fix |
|---|---------|---------|----------|-----|
| 1 | `sections` demo-prd.md, five headings | prd | the checker | add them |

## Worth Discussing (3)
| # | Finding | Section | Evidence | Fix |
|---|---------|---------|----------|-----|
| 2 | `parent_complete` the design is missing | prd | the checker | write it |
"""
REVIEW = """# Review Report — demo

## Summary
- Findings (3+): 2 — 1C, 0I, 1D
- Verdict: BLOCKED

## Accepted Findings
| # | Level | Section | Finding | Fix |
|---|-------|---------|---------|-----|
| 1 | 5 | prd | `sections` demo-prd.md | add them |
| 2 | 3 | prd | `parent_complete` | write the documents |

## Deferred
| # | Issue | Why deferred |
|---|-------|-------------|
| 3 | a name | the user is away |
"""


def finish(repo: Path, report: str) -> tuple[int, str]:
    """The checker finds missing sections in demo-prd.md, missing documents in demo and a fault in another feature."""
    for feature in ("demo", "other"):
        doc = repo / f"docs/features/{feature}/prd/{feature}-prd.md"
        doc.parent.mkdir(parents=True, exist_ok=True)
        doc.write_text(f"---\nfeature: {feature}\ntype: prd\nstate: draft\n---\n\n**PRD-A** x\n\n## Change Log\n\n| Date | Change |\n|---|---|\n| 2026-11-05 | new |\n", encoding="utf-8")
    path = repo / "docs/features/demo/raw/review/2026-12-28-spec-review-demo.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(report, encoding="utf-8")
    run = subprocess.run([sys.executable, str(ROOT / "tools/compare_review_report.py"), "--finish", str(path)], cwd=repo, capture_output=True, text=True)
    return run.returncode, run.stdout + run.stderr


def test_a_right_report_gets_its_line_for_the_commit(tmp_path):
    for report in (GAP, REVIEW):
        code, out = finish(tmp_path, report)
        assert (code, out.splitlines()[-1]) == (0, "Spec-Review: docs/features/demo/raw/review/2026-12-28-spec-review-demo.md"), out
        assert out.startswith("2 table rows") and "several findings counts as one" in out


def test_counts_and_verdict_that_do_not_follow_the_rows_are_named(tmp_path):
    code, out = finish(tmp_path, GAP.replace("2 findings: 0", "12 findings: 0").replace("NEEDS WORK", "PASS after the fixes"))
    assert code == 1 and "Spec-Review:" not in out
    assert "`- 2 findings: 0 critical, 1 important, 1 worth discussing`" in out and "`- Verdict: NEEDS WORK`" in out
    assert "`- Verdict: NEEDS WORK`" in finish(tmp_path, GAP.replace("NEEDS WORK", "PASS / NEEDS WORK"))[1]
    assert "`- Verdict: NEEDS REVISION or BLOCKED`" in finish(tmp_path, REVIEW.replace("BLOCKED", "BLOCKED / APPROVED"))[1]
    out = finish(tmp_path, REVIEW.replace("1C, 0I", "0C, 1I").replace("BLOCKED", "APPROVED"))[1]
    assert "`- Findings (3+): 2 — 1C, 0I, 1D`" in out and "`- Verdict: NEEDS REVISION or BLOCKED`" in out


def test_a_row_without_evidence_or_level_is_named(tmp_path):
    assert "row 2 of `## Worth Discussing (3)` has no evidence" in finish(tmp_path, GAP.replace("missing | prd | the checker", "missing | prd | "))[1]
    assert "cannot be counted: no level in '| 1 |  | prd" in finish(tmp_path, REVIEW.replace("| 1 | 5 |", "| 1 |  |"))[1]


def test_a_row_with_too_few_cells_is_named_and_does_not_break_the_run(tmp_path):
    for report in (GAP.replace(" | the checker | write it |", " |"), REVIEW.replace("| 2 | 3 | prd | `parent_complete` | write the documents |", "| 2 |")):
        code, out = finish(tmp_path, report)
        assert code == 1 and "Traceback" not in out and "| 2 |" in out and "fewer cells" in out


def test_a_finding_whose_path_starts_below_docs_is_kept(tmp_path):
    finish(tmp_path, GAP)
    (tmp_path / "docs/INDEX.md").write_text("# Index\n", encoding="utf-8")
    assert "the finding `index_book` demo-prd.md" in finish(tmp_path, GAP)[1]


def test_a_sub_feature_with_the_same_name_is_another_feature(tmp_path):
    for kind, text in (("prd", "**PRD-A** x\n"), ("design", "nothing\n")):  # PRD-A of big/demo is in no design
        doc = tmp_path / f"docs/features/big/features/demo/{kind}/demo-{kind}.md"
        doc.parent.mkdir(parents=True)
        doc.write_text(text, encoding="utf-8")
    assert "test_trace" not in finish(tmp_path, GAP)[1]


def test_an_acceptance_report_is_told_that_it_has_nothing_to_finish(tmp_path):
    assert "acceptance" in finish(tmp_path, "# Acceptance — demo\n")[1]


def test_findings_in_another_form_are_not_counted_as_none(tmp_path):
    code, out = finish(tmp_path, "# Gap Report — demo\n\n## Findings\n\n| # | Level |\n|---|---|\n| 1 | 4 |\n")
    assert code == 1 and "cannot be counted: no findings section" in out
    assert "in neither form" in finish(tmp_path, "# Notes\n")[1]


def test_a_checker_finding_left_out_is_named_and_one_of_another_feature_is_not(tmp_path):
    out = finish(tmp_path, GAP.replace("`sections`", "the headings of"))[1]
    assert "the finding `sections` demo-prd.md of the checker is not in the report" in out and "other-prd" not in out


def test_a_path_or_id_called_missing_that_is_there_is_named(tmp_path):
    claims = "`docs/features/demo/prd/demo-prd.md` does not exist, `PRD-A` is not defined. `PRD-B` 不存在。 `docs/none.md` is missing. `docs/features` is missing a line."
    out = finish(tmp_path, GAP.replace("## Critical", claims + "\n\n## Critical", 1))[1]
    assert [line.split("`")[1] for line in out.splitlines() if "is there" in line] == ["docs/features/demo/prd/demo-prd.md", "PRD-A"]


def test_removed_content_that_the_report_does_not_name_is_named(tmp_path):
    finish(tmp_path, GAP)
    doc = tmp_path / "docs/features/demo/prd/demo-prd.md"
    doc.write_text(doc.read_text(encoding="utf-8") + "\nIt MUST stop.\n", encoding="utf-8")
    for args in (["init", "-q"], ["add", "docs/features/demo/prd"], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "x"]):
        subprocess.run(["git", *args], cwd=tmp_path, check=True)
    out = finish(tmp_path, GAP)[1]
    assert "the finding `l1_delta` demo-prd.md of the checker is not in the report (MUST sentences 1 -> 0" in out
    named = GAP.replace("## Worth Discussing (3)", "| 3 | `l1_delta` demo-prd.md lost a rule | prd | the checker | put it back |\n\n## Worth Discussing (3)")
    named = named.replace("2 findings: 0 critical, 1 important", "3 findings: 0 critical, 2 important").replace("add them |\n\n|", "add them |\n|")
    code, out = finish(tmp_path, named)
    assert code == 0, out


def test_a_file_outside_raw_review_is_refused(tmp_path):
    run = subprocess.run([sys.executable, str(ROOT / "tools/compare_review_report.py"), "--finish", "x.md"], cwd=tmp_path, capture_output=True, text=True)
    assert run.returncode == 1 and "Give a file under docs/features/<f>/raw/review/" in run.stderr
