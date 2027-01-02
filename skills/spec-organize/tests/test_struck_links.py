"""struck_ard_link: body links to struck ARDs are reported outside the decision-history."""

import pytest

from checks.struck_links import check_struck_links, struck_ids

DH = """---
type: decision-history
---
# DH

## Decision Log

| ID | Date | Decision |
|----|------|----------|
| ARD-B | 2026-11-02 | live → see [ARD-A](#ard-a) |
| ~~ARD-A~~ | 2026-11-01 | ~~old~~ → [ARD-B](#ard-b) |

## Change Log

| Date | Change |
|------|--------|
| 2026-11-02 | struck [ARD-A](#ard-a) |
"""

PRD = """# PRD

Body cites [ARD-A](../decision-history/f-decision-history.md#ard-a) and
[ARD-B](../decision-history/f-decision-history.md#ard-b); a local [x](#ard-a).

## Change Log

| Date | Change |
|------|--------|
| 2026-11-02 | dropped [ARD-A](../decision-history/f-decision-history.md#ard-a) |
"""


def _tree(tmp_path):
    (tmp_path / "decision-history").mkdir()
    (tmp_path / "prd").mkdir()
    (tmp_path / "raw").mkdir()
    (tmp_path / "decision-history/f-decision-history.md").write_text(DH, encoding="utf-8")
    (tmp_path / "prd/f-prd.md").write_text(PRD, encoding="utf-8")
    (tmp_path / "raw/notes.md").write_text(PRD, encoding="utf-8")
    return tmp_path


def test_struck_ids_reads_decision_log_only():
    assert struck_ids(DH) == {"ard-a"}


def test_body_link_to_struck_ard_is_reported(tmp_path):
    findings = check_struck_links(_tree(tmp_path))
    assert [(f.check, f.path.rsplit("/", 1)[-1]) for f in findings] == [("struck_ard_link", "f-prd.md:3")]
    assert "ARD-A" in findings[0].message


def test_live_ard_link_is_clean(tmp_path):
    root = _tree(tmp_path)
    (root / "prd/f-prd.md").write_text(
        "[ARD-B](../decision-history/f-decision-history.md#ard-b)\n", encoding="utf-8"
    )
    assert check_struck_links(root) == []


@pytest.mark.parametrize("next_section", ["", "## Current Rules", "# Appendix", "Current Rules\n---", "Appendix\n==="])
def test_only_change_log_table_rows_are_historical(tmp_path, next_section):
    root = _tree(tmp_path)
    source = root / "prd/f-prd.md"
    link = "[old](../decision-history/f-decision-history.md#ard-a)"
    body = [
        "## Change Log",
        "| Date | Change |",
        "|---|---|",
        f"| yesterday | {link} |",
        "### Previous Releases",
        "```markdown",
        "## Example Heading",
        f"| example | {link} |",
        "```",
        f"| last week | {link} |",
        "",
        "---",
        f"| last month | {link} |",
    ]
    expected = []
    if next_section:
        body.extend(["", *next_section.splitlines(), f"| Rule | {link} |"])
        expected.append(("struck_ard_link", f"{source}:{len(body)}"))
    source.write_text("\n".join(body) + "\n", encoding="utf-8")

    assert [(f.check, f.path) for f in check_struck_links(root)] == expected


def test_comment_markers_in_inline_code_do_not_hide_section_boundary(tmp_path):
    root = _tree(tmp_path)
    source = root / "prd/f-prd.md"
    link = "[old](../decision-history/f-decision-history.md#ard-a)"
    source.write_text(
        "## Change Log\n\n"
        "<!--\n## A heading in a real comment\n-->\n"
        f"| Old rule used `<!--` | {link} |\n\n"
        f"| Earlier rule | {link} |\n\n"
        "## Current Rules\n\n"
        f"| Document `-->` here | {link} |\n",
        encoding="utf-8",
    )

    assert [(f.check, f.path) for f in check_struck_links(root)] == [
        ("struck_ard_link", f"{source}:12"),
    ]


def test_struck_decision_history_can_link_to_another_struck_history(tmp_path):
    directory = tmp_path / "decision-history"
    directory.mkdir()
    source = directory / "a.md"
    source.write_text(
        "## Decision Log\n\n"
        "| ~~ARD-A~~ | d | ~~old~~ → [replacement](b.md#ard-b) |\n"
        "| ARD-D | d | [still cites old rule](b.md#ard-b) |\n\n"
        "[local](#ard-a) and [same file](./a.md#ard-a)\n"
        "[another file](b.md#ard-b) and [live decision](b.md#ard-c)\n\n"
        "## Change Log\n\n| removed [old link](b.md#ard-b) |\n",
        encoding="utf-8",
    )
    (directory / "b.md").write_text(
        "## Decision Log\n\n| ~~ARD-B~~ | d | ~~old~~ → [replacement](#ard-c) |\n| ARD-C |\n",
        encoding="utf-8",
    )

    assert [(f.check, f.path, f.message) for f in check_struck_links(tmp_path)] == [
        ("struck_ard_link", f"{source}:4", "links to struck ARD-B in b.md"),
        ("struck_ard_link", f"{source}:7", "links to struck ARD-B in b.md"),
    ]
