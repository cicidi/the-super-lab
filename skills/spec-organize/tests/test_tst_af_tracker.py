"""TST-AF: wayfinder, spec-ticket and implement state the tracker and handoff rules (parent ARD-CT, ARD-DC;
host label and local tracker folder: walter-worker install-and-uninstall DSGN-E).

Since 2026-12-28 a script does the fixed steps (ARD-EM). Labels, comment forms, the 24 hours, the host filter and
the fallback without `ww` are proved in `tests/test_sdd_tracker*.py`. Here: what the script cannot keep, and that the
forms written out for Jira are the script's."""

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
SKILLS = ROOT / "skills"
IMPORTED = ROOT / "import-skills"  # wayfinder and implement are by another author
sys.path.insert(0, str(ROOT / "tools"))

import sdd_tracker  # noqa: E402
from sdd_tracker_handoff import FIELDS  # noqa: E402

REQUIRED = {
    "spec-ticket": {
        "the script by its full command": 'python3 "${CLAUDE_PLUGIN_ROOT}/tools/sdd_tracker.py" <command>',
        "a refusal is not worked around": "Never go around it with `gh`",
        "warnings reach the user": "every warning it prints, word for word",
        "one main issue per feature": "never open another",
        "nothing by hand when the script is missing": "Write nothing on the tracker by hand",
        "Jira has its own file": "Follow [JIRA.md](JIRA.md) by hand",
        "the user says yes before tickets are opened": "Run it again with `--yes` only after the user said yes",
        "the plan is the source": "goes into the impl-plan first",
        "an old ticket stays as it is": "never close or edit an existing ticket on your own",
        "a small ticket only without open decisions": "Clear, small work with no open decision and no impl-plan",
        "a ticket says how it is checked": "`Verify: <how to check that it is done>`",
        "claim before the first edit": "`claim <n>`, before the first edit",
        "reopening is the user's": "Reopening a closed issue is the user's call",
        "done only when it is done": "only when the tests pass, the review is finished and the work is committed",
        "the commit is checked": "Check the commit it prints",
        "handoff fields never blank": "never leave a line blank",
        "handoff can be gone on with": "Somebody who reads only this must be able to go on with the work",
        "handoff carries the session id": "Leave the `session:` line at the end as it is",
        "no secret": "Never write a key, token or password",
        "a plain question registers nothing": "for a plain question about progress, leave it out",
        "live claims of others stay": "Do not take a live claim of another session",
        "an automatic handoff is checked": "Check it against git before you rely on it",
    },
    "wayfinder": {
        "the feature owns the progress": "progress and handoff belong to the **feature**",
        "map only with open decisions": "Only when the work has open decisions",
        "spec-ticket gives the script": "Load the **spec-ticket** skill first",
        "handoff before stopping": "| Before you stop, and after a PR merges | spec-ticket `handoff` |",
        "a parent ticket becomes the map": "an existing parent ticket is turned into the map",
        "one main issue per feature": "A feature has one main issue for its whole life",
        "an unknown tracker stops it (PRD-O)": "say that its operations are not written, and ask the user",
        "the map is read again before it is changed": "read it again, and change only those lines",
    },
    "implement": {
        "spec-ticket gives the script": "Load the /spec-ticket skill first",
        "resume first": '`resume --goal "<goal>"`, before anything else',
        "never a blocked or held ticket": "Never start one that is blocked or that another\n   session holds",
        "claim before the first edit": "`claim <n>` before the first edit",
        "done after the commit": "`done <n>` when the tests pass, the review is finished and the work is committed",
        "handoff when stopping": "`handoff` when you stop early, after a PR merges",
        "no edit without a feature": "Never switch the check off to get past it",
        "no result for a case that was not run": "Never write a result for a case that was not run",
    },
}


@pytest.mark.parametrize("skill", sorted(REQUIRED))
def test_skill_states_each_tracker_rule(skill):
    root = SKILLS if (SKILLS / skill).is_dir() else IMPORTED
    text = (root / skill / "SKILL.md").read_text(encoding="utf-8")
    missing = [what for what, needle in REQUIRED[skill].items() if needle not in text]
    assert not missing, f"{skill} SKILL.md lacks: {missing}"


def test_the_handoff_form_is_the_same_in_the_design_the_script_and_the_jira_file():
    """The design part owns the form; the script and the text for Jira must keep the same fields."""
    design = (ROOT / "docs/features/spec-driven-development/features/pipeline/design/pipeline-design-tracker.md").read_text(encoding="utf-8")
    jira = (SKILLS / "spec-ticket/JIRA.md").read_text(encoding="utf-8")
    form = jira[jira.index("The form of a handoff:"):]
    assert len(FIELDS) == 12, FIELDS
    assert [line[2:].split(":")[0] for line in form.splitlines() if line.startswith("- ")] == list(FIELDS)
    for field in FIELDS:
        assert f"\n- {field}:" in design, field
    for line in ("## Handoff — <date> — <branch> @ <worktree>", "<!-- session:<session id> -->"):
        assert line in form, line


def test_spec_ticket_names_every_command_of_the_script():
    text = (SKILLS / "spec-ticket/SKILL.md").read_text(encoding="utf-8")
    for line in ("open F --yes", "add W --type ticket --body-file F --blocked-by 1,2", "next", "claim 7", "done 7 --commit S",
                 "done 7 --no-commit W", "done 7 --out-of-scope W", "handoff --start", "handoff --file F", "resume --goal G", "claim 7 --feature F"):
        name, *rest = line.split()
        assert sdd_tracker.arguments([name, *rest]).command == name
        assert f"`{name}" in text and all(word in text for word in rest if word.startswith("--")), line


def test_no_skill_names_the_tracker_of_one_person():
    """The skills are public: a reader who follows a literal name writes to somebody else's tracker."""
    roots = (SKILLS, IMPORTED, SKILLS.parent / "personal-skills")
    named = [str(p) for r in roots for p in r.glob("*/*.md") if "agent-job-tracker" in p.read_text(encoding="utf-8")]
    assert not named
