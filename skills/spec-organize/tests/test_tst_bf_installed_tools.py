"""TST-BF: the installed scripts check and build the repository they are run in (ARD-CP, ARD-DU)."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
CLEAN = ROOT / "skills/spec-organize/tests/fixtures/pos/clean-feature/docs"
PRD = "docs/features/demo/prd/demo-prd.md"
ENV = {**os.environ, **{f"GIT_{who}_{what}": "t@example.com" for who in ("AUTHOR", "COMMITTER") for what in ("NAME", "EMAIL")},
       "GIT_CONFIG_GLOBAL": os.devnull, "PYTHONDONTWRITEBYTECODE": "1"}


def _run(cwd: Path, *cmd: object) -> subprocess.CompletedProcess:
    return subprocess.run([str(c) for c in cmd], cwd=cwd, capture_output=True, text=True, env=ENV)


def _files(folder: Path) -> list[str]:
    return sorted(p.relative_to(folder).as_posix() for p in folder.rglob("*"))


@pytest.fixture
def plugin(tmp_path):
    """A copy where Claude Code puts a plugin; the space checks the quoting. Its own spec has findings."""
    root = tmp_path / "my home/plugins/cache/market/the-super-lab/v1"
    skip = shutil.ignore_patterns("__pycache__", "runs", "reports", ".pytest_cache")
    for name in ("tools", "skills"):
        shutil.copytree(ROOT / name, root / name, ignore=skip)
    own = root / "docs/features/own/prd/own-prd.md"
    own.parent.mkdir(parents=True)
    own.write_text("# Not the target\n", encoding="utf-8")
    return root


@pytest.fixture
def repo(tmp_path):
    root = tmp_path / "other"
    shutil.copytree(CLEAN, root / "docs")
    _run(tmp_path, "git", "init", "-q", root)
    _run(root, "git", "add", "-A")
    assert _run(root, "git", "commit", "-qm", "start").returncode == 0
    return root


def _commit_spec(repo: Path, *message: str) -> subprocess.CompletedProcess:
    with (repo / PRD).open("a", encoding="utf-8") as f:
        f.write("\nMore.\n")
    _run(repo, "git", "add", "-A")
    return _run(repo, "git", "commit", *(a for m in message for a in ("-m", m)))


@pytest.mark.parametrize("args", [(), ("docs/features",), ("docs/features/demo",)])
def test_the_checker_checks_the_repository_it_is_run_in(plugin, repo, args):
    check = (sys.executable, plugin / "tools/run_spec_checks.py", *args)
    good = _run(repo, *check)
    assert (good.returncode, "# findings: 0" in good.stdout) == (0, True), good.stdout + good.stderr
    bad = repo / PRD
    bad.write_text(bad.read_text(encoding="utf-8").replace("PRD-A", "PRD-1"), encoding="utf-8")
    (repo / "docs/INDEX.md").write_text("# Index\n", encoding="utf-8")
    result = _run(repo, *check)
    assert result.returncode == 1
    assert "PRD-1" in result.stdout and "index_book\tfeatures/demo/prd/demo-prd.md" in result.stdout
    assert "own-prd" not in result.stdout


def test_without_an_argument_a_subfolder_and_a_folder_without_specs(plugin, repo, tmp_path):
    check = (sys.executable, plugin / "tools/run_spec_checks.py")
    assert _run(repo / "docs", *check).returncode == 0
    empty = tmp_path / "empty"
    empty.mkdir()
    nothing = _run(empty, *check)
    assert nothing.returncode == 1 and "missing:" in nothing.stderr


def test_the_site_is_built_in_the_repository_not_in_the_plugin(plugin, repo, tmp_path):
    before = _files(plugin)
    done = _run(repo, sys.executable, plugin / "tools/build_sdd_site.py")
    assert done.returncode == 0, done.stderr
    assert (repo / "docs/book/html/demo/prd/demo-prd.html").is_file()
    assert _run(repo, sys.executable, plugin / "tools/check_site_reachable.py").returncode == 0
    assert _run(repo, sys.executable, plugin / "tools/run_spec_checks.py").returncode == 0
    empty = tmp_path / "empty"
    empty.mkdir()
    refused = _run(empty, sys.executable, plugin / "tools/build_sdd_site.py")
    assert refused.returncode == 2 and "no docs/features" in refused.stderr
    assert _files(empty) == [] and _files(plugin) == before


def test_the_hook_stops_a_commit_until_it_is_deleted(plugin, repo):
    assert _commit_spec(repo, "docs: before").returncode == 0
    enabled = _run(repo, "bash", plugin / "tools/enable_commit_hook.sh")
    assert enabled.returncode == 0, enabled.stderr
    assert "Already on" in _run(repo, "bash", plugin / "tools/enable_commit_hook.sh").stdout
    refused = _commit_spec(repo, "docs: change", "Spec-Review: skipped by user")
    assert refused.returncode == 1 and "no `Tracker:` line" in refused.stderr
    lines = "Tracker: owner/repo#1\nSpec-Review: skipped by user"
    accepted = _commit_spec(repo, "docs: change", lines)
    assert accepted.returncode == 0, accepted.stderr
    (repo / ".git/hooks/commit-msg").unlink()
    assert _commit_spec(repo, "docs: after").returncode == 0


def test_the_hook_follows_an_update_and_says_when_the_plugin_is_gone(plugin, repo):
    assert _run(repo, "bash", plugin / "tools/enable_commit_hook.sh").returncode == 0
    newer = plugin.rename(plugin.with_name("v2"))
    assert _commit_spec(repo, "docs: change").returncode == 1
    shutil.rmtree(newer)
    gone = _commit_spec(repo, "docs: change")
    assert gone.returncode == 0 and "not installed" in gone.stderr


@pytest.mark.parametrize("own", ["commit-msg", "hooksPath"])
def test_hooks_the_repository_already_has_stay(plugin, repo, own):
    folder = repo / (".git/hooks" if own == "commit-msg" else ".husky")
    folder.mkdir(exist_ok=True)
    if own == "commit-msg":
        (folder / own).write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
    else:
        _run(repo, "git", "config", "core.hooksPath", ".husky")
    before = _files(repo)
    result = _run(repo, "bash", plugin / "tools/enable_commit_hook.sh")
    assert result.returncode == 1 and _files(repo) == before
    if own == "commit-msg":
        assert (folder / own).read_text(encoding="utf-8") == "#!/bin/sh\nexit 0\n"
    # The line it prints works inside the hook the repository has.
    line = next(ln.strip() for ln in result.stderr.splitlines() if ln.strip().startswith("gate="))
    hook = folder / "commit-msg"
    hook.write_text(f"#!/bin/sh\n{line}\nexit 0\n", encoding="utf-8")
    hook.chmod(0o755)
    refused = _commit_spec(repo, "docs: change")
    assert refused.returncode == 1 and "no `Tracker:` line" in refused.stderr
    # After the-super-lab is gone the same line lets every commit pass.
    (plugin / "tools/git-hooks/commit-msg").unlink()
    assert _commit_spec(repo, "docs: change").returncode == 0


def test_the_hook_works_through_a_symlink(plugin, repo):
    (repo / ".git/hooks").mkdir(exist_ok=True)
    (repo / ".git/hooks/commit-msg").symlink_to(plugin / "tools/git-hooks/commit-msg")
    refused = _commit_spec(repo, "docs: change")
    assert refused.returncode == 1 and "no `Tracker:` line" in refused.stderr


def test_the_pre_push_judge_does_nothing_without_judgments(plugin, repo):
    sha = _run(repo, "git", "rev-parse", "HEAD").stdout.strip()
    result = subprocess.run(["bash", str(plugin / "tools/git-hooks/pre-push"), "origin", "nowhere"], cwd=repo, env=ENV,
                            input=f"refs/heads/x {sha} refs/heads/x {'0' * 40}\n", capture_output=True, text=True)
    assert (result.returncode, result.stdout, result.stderr) == (0, "", "")
