"""TST-F, TST-S, TST-P: the runner on canned model answers (no model call)."""
import json
import re
import sys
from pathlib import Path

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
