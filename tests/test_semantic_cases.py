"""The semantic spec-review cases (SDD IMPL-Y, TST-H, TST-I): the files are well formed, and the
runner reads the judge's answer right. Canned answers only; no test here calls a model."""

from __future__ import annotations

import re
import shutil
import subprocess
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


def test_the_semantic_cases_are_well_formed():
    cases = catalog.semantic_cases()
    assert len(cases) == 7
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


@pytest.mark.parametrize("body", ["无。", "None.", "(none)", "", "Nothing deferred.", "| # | Issue |\n|---|---|\n\nNothing is deferred."])
def test_a_clean_report_may_say_there_is_nothing(body):
    assert runner.serious_findings(f"## Critical (5)\n{body}\n\n## Important (4)\n{body}\n") == []


def test_the_clean_input_holds_the_sample_and_the_two_files_it_cites(tmp_path):
    runner.make_clean_input(tmp_path / "input")
    files = {p.relative_to(tmp_path / "input").as_posix() for p in (tmp_path / "input").rglob("*") if p.is_file()}
    gold = "skills/spec-organize/tests/gold/v1"
    assert {f for f in files if f.startswith("skills/")} == {f"{gold}/context.md", f"{gold}/requirement.md"}
    specs = files - {f"{gold}/context.md", f"{gold}/requirement.md"} - {".gitignore", "docs/INDEX.md"}
    assert len(files) - len(specs) == 4  # a repository with specs has the last two; without them a report names their absence
    assert len(specs) == 5 and all(f.startswith("docs/features/iphone-purchase/") for f in specs)


def test_the_clean_plugin_leaves_out_what_gives_the_answers_away(tmp_path, monkeypatch):
    root = tmp_path / "root"
    sdd = "docs/features/spec-driven-development"
    kept = ["skills/spec-review/SKILL.md", "skills/spec-review/tests/run_semantic_cases.py", "skills/spec-organize/SPEC-STANDARD.md", "tools/a.py", f"{sdd}/design/d.md"]
    left_out = ["skills/spec-review/tests/cases/x/expected.yaml", "skills/spec-review/tests/README.md", "skills/spec-organize/tests/gold/v1/context.md",
                "skills/spec-organize/tests/runs/1/r.md", f"{sdd}/raw/review/r.md",
                f"{sdd}/test-plan/results.md"]  # tells what earlier reviews of the sample found
    for name in kept + left_out:
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text("x", encoding="utf-8")
    monkeypatch.setattr(runner, "ROOT", root)
    plugin = runner.make_plugin(tmp_path)
    assert [f for f in kept + left_out if (plugin / f).exists()] == kept


def test_a_reviewer_may_run_each_script_the_skill_names_and_they_work_from_the_plugin(tmp_path):
    """SKILL.md, the permissions of a run and the files of the throwaway plugin fit together."""
    plugin, repo = runner.make_plugin(tmp_path), tmp_path / "repo"
    skill = (ROOT / "skills/spec-review/SKILL.md").read_text(encoding="utf-8").replace("${CLAUDE_PLUGIN_ROOT}", str(plugin))
    named = re.findall(r'`(python3 "[^`]+)`', skill)
    allowed = [rule[len("Bash("):-len("*)")] for rule in runner.allowed_scripts(plugin)]
    assert len(named) == 3 and all(any(command.startswith(rule) for rule in allowed) for command in named), named

    shutil.copytree(runner.CASES / "semantic-documents-disagree/input", repo)
    subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
    values = {"<feature>": "note-trash", "<name>": "trash", "<f>": "note-trash"}

    def run(command):
        for name, value in values.items():
            command = command.replace(name, value)
        return subprocess.run(command, shell=True, cwd=repo, capture_output=True, text=True)

    new, checks, finish = (next(c for c in named if script in c) for script in ("/spec.py", "/run_spec_checks.py", "--finish"))
    made = run(new)
    assert made.returncode == 0, made.stderr
    mode, report = made.stdout.splitlines()[:2]
    assert mode == "Full Adversarial Review" and Path(report).is_file()
    assert "# findings:" in run(checks).stdout
    values["<report>"] = report
    unfilled = run(finish)
    assert unfilled.returncode == 1 and "Traceback" not in unfilled.stderr and "verdict" in unfilled.stdout, unfilled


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


# The repeat rule (SDD ARD-EJ, TST-BP): a case runs 3 times and passes at 2; the suite passes at 85 percent.

def verdicts(*outcomes: str) -> list[dict]:
    return [{"outcome": o, "severity": 4 if o == "found" else 0, "fix_ok": o == "found", "reason": ""} for o in outcomes]


def test_a_case_found_in_two_of_three_runs_passes():
    lines, ok = runner.summary({"a": verdicts("found", "missed", "found")})
    assert ok
    assert lines == ["case a: PASS, found in 2 of 3 run(s), fix right in 2",
                     "suite PASS: 1 of 1 case(s) passed; fix right 1 of 1"]


def test_a_case_found_in_one_of_three_runs_fails():
    lines, ok = runner.summary({"a": verdicts("found", "missed", "missed")})
    assert not ok
    assert lines[0].startswith("case a: FAIL, found in 1 of 3") and lines[-1].startswith("suite FAIL: 0 of 1")


def test_an_error_run_counts_as_not_found():
    assert not runner.summary({"a": verdicts("found", "error", "error")})[1]
    assert runner.summary({"a": verdicts("found", "error", "found")})[1]


def test_six_of_seven_cases_pass_the_suite_and_five_do_not():
    done = {f"c{i}": verdicts("found", "found", "found") for i in range(6)}
    done["c6"] = verdicts("missed", "missed", "missed")
    lines, ok = runner.summary(done)
    assert ok and lines[-1] == "suite PASS: 6 of 7 case(s) passed; fix right 6 of 6"
    done["c5"] = verdicts("found", "missed", "error")
    lines, ok = runner.summary(done)
    assert not ok and lines[-1].startswith("suite FAIL: 5 of 7")


def test_a_fix_is_right_when_it_is_right_in_two_of_three_runs():
    found = verdicts("found", "found", "found")
    right_once = [found[0], {**found[1], "fix_ok": False}, {**found[2], "fix_ok": False}]
    lines, ok = runner.summary({"a": found, "b": right_once})
    assert ok and lines[-1] == "suite PASS: 2 of 2 case(s) passed; fix right 1 of 2"


def test_fewer_than_three_runs_is_called_a_trial():
    lines, ok = runner.summary({"a": verdicts("found")})
    assert ok and lines[-2].startswith("trial") and lines[-1].startswith("suite PASS")
    assert not any(line.startswith("trial") for line in runner.summary({"a": verdicts("found", "found", "found")})[0])


def run_main(monkeypatch, argv, found=lambda case, n: True):
    """main() with a fake reviewer and a fake judge: (exit code, the folder of every review, in order)."""
    reviewed = []

    def review(source, repo, plugin, model, timeout, note=""):
        reviewed.append(repo.name)
        return REPORT

    def ask(prompt, system, *a, **k):
        case, n = reviewed[-1].rsplit("-", 1)
        return answer(severity=5) if found(case, int(n)) else answer(found=False, quote="", severity=0)

    monkeypatch.setattr(runner, "review", review)
    monkeypatch.setattr(runner, "make_plugin", lambda base: base)
    monkeypatch.setattr(runner.claude_cli, "available", lambda: True)
    monkeypatch.setattr(runner.claude_cli, "ask", ask)
    monkeypatch.setattr(sys, "argv", ["run_semantic_cases.py", *argv])
    with pytest.raises(SystemExit) as stop:
        runner.main()
    return stop.value.code, reviewed


def test_every_case_runs_three_times_by_default(monkeypatch, capsys):
    cases = sorted(catalog.semantic_cases())
    code, reviewed = run_main(monkeypatch, [])
    out = capsys.readouterr().out.splitlines()
    assert reviewed == [f"{case}-{n}" for case in cases for n in (1, 2, 3)]
    assert code == 0 and out[-1] == f"suite PASS: {len(cases)} of {len(cases)} case(s) passed; fix right {len(cases)} of {len(cases)}"
    assert len([line for line in out if line.startswith("found ")]) == 3 * len(cases)  # one line per run
    assert len([line for line in out if line.startswith("case ")]) == len(cases)  # one line per case


def test_one_missed_run_does_not_fail_a_case_and_two_do(monkeypatch, capsys):
    case = sorted(catalog.semantic_cases())[0]
    code, reviewed = run_main(monkeypatch, ["--case", case], found=lambda case, n: n != 2)
    assert (code, reviewed) == (0, [f"{case}-1", f"{case}-2", f"{case}-3"])
    assert capsys.readouterr().out.splitlines()[-1] == "suite PASS: 1 of 1 case(s) passed; fix right 1 of 1"
    code, _ = run_main(monkeypatch, ["--case", case], found=lambda case, n: n == 2)
    assert code == 1 and capsys.readouterr().out.splitlines()[-1].startswith("suite FAIL: 0 of 1")


def test_the_number_of_runs_can_be_set(monkeypatch, capsys):
    case = sorted(catalog.semantic_cases())[0]
    code, reviewed = run_main(monkeypatch, ["--case", case, "--runs", "1"])
    assert (code, reviewed) == (0, [f"{case}-1"])
    assert "trial" in capsys.readouterr().out
