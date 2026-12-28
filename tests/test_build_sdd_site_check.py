"""`build_sdd_site.py --check` names what a build would change and writes nothing."""
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools/build_sdd_site.py"
PAGES = "docs/book/html"


def build(repo: Path, *args: str) -> tuple[int, list[str]]:
    run = subprocess.run([sys.executable, str(SCRIPT), *args], cwd=repo, capture_output=True, text=True)
    return run.returncode, run.stdout.splitlines() + run.stderr.splitlines()


def named(repo: Path) -> tuple[int, list[str]]:
    code, lines = build(repo, "--check")
    return code, [line for line in lines if "\t" in line]


def git(repo: Path, *args: str) -> None:
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=repo, check=True, capture_output=True)


@pytest.fixture
def repo(tmp_path):
    root = tmp_path / "repo"
    for kind in ("prd", "design"):
        doc = root / f"docs/features/demo/{kind}/demo-{kind}.md"
        doc.parent.mkdir(parents=True)
        doc.write_text(f"---\nfeature: demo\ntype: {kind}\nstate: draft\n---\n\n# Demo {kind}\n\nOne.\n", encoding="utf-8")
    git(tmp_path, "init", "-q", str(root))
    assert build(root)[0] == 0
    return root


def test_a_fresh_build_and_a_fresh_clone_with_other_file_times_are_up_to_date(repo, tmp_path):
    assert build(repo, "--check") == (0, ["ok: docs/book/html is what a build writes now"])
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "x")
    git(tmp_path, "clone", "-q", str(repo), "clone")
    for path in (tmp_path / "clone/docs/features").rglob("*.md"):
        os.utime(path, (4e9, 4e9))
    assert named(tmp_path / "clone") == (0, [])


def test_a_changed_a_deleted_and_a_new_document_name_their_pages_and_nothing_is_written(repo):
    prd = repo / "docs/features/demo/prd/demo-prd.md"
    prd.write_text(prd.read_text(encoding="utf-8").replace("One.", "Two."), encoding="utf-8")
    assert named(repo) == (1, [f"stale\t{PAGES}/demo/prd/demo-prd.html"])
    (repo / "docs/features/demo/design/demo-design.md").rename(repo / "docs/features/demo/design/demo-design-new.md")
    before = {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in repo.rglob("*") if p.is_file() and ".git" not in p.parts}
    code, lines = named(repo)
    assert code == 1
    assert {f"missing\t{PAGES}/demo/design/demo-design-new.html", f"left over\t{PAGES}/demo/design/demo-design.html"} <= set(lines)
    assert before == {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in repo.rglob("*") if p.is_file() and ".git" not in p.parts}


def test_another_build_number_is_not_stale(repo):
    build(repo)
    assert (repo / PAGES / "build-version.txt").read_text(encoding="utf-8") == "2\n"
    (repo / PAGES / "build-version.txt").write_text("7\n", encoding="utf-8")
    assert named(repo) == (0, [])


def test_the_reader_is_covered_in_a_repository_with_the_sdd_spec(tmp_path):
    repo = tmp_path / "sdd"
    shutil.copytree(ROOT / "docs/features/spec-driven-development", repo / "docs/features/spec-driven-development", ignore=shutil.ignore_patterns("raw"))
    git(tmp_path, "init", "-q", str(repo))
    build(repo)
    build(repo)  # a document names build-version.txt, which is a link only once the first build has made that file
    git(repo, "add", "docs/features")
    git(repo, "commit", "-qm", "another revision")
    assert named(repo) == (0, [])
    reader = repo / PAGES / "spec-driven-development/spec-driven-development-reader.html"
    reader.write_text(reader.read_text(encoding="utf-8") + "x", encoding="utf-8")
    assert named(repo) == (1, [f"stale\t{reader.relative_to(repo).as_posix()}"])
