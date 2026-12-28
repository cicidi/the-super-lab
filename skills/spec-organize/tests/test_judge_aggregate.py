"""ARD-CJ: 5 judge runs, 4 must agree; non-pass items leave room for Claude's audit."""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
import judge_claude as j  # noqa: E402


def _runs(*verdicts):
    return [{"items": [{"id": "MUST-A", "verdict": v, "evidence": "e"}]} for v in verdicts]


def test_four_of_five_pass_is_pass():
    (row,) = j.aggregate(_runs("pass", "pass", "pass", "pass", "fail"))
    assert row["verdict"] == "pass" and "claude_audit" not in row


def test_three_of_five_is_disputed_and_needs_audit():
    (row,) = j.aggregate(_runs("pass", "pass", "pass", "fail", "fail"))
    assert row["verdict"] == "disputed" and row["claude_audit"] is None


def test_missing_vote_counts_as_fail():
    runs = _runs("pass", "pass", "pass", "pass") + [{"items": []}]
    (row,) = j.aggregate(runs)
    assert row["votes"].count("fail") == 1 and row["verdict"] == "pass"


def test_default_is_five_runs():
    assert j.RUNS == 5


def test_keep_audits_only_when_corpus_verdict_votes_unchanged():
    votes = ["pass", "pass", "pass", "fail", "fail"]
    old = [
        {"id": "MUST-A", "verdict": "disputed", "votes": votes, "claude_audit": "agree: x"},
        {"id": "MUST-B", "verdict": "disputed", "votes": votes, "claude_audit": "disagree: y"},
    ]
    new = [
        {"id": "MUST-A", "verdict": "disputed", "votes": list(votes), "claude_audit": None},
        {"id": "MUST-B", "verdict": "fail", "votes": ["fail"] * 5, "claude_audit": None},
        {"id": "MUST-C", "verdict": "disputed", "votes": votes, "claude_audit": None},
        {"id": "MUST-D", "verdict": "pass", "votes": ["pass"] * 5},
    ]
    a, b, c, d = j.keep_audits(old, new, "sha1", "sha1")
    assert a["claude_audit"] == "agree: x"
    assert b["claude_audit"] is None and c["claude_audit"] is None
    assert "claude_audit" not in d


def test_keep_audits_ignores_vote_order():
    old = [{"id": "MUST-A", "verdict": "disputed", "votes": ["pass", "pass", "pass", "fail", "fail"], "claude_audit": "agree: x"}]
    new = [{"id": "MUST-A", "verdict": "disputed", "votes": ["fail", "pass", "fail", "pass", "pass"], "claude_audit": None}]
    (a,) = j.keep_audits(old, new, "sha1", "sha1")
    assert a["claude_audit"] == "agree: x"


def test_keep_audits_drops_all_when_corpus_changed():
    votes = ["pass", "pass", "pass", "fail", "fail"]
    old = [{"id": "MUST-A", "verdict": "disputed", "votes": votes, "claude_audit": "agree: x"}]
    new = [{"id": "MUST-A", "verdict": "disputed", "votes": list(votes), "claude_audit": None}]
    (a,) = j.keep_audits(old, new, "sha1", "sha2")
    assert a["claude_audit"] is None


def test_only_asked_ids_are_kept():
    runs = [{"items": [{"id": "MUST-A", "verdict": "pass"}, {"id": "MUST-Z", "verdict": "fail"}]}] * 5
    rows = j.aggregate(runs, ["MUST-A", "MUST-B"])
    assert [r["id"] for r in rows] == ["MUST-A", "MUST-B"]
    assert rows[0]["verdict"] == "pass"
    assert rows[1]["verdict"] == "fail" and rows[1]["votes"] == ["fail"] * 5 and rows[1]["claude_audit"] is None


def test_file_headers_carry_line_counts():
    assert " lines) =====" in j.corpus()


def test_another_features_index_row_does_not_change_the_corpus(tmp_path, monkeypatch):
    index = tmp_path / "INDEX.md"
    monkeypatch.setattr(j, "INDEX", index)
    monkeypatch.setattr(j, "ROOT", tmp_path)
    monkeypatch.setattr(j, "corpus_files", lambda: [index])
    sdd = "# Index\n- [PRD](features/spec-driven-development/prd/x.md)\n"
    index.write_text(sdd, encoding="utf-8")
    before = j.corpus()
    index.write_text(sdd + "- [Other](features/quality-automation/prd/y.md)\n", encoding="utf-8")
    assert j.corpus() == before
    index.write_text(sdd + "- [Checks](features/spec-driven-development/features/spec-checks/prd/y.md)\n", encoding="utf-8")
    assert j.corpus() == before
    index.write_text(sdd + "- [W](features/skill-factory/features/spec-write/design/spec-write-design.md)\n", encoding="utf-8")
    assert j.corpus() != before
    index.write_text(sdd + "- [More](features/spec-driven-development/design/z.md)\n", encoding="utf-8")
    assert j.corpus() != before


def test_the_judge_is_told_that_index_is_an_excerpt(tmp_path, monkeypatch):
    index, other = tmp_path / "INDEX.md", tmp_path / "other.md"
    monkeypatch.setattr(j, "INDEX", index)
    monkeypatch.setattr(j, "ROOT", tmp_path)
    monkeypatch.setattr(j, "corpus_files", lambda: [index, other])
    index.write_text("# Index\n- [PRD](features/spec-driven-development/prd/x.md)\n", encoding="utf-8")
    other.write_text("# Other\n", encoding="utf-8")
    text = j.corpus()
    head, body = text.split("FILE: INDEX.md (2 lines) =====\n")
    note = body.split("# Index\n")[0]
    assert "EXCERPT" in note and "not evidence that a document is unlisted" in note
    assert text.count("EXCERPT") == 1  # only INDEX is cut; every other file is whole
def test_the_prompt_carries_the_text_of_every_rule():
    prompt = j.build_prompt("", "must")
    for item in j.load_registry():
        assert json.dumps(item["text"], ensure_ascii=False) in prompt, item["id"]


def test_an_answer_without_items_is_refused_and_writes_nothing(monkeypatch, tmp_path):
    monkeypatch.setattr(j, "OUT_MUST", tmp_path / "must.yaml")
    monkeypatch.setattr(j.claude_cli, "available", lambda: True)
    monkeypatch.setattr(sys, "argv", ["judge_claude.py", "--runs", "1"])
    for answer in ({"items": []}, {"verdicts": [{"id": "MUST-A"}]}):
        monkeypatch.setattr(j, "call", lambda prompt, answer=answer: answer)
        with pytest.raises(SystemExit, match="no items list"):
            j.main()
    assert not j.OUT_MUST.exists()


@pytest.mark.parametrize("folder", [".ww", ".coworker"])
def test_the_strict_mode_is_off_until_its_switch_is_on(monkeypatch, tmp_path, folder):
    monkeypatch.setattr(j.Path, "home", lambda: tmp_path)
    assert j.LENIENT in j.build_prompt("", "must")
    (tmp_path / folder).mkdir()
    (tmp_path / folder / "flags.json").write_text('{"judge-strict": true}', encoding="utf-8")
    prompt = j.build_prompt("", "must")
    assert j.LENIENT not in prompt and "the rule is applied, not merely written down" in prompt
