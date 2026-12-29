"""The commands of skills/bug/SKILL.md, run as written."""
import os
import re
import subprocess
from pathlib import Path

import pytest
import yaml

SKILL = (Path(__file__).resolve().parents[1] / "skills/bug/SKILL.md").read_text(encoding="utf-8")
BLOCKS = [re.sub(r"(?m)^   ", "", b) for b in re.findall(r"(?ms)^ *```(?:bash|yaml)\n(.*?)^ *```", SKILL)]


def test_a_trace_holds_any_words_of_the_user():
    block = next(b for b in BLOCKS if "correction:" in b)
    quote = "no: don't do that # again"
    trace = yaml.safe_load(re.sub(r"<what the user said>", lambda _: quote, block))[0]
    assert trace["correction"].strip() == quote


@pytest.mark.parametrize("folder", [".ww", ".coworker"])
def test_the_corrections_walter_worker_keeps_are_counted(tmp_path, folder):
    block = next(b for b in BLOCKS if "analytics/traces" in b)
    count = lambda: subprocess.run(["bash", "-c", block], env={**os.environ, "HOME": str(tmp_path)}, capture_output=True, text=True)  # noqa: E731
    assert "correction-" not in count().stdout
    kept = tmp_path / folder / "analytics/traces"
    kept.mkdir(parents=True)
    if folder == ".ww":
        (tmp_path / ".ww/.walter-worker").touch()
        (tmp_path / ".coworker").symlink_to(".ww")  # as the move leaves it: nothing is counted twice
    (kept / "correction-20261226-180527.md").write_text("x")
    (kept / "correction-20261225-180527.md").write_text("x")
    said = count().stdout
    assert "correction-20261226-180527.md" in said and "correction-20261225" not in said and "2" in said.split()


@pytest.mark.parametrize("rule", [
    "Never move or remove a block in another file",
    "is the same file, not a second one",
    "whether git shares it",
    "each old rule of that block that would be dropped",
    "Keep an old rule that has no trace on this machine",
    "Write only after a yes",
])
def test_heal_does_not_touch_the_rules_of_the_user_unseen(rule):
    """The steps are text for an agent, so the test can only see that they are there (bug DSGN-H)."""
    steps = " ".join(SKILL.split("### Phase C2")[1].split("\n## ")[0].split())
    assert rule in steps
    assert "remove it there" not in steps


def test_the_command_says_whether_git_shares_the_file(tmp_path):
    block = next(b for b in BLOCKS if "ls-files" in b)
    subprocess.run(["git", "init", "-q", tmp_path], check=True)
    (tmp_path / ".gitignore").write_text("CLAUDE.md\n")
    for name, said in (("AGENTS.md", "shared"), ("CLAUDE.md", "private")):
        (tmp_path / name).write_text("x")
        run = subprocess.run(["bash", "-c", block.replace("<file>", name)], cwd=tmp_path, capture_output=True, text=True)
        assert run.stdout.strip() == said
    subprocess.run(["git", "add", "-f", "CLAUDE.md"], cwd=tmp_path, check=True)  # tracked although it is ignored
    assert subprocess.run(["bash", "-c", block.replace("<file>", "CLAUDE.md")], cwd=tmp_path, capture_output=True, text=True).stdout.strip() == "shared"
