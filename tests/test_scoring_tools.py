"""The scoring tools must not pass what they did not judge (spec-checks DSGN-I, DSGN-M to DSGN-O)."""

import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import check_l1_delta as l1  # noqa: E402
import judge_claude as judge  # noqa: E402
import run_readability as reading  # noqa: E402
import score_eval  # noqa: E402

DOC = "## One\ntext\n\n## Two\ntext\n"


def _run(*verdicts):
    return {"items": [{"id": "MUST-A", "verdict": v} for v in verdicts]}


# --- judge_claude ---

def test_an_id_answered_twice_is_one_vote():
    (row,) = judge.aggregate([_run("pass", "pass"), _run("pass"), _run("pass"), _run("fail"), _run("fail")], ["MUST-A"])
    assert row["verdict"] == "disputed" and len(row["votes"]) == 5
    (row,) = judge.aggregate([_run("pass", "fail")] * 5, ["MUST-A"])
    assert row["verdict"] == "fail"


def test_an_item_that_cannot_be_read_is_a_missing_vote():
    odd = {"items": ["MUST-A pass", {"id": ["MUST-A"], "verdict": "pass"}]}
    (row,) = judge.aggregate([odd] + [_run("pass")] * 4, ["MUST-A"])
    assert row["verdict"] == "pass" and row["votes"].count("fail") == 1


@pytest.mark.parametrize("runs, written", [("1", False), ("5", True)])
def test_a_trial_with_fewer_runs_leaves_the_verdicts_alone(monkeypatch, tmp_path, capsys, runs, written):
    out = ROOT / "docs/no-such-verdicts.yaml"
    saved = []
    monkeypatch.setattr(judge, "OUT_MUST", out)
    monkeypatch.setattr(judge, "save", lambda path, *_: saved.append(path))
    monkeypatch.setattr(judge, "corpus", lambda: "")
    monkeypatch.setattr(judge, "asked_ids", lambda target: ["MUST-A"])
    monkeypatch.setattr(judge, "call", lambda prompt: _run("pass"))
    monkeypatch.setattr(judge.claude_cli, "available", lambda: True)
    monkeypatch.setattr(sys, "argv", ["judge_claude.py", "--runs", runs])
    with pytest.raises(SystemExit) as end:
        judge.main()
    assert end.value.code == 0 and saved == ([out] if written else [])
    assert ("nothing written" in capsys.readouterr().out) is not written


# --- score_eval ---

def _score(*args):
    return subprocess.run([sys.executable, str(ROOT / "tools/score_eval.py"), *args], capture_output=True, text=True)


def test_a_folder_without_documents_is_not_scored(tmp_path):
    run = _score(str(tmp_path / "no-such"))
    assert run.returncode == 1 and "no markdown under" in run.stderr and "score1" not in run.stdout


def test_the_verdicts_count_only_for_the_feature_they_judged():
    run = _score("docs/features/skill-factory")
    assert run.returncode == 1 and "\tunjudged" in run.stdout and "[judge]" not in run.stdout


@pytest.mark.parametrize("rows, newest_first", [
    ("| ARD-B | 2026-02-01 | b |\n| ARD-A | 2026-01-01 | a |", True),
    ("| **ARD-A** | 2026-01-01 | a |\n| **ARD-B** | 2026-02-01 | b |", False),
    ("| ~~ARD-A~~ | 2026-01-01 | a |\n| ARD-B | 2026-02-01 | b |", False),
    ("no decision here", False)])
def test_newest_first_is_read_from_every_form_of_a_row(tmp_path, rows, newest_first):
    log = tmp_path / "f/decision-history/f-decision-history.md"
    log.parent.mkdir(parents=True)
    log.write_text(f"# H\n\n{rows}\n", encoding="utf-8")
    assert score_eval.a_dh_newest_first(tmp_path / "f") is newest_first


@pytest.mark.parametrize("unlisted, sign", [([], " "), (["an unlisted document"], "-")])
def test_a_script_decides_the_index_annotation(monkeypatch, tmp_path, unlisted, sign):
    assert "BAD-A" not in judge.asked_ids("gold") and "BAD-B" in judge.asked_ids("gold")
    assert '"BAD-A"' not in judge.build_prompt("", "gold")
    opposite = "pass" if unlisted else "fail"
    verdicts = tmp_path / "verdicts.yaml"
    verdicts.write_text(f"items:\n- {{id: BAD-A, verdict: {opposite}}}\n", encoding="utf-8")
    monkeypatch.setattr(score_eval, "ANNOT_VERDICTS", verdicts)
    monkeypatch.setattr(score_eval, "check_index_book", lambda root: unlisted)
    (line,) = [x for x in score_eval.score2(score_eval.DEFAULT_FEATURE)[1] if "\tBAD-A\t" in x]
    assert line.startswith(f"{sign}\tBAD-A\t[mechanical]")


# --- run_readability ---

def _model(task, change):
    fake = reading.FakeModel()

    def ask(prompt):
        out = fake(prompt)
        return change(out) if prompt.startswith(f"TASK: {task}\n") else out
    return ask


@pytest.mark.parametrize("task, change, flag", [
    ("QUESTIONS", lambda o: {"items": o["questions"]}, "no questions list"),
    ("QUESTIONS", lambda o: {"questions": o["questions"][:1]}, "questions for 1 of 2 items"),
    ("QUESTIONS", lambda o: {"questions": [{"id": q["id"], "question": "?"} for q in o["questions"]]}, "0 of 2 items"),
    ("TERMS", lambda o: {"unexplained": []}, "no terms list")])
def test_an_answer_without_its_list_fails_the_run(task, change, flag):
    run = reading.run_once(DOC, "", _model(task, change), 20)
    assert not run["passed"] and flag in run["flag"]


def test_only_true_counts_as_correct():
    def as_text(out):
        return {"grades": [{"id": g["id"], "correct": "false"} for g in out["grades"]]}
    run = reading.run_once(DOC, "", _model("GRADE", as_text), 20)
    assert run["kept"] == 2 and run["accuracy"] == 0 and not run["passed"]


def test_a_bold_id_in_a_table_is_an_item():
    assert [i["id"] for i in reading.extract_items("| **PRD-A** | x |\n| PRD-B | y |\n", 20)] == ["PRD-A", "PRD-B"]


# --- check_l1_delta ---

DESIGN = "docs/features/demo/design/demo-design.md"
OWN = "docs/features/demo/decision-history/demo-decision-history.md"
CHILD = "docs/features/demo/features/part/design/part-design.md"
OTHER = "docs/features/other/decision-history/other-decision-history.md"
CLAUSE = "# D\n\n#### DSGN-A — a\n\nx\n\n#### DSGN-B — b\n\ny\n"


@pytest.mark.parametrize("doc, log, line, excused", [
    (DESIGN, OWN, "DSGN-B merged into DSGN-A.", True),
    (CHILD, OWN, "DSGN-B of part merged into DSGN-A.", True),
    (DESIGN, OTHER, "demo-design: DSGN-B is dropped.", True),
    (DESIGN, OTHER, "Our DSGN-B is new.", False),
    (DESIGN, OWN, "Adds DSGN-BA and DSGN-B-C.", False),
    (DESIGN, OWN, "Adds demo-design-rules.", False)])
def test_a_removal_is_excused_only_by_a_decision_about_it(tmp_path, doc, log, line, excused):
    assert _delta(tmp_path, {doc: CLAUSE, log: "# H\n"}, {doc: CLAUSE.split("#### DSGN-B")[0], log: f"# H\n\n{line}\n"}) is excused


def test_a_removed_sub_clause_and_a_file_name_that_is_not_ascii_are_seen(tmp_path):
    assert not _delta(tmp_path / "a", {DESIGN: "#### DSGN-N\n\n#### DSGN-N-F — f\n"}, {DESIGN: "#### DSGN-N\n"})
    name = "docs/features/demo/design/设计.md"
    assert not _delta(tmp_path / "b", {name: "#### DSGN-A\n"}, {name: "text\n"})


def _delta(repo, before, after) -> bool:
    """True when the check finds nothing."""
    def write(files):
        for rel, text in files.items():
            (repo / rel).parent.mkdir(parents=True, exist_ok=True)
            (repo / rel).write_text(text, encoding="utf-8")
    write(before)
    for args in (["init", "-q"], ["add", "."], ["-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "base"]):
        subprocess.run(["git", "-c", "core.hooksPath=/dev/null", *args], cwd=repo, check=True, capture_output=True)
    write(after)
    return l1.check(repo, "HEAD", None, "docs/features") == []
