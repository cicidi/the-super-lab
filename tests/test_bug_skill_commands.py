"""The commands of skills/bug/SKILL.md, run as written with a stand-in for gh."""
import os
import re
import subprocess
from pathlib import Path

import pytest
import yaml

SKILL = (Path(__file__).resolve().parents[1] / "skills/bug/SKILL.md").read_text(encoding="utf-8")
BLOCKS = [re.sub(r"(?m)^   ", "", b) for b in re.findall(r"(?ms)^ *```(?:bash|yaml)\n(.*?)^ *```", SKILL)]


def test_the_text_of_an_issue_is_never_run(tmp_path):
    """An issue's text holds code in backticks. Between double quotes the shell ran it."""
    said = {"title": "fix: `touch ran` fails for $HOME", "body": "Run `touch ran`, see $(touch ran).\nIt costs $5, \"quoted\", don't."}
    for name, text in said.items():
        (tmp_path / name).write_text(text, encoding="utf-8")
    gh = tmp_path / "gh"
    gh.write_text('#!/bin/sh\nwhile [ $# -gt 0 ]; do\n  case $1 in\n    --title) printf %s "$2" > got-title;;\n'
                  '    --body) printf %s "$2" > got-body;;\n    --body-file) cat "$2" > got-body;;\n  esac\n  shift\ndone\n')
    gh.chmod(0o755)
    command = next(b for b in BLOCKS if "gh issue create" in b)
    values = {"owner": "o", "repo": "r", "labels": "bug", "dir": str(tmp_path), **said}
    command = re.sub(r"\{(\w+)\}", lambda m: values[m[1]], command)
    subprocess.run(["bash", "-c", command], cwd=tmp_path, check=True, env={**os.environ, "PATH": f"{tmp_path}:{os.environ['PATH']}"})
    assert not (tmp_path / "ran").exists()
    assert (tmp_path / "got-title").read_text() == said["title"] and (tmp_path / "got-body").read_text() == said["body"]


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
