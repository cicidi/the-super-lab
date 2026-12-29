"""AGENTS.local.md and its old name CLAUDE.local.md (skill-factory DSGN-BV, TST-AI): the tools read the new file, and the
old one in a project that has no new one. The skills name the new files and cite the rule in CONVENTIONS.md."""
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
    ({OLD: "@AGENTS.local.md\n"}, False),
    ({}, False),
]


@pytest.fixture
def project(world):  # noqa: F811
    """Put exactly these private files into the checkout."""
    def put(files: dict) -> Path:
        (world.repo / OLD).unlink()
        for name, text in files.items():
            world.file(name, text)
        return world.repo
    return put


@pytest.mark.parametrize("files, found", CASES)
def test_the_tracker_and_the_feature_are_found(project, files, found):
    root = project(files)
    tracker = sdd_tracker_store._from_line(root)
    assert (tracker["kind"], tracker["repo"]) == (("github", "me/tracker") if found else ("local", ""))
    assert sdd_tracker_issues.active_feature(root) == (("demo", "me/tracker#1") if found else ("", ""))
    assert spec_cleanup_scan.tracker_name(root) == ("me/tracker" if found else None)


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


def test_the_rule_is_in_conventions_and_no_skill_beside_it_writes_it_out():
    assert "\n## Project Files\n" in (ROOT / "CONVENTIONS.md").read_text(encoding="utf-8")
    assert [str(p) for p in SKILL_TEXTS if OLD in p.read_text(encoding="utf-8")] == []


def test_a_skill_that_names_the_new_files_cites_the_rule():
    named = [p for p in SKILL_TEXTS if re.search(r"AGENTS(\.local)?\.md", p.read_text(encoding="utf-8"))]
    assert named
    for path in named:
        assert re.search(r"CONVENTIONS\.md`?, (Project Files|Offline)", " ".join(path.read_text(encoding="utf-8").split())), path


def test_implement_cannot_cite_it_and_names_both():
    text = (ROOT / "import-skills/implement/SKILL.md").read_text(encoding="utf-8")
    assert NEW in text and OLD in text and "Project Files" not in text
