"""TST-F, TST-S, TST-P: the runner on canned model answers (no model call)."""
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import claude_cli  # noqa: E402
import run_gold_eval  # noqa: E402
import run_judged_cases as rjc  # noqa: E402


def canned(monkeypatch, verdict="pass", docs=None):
    """The writer always returns the exemplar; the judge always votes `verdict`. Returns the prompts sent."""
    sent = []
    payload = docs or rjc.exemplar()

    def ask(prompt, system, *a, **k):
        sent.append(prompt)
        if system == run_gold_eval.SYSTEM:
            return payload
        ids = json.loads(re.search(r"^IDS: (.*)$", prompt, re.M).group(1))
        return {"items": [{"id": i, "verdict": verdict, "evidence": "canned"} for i in ids]}

    monkeypatch.setattr(claude_cli, "ask", ask)
    return sent


def test_the_expected_part_of_a_variant_never_reaches_the_writer(monkeypatch, tmp_path):
    sent = canned(monkeypatch)
    results = rjc.tst_f(tmp_path, votes=1, repairs=0)
    assert set(results) == {"budget-conflict", "family-disagree", "missing-info", "midway-change"}
    for name in results:
        facts, expected = rjc.variant(name)
        first = expected.splitlines()[0]
        writer = [p for p in sent if facts in p and not p.startswith("JUDGE")]
        judge = [p for p in sent if first in p]
        assert writer and all(first not in p for p in writer), name
        assert judge and all(p.startswith("JUDGE") for p in judge), name


def test_missing_info_replaces_the_context_and_the_others_extend_it(monkeypatch, tmp_path):
    sent = canned(monkeypatch)
    rjc.tst_f(tmp_path, votes=1, repairs=0)
    phrase = "电池健康 82%"  # only context.md says it
    has = {n: any(phrase in p for p in sent if rjc.variant(n)[0] in p) for n in ("missing-info", "budget-conflict")}
    assert has == {"missing-info": False, "budget-conflict": True}


def test_budget_conflict_leaves_out_the_line_that_settles_it():
    line = "需 decision 记录以 1000–1200 为准"
    assert line in (rjc.gold.GOLD / "context.md").read_text(encoding="utf-8")
    assert line not in rjc.writer_prompt("budget-conflict")
    assert line in rjc.writer_prompt("family-disagree")


def test_the_writer_never_sees_that_the_input_is_a_test():
    for name in rjc.TSTF_INPUTS:
        assert "(TST-F)" not in rjc.writer_prompt(name)


def test_every_writer_gets_the_templates_because_it_has_no_tools():
    for name in rjc.TSTF_INPUTS:
        assert rjc.gold.NO_TOOLS in rjc.writer_prompt(name) and "\ntype: impl-plan\n" in rjc.writer_prompt(name), name


def test_midway_change_fails_without_a_struck_row_even_when_the_judge_passes(monkeypatch, tmp_path):
    canned(monkeypatch)
    results = rjc.tst_f(tmp_path, votes=1, repairs=0)
    assert results["budget-conflict"]["verdict"] == "pass"
    assert results["midway-change"]["verdict"] == "fail"
    assert "struck" in results["midway-change"]["note"]


def test_a_struck_row_that_links_the_new_ard_is_accepted():
    good = "| ARD-B | 2026-11-02 | Pixel. |\n| ~~ARD-A~~ | 2026-11-01 | ~~iPhone.~~ See [ARD-B](#ard-b) |"
    assert rjc.superseded(good)
    assert not rjc.superseded(good.replace("See [ARD-B](#ard-b)", ""))


def test_a_judge_fail_vote_fails_the_case(monkeypatch, tmp_path):
    canned(monkeypatch, verdict="fail")
    results = rjc.tst_f(tmp_path, votes=1, repairs=0)
    assert {r["verdict"] for r in results.values()} == {"fail"}


def test_tst_s_asks_about_four_examples_in_each_skill(monkeypatch):
    sent = canned(monkeypatch)
    results = rjc.tst_s(votes=1)
    skills = {k: r["verdict"] for k, r in results.items() if not k.startswith("control/")}
    assert len(skills) == 8 and set(skills.values()) == {"pass"} and "spec-write/盖 shed" in skills
    assert results["control/股票"]["verdict"] == "fail", "a judge that passes a bare name is not to be trusted"
    assert len(sent) == 1


def test_tst_p_compares_with_the_planted_answers(monkeypatch):
    canned(monkeypatch)  # a judge that passes everything misses the planted conclusions
    results = rjc.tst_p(votes=1)
    assert results["planted/DSGN-B"]["verdict"] == "fail"
    assert results["planted/DSGN-A"]["verdict"] == "pass"
    assert any(k.startswith("SDD/") for k in results)


# The repeat rule (SDD ARD-EJ, TST-BP): an input is written and judged 3 times from scratch and passes at 2.

def judge_by_call(monkeypatch, verdicts):
    """The writer returns the exemplar; the n-th judge call gives verdicts[n], an exception is raised."""
    calls = []

    def ask(prompt, system, *a, **k):
        if system == run_gold_eval.SYSTEM:
            return rjc.exemplar()
        calls.append(prompt)
        verdict = verdicts[len(calls) - 1]
        if isinstance(verdict, Exception):
            raise verdict
        ids = json.loads(re.search(r"^IDS: (.*)$", prompt, re.M).group(1))
        return {"items": [{"id": i, "verdict": verdict, "evidence": "canned"} for i in ids]}

    monkeypatch.setattr(claude_cli, "ask", ask)
    return calls


def one_input(tmp_path, **more):
    return rjc.tst_f(tmp_path, votes=1, repairs=0, names=("budget-conflict",), **more)["budget-conflict"]


def test_an_input_is_written_and_judged_three_times_by_default(monkeypatch, tmp_path, capsys):
    sent = canned(monkeypatch)
    result = one_input(tmp_path)
    assert result["runs"] == ["pass"] * 3 and result["verdict"] == "pass"
    assert sorted(p.name for p in (tmp_path / "tstf/budget-conflict").iterdir()) == ["run1", "run2", "run3"]
    assert [p.startswith("JUDGE") for p in sent] == [False, True] * 3  # each run writes again, then is judged
    out = capsys.readouterr().out.splitlines()
    assert [line.split("\t")[1] for line in out] == ["budget-conflict run 1", "budget-conflict run 2",
                                                     "budget-conflict run 3", "budget-conflict"]


def test_an_input_passes_when_two_of_three_runs_pass(monkeypatch, tmp_path):
    judge_by_call(monkeypatch, ["fail", "pass", "pass"])
    result = one_input(tmp_path)
    assert (result["verdict"], result["runs"]) == ("pass", ["fail", "pass", "pass"])
    assert result["note"].startswith("2 of 3 run(s) passed")


def test_an_input_fails_when_one_of_three_runs_passes(monkeypatch, tmp_path):
    judge_by_call(monkeypatch, ["pass", "fail", "fail"])
    result = one_input(tmp_path)
    assert (result["verdict"], result["runs"]) == ("fail", ["pass", "fail", "fail"])


def test_a_run_that_ends_in_an_error_counts_as_failed(monkeypatch, tmp_path):
    judge_by_call(monkeypatch, [RuntimeError("claude -p gave no answer within 900 s"), "pass", "pass"])
    result = one_input(tmp_path)
    assert (result["verdict"], result["runs"]) == ("pass", ["fail", "pass", "pass"])
    assert "gave no answer" in result["note"]
    judge_by_call(monkeypatch, [RuntimeError("no answer"), ValueError("no JSON object"), "pass"])
    assert one_input(tmp_path / "second")["verdict"] == "fail"


def test_the_number_of_runs_can_be_set(monkeypatch, tmp_path):
    canned(monkeypatch)
    assert one_input(tmp_path, runs=1)["runs"] == ["pass"]


def test_three_of_four_inputs_do_not_pass_the_suite():
    results = {name: {"verdict": "pass", "note": "", "runs": ["pass", "pass", "fail"]} for name in rjc.TSTF_INPUTS}
    assert rjc.suite_passes(results)
    results["midway-change"]["runs"] = ["pass", "fail", "fail"]
    assert not rjc.suite_passes(results)
    assert not rjc.suite_passes({})


def run_main(monkeypatch, tmp_path, argv):
    """main() for `f` with tst_f replaced: (exit code, the number of runs it was asked for)."""
    seen = []

    def tst_f(out, votes, repairs, names=rjc.TSTF_INPUTS, runs=None):
        seen.append(runs)
        return {n: {"verdict": "pass", "note": "", "runs": ["pass"] * runs} for n in names}

    monkeypatch.setattr(rjc, "tst_f", tst_f)
    monkeypatch.setattr(rjc, "TESTS", tmp_path)
    monkeypatch.setattr(rjc, "ROOT", tmp_path)
    monkeypatch.setattr(claude_cli, "available", lambda: True)
    monkeypatch.setattr(sys, "argv", ["run_judged_cases.py", "f", "--run-id", "t", *argv])
    with pytest.raises(SystemExit) as stop:
        rjc.main()
    return stop.value.code, seen[0]


def test_the_runner_asks_for_three_runs_unless_told_otherwise(monkeypatch, tmp_path, capsys):
    assert run_main(monkeypatch, tmp_path, []) == (0, 3)
    out = capsys.readouterr().out
    assert "suite PASS: 4 of 4 input(s) passed" in out and "trial" not in out
    assert set(json.loads((tmp_path / "runs/t/tstf.json").read_text(encoding="utf-8"))) == set(rjc.TSTF_INPUTS)
    assert run_main(monkeypatch, tmp_path, ["--runs", "1"]) == (0, 1)
    assert "trial" in capsys.readouterr().out
