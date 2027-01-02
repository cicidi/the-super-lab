"""TST-AQ: a struck or changed decision names the decisions that depend on it (ARD-DO)."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

from checks import decision_deps
from checks.decision_deps import check_decision_deps, check_staged_decision_deps, texts_in_git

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


@pytest.mark.parametrize("heading", ["### ", "###\t", "### \t", "##\t", "#\t"])
def test_entry_body_ends_at_same_or_higher_heading(heading):
    body = "First decision.\n####\tRationale\nKeep this subsection.\n"
    entries = decision_deps._entries(f"### ARD-A\n{body}{heading}ARD-B\n**Depends on:** ARD-C\n")

    assert entries["ARD-A"][1].strip() == body.strip()
    if heading.startswith("##"):
        assert entries["ARD-B"][1].strip() == "**Depends on:** ARD-C"


@pytest.fixture
def repo(tmp_path):
    _git(tmp_path, "init", "-q")
    return tmp_path


def test_nothing_to_report_when_nothing_changed(repo):
    _log(repo, [C, B, A])
    _commit(repo)
    assert _messages(repo) == []


@pytest.mark.parametrize("with_wording_check", [False, True])
def test_markdown_named_directory_does_not_interrupt_spec_checks(repo, with_wording_check):
    _log(repo, [("ARD-A", "**Depends on:** ARD-B")])
    if with_wording_check:
        standard = repo / "skills/spec-organize/SPEC-STANDARD.md"
        standard.parent.mkdir(parents=True)
        standard.write_text("# Spec standard\n", encoding="utf-8")
    _commit(repo)
    command = [sys.executable, str(ROOT / "tools/run_spec_checks.py"), "docs/features/demo"]
    before = subprocess.run(command, cwd=repo, capture_output=True, text=True)
    assert "depends on ARD-B, which is in no Decision Log" in before.stdout

    (repo / "docs/features/demo/decision-history/example.md").mkdir()
    assert _named(repo) == ["demo/ARD-A"]
    after = subprocess.run(command, cwd=repo, capture_output=True, text=True)
    assert (after.returncode, after.stdout, after.stderr) == (before.returncode, before.stdout, before.stderr)


@pytest.mark.parametrize("text", ["无效", "nonetheless", "not none.", "none..", ""])
def test_invalid_dependency_text_is_reported(repo, text):
    _log(repo, [("ARD-A", f"**Depends on:** {text}")])

    (message,) = _messages(repo)
    assert message == (
        "demo/ARD-A (title ARD-A): the dependency line names no decision and does not say none"
    )


@pytest.mark.parametrize("line", [
    "**依赖：** 无",
    "**依赖：** 无。",
    "**Depends on:** none",
    "**Depends on:** none.",
    "**Depends on:**   NONE  ",
    "**Depends on:** [ARD-B](#ard-b)",
])
def test_valid_dependency_declaration_has_no_reminder(repo, line):
    _log(repo, [("ARD-A", line), ("ARD-B", "**依赖：** 无")])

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


PAGE = "docs/features/demo/decision-history/demo-decision-history.md"
CHANGED = ("ARD-A", "**依赖：** 无\n\n改了。")


def _fail_git(monkeypatch, *start: str) -> None:
    """Every git call that starts with these arguments exits with 128; the others run."""
    real = subprocess.run

    def run(cmd, *args, **kwargs):
        if cmd[1:len(start) + 1] == list(start):
            return subprocess.CompletedProcess(cmd, 128, "", "fatal: synthetic\n")
        return real(cmd, *args, **kwargs)

    monkeypatch.setattr(decision_deps.subprocess, "run", run)


def _object(repo: Path, name: str) -> Path:
    sha = subprocess.run(["git", "rev-parse", name], cwd=repo, check=True, capture_output=True, text=True).stdout.strip()
    return repo / ".git/objects" / sha[:2] / sha[2:]


@pytest.mark.parametrize("ref, failing", [
    ("HEAD", ["ls-tree"]), ("", ["ls-files"]), ("HEAD", ["show", f"HEAD:{PAGE}"]), ("", ["show", f":{PAGE}"]),
])
def test_a_failed_git_read_is_an_error_and_no_empty_text(repo, monkeypatch, ref, failing):
    _log(repo, [B, A])
    _commit(repo)
    _fail_git(monkeypatch, *failing)
    with pytest.raises(decision_deps.GitReadError, match=f"git {failing[0]} .*fatal: synthetic"):
        texts_in_git(repo, ref)


@pytest.mark.parametrize("failing", [["rev-parse", "--show-toplevel"], ["ls-tree"], ["show", "HEAD:docs/features/other/decision-history/other.md"]])
def test_without_a_whole_baseline_nothing_is_compared_and_the_reason_is_named(repo, monkeypatch, failing):
    """One page of two cannot be read: the other one is not compared either."""
    _log(repo, [B, A])
    other = repo / "docs/features/other/decision-history/other.md"
    other.parent.mkdir(parents=True)
    other.write_text("---\nfeature: other\ntype: decision-history\n---\n", encoding="utf-8")
    _commit(repo)
    _log(repo, [B, CHANGED])
    assert _named(repo) == ["demo/ARD-B"]
    _fail_git(monkeypatch, *failing)
    (message,) = _messages(repo)
    assert "fatal: synthetic" in message and "not compared with the last commit" in message


def test_what_the_files_alone_show_is_still_found_without_a_baseline(repo, monkeypatch):
    _log(repo, [("ARD-D", "**依赖：** 无"), B, (*A, "2026-12-27", "ARD-D")])
    _commit(repo)
    _fail_git(monkeypatch, "ls-tree")
    reason, struck = _messages(repo)
    assert "fatal: synthetic" in reason
    assert struck.startswith("demo/ARD-B (title ARD-B) depends on ARD-A, which is struck")


def test_staged_pages_that_cannot_be_read_are_not_checked_at_all(repo, monkeypatch):
    """ARD-A is on the page that fails: ARD-B must not be said to rest on an unknown decision."""
    _log(repo, [A], feature="base")
    _log(repo, [("ARD-B", "**依赖：** base/ARD-A")])
    _git(repo, "add", "-A")
    assert check_staged_decision_deps(repo) == []
    _fail_git(monkeypatch, "show", ":docs/features/base/decision-history/base-decision-history.md")
    (found,) = check_staged_decision_deps(repo)
    assert found.level == "nice" and "fatal: synthetic" in found.message and "staged decisions were not checked" in found.message


@pytest.mark.parametrize("damage", ["tree", "page", "branch", "HEAD"])
def test_a_damaged_repository_is_no_new_repository(repo, damage):
    _log(repo, [B, A])
    _commit(repo)
    _log(repo, [B, CHANGED])
    if damage == "tree":
        _object(repo, "HEAD:docs/features/demo").unlink()
    elif damage == "page":
        _object(repo, f"HEAD:{PAGE}").unlink()
    elif damage == "branch":
        (ref,) = (repo / ".git/refs/heads").iterdir()
        ref.write_text("garbage\n", encoding="utf-8")
    else:
        (repo / ".git/HEAD").write_text("garbage\n", encoding="utf-8")
    (message,) = _messages(repo)
    assert "not compared with the last commit" in message


def test_the_commit_gate_says_why_it_could_not_compare(repo):
    _log(repo, [B, A])
    _commit(repo)
    page = _object(repo, f"HEAD:{PAGE}")
    _log(repo, [B, CHANGED])
    _git(repo, "add", "-A")
    page.unlink()
    result = _gate(repo)
    assert result.returncode == 0
    assert "git show" in result.stderr and "not compared with the last commit" in result.stderr


@pytest.mark.parametrize("ref", ["HEAD", ""])
def test_without_a_git_program_the_read_fails_by_name(repo, monkeypatch, ref):
    monkeypatch.setenv("PATH", "")
    with pytest.raises(decision_deps.GitReadError, match="git ls-"):
        texts_in_git(repo, ref)


def test_bytes_that_are_no_utf8_do_not_stop_the_check(repo):
    _log(repo, [B, A])
    page = repo / PAGE
    page.write_bytes(page.read_bytes() + b"\n\xe9\n")
    odd = Path(os.fsdecode(os.fsencode(page.parent) + b"/\xe9.md"))
    try:
        odd.write_text("only here", encoding="utf-8")
    except OSError:
        pytest.skip("this file system takes only UTF-8 names")
    _commit(repo)
    assert _messages(repo) == []
    _object(repo, "HEAD:" + str(odd.relative_to(repo))).unlink()
    (message,) = _messages(repo)
    assert "\ufffd.md" in message and message.encode("utf-8")  # it can be printed


def test_a_repository_without_a_commit_has_no_baseline_and_no_error(repo):
    _log(repo, [B, A])
    _git(repo, "add", "-A")
    assert texts_in_git(repo, "HEAD") == {}
    assert _messages(repo) == [] and check_staged_decision_deps(repo) == []
    _commit(repo)
    _git(repo, "checkout", "-q", "--orphan", "new")
    _log(repo, [B, CHANGED])
    assert texts_in_git(repo, "HEAD") == {} and _messages(repo) == []


def test_a_commit_without_the_folder_or_the_page_is_read_as_it_is(repo):
    (repo / "README.md").write_text("x\n", encoding="utf-8")
    _commit(repo)
    _log(repo, [B, A])
    assert texts_in_git(repo, "HEAD") == {} and _messages(repo) == []
    _commit(repo)
    _log(repo, [A], feature="later")
    assert list(texts_in_git(repo, "HEAD")) == [PAGE] and _messages(repo) == []


def test_an_empty_page_in_git_is_empty_text(repo):
    _log(repo, [B, A])
    (repo / PAGE).write_text("", encoding="utf-8")
    _commit(repo)
    assert texts_in_git(repo, "HEAD") == texts_in_git(repo, "") == {PAGE: ""}
    _log(repo, [B, A])
    assert _messages(repo) == []


def test_the_commit_msg_hook_runs_the_warning():
    hook = (ROOT / "tools/git-hooks/commit-msg").read_text(encoding="utf-8")
    assert 'python3 "$gates" deps "$1" || true' in hook
