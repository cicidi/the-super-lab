"""The commands of skills/github-issue-reporter/SKILL.md that write, run as written with a stand-in for gh."""
import os
import re
import subprocess
from pathlib import Path

import pytest

SKILL = (Path(__file__).resolve().parents[1] / "skills/github-issue-reporter/SKILL.md").read_text(encoding="utf-8")
BLOCKS = [re.sub(r"(?m)^   ", "", b) for b in re.findall(r"(?ms)^ *```bash\n(.*?)^ *```", SKILL)]
SAID = {"title": "fix: `touch ran` fails for $HOME", "body": "Run `touch ran`, see $(touch ran).\nIt costs $5, \"quoted\", don't."}


def run(command, tmp_path):
    """Fill in the placeholders and run it; the stand-in keeps the title, the body and the arguments."""
    for name, text in SAID.items():
        (tmp_path / name).write_text(text, encoding="utf-8")
    gh = tmp_path / "gh"
    gh.write_text('#!/bin/sh\necho "$@" >> got-args\nwhile [ $# -gt 0 ]; do\n  case $1 in\n    --title) printf %s "$2" > got-title;;\n'
                  '    --body-file) cat "$2" > got-body;;\n  esac\n  shift\ndone\n')
    gh.chmod(0o755)
    values = {"owner": "o", "repo": "r", "labels": "bug", "n": "7", "dir": str(tmp_path)}
    command = re.sub(r"\{(\w+)\}", lambda m: values[m[1]], command)
    subprocess.run(["bash", "-c", command], cwd=tmp_path, check=True, env={**os.environ, "PATH": f"{tmp_path}:{os.environ['PATH']}"})
    assert not (tmp_path / "ran").exists()
    assert (tmp_path / "got-body").read_text() == SAID["body"]
    return (tmp_path / "got-args").read_text()


def test_the_text_of_an_issue_is_never_run(tmp_path):
    """An issue's text holds code in backticks. Between double quotes the shell would run it."""
    run(next(b for b in BLOCKS if "gh issue create" in b), tmp_path)
    assert (tmp_path / "got-title").read_text() == SAID["title"]


@pytest.mark.parametrize("command", ["gh issue edit", "gh issue comment"])
def test_a_change_goes_to_the_named_issue(tmp_path, command):
    line = next(li for b in BLOCKS for li in b.splitlines() if li.startswith(command))
    assert run(line, tmp_path).startswith(f"{command.removeprefix('gh ')} 7 --repo o/r ")


def test_nothing_in_the_skill_opens_a_pull_request():
    assert not re.search(r"gh pr (create|merge)|git (push|commit)", SKILL)
