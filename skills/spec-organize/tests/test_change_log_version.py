"""TST-AP: three-part versions in a Change Log with a Version column, and the word "spec" (ARD-DN)."""

from pathlib import Path

import pytest

from checks.change_log import check_change_log
from checks.wording import check_wording

FIX = Path(__file__).resolve().parent / "fixtures"
HEAD = "---\nfeature: demo\ntype: prd\nstate: draft\n---\n\n## Change Log\n\n"


def _versions(*rows: str, header: str = "| Version | Date | Description |") -> list[str]:
    text = HEAD + "\n".join([header, "|---|---|---|", *rows]) + "\n"
    return [f.message for f in check_change_log(Path("demo-prd.md"), text)]


def test_old_two_part_rows_then_three_part_rows_pass():
    assert _versions(
        "| 0.9 | 2026-12-01 | new |",
        "| 0.10 | 2026-12-26 | old form, still allowed on that day |",
        "| 0.10.1 | 2026-12-26 | wording |",
        "| 0.11.0 | 2026-12-27 | added PRD-B |",
        "| 1.0.0 | 2026-12-28 | final |",
    ) == []


def test_a_two_part_row_counts_as_patch_zero():
    assert "is not higher than" in _versions("| 0.5 | 2026-12-01 | a |", "| 0.5.0 | 2026-12-26 | b |")[0]


@pytest.mark.parametrize("version", ["0.6", "6", "v0.6.0", "0.06.0", "0.6.0.1", ""])
def test_a_new_row_of_another_form_is_reported(version):
    found = _versions("| 0.5 | 2026-12-01 | a |", f"| {version} | 2026-12-27 | b |")
    assert len(found) == 1 and "MAJOR.MINOR.PATCH" in found[0]


@pytest.mark.parametrize("version", ["0.5.2", "0.4.9", "0.5.1"])
def test_a_new_row_that_is_not_higher_is_reported(version):
    found = _versions("| 0.5.2 | 2026-12-26 | a |", f"| {version} | 2026-12-27 | b |")
    assert len(found) == 1 and "is not higher than 0.5.2" in found[0]


def test_parts_are_compared_as_numbers():
    assert _versions("| 0.9.0 | 2026-12-26 | a |", "| 0.10.0 | 2026-12-27 | b |") == []


def test_the_columns_are_found_by_name():
    assert _versions("| 2026-12-27 | 0.6 | b |", header="| 日期 | 版本 | 改了什么 |")


def test_a_new_row_in_a_table_without_the_column_is_reported():
    header = "| Date | Note | Change |"
    assert _versions("| 2026-12-26 | 0.6 | b |", header=header) == []
    assert _versions("| 2026-12-27 | 0.6 | b |", header=header) == ["Change Log has a row of 2026-12-27 and no Version column"]


@pytest.mark.parametrize("date", ["TBD", "Dec 1 2026", "2027/01/02"])
def test_a_date_in_another_form_is_not_judged(date):
    assert _versions(f"| 0.6 | {date} | b |") == []


def test_a_pipe_in_the_text_does_not_shift_the_cells():
    header = "| Date | Change | Version |"
    assert _versions("| 2026-12-27 | a \\| b | 0.1.0 |", header=header) == []


def test_a_row_without_a_number_does_not_hide_a_fall():
    assert len(_versions("| 0.1.0 | 2026-12-26 | a |", "| — | 2026-12-26 | b |", "| 0.0.9 | 2026-12-27 | c |")) == 1


def test_rows_from_before_the_rule_may_have_a_dash():
    assert _versions("| — | 2026-12-01 | a |", "| 0.1.0 | 2026-12-26 | b |", "| 0.1.1 | 2026-12-27 | c |") == []


def test_an_example_in_a_code_fence_is_not_the_change_log():
    text = HEAD.replace("## Change Log", "## Overview\n\n```markdown\n## Change Log\n\n"
                        "| Version | Date | Description |\n|---|---|---|\n| 9 | 2027-01-01 | x |\n```\n\n## Change Log")
    assert check_change_log(Path("demo-prd.md"), text + "| Version | Date | Change |\n|---|---|---|\n| 0.1.0 | 2027-01-01 | x |\n") == []


def test_neg_fixture_is_reported():
    path = FIX / "neg/bad-change-log-version/docs/features/demo/prd/demo-prd.md"
    assert [f.message for f in check_change_log(path)] == [
        "Change Log row 0.6 (2026-12-27): the version is not MAJOR.MINOR.PATCH",
        "Change Log row 0.5.3 (2026-12-28): the version is not higher than 0.6",
    ]


def test_the_chinese_word_for_spec_is_reported_with_its_line():
    found = check_wording(FIX / "neg/bad-wording")
    assert [(f.check, Path(f.path).name) for f in found] == [("wording", "demo-prd.md:9")]


def _with(root, rel, text):
    (root / rel).parent.mkdir(parents=True, exist_ok=True)
    (root / rel).write_text(f"{text}\n", encoding="utf-8")
    return root


def test_wording_leaves_raw_notes_and_test_files_alone(tmp_path):
    word = "规" + "格"
    assert check_wording(_with(tmp_path, "docs/features/demo/prd/demo-prd.md", word)) == []  # another repository
    (tmp_path / "docs/features/demo/prd/demo-prd.md").unlink()
    _with(tmp_path, "skills/spec-organize/SPEC-STANDARD.md", "x")
    for rel in ("docs/features/demo/raw/review/a.md", "skills/demo/tests/gold/b.md", "skills/demo/SKILL.md"):
        _with(tmp_path, rel, word)
    assert [Path(f.path).name for f in check_wording(tmp_path)] == ["SKILL.md:1"]


def test_this_repository_says_spec():
    assert check_wording(Path(__file__).resolve().parents[3]) == []
