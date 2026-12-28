"""The line `offline: true` (skill-factory DSGN-BU, TST-AH): the command in CONVENTIONS.md finds it, the hook
refuses the web tools, and the skills that go to the web or to GitHub by themselves cite the rule."""
import json
import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SECTION = re.search(r"^## Offline$(.*?)^## ", (ROOT / "CONVENTIONS.md").read_text(encoding="utf-8"), re.M | re.S).group(1)
COMMAND = re.search(r"```bash\n(.*?)```", SECTION, re.S).group(1)


@pytest.mark.parametrize("project, everywhere, printed", [
    (None, None, ""),
    ("tracker: local\n", "The word offline: in a sentence.\n", ""),
    (None, "offline: true\n", "offline: true"),
    ("offline: true\n", None, "offline: true"),
    ("offline: false\n", "offline: true\n", "offline: false"),
    ("offline: ture\n", None, "offline: ture"),
    ("Offline: yes\n", None, "Offline: yes"),
])
@pytest.mark.parametrize("git", [True, False])
def test_the_command_prints_the_line_that_counts(tmp_path, project, everywhere, printed, git):
    home, repo = tmp_path / "home", tmp_path / "repo"
    (home / ".claude").mkdir(parents=True)
    (repo / "sub").mkdir(parents=True)
    if git:
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
    if project:
        (repo / "CLAUDE.local.md").write_text(project)
    if everywhere:
        (home / ".claude" / "CLAUDE.md").write_text(everywhere)
    run = subprocess.run(["bash", "-c", COMMAND], cwd=repo / "sub" if git else repo, capture_output=True, text=True,
                         env={"HOME": str(home), "PATH": "/usr/bin:/bin:/usr/local/bin:/opt/homebrew/bin"})
    assert (run.stdout.strip(), run.stderr) == (printed, "")

    hook = subprocess.run(["bash", str(ROOT / "hooks" / "offline.sh")], cwd=repo / "sub" if git else repo, input="{}",
                          capture_output=True, text=True, env={"HOME": str(home), "PATH": "/usr/bin:/bin:/usr/local/bin:/opt/homebrew/bin"})
    assert (hook.returncode, hook.stderr) == (0, "")
    if printed in ("", "offline: false"):
        assert hook.stdout == ""
    else:
        assert json.loads(hook.stdout)["hookSpecificOutput"]["permissionDecision"] == "deny"


def test_the_hook_runs_before_the_web_tools():
    (entry,) = json.loads((ROOT / "hooks" / "hooks.json").read_text(encoding="utf-8"))["hooks"]["PreToolUse"]
    assert entry["matcher"] == "WebSearch|WebFetch"
    assert "hooks/offline.sh" in entry["hooks"][0]["command"]


@pytest.mark.parametrize("file", ["research/SKILL.md", "devil-advocate/SKILL.md", "spec-review/SKILL.md",
                                  "skill-builder/SKILL.md", "github-issue-reporter/SKILL.md"])
def test_a_skill_that_goes_outside_cites_the_rule(file):
    text = " ".join((ROOT / "skills" / file).read_text(encoding="utf-8").split())
    assert re.search(r"CONVENTIONS\.md`?, Offline", text)
