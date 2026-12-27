"""TST-AQ: a struck or changed decision names the decisions that depend on it (ARD-DO)."""

import subprocess
import sys
from pathlib import Path

import pytest

from checks.decision_deps import check_decision_deps

ROOT = Path(__file__).resolve().parents[3]
GATE = ROOT / "tools/check_commit_gates.py"
FIX = Path(__file__).resolve().parent / "fixtures"


def _log(repo: Path, entries: list[tuple], feature: str = "demo") -> None:
    """Write a decision-history. An entry is (id, body), (id, body, date) or (id, body, date, struck by)."""
    rows, notes = [], []
    for ident, body, *rest in entries:
        date, by = (rest + ["2026-12-27", ""][len(rest):])[:2]
        cell = f"~~choice {ident}~~ 已被 [{by}](#{by.lower()}) 取代" if by else f"choice {ident}"
        mark = "~~" if by else ""
        rows.append(f"| {mark}{ident}{mark} | {mark}{date}{mark} | {cell} |")
        notes.append(f'<a id="{ident.lower()}"></a>\n\n### {ident} — title {ident}\n\n{body}\n')
    path = repo / f"docs/features/{feature}/decision-history/{feature}-decision-history.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        f"---\nfeature: {feature}\ntype: decision-history\nstate: draft\n---\n\n## Decision Log\n\n"
        "| ID | Date | Decision |\n|---|---|---|\n" + "\n".join(rows)
        + "\n\n## Evidence Appendix\n\n" + "\n".join(notes) + "\n## Change Log\n\n| Date | Change |\n|---|---|\n",
        encoding="utf-8",
    )


def _git(repo: Path, *args: str) -> None:
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args], cwd=repo, check=True, capture_output=True)


def _commit(repo: Path) -> None:
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "x", "--no-verify")


def _messages(repo: Path) -> list[str]:
    found = check_decision_deps(repo)
    assert all(f.level == "nice" and f.check == "decision_deps" for f in found)
    return [f.message for f in found]


def _named(repo: Path) -> list[str]:
    return [m.split(" ")[0] for m in _messages(repo)]


A, B, C = ("ARD-A", "**依赖：** 无"), ("ARD-B", "**依赖：** ARD-A"), ("ARD-C", "Depends on: [ARD-B](#ard-b)")


@pytest.fixture
def repo(tmp_path):
    _git(tmp_path, "init", "-q")
    return tmp_path


def test_nothing_to_report_when_nothing_changed(repo):
    _log(repo, [C, B, A])
    _commit(repo)
    assert _messages(repo) == []


def test_a_struck_decision_names_direct_and_indirect_dependents(repo):
    _log(repo, [("ARD-D", "**依赖：** 无"), C, B, (*A, "2026-12-27", "ARD-D")])
    direct, indirect = _messages(repo)
    assert direct.startswith("demo/ARD-B (title ARD-B) depends on ARD-A, which is struck")
    assert indirect.startswith("demo/ARD-C (title ARD-C) depends through ARD-B on ARD-A, which is struck")
    assert "keep, change or drop" in direct and "**Dependency review:** ARD-A" in direct


def test_a_changed_decision_is_found_against_head(repo):
    _log(repo, [C, B, A])
    _commit(repo)
    _log(repo, [C, B, ("ARD-A", "**依赖：** 无\n\n**后来的修改。** 上限改为 5。")])
    assert _named(repo) == ["demo/ARD-B", "demo/ARD-C"]
    assert "changed since the last commit" in _messages(repo)[0]
    _commit(repo)
    assert _messages(repo) == []


def test_a_new_decision_and_a_new_dependency_line_change_no_old_decision(repo):
    _log(repo, [C, B, ("ARD-A", "原因。")])
    _commit(repo)
    _log(repo, [("ARD-D", "**依赖：** 无"), C, B, ("ARD-A", "**依赖：** 无\n\n原因。")])
    assert _messages(repo) == []


@pytest.mark.parametrize("line", ["**Challenged.** 2026-12-28: the limit is too low. keep: it has held for a year", "**复议。** 2026-12-28：上限太低。保留：一年来够用"])
def test_a_kept_challenge_does_not_change_the_decision(repo, line):
    _log(repo, [C, B, ("ARD-A", "**依赖：** 无\n\n原因。")])
    _commit(repo)
    _log(repo, [C, B, ("ARD-A", f"**依赖：** 无\n\n原因。\n\n{line}")])
    assert _messages(repo) == []


def test_a_decision_written_together_with_the_change_is_not_named(repo):
    _log(repo, [A])
    _commit(repo)
    _log(repo, [B, ("ARD-A", "**依赖：** 无\n\n**后来的修改。** 见 ARD-B。")])
    assert _messages(repo) == []


@pytest.mark.parametrize("line", [
    "**依赖复核：** ARD-A 2026-12-28 保留：理由",
    "**依赖复核：** ARD-A 2026-12-28 改：理由",
    "**依赖复核：** [ARD-A](#ard-a) 2026-12-28 作废：理由",
    "Dependency review: ARD-A 2026-12-28 keep: reason",
])
def test_a_recorded_outcome_takes_the_dependent_off_the_list(repo, line):
    _log(repo, [("ARD-D", "**依赖：** 无"), ("ARD-B", f"**依赖：** ARD-A\n\n{line}"), (*A, "2026-12-27", "ARD-D")])
    assert _messages(repo) == []


@pytest.mark.parametrize("line", ["**依赖复核：** ARD-A 2026-12-28", "**依赖复核：** ARD-X 2026-12-28 保留：理由"])
def test_an_outcome_without_a_choice_or_for_another_decision_does_not_count(repo, line):
    _log(repo, [("ARD-D", "**依赖：** 无"), ("ARD-B", f"**依赖：** ARD-A\n\n{line}"), (*A, "2026-12-27", "ARD-D")])
    assert _named(repo) == ["demo/ARD-B"]


def test_keep_stops_the_chain_and_change_does_not(repo):
    def after(outcome):
        _log(repo, [("ARD-D", "**依赖：** 无"), C, ("ARD-B", f"**依赖：** ARD-A\n\n**依赖复核：** ARD-A 2026-12-28 {outcome}：理由"),
                    (*A, "2026-12-27", "ARD-D")])
        return _named(repo)

    assert after("保留") == []
    assert after("改") == ["demo/ARD-C"]


def test_an_old_outcome_does_not_answer_a_new_change(repo):
    kept = ("ARD-B", "**依赖：** ARD-A\n\n**依赖复核：** ARD-A 2026-12-20 保留：理由")
    _log(repo, [kept, A])
    _commit(repo)
    _log(repo, [kept, ("ARD-A", "**依赖：** 无\n\n**后来的修改。** 又改了。")])
    assert _named(repo) == ["demo/ARD-B"]  # changed again since the outcome
    _log(repo, [("ARD-D", "**依赖：** 无", "2026-12-27"), kept, (*A, "2026-12-01", "ARD-D")])
    assert _named(repo) == ["demo/ARD-B"]  # struck by a decision later than the outcome


def test_a_struck_dependent_is_not_named_and_answers_for_its_own_dependents(repo):
    new = ("ARD-D", "**依赖：** 无")
    _log(repo, [new, C, (*B, "2026-12-27", "ARD-D"), (*A, "2026-12-27", "ARD-D")])
    assert _named(repo) == ["demo/ARD-C"]
    assert "depends on ARD-B, which is struck" in _messages(repo)[0]


def test_a_cycle_ends(repo):
    new = ("ARD-D", "**依赖：** 无")
    _log(repo, [new, C, ("ARD-B", "**依赖：** ARD-A、ARD-C"), (*A, "2026-12-27", "ARD-D")])
    assert _named(repo) == ["demo/ARD-B", "demo/ARD-C"]
    _log(repo, [C, ("ARD-B", "**依赖：** ARD-C")])
    _commit(repo)
    _log(repo, [("ARD-C", "**依赖：** ARD-B\n\n改了。"), ("ARD-B", "**依赖：** ARD-C")])
    assert _named(repo) == ["demo/ARD-B"]


def test_a_dependency_on_another_feature_counts(repo):
    _log(repo, [("ARD-B", "**依赖：** 无"), (*A, "2026-12-27", "ARD-B")], feature="base")
    _log(repo, [("ARD-A", "**依赖：** [base/ARD-A](../../base/decision-history/base-decision-history.md#ard-a)")], feature="user")
    assert _named(repo) == ["user/ARD-A"]
    assert "depends on base/ARD-A, which is struck" in _messages(repo)[0]


def test_only_a_new_decision_needs_the_line(repo):
    _log(repo, [("ARD-C", "没有写。", "2026-12-27"), ("ARD-B", "没有写。", "2026-12-26"), ("ARD-A", "没有写。", "2026-01-01")])
    assert _messages(repo) == ["demo/ARD-C (title ARD-C) has no dependency line; write **Depends on:** with the decisions it rests on, or none"]


def test_a_line_that_names_nothing_or_an_unknown_decision_is_reported(repo):
    _log(repo, [("ARD-B", "**依赖：** 上面那条"), ("ARD-A", "**依赖：** ARD-Z")])
    first, second = _messages(repo)
    assert "names no decision and does not say none" in first
    assert "depends on ARD-Z, which is in no Decision Log" in second


def test_neg_fixture_outside_git(tmp_path):
    assert [f.message.split(" ")[0] for f in check_decision_deps(FIX / "neg/decision-deps")] == ["demo/ARD-B", "demo/ARD-C"]


def _gate(repo: Path) -> subprocess.CompletedProcess:
    (repo / ".git/MSG").write_text("docs: x\n", encoding="utf-8")
    return subprocess.run([sys.executable, str(GATE), "deps", ".git/MSG"], cwd=repo, capture_output=True, text=True)


def test_the_commit_gate_warns_and_lets_the_commit_through(repo):
    _log(repo, [C, B, A])
    _commit(repo)
    _log(repo, [("ARD-D", "**依赖：** 无"), C, B, (*A, "2026-12-27", "ARD-D")])
    assert _gate(repo).stderr == ""  # nothing staged yet
    _git(repo, "add", "-A")
    result = _gate(repo)
    assert result.returncode == 0
    assert "demo/ARD-B" in result.stderr and "demo/ARD-C" in result.stderr
    assert result.stderr.startswith("commit warning (ARD-DO)")


def test_the_commit_gate_reads_the_staged_text_not_the_working_tree(repo):
    _log(repo, [C, B, A])
    _commit(repo)
    _log(repo, [C, B, ("ARD-A", "**依赖：** 无\n\n改了。")])
    _git(repo, "add", "-A")
    _log(repo, [C, B, A])
    assert "demo/ARD-B" in _gate(repo).stderr


def test_the_commit_msg_hook_runs_the_warning():
    hook = (ROOT / "tools/git-hooks/commit-msg").read_text(encoding="utf-8")
    assert 'python3 "$gates" deps "$1" || true' in hook
