"""TST-AE: the commit gates stop a spec commit that lacks a Tracker or a review line (ARD-CQ, ARD-CT)."""

import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[3] / "tools/check_commit_gates.py"
DOC = "docs/features/demo/features/sub/design/sub-design.md"
OK = "docs: change\n\nTracker: cicidi/agent-job-tracker#1\nSpec-Review: skipped by user\n"


@pytest.fixture
def repo(tmp_path):
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    return tmp_path


def _stage(repo: Path, rel: str) -> None:
    path = repo / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("x\n", encoding="utf-8")
    subprocess.run(["git", "add", "-f", rel], cwd=repo, check=True)


def _write(repo: Path, rel: str, text: str = "phase: Converge\n") -> None:
    path = repo / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _gate(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=repo, capture_output=True, text=True)


def _msg(repo: Path, gate: str, message: str) -> subprocess.CompletedProcess:
    msg = repo / "MSG"
    msg.write_text(message, encoding="utf-8")
    return _gate(repo, gate, str(msg))


def _review(repo: Path, message: str) -> subprocess.CompletedProcess:
    return _msg(repo, "review", message)


def _tracker(repo: Path, message: str) -> subprocess.CompletedProcess:
    return _msg(repo, "tracker", message)


def test_commit_without_spec_docs_passes_both_gates(repo):
    _stage(repo, "tools/x.py")
    _stage(repo, "docs/features/demo/raw/review/notes.md")
    assert _tracker(repo, "fix: tool\n").returncode == 0
    assert _review(repo, "fix: tool\n").returncode == 0


def test_spec_doc_without_tracker_line_is_stopped(repo):
    _stage(repo, DOC)
    result = _tracker(repo, "docs: change\n\n# Tracker: cicidi/agent-job-tracker#1\n")
    assert result.returncode == 1
    assert "Tracker:" in result.stderr


@pytest.mark.parametrize(
    "value",
    ["cicidi/agent-job-tracker#1", "#12", "https://github.com/cicidi/agent-job-tracker/issues/12",
     "https://github.com/cicidi/agent-job-tracker/issues/12#issuecomment-345", "SDD-12"],
)
def test_tracker_line_with_an_issue_reference_passes(repo, value):
    _stage(repo, DOC)
    assert _tracker(repo, f"docs: change\n\nTracker: {value}\n").returncode == 0


def test_tracker_line_with_an_existing_local_file_passes(repo):
    _stage(repo, DOC)
    _write(repo, ".scratch/sdd/map.md")
    assert _tracker(repo, "docs: change\n\nTracker: local:.scratch/sdd/map.md\n").returncode == 0


@pytest.mark.parametrize("value", ["~/.coworker/tracker/sdd/map.md", "$HOME_ABS/.coworker/tracker/sdd/map.md"])
def test_tracker_line_with_a_file_in_the_local_tracker_passes(repo, tmp_path, monkeypatch, value):
    """The local tracker lives in ~/.coworker/tracker/, outside every repo (walter-worker DSGN-E)."""
    home = tmp_path / "home"
    monkeypatch.setenv("HOME", str(home))
    (home / ".coworker/tracker/sdd").mkdir(parents=True)
    (home / ".coworker/tracker/sdd/map.md").write_text("x\n", encoding="utf-8")
    _stage(repo, DOC)
    value = value.replace("$HOME_ABS", str(home))
    assert _tracker(repo, f"docs: change\n\nTracker: local:{value}\n").returncode == 0


@pytest.mark.parametrize("value", ["~/.coworker/tracker/sdd/none.md", "~/.coworker/other.md", "~/.coworker/tracker/../x.md"])
def test_tracker_line_outside_or_missing_in_the_local_tracker_is_stopped(repo, tmp_path, monkeypatch, value):
    home = tmp_path / "home"
    monkeypatch.setenv("HOME", str(home))
    (home / ".coworker/tracker").mkdir(parents=True)
    (home / ".coworker/other.md").write_text("x\n", encoding="utf-8")
    (home / ".coworker/x.md").write_text("x\n", encoding="utf-8")
    _stage(repo, DOC)
    assert _tracker(repo, f"docs: change\n\nTracker: local:{value}\n").returncode == 1


@pytest.mark.parametrize("value", ["local:.scratch/none.md", "local:/etc/hostname", "local:", "see map", "#", "local:../outside.md"])
def test_tracker_line_that_names_nothing_is_stopped(repo, value):
    _stage(repo, DOC)
    (repo.parent / "outside.md").write_text("x\n", encoding="utf-8")
    assert _tracker(repo, f"docs: change\n\nTracker: {value}\n").returncode == 1


def test_a_local_map_file_alone_no_longer_passes(repo):
    """The old gate looked for raw/state/wayfinder/map.md; ARD-CT replaced it with the Tracker: line."""
    _stage(repo, DOC)
    _write(repo, "docs/features/demo/raw/state/wayfinder/map.md")
    assert _tracker(repo, "docs: change\n").returncode == 1


def test_commit_msg_hook_runs_both_gates(repo):
    _stage(repo, DOC)
    hook = SCRIPT.parent / "git-hooks/commit-msg"
    (repo / "tools").mkdir(exist_ok=True)
    (repo / "tools/check_commit_gates.py").write_text(SCRIPT.read_text(encoding="utf-8"), encoding="utf-8")
    msg = repo / "MSG"
    for text, code in [(OK, 0), ("docs: change\n\nSpec-Review: skipped by user\n", 1),
                       ("docs: change\n\nTracker: cicidi/agent-job-tracker#1\n", 1)]:
        msg.write_text(text, encoding="utf-8")
        result = subprocess.run(["bash", str(hook), str(msg)], cwd=repo, capture_output=True, text=True)
        assert result.returncode == code, text + result.stderr


def test_non_ascii_file_name_is_checked(repo):
    _stage(repo, "docs/features/demo/design/设计.md")
    assert _tracker(repo, "docs: change\n").returncode == 1
    assert _review(repo, "docs: change\n").returncode == 1


def test_deleting_a_spec_doc_is_checked(repo):
    _stage(repo, DOC)
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "add"], cwd=repo, check=True)
    subprocess.run(["git", "rm", "-q", DOC], cwd=repo, check=True)
    assert _tracker(repo, "docs: change\n").returncode == 1
    assert _review(repo, "docs: remove\n").returncode == 1


BASE = '---\nfeature: demo\nversion: "1.0.1"\n---\nbody\n-- a dashed line\nversion: 7\n'


@pytest.mark.parametrize("change", ["to another ending", "into raw/", "into a link"])
def test_a_spec_doc_that_stops_being_one_is_checked(repo, change):
    """git names only the new path of a renamed file, and a link in place of a file is a change of its type."""
    _write(repo, DOC, "a document that is long enough for git to see a rename\n" * 5)
    _git(repo, "add", "-f", DOC)
    _git(repo, "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "init")
    if change == "into a link":
        (repo / DOC).unlink()
        (repo / DOC).symlink_to("elsewhere.md")
        _git(repo, "add", "-f", DOC)
    else:
        new = DOC.replace(".md", ".txt") if change == "to another ending" else "docs/features/demo/raw/old.md"
        (repo / new).parent.mkdir(parents=True, exist_ok=True)
        _git(repo, "mv", DOC, new)
    assert _tracker(repo, "docs: move\n").returncode == 1
    assert _review(repo, "docs: move\n").returncode == 1


def _commit_then_stage(repo: Path, staged: str) -> None:
    doc = repo / DOC
    doc.parent.mkdir(parents=True)
    doc.write_text(BASE, encoding="utf-8")
    subprocess.run(["git", "add", DOC], cwd=repo, check=True)
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "add"], cwd=repo, check=True)
    doc.write_text(staged, encoding="utf-8")
    subprocess.run(["git", "add", DOC], cwd=repo, check=True)


def test_a_version_stamp_alone_is_not_a_spec_change(repo):
    _commit_then_stage(repo, BASE.replace('"1.0.1"', '"1.0.2"'))
    assert _tracker(repo, "docs: change\n").returncode == 0
    assert _review(repo, "build: stamp\n").returncode == 0


@pytest.mark.parametrize(
    "staged",
    [
        BASE.replace('"1.0.1"', '"1.0.2"').replace("body\n", "body changed\n"),  # stamp plus a body change
        BASE.replace("version: 7", "version: 8"),  # a body line that starts with version:
        BASE.replace('"1.0.1"', '"1.0.2" and more text'),  # text after the version value
        BASE.replace('"1.0.1"', '"1.0.2"').replace("-- a dashed line\n", ""),  # stamp plus a deleted `--` line
    ],
)
def test_a_version_stamp_with_any_other_change_is_checked(repo, staged):
    _commit_then_stage(repo, staged)
    assert _tracker(repo, "docs: change\n").returncode == 1
    assert _review(repo, "build: stamp\n").returncode == 1


def test_a_new_file_holding_only_a_version_line_is_checked(repo):
    _stage(repo, "tools/x.py")
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "init"], cwd=repo, check=True)
    path = repo / DOC
    path.parent.mkdir(parents=True)
    path.write_text('version: "1.0.1"\n', encoding="utf-8")
    subprocess.run(["git", "add", DOC], cwd=repo, check=True)
    assert _tracker(repo, "docs: change\n").returncode == 1


def test_a_leftover_rebase_head_file_does_not_switch_the_gates_off(repo):
    _stage(repo, DOC)
    (repo / ".git" / "REBASE_HEAD").write_text("0" * 40 + "\n", encoding="utf-8")
    assert _tracker(repo, "docs: change\n").returncode == 1
    (repo / ".git" / "rebase-merge").mkdir()
    assert _tracker(repo, "docs: change\n").returncode == 0


def test_spec_doc_without_review_line_is_stopped(repo):
    _stage(repo, DOC)
    result = _review(repo, "docs: change\n\nbody\n# Spec-Review: skipped by user\n")
    assert result.returncode == 1
    assert "Spec-Review:" in result.stderr


PLAN = "---\ntype: {}\n---\n# Plan\n\n{}\n\n## Change Log\n"
IMPL = PLAN.format("impl-plan", "## IMPL-A — One\n\nBuild it.\n\n## IMPL-B — Two\n\n**状态：** 进行中\n\nBuild more.\n\n```\nStatus: todo\n```")
TEST = PLAN.format("test-plan", "| ID | Case | Result |\n|---|---|---|\n| **TST-A** | One | not run |\n| **TST-B** | Two \\| three | |\n\n### TST-C — Three\n\nLook.")


def _commit_then_change(repo: Path, kind: str, old: str, new: str) -> None:
    path = repo / f"docs/features/demo/{kind}/demo-{kind}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    for text in (old, new):
        path.write_text(text, encoding="utf-8")
        _git(repo, "add", "-A")
        if text is old:
            _git(repo, "commit", "-qm", "add")


@pytest.mark.parametrize("kind, old, new", [
    ("impl-plan", IMPL, IMPL.replace("进行中", "已完成 2026-12-14（abc1234）")),
    ("impl-plan", IMPL, IMPL.replace("One\n\n", "One\n\n**状态：** 进行中\n\n")),  # the first mark of a task
    ("test-plan", TEST, TEST.replace("not run", "pass 2026-12-14").replace("three | |", "three | fail 2026-12-14: no data |")),
    ("test-plan", TEST, TEST.replace("Look.", "Look.\n\n结果：通过 2026-12-14")),
])
def test_marks_alone_need_a_tracker_line_and_no_review(repo, kind, old, new):
    _commit_then_change(repo, kind, old, new)
    assert _review(repo, "docs: marks\n").returncode == 0
    assert _tracker(repo, "docs: marks\n").returncode == 1


@pytest.mark.parametrize("kind, old, new", [
    ("impl-plan", IMPL, IMPL.replace("进行中", "已完成 2026-12-14（abc1234）").replace("Build it.", "Build that.")),
    ("impl-plan", IMPL, IMPL.replace("进行中", "差不多了")),  # no mark of DSGN-E
    ("impl-plan", IMPL, IMPL.replace("Build more.", "Build more.\n\nStatus: todo")),  # a second one is text
    ("impl-plan", IMPL, IMPL.replace("Status: todo", "Status: done 2026-12-14 (x)")),  # an example in a code block
    ("test-plan", TEST, TEST.replace("not run", "pass 2026-12-14").replace("| One |", "| Other |")),
    ("test-plan", TEST, TEST.replace("not run", "fine")),
    ("test-plan", TEST, TEST.replace("| **TST-A** | One | not run |\n", "")),
    ("design", IMPL.replace("impl-plan", "design"), IMPL.replace("impl-plan", "design").replace("进行中", "未开始")),
])
def test_any_other_change_still_needs_a_review(repo, kind, old, new):
    _commit_then_change(repo, kind, old, new)
    assert _review(repo, "docs: marks\n").returncode == 1


def test_marks_beside_another_changed_document_need_a_review(repo):
    _commit_then_change(repo, "impl-plan", IMPL, IMPL.replace("进行中", "已完成 2026-12-14（abc1234）"))
    _stage(repo, DOC)
    assert _review(repo, "docs: marks\n").returncode == 1


def test_review_line_passes_when_skipped_or_report_exists(repo):
    _stage(repo, DOC)
    _write(repo, "docs/features/demo/raw/review/report.md")
    assert _review(repo, "docs: change\n\nSpec-Review: skipped by user\n").returncode == 0
    assert _review(repo, "docs: change\n\nSpec-Review: docs/features/demo/raw/review/report.md\n").returncode == 0


@pytest.mark.parametrize("value", ["docs/features/demo/raw/review/none.md", "README.md", "/etc/hostname", "../raw/review/other.md"])
def test_review_line_that_names_no_review_report_is_stopped(repo, value):
    _stage(repo, DOC)
    _write(repo, "README.md")
    _write(repo, "../raw/review/other.md")
    assert _review(repo, f"docs: change\n\nSpec-Review: {value}\n").returncode == 1


# ── a hook in a linked worktree hands GIT_DIR to everything it starts ────────


def _git(cwd: Path, *args: str) -> str:
    out = subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
                         cwd=cwd, check=True, capture_output=True, text=True)
    return out.stdout.strip()


@pytest.fixture
def linked(tmp_path):
    """A repository with one linked worktree; returns (main checkout, worktree, the worktree's git dir)."""
    main, side = tmp_path / "main", tmp_path / "side"
    subprocess.run(["git", "init", "-q", str(main)], check=True)
    _git(main, "commit", "-q", "--allow-empty", "-m", "init")
    _git(main, "worktree", "add", "-q", str(side), "-b", "side")
    return main, side, main / ".git" / "worktrees" / "side"


def test_the_tests_leave_alone_the_repository_git_dir_points_at(linked):
    """Run one of the tests above the way a hook in a linked worktree would."""
    import os

    main, side, git_dir = linked
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", __file__,
         "-k", "test_deleting_a_spec_doc_is_checked"],
        env={**os.environ, "GIT_DIR": str(git_dir)}, capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert _git(main, "config", "core.bare") == "false"
    assert _git(side, "log", "--format=%s") == "init"
    assert _git(main, "status", "--short") == ""


def test_pre_push_does_not_pass_git_dir_on(linked, tmp_path):
    """The hook checks out the pushed commit elsewhere and runs tests there. They must not inherit GIT_DIR."""
    import os

    main, side, git_dir = linked
    probe = side / "skills/spec-organize/tests/test_judge_freshness.py"
    probe.parent.mkdir(parents=True)
    probe.write_text(
        "import os\n\n\ndef test_probe():\n"
        "    open(os.environ['PROBE_OUT'], 'w').write(os.environ.get('GIT_DIR', 'unset'))\n",
        encoding="utf-8",
    )
    _git(side, "add", "-f", ".")
    _git(side, "commit", "-q", "-m", "probe")
    sha = _git(side, "rev-parse", "HEAD")
    out = tmp_path / "probe.txt"
    hook = Path(__file__).resolve().parents[3] / "tools/git-hooks/pre-push"
    result = subprocess.run(
        ["bash", str(hook), "origin", "nowhere"], cwd=side, text=True, capture_output=True,
        input=f"refs/heads/side {sha} refs/heads/side {'0' * 40}\n",
        env={**os.environ, "GIT_DIR": str(git_dir), "PROBE_OUT": str(out)},
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert out.read_text(encoding="utf-8") == "unset"
    assert _git(main, "config", "core.bare") == "false"
