"""ARD-CJ: 5 judge runs, 4 must agree; non-pass items leave room for Claude's audit."""

import sys
from pathlib import Path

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
