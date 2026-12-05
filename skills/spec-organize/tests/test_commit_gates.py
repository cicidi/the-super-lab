"""TST-AE: the commit gates stop a spec commit that lacks a map or a review line (ARD-CQ)."""

import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[3] / "tools/check_commit_gates.py"
DOC = "docs/features/demo/features/sub/design/sub-design.md"
MAP = "raw/state/wayfinder/map.md"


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


def _review(repo: Path, message: str) -> subprocess.CompletedProcess:
    msg = repo / "MSG"
    msg.write_text(message, encoding="utf-8")
    return _gate(repo, "review", str(msg))


def test_commit_without_spec_docs_passes_both_gates(repo):
    _stage(repo, "tools/x.py")
    _stage(repo, "docs/features/demo/raw/review/notes.md")
    assert _gate(repo, "map").returncode == 0
    assert _review(repo, "fix: tool\n").returncode == 0


def test_spec_doc_without_map_is_stopped(repo):
    _stage(repo, DOC)
    result = _gate(repo, "map")
    assert result.returncode == 1
    assert DOC in result.stderr


@pytest.mark.parametrize(
    "map_path",
    [f"docs/features/demo/features/sub/{MAP}", f"docs/features/demo/{MAP}"],
)
def test_map_of_the_feature_or_a_parent_passes(repo, map_path):
    _stage(repo, DOC)
    _write(repo, map_path)
    assert _gate(repo, "map").returncode == 0


@pytest.mark.parametrize("map_path", [f"docs/features/other/{MAP}", "docs/state/wayfinder-working-name/map.md"])
def test_map_of_another_feature_or_an_unnamed_effort_does_not_count(repo, map_path):
    _stage(repo, DOC)
    _write(repo, map_path)
    assert _gate(repo, "map").returncode == 1


def test_map_without_the_header_does_not_count(repo):
    _stage(repo, DOC)
    _write(repo, f"docs/features/demo/{MAP}", "")
    assert _gate(repo, "map").returncode == 1


def test_non_ascii_file_name_is_checked(repo):
    _stage(repo, "docs/features/demo/design/设计.md")
    assert _gate(repo, "map").returncode == 1
    assert _review(repo, "docs: change\n").returncode == 1


def test_deleting_a_spec_doc_is_checked(repo):
    _stage(repo, DOC)
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "add"], cwd=repo, check=True)
    subprocess.run(["git", "rm", "-q", DOC], cwd=repo, check=True)
    assert _gate(repo, "map").returncode == 1
    assert _review(repo, "docs: remove\n").returncode == 1


BASE = '---\nfeature: demo\nversion: "1.0.1"\n---\nbody\n-- a dashed line\nversion: 7\n'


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
    assert _gate(repo, "map").returncode == 0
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
    assert _gate(repo, "map").returncode == 1
    assert _review(repo, "build: stamp\n").returncode == 1


def test_a_new_file_holding_only_a_version_line_is_checked(repo):
    _stage(repo, "tools/x.py")
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "init"], cwd=repo, check=True)
    path = repo / DOC
    path.parent.mkdir(parents=True)
    path.write_text('version: "1.0.1"\n', encoding="utf-8")
    subprocess.run(["git", "add", DOC], cwd=repo, check=True)
    assert _gate(repo, "map").returncode == 1


def test_a_leftover_rebase_head_file_does_not_switch_the_gates_off(repo):
    _stage(repo, DOC)
    (repo / ".git" / "REBASE_HEAD").write_text("0" * 40 + "\n", encoding="utf-8")
    assert _gate(repo, "map").returncode == 1
    (repo / ".git" / "rebase-merge").mkdir()
    assert _gate(repo, "map").returncode == 0


def test_spec_doc_without_review_line_is_stopped(repo):
    _stage(repo, DOC)
    result = _review(repo, "docs: change\n\nbody\n# Spec-Review: skipped by user\n")
    assert result.returncode == 1
    assert "Spec-Review:" in result.stderr


def test_review_line_passes_when_skipped_or_report_exists(repo):
    _stage(repo, DOC)
    _write(repo, "docs/features/demo/raw/review/report.md")
    assert _review(repo, "docs: change\n\nSpec-Review: skipped by user\n").returncode == 0
    assert _review(repo, "docs: change\n\nSpec-Review: docs/features/demo/raw/review/report.md\n").returncode == 0


@pytest.mark.parametrize("value", ["docs/features/demo/raw/review/none.md", "README.md", "/etc/hostname"])
def test_review_line_that_names_no_review_report_is_stopped(repo, value):
    _stage(repo, DOC)
    _write(repo, "README.md")
    assert _review(repo, f"docs: change\n\nSpec-Review: {value}\n").returncode == 1
