"""TST-G: a spec-review report and the checker output are compared by (check id, file)."""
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
