"""TST-AF: wayfinder, spec-ticket and implement state the tracker and handoff rules (parent ARD-CT)."""

from pathlib import Path

import pytest

SKILLS = Path(__file__).resolve().parents[3] / "skills"
IMPORTED = SKILLS.parent / "import-skills"  # wayfinder and implement are by another author

REQUIRED = {
    "spec-ticket": {
        "tracker line read from project, then global CLAUDE": "then in `~/.claude/CLAUDE.md`",
        "tracker may name a repo": "`github:<owner>/<repo>`",
        "SDD tracker is the private repo": "`github:cicidi/agent-job-tracker`",
        "every issue carries the feature label": "every issue also gets `feature:<f>`",
        "find filters by the feature label": "--label \"feature:<f>\"",
        "claim adds a label and a claimed-by comment": "claimed-by: <branch> @ <worktree> <time>",
        "stale claim after 24 hours": "under 24 hours old",
        "handoff releases claims": "handed-off: <branch> @ <worktree> <time>",
        "claim re-reads to settle a race": "The earliest live claim wins.",
        "resume creates nothing": "`resume` creates nothing",
        "handoff template heading": "## Handoff — <date> — <branch> @ <worktree>",
        "handoff fields never blank": "Every line is filled in",
        "resume registers the branch": "branch: <branch> @ <worktree>",
        "one ticket for clear small work": "### ticket — one ticket for clear, small work",
        "doc links stay on the code repo": "still point at the **code** repo",
    },
    "wayfinder": {
        "feature, branch, session": "**Feature, branch, session.**",
        "map only with open decisions": "Only when the work has open decisions",
        "spec-ticket owns the shared operations": "spec-ticket owns the tracker setting and the operations",
        "a handed-off claim can be taken over": "newer `handed-off:` comment exists",
        "frontier ignores not-planned blockers": "a blocker closed as not planned still",
        "queries filter by feature": "**Every query filters by `feature:<f>`**",
        "handoff before stopping": "run spec-ticket `handoff` on the map",
    },
    "implement": {
        "resume first": "run spec-ticket\n  `resume`",
        "claim via spec-ticket": "spec-ticket `claim`",
        "handoff when stopping": "Run spec-ticket `handoff`",
        "global tracker line": "`~/.claude/CLAUDE.md`",
    },
}


@pytest.mark.parametrize("skill", sorted(REQUIRED))
def test_skill_states_each_tracker_rule(skill):
    root = SKILLS if (SKILLS / skill).is_dir() else IMPORTED
    text = (root / skill / "SKILL.md").read_text(encoding="utf-8")
    missing = [what for what, needle in REQUIRED[skill].items() if needle not in text]
    assert not missing, f"{skill} SKILL.md lacks: {missing}"


def test_spec_ticket_handoff_template_matches_the_design():
    """The design part owns the template; the skill copy must keep the same fields."""
    design = (SKILLS.parent / "docs/features/spec-driven-development/features/pipeline/design/pipeline-design-tracker.md")
    skill = (SKILLS / "spec-ticket/SKILL.md").read_text(encoding="utf-8")
    fields = [line.split(":")[0] for line in design.read_text(encoding="utf-8").splitlines()
              if line.startswith("- ") and ":" in line and line.split(":")[0] in (
                  "- phase", "- 本次做了", "- 已认领没做完", "- 已决定还没写进 spec", "- 没提交或没推送的改动",
                  "- 阻塞中的问题", "- 怎么运行和测试", "- 下一步")]
    assert len(fields) == 8, fields
    for field in fields:
        assert f"\n{field}:" in skill, field
