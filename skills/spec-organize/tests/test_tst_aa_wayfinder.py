"""TST-AA: wayfinder carries the SDD progress rules (parent ARD-CH, ARD-CT)."""

from pathlib import Path

SKILL = Path(__file__).resolve().parents[3] / "import-skills/wayfinder/SKILL.md"

REQUIRED = {
    "working name before the name is confirmed": "Before the name is confirmed, `<f>` is the working name",
    "the map is a tracker issue with feature label (ARD-CT)": "labels `wayfinder:map` and `feature:<f>`",
    "a map only when there are open decisions (ARD-CT)": "Only when the work has open decisions",
    "review gate asks for spec-review (PIPE-A-D)": "ask whether to run **spec-review** first",
    "a declined review is recorded in the commit message (ARD-CQ)": "`Spec-Review: skipped by user`",
    "PRD five items before Downstream (PIPE-E-B)": "PRD five items before Downstream (PIPE-E-B)",
    "blocking briefs stop Downstream (PIPE-E-A)": "do not\n  start Downstream",
    "recap on resume (PIPE-A-E)": "Recap on resume",
    "blocking questions come from the design's QUES tracker": "design's Open Questions tracker: `QUES-*`",
    "SDD claim goes through spec-ticket (ARD-CT)": "spec-ticket `claim` adds the `claimed` label",
    "local layout claim sets Status claimed": "set `Status: claimed`",
    "SDD out-of-scope operation": "comment `out-of-scope: <why>`",
    "commit message names the tracker issue (ARD-CT)": "`Tracker: cicidi/agent-job-tracker#12`",
    "SDD resolve adds an Answer section": "add a `## Answer` section",
    "SDD committed docs are authoritative": "the committed docs (decision-history, PRD, design) are authoritative",
    "SDD Downstream needs no open blocking QUES": "marked blocking = yes (PIPE-E-A)",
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
