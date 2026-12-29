"""The gh commands of skills/github-issue-reporter/SKILL.md, run as written with a stand-in for gh."""
import os
import re
import subprocess
from pathlib import Path

import pytest

SKILL = (Path(__file__).resolve().parents[1] / "skills/github-issue-reporter/SKILL.md").read_text(encoding="utf-8")
TEXT = " ".join(SKILL.split())
BLOCKS = [re.sub(r"(?m)^   ", "", b) for b in re.findall(r"(?ms)^ *```bash\n(.*?)^ *```", SKILL)]
COMMANDS = [li for b in BLOCKS for li in b.replace("\\\n", " ").splitlines()] + re.findall(r"`(gh \w+ \w+ [^`]+)`", SKILL)
CREATE = next(c for c in COMMANDS if c.startswith("gh issue create"))
SAID = {"title": "fix: `touch ran` fails for $HOME", "body": "Run `touch ran`, see $(touch ran).\nIt costs $5, \"quoted\", don't."}
# What `gh <command> --help` lists in the official gh 2.93.0 (2026-05-27), the last one before 2.94.0 brought
# `--blocked-by`. The list is fixed, so the result does not depend on the gh of the machine that runs the test.
OLD_GH = """\
repo view: -b --branch -q --jq --json -t --template -w --web --help
issue list: --app -a --assignee -A --author -q --jq --json -l --label -L --limit --mention -m --milestone -S --search -s --state -t --template -w --web --help -R --repo
issue view: -c --comments -q --jq --json -t --template -w --web --help -R --repo
issue create: -a --assignee -b --body -F --body-file -e --editor -l --label -m --milestone -p --project --recover -T --template -t --title -w --web --help -R --repo
issue edit: --add-assignee --add-label --add-project -b --body -F --body-file -m --milestone --remove-assignee --remove-label --remove-milestone --remove-project -t --title --help -R --repo
issue comment: -b --body -F --body-file --create-if-none --delete-last --edit-last -e --editor -w --web --yes --help -R --repo
label list: -q --jq --json -L --limit --order -S --search --sort -t --template -w --web --help -R --repo
pr list: --app -a --assignee -A --author -B --base -d --draft -H --head -q --jq --json -l --label -L --limit -S --search -s --state -t --template -w --web --help -R --repo
"""
STAND_IN = """#!/bin/sh
known=$(grep "^$1 $2: " flags) || { echo "unknown command: $1 $2" >&2; exit 1; }
for a in "$@"; do
  case $a in -*) case "$known " in *" ${a%%=*} "*) ;; *) echo "unknown flag: $a" >&2; exit 1;; esac;; esac
done
echo "$@" >> got-args
while [ $# -gt 0 ]; do
  case $1 in
    --title) printf %s "$2" > got-title;;
    --body-file) cat "$2" > got-body;;
  esac
  shift
done
"""


def run(command, tmp_path, flags=OLD_GH):
    """Fill in the placeholders and run it; the stand-in knows only `flags`, and keeps the title, the body and the arguments."""
    for name, text in {**SAID, "flags": flags, "gh": STAND_IN}.items():
        (tmp_path / name).write_text(text, encoding="utf-8")
    (tmp_path / "gh").chmod(0o755)
    values = {"owner": "o", "repo": "r", "labels": "bug", "n": "7", "words": "two words", "dir": str(tmp_path)}
    command = re.sub(r"\{(\w+)\}", lambda m: values[m[1]], command.replace("<n>", "7"))
    done = subprocess.run(["bash", "-c", command], cwd=tmp_path, capture_output=True, text=True,
                          env={**os.environ, "PATH": f"{tmp_path}:{os.environ['PATH']}"})
    assert not (tmp_path / "ran").exists()
    return done


def got(tmp_path, what):
    return (tmp_path / f"got-{what}").read_text()


@pytest.mark.parametrize("command", COMMANDS)
def test_an_old_gh_knows_every_flag(tmp_path, command):
    assert command.startswith("gh ")
    done = run(command, tmp_path)
    assert done.returncode == 0, done.stderr


def test_the_text_of_an_issue_is_never_run(tmp_path):
    """An issue's text holds code in backticks. Between double quotes the shell would run it."""
    run(CREATE, tmp_path)
    assert (got(tmp_path, "title"), got(tmp_path, "body")) == (SAID["title"], SAID["body"])


@pytest.mark.parametrize("command", ["gh issue edit", "gh issue comment"])
def test_a_change_goes_to_the_named_issue(tmp_path, command):
    run(next(c for c in COMMANDS if c.startswith(command)), tmp_path)
    assert got(tmp_path, "args").startswith(f"{command.removeprefix('gh ')} 7 --repo o/r ")
    assert got(tmp_path, "body") == SAID["body"]


def test_a_later_issue_is_linked_with_a_new_gh_and_with_an_old_one(tmp_path):
    """The skill names flags outside its commands too. An old gh refuses one of them, so the skill says what links the issue then."""
    refused = []
    for flag in dict.fromkeys(re.findall(r"`(--[\w-]+)[^`]*`", SKILL)):
        done = run(f"{CREATE} {flag} 7", tmp_path)
        if done.returncode:
            assert done.stderr == f"unknown flag: {flag}\n"
            refused.append(flag)
    assert refused == ["--blocked-by"]
    run(f"{CREATE} --blocked-by 7", tmp_path, OLD_GH.replace("issue create:", "issue create: --blocked-by"))
    assert got(tmp_path, "args").endswith(" --blocked-by 7\n")
    assert "A `gh` before 2.94.0 answers `unknown flag` to `--blocked-by` and creates nothing; then create the issue without it" in TEXT
    # the names of GitHub's API; the wrong way round, the first issue would wait for the later one
    assert re.search(r"mutation `addBlockedBy` with the node ids of the two issues: `issueId` is the later one, `blockingIssueId` is `<n>`", TEXT)


def test_a_link_that_fails_is_told_and_the_issue_is_not_made_twice():
    assert re.search(r"link fails[^.]*, tell the user[^.]*, and do not create the issue again\.", TEXT)


def test_nothing_in_the_skill_opens_a_pull_request():
    assert not re.search(r"gh pr (create|merge)|git (push|commit)", SKILL)
