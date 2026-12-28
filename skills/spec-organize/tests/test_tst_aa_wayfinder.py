"""TST-AA: wayfinder carries the SDD progress rules (parent ARD-CH, ARD-CT).

The fixed steps on the tracker are commands of `tools/sdd_tracker.py` since 2026-12-28 (ARD-EM); their forms
are proved in `tests/test_sdd_tracker*.py`. Here: the rules the script cannot keep, and that the skill names it.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SKILL = ROOT / "import-skills/wayfinder/SKILL.md"

REQUIRED = {
    "working name before the name is confirmed": "Before the name of the feature is confirmed, `<f>` is a working name",
    "no directory before the user confirms the name": "Only when the user confirms the split and the name, make the feature directory",
    "a map only when there are open decisions (ARD-CT)": "Only when the work has open decisions",
    "review gate asks for spec-review (PIPE-A-D)": "ask whether to run **spec-review** first",
    "a declined review is recorded in the commit message (ARD-CQ)": "`Spec-Review: skipped by user`",
    "never says so when the user did not": "Never write that when the user did not say so",
    "blocking questions, documents and the five PRD items (PIPE-E-A, PIPE-E-B)": "`run_spec_checks.py --ready docs/features/<f>/`",
    "what the check names stops Downstream": "do not start Downstream",
    "the user gives a missing item": "never fill one in yourself",
    "enough design to build from stays a judgment (PIPE-E-C)": "states the interfaces and boundaries the implementation needs",
    "a brief on a blocking question names it": "names its `QUES-*` id in its body",
    "recap on resume (PIPE-A-E)": "or the user asks for a recap | spec-ticket `resume`",
    "an out-of-scope close does not count as resolved": "does **not** unblock the briefs it blocks",
    "the commit message names the tracker issue (ARD-CT)": "Every spec commit has a `Tracker:` line",
    "the hook is bypassed only when the user says so": "bypass the hook only when the user says so",
    "SDD committed docs are authoritative": "the committed docs (decision-history, PRD, design) are authoritative",
    "another skill in place of a default (PRD-E, PRD-N)": "never fall back to the default silently",
}


def test_wayfinder_states_each_progress_rule():
    text = SKILL.read_text(encoding="utf-8")
    missing = [what for what, needle in REQUIRED.items() if needle not in text]
    assert not missing, f"wayfinder SKILL.md lacks: {missing}"


def test_wayfinder_no_longer_uses_assignee_claim():
    assert "Assignee:" not in SKILL.read_text(encoding="utf-8")


def test_wayfinder_no_longer_points_at_doc_review_or_mkdocs():
    text = SKILL.read_text(encoding="utf-8").lower()
    assert "doc-review" not in text and "mkdocs" not in text


def test_wayfinder_is_tracker_neutral():
    assert "jira" not in SKILL.read_text(encoding="utf-8").lower()


def test_wayfinder_has_no_bare_commit_trigger():
    import yaml

    text = SKILL.read_text(encoding="utf-8")
    front = yaml.safe_load(text.split("---", 2)[1])
    triggers = [t.strip().lower() for t in front["metadata"]["triggers"]]
    assert "commit" not in triggers, "bare `commit` trigger collides with the commit skill"


def test_wayfinder_no_longer_keeps_the_map_in_the_worktree():
    text = SKILL.read_text(encoding="utf-8")
    for gone in ("raw/state/wayfinder", "docs/state/wayfinder-", "always create the map"):
        assert gone not in text, gone


def test_a_research_brief_goes_to_a_subagent_that_exists():
    """`research` is a skill; an agent type of that name is not there (wayfinder ARD-O)."""
    text = SKILL.read_text(encoding="utf-8")
    assert "`research` **subagent**" not in text and "`research` subagent" not in text
    assert text.count("load the `research` skill and use its lookup method") == 2


def test_every_step_on_the_tracker_names_its_command():
    """A command that the script does not take would send the reader back to steps by hand."""
    sys.path.insert(0, str(ROOT / "tools"))
    import sdd_tracker

    text = SKILL.read_text(encoding="utf-8")
    table = text[text.index("| Step | Command |"):text.index("Three things have no command")]
    for line in ("add T --type map --body-file F", "add T --type research --body-file F --blocked-by 1,2", "next 7", "claim 7",
                 "done 7 --answer-file F --gist L", "done 7 --out-of-scope W"):
        assert sdd_tracker.arguments(line.split()).command == line.split()[0]
        assert all(f"{word}" in table for word in re.findall(r"^\w+|--[\w-]+", line)), line
    assert "Load the **spec-ticket** skill first" in text, "this plugin has no tools/ folder"
    assert "${CLAUDE_PLUGIN_ROOT}" not in text


def test_the_long_query_and_the_interface_questions_are_gone():
    text = SKILL.read_text(encoding="utf-8")
    assert "graphql" not in text and "wayfinder interfaces:" not in text
