"""The semantic spec-review cases (SDD IMPL-Y, TST-H, TST-I): the files are well formed, and the
runner reads the judge's answer right. Canned answers only; no test here calls a model."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "skills/spec-review/tests")]

import check_review_case_catalog as catalog  # noqa: E402
import run_semantic_cases as runner  # noqa: E402

REPORT = "| 1 | 4 | Retention | The PRD says 30 days,\n but the design says 7 days | Use one number |"


def answer(**over) -> dict:
    return {"found": True, "quote": "The PRD says 30 days, but the design says 7 days",
            "severity": 4, "fix_ok": True, "reason": "same clash", **over}


def test_found_with_a_real_quote():
    v = runner.read_verdict(answer(), REPORT, 3)
    assert (v["outcome"], v["fix_ok"]) == ("found", True)


def test_not_found_has_no_fix():
    v = runner.read_verdict(answer(found=False, quote="", severity=0, fix_ok=True), REPORT, 3)
    assert (v["outcome"], v["fix_ok"]) == ("missed", False)


def test_a_problem_below_the_severity_bar_is_missed():
    v = runner.read_verdict(answer(severity=2), REPORT, 3)
    assert (v["outcome"], v["fix_ok"]) == ("missed", False)


@pytest.mark.parametrize("quote", ["The PRD never says how long", "", "7"])
def test_a_quote_that_is_not_in_the_report_is_no_verdict(quote):
    with pytest.raises(ValueError, match="quote"):
        runner.read_verdict(answer(quote=quote), REPORT, 3)


@pytest.mark.parametrize("bad", [{"found": "yes"}, {"severity": "high"}, {"fix_ok": None}])
def test_an_answer_of_the_wrong_shape_is_no_verdict(bad):
    with pytest.raises(ValueError):
        runner.read_verdict(answer(**bad), REPORT, 3)


def test_the_reports_are_read_from_raw_review(tmp_path):
    folder = tmp_path / "docs/features/demo/raw/review"
    folder.mkdir(parents=True)
    (folder / "2026-12-26-spec-review-demo-gaps.md").write_text("# Gap Report", encoding="utf-8")
    (tmp_path / "docs/features/demo/other.md").write_text("not a report", encoding="utf-8")
    assert runner.read_reports(tmp_path) == "# Gap Report"


def test_the_five_semantic_cases_are_well_formed():
    cases = catalog.semantic_cases()
    assert len(cases) == 5
    assert catalog.semantic_problems(cases) == []


def test_a_semantic_block_with_a_gap_is_reported():
    good = {"finding_id": "REV-SEM-A", "severity": 3, "rubric": "r", "planted": "p", "expected_fix": "f"}
    assert catalog.semantic_problems({"x": good}) == []
    assert "expected_fix" in catalog.semantic_problems({"x": {**good, "expected_fix": ""}})[0]
    assert "severity" in catalog.semantic_problems({"x": {**good, "severity": 2}})[0]
    assert "finding_id" in catalog.semantic_problems({"x": {**good, "finding_id": "REV-SEM-1"}})[0]
    assert "REV-SEM-A" in catalog.semantic_problems({"x": good, "y": good})[0]


def test_the_gate_does_not_start_the_runner():
    gate = (ROOT / "skills/spec-organize/tests/run_mechanical.sh").read_text(encoding="utf-8")
    assert "run_semantic_cases" not in gate


ROW = "| 1 | The limit is missing | PRD-A | prd.md:3 | Add it |"
HEAD = "| # | Finding | Section | Evidence | Fix |\n|---|---|---|---|---|\n"


def test_clean_findings_by_severity_section():
    report = (f"# Gap\n\n## Summary\n1 finding\n\n## Critical (5)\n无。\n\n## Important (4)\n{HEAD}{ROW}\n\n"
              f"## Worth Discussing (3)\n{HEAD}\n## Skipped (1-2)\n{HEAD}| 1 | A comma | PRD-B | x | y |\n")
    assert runner.serious_findings(report) == [(4, ROW)]


def test_clean_findings_by_level_heading_and_by_level_column():
    assert runner.serious_findings(f"## Level 3 (Worth Discussing)\n{HEAD}{ROW}\n") == [(3, ROW)]
    table = "| # | Level | Section | Finding | Fix |\n|---|---|---|---|---|\n"
    rows = ["| 1 | 4 | PRD-A | Gap | Add |", "| 2 | **3** | PRD-B | Gap | Add |", "| 3 | 2 | PRD-C | Comma | Add |"]
    report = f"## Accepted Findings\n{table}" + "\n".join(rows) + f"\n\n## Skipped (1-2)\n{table}{rows[0]}\n"
    assert runner.serious_findings(report) == [(4, rows[0]), (3, rows[1])]


@pytest.mark.parametrize("report", [
    "# Gap\n\n## Summary\nLooks fine.\n",
    "## Worth Discussing (3)\n\n### 1. The limit is missing\nThe PRD never says how much may be spent, and nobody is asked.\n",
    "## Accepted Findings\n| # | Finding |\n|---|---|\n| 1 | The limit is missing |\n",
    "## Accepted Findings\n| # | Level |\n|---|---|\n| 1 | Important |\n",
])
def test_a_clean_report_that_cannot_be_read_is_not_a_clean_report(report):
    with pytest.raises(ValueError, match="read the report"):
        runner.serious_findings(report)


@pytest.mark.parametrize("body", ["无。", "None.", "(none)", ""])
def test_a_clean_report_may_say_there_is_nothing(body):
    assert runner.serious_findings(f"## Critical (5)\n{body}\n\n## Important (4)\n{body}\n") == []


def test_the_clean_input_holds_the_sample_and_the_two_files_it_cites(tmp_path):
    runner.make_clean_input(tmp_path / "input")
    files = {p.relative_to(tmp_path / "input").as_posix() for p in (tmp_path / "input").rglob("*") if p.is_file()}
    gold = "skills/spec-organize/tests/gold/v1"
    assert {f for f in files if f.startswith("skills/")} == {f"{gold}/context.md", f"{gold}/requirement.md"}
    specs = files - {f"{gold}/context.md", f"{gold}/requirement.md"}
    assert len(specs) == 5 and all(f.startswith("docs/features/iphone-purchase/") for f in specs)


def test_the_clean_plugin_leaves_out_what_gives_the_answers_away(tmp_path, monkeypatch):
    root = tmp_path / "root"
    sdd = "docs/features/spec-driven-development"
    kept = ["skills/spec-review/SKILL.md", "skills/spec-organize/SPEC-STANDARD.md", "tools/a.py", f"{sdd}/design/d.md"]
    left_out = ["skills/spec-review/tests/cases/x/expected.yaml", "skills/spec-organize/tests/gold/v1/context.md",
                "skills/spec-organize/tests/runs/1/r.md", f"{sdd}/raw/review/r.md",
                f"{sdd}/test-plan/results.md"]  # tells what earlier reviews of the sample found
    for name in kept + left_out:
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text("x", encoding="utf-8")
    monkeypatch.setattr(runner, "ROOT", root)
    plugin = runner.make_plugin(tmp_path)
    assert [f for f in kept + left_out if (plugin / f).exists()] == kept


def fake_review(replies, seen):
    """Stands in for the model: hands out one reply per round and notes what each round could see."""
    def review(source, repo, plugin, model, timeout, note=""):
        seen.append(sorted(p.name for p in repo.parent.iterdir()))
        reply = replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply
    return review


def run_clean(monkeypatch, tmp_path, replies):
    seen = []
    monkeypatch.setattr(runner, "review", fake_review(replies, seen))
    return runner.run_clean(tmp_path / "plugin", 3, "model", 600, tmp_path / "keep"), seen


NOTHING = "## Worth Discussing (3)\n无。\n"


def test_a_clean_run_lists_findings_and_keeps_every_report(monkeypatch, tmp_path, capsys):
    ok, seen = run_clean(monkeypatch, tmp_path, [NOTHING, f"## Important (4)\n{HEAD}{ROW}\n", NOTHING])
    out = capsys.readouterr().out
    assert ok and ROW in out and "1 finding" in out
    assert sorted(p.name for p in (tmp_path / "keep").iterdir()) == ["clean-1.md", "clean-2.md", "clean-3.md"]
    assert seen == [["input"]] * 3  # no round sees another round's folder


def test_a_clean_round_without_a_readable_report_fails_the_run(monkeypatch, tmp_path, capsys):
    ok, _ = run_clean(monkeypatch, tmp_path, [NOTHING, ValueError("spec-review wrote no report"), "# odd\n"])
    out = capsys.readouterr().out
    assert not ok and "wrote no report" in out
    assert (tmp_path / "keep/clean-3.md").read_text(encoding="utf-8") == "# odd\n"


@pytest.mark.parametrize("report", [
    "## Critical (5)\nNo spending limit.\n",
    f"## Important (4)\nThe PRD never says how much may be spent, and nobody is asked.\n\n{HEAD}",
])
def test_a_clean_report_with_a_finding_in_prose_is_not_read_as_empty(report):
    with pytest.raises(ValueError, match="read the report"):
        runner.serious_findings(report)


def test_clean_findings_under_other_headings_and_in_a_second_table():
    assert runner.serious_findings(f"## Critical (5)\nNone.\n\n## Important\n{HEAD}{ROW}\n") == [(4, ROW)]
    assert runner.serious_findings(f"## Severity 4\n{HEAD}{ROW}\n") == [(4, ROW)]
    assert runner.serious_findings(f"## Important (4)\n{HEAD}{ROW}\n\nAnd:\n\n{HEAD}{ROW}\n") == [(4, ROW)] * 2


def test_a_clean_report_with_a_deferred_finding_lists_it():
    accepted = "## Accepted Findings\n| # | Level | Section | Finding | Fix |\n|---|---|---|---|---|\n\n"
    row = "| 1 | The limit is missing | the reviewers disagree |"
    deferred = f"## Deferred\n| # | Issue | Why deferred |\n|---|---|---|\n{row}\n"
    assert runner.serious_findings(accepted + deferred) == [(3, row)]


def test_a_table_row_that_says_there_is_nothing_is_no_finding():
    report = "## Critical (5)\nNone.\n\n## Deferred\n| # | Issue | Why deferred |\n|---|---|---|\n| — | None | — |\n"
    assert runner.serious_findings(report) == []


def test_a_clean_report_may_say_none_at_level_3_or_higher():
    assert runner.serious_findings("## Accepted Findings\nNone at level 3 or higher.\n") == []
    with pytest.raises(ValueError, match="read the report"):
        runner.serious_findings("## Accepted Findings\nNone at level 5, but PRD-A has no limit.\n")
