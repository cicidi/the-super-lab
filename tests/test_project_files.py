"""AGENTS.local.md and its old name CLAUDE.local.md (skill-factory DSGN-BV, TST-AI): the tools look for each thing in the
new file first, and in the old one when the new one does not say it. The skills name both and cite the rule in CONVENTIONS.md."""
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest
from test_sdd_tracker_fakes import ROOT, run, world  # noqa: F401

sys.path.insert(0, str(ROOT / "skills/spec-organize"))

import sdd_tracker_issues  # noqa: E402
import sdd_tracker_store  # noqa: E402
import spec_cleanup_scan  # noqa: E402

NEW, OLD = "AGENTS.local.md", "CLAUDE.local.md"
THIS = "## Active Feature: demo\n\nTracker issue: me/tracker#1\n\ntracker: github:me/tracker\noffline: true\n"
OTHER = "## Active Feature: other\n\nTracker issue: me/else#9\n\ntracker: github:me/else\noffline: false\n"
CASES = [
    ({NEW: THIS}, True),
    ({OLD: THIS}, True),
    ({NEW: THIS, OLD: OTHER}, True),
    ({NEW: THIS, OLD: "@AGENTS.local.md\n"}, True),
    ({NEW: "offline: true\n", OLD: THIS}, True),  # a new file made for one line does not hide the old one
    ({OLD: "@AGENTS.local.md\n"}, False),
    ({}, False),
]


@pytest.fixture
def project(world):  # noqa: F811
    """Put exactly these private files into the checkout. walter-worker gives no answer, so they decide about the tracker."""
    world.set(world.ww_file, tracker=None)

    def put(files: dict) -> Path:
        (world.repo / OLD).unlink()
        for name, text in files.items():
            world.file(name, text)
        return world.repo
    return put


@pytest.mark.parametrize("files, found", CASES)
def test_the_tracker_and_the_feature_are_found(project, capsys, files, found):
    root = project(files)
    tracker = sdd_tracker_store._from_line(root)
    assert (tracker["kind"], tracker["repo"]) == (("github", "me/tracker") if found else ("local", ""))
    assert sdd_tracker_issues.active_feature(root) == (("demo", "me/tracker#1") if found else ("", ""))
    assert spec_cleanup_scan.tracker_name(root) is None  # offline is on, so GitHub may not be asked
    assert ("`offline:`" in capsys.readouterr().err) == found
    for name, text in files.items():
        (root / name).write_text(text.replace("offline: true", "offline: false"))
    assert spec_cleanup_scan.tracker_name(root) == ("me/tracker" if found else None)


def test_a_new_file_does_not_hide_the_local_tracker_of_the_old_one(project, world):  # noqa: F811
    """The global line names GitHub: without the old file's line the tickets would leave the machine."""
    (world.base / "home/.claude").mkdir()
    (world.base / "home/.claude/CLAUDE.md").write_text("tracker: github:me/tracker\n")
    root = project({NEW: "offline: true\n", OLD: "tracker: local\n"})
    assert sdd_tracker_store._from_line(root)["kind"] == "local"
    assert spec_cleanup_scan.tracker_name(root) is None


def test_an_empty_line_does_not_take_its_value_from_the_next_one(project):
    root = project({NEW: "tracker:\noffline: false\n\n## Active Feature: demo\n\nTracker issue:\n\n> text\n", OLD: THIS})
    assert spec_cleanup_scan.tracker_name(root) == "me/tracker"
    assert sdd_tracker_store._from_line(root)["repo"] == "me/tracker"
    assert sdd_tracker_issues.active_feature(root) == ("demo", "me/tracker#1")


@pytest.mark.parametrize("old, issue", [("demo", "me/tracker#1"), ("other", "")])
def test_the_main_issue_comes_from_the_old_file_only_for_the_same_feature(project, old, issue):
    root = project({NEW: "## Active Feature: demo\n", OLD: f"## Active Feature: {old}\n\nTracker issue: me/tracker#1\n"})
    assert sdd_tracker_issues.active_feature(root) == ("demo", issue)


@pytest.mark.parametrize("name", [NEW, OLD])
def test_the_script_works_the_same_with_either_file(project, world, run, name):  # noqa: F811
    (world.base / "bin/ww").unlink()
    project({name: "## Active Feature: demo\n\ntracker: github:me/tracker\n"})
    world.issue("[demo] small")
    code, said = run("next")
    assert code == 0 and "[demo] small" in said


def test_without_a_feature_the_message_names_both_files(project, run):  # noqa: F811
    project({})
    code, said = run("add", "x", "--type", "ticket", "--body-file", "a.txt")
    assert code == 1 and NEW in said and OLD in said


@pytest.mark.parametrize("files, denied", [
    *CASES,
    ({NEW: OTHER, OLD: THIS}, False),
    ({NEW: "tracker: local\n", OLD: THIS}, True),  # a file left behind must not open the net without a word
])
def test_the_offline_line_is_found(project, files, denied):
    root = project(files)
    hook = subprocess.run(["bash", str(ROOT / "hooks/offline.sh")], cwd=root, input="{}", capture_output=True, text=True, check=True)
    assert bool(hook.stdout) == denied
    if denied:
        assert NEW in json.loads(hook.stdout)["hookSpecificOutput"]["permissionDecisionReason"]
    section = (ROOT / "CONVENTIONS.md").read_text(encoding="utf-8").split("\n## Offline\n")[1]
    command = re.search(r"```bash\n(.*?)```", section, re.S)[1]
    said = subprocess.run(["bash", "-c", command], cwd=root, capture_output=True, text=True)
    assert (said.stdout.strip() == "offline: true") == denied and not said.stderr


# ── the skills ──────────────────────────────────────────────────────────────

# SPEC-STANDARD.md is a copy of a spec document. It is complete by itself, so it cites nothing here (SDD ARD-EL).
SKILL_TEXTS = [p for p in sorted((ROOT / "skills").rglob("*.md")) if "tests" not in p.parts and p.name != "SPEC-STANDARD.md"]


def paragraphs(text: str) -> list[str]:
    """Each list item, table row or paragraph, on one line."""
    return [" ".join(part.split()) for part in re.split(r"\n\s*\n|\n(?=\s*(?:[-*|]|\d+\.) )", text)]


def test_a_skill_that_names_a_file_names_both_and_cites_the_rule():
    """An agent in a project with only the old file must not have to open CONVENTIONS.md to know its name."""
    assert "\n## Project Files\n" in (ROOT / "CONVENTIONS.md").read_text(encoding="utf-8")
    seen = 0
    for path in SKILL_TEXTS:
        for text in paragraphs(path.read_text(encoding="utf-8")):
            text = text.replace("~/.claude/CLAUDE.md", "")
            for new, old in ((NEW, OLD), ("AGENTS.md", "CLAUDE.md")):
                if new in text or old in text:
                    seen += 1
                    assert new in text and old in text, (path, text[:200])
                    assert re.search(r"CONVENTIONS\.md`?, (Project Files|Offline)|SOURCES\.md", text), (path, text[:200])
    assert seen >= 9


@pytest.mark.parametrize("skill", ["research", "devil-advocate", "spec-review"])
def test_the_offline_check_names_every_file_that_can_hold_the_line(skill):
    text = (ROOT / "skills" / skill / "SKILL.md").read_text(encoding="utf-8")
    (check,) = [p for p in paragraphs(text) if "a line `offline:`" in p]
    assert NEW in check and OLD in check and "~/.claude/CLAUDE.md" in check


@pytest.mark.parametrize("rule", [
    "from the new file, and from the old one when the new one does not say it",
    "nothing that the old one says may be lost",
    "**Write private context** into the file that exists; into the new one when both or neither do",
    "read both files when both are there",
    "Never move or remove what stands in either",
    "tell the user that Claude Code by default does not load the new text",
])
def test_the_rule_says(rule):
    text = (ROOT / "CONVENTIONS.md").read_text(encoding="utf-8")
    assert rule in " ".join(text.split("\n## Project Files\n")[1].split("\n## ")[0].split())


@pytest.mark.parametrize("file", ["README.md", "CONVENTIONS.md"])
def test_the_user_is_not_told_to_make_a_second_file(file):
    (said,) = [p for p in paragraphs((ROOT / file).read_text(encoding="utf-8")) if "line `offline: true`" in p]
    assert "the private file that the project has" in said and NEW in said and OLD in said


def test_implement_cannot_cite_it_and_names_both():
    text = (ROOT / "import-skills/implement/SKILL.md").read_text(encoding="utf-8")
    assert NEW in text and OLD in text and "Project Files" not in text
