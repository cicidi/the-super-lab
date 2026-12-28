"""TST-AF: wayfinder, spec-ticket and implement state the tracker and handoff rules (parent ARD-CT, ARD-DC;
host label and local tracker folder: walter-worker install-and-uninstall DSGN-E)."""

from pathlib import Path

import pytest

SKILLS = Path(__file__).resolve().parents[3] / "skills"
IMPORTED = SKILLS.parent / "import-skills"  # wayfinder and implement are by another author

REQUIRED = {
    "spec-ticket": {
        "tracker line read from project, then global CLAUDE": "then in `~/.claude/CLAUDE.md`",
        "tracker may name a repo": "`github:<owner>/<repo>`",
        "SDD tracker is one private repo": "one private repo in this form",
        "every issue carries the feature label": "every issue also gets `feature:<f>`",
        "find filters by the feature label": "--label \"feature:<f>\"",
        "claim adds a label and a claimed-by comment": "claimed-by: <branch> @ <worktree> <time>",
        "stale claim after 24 hours": "under 24 hours old",
        "handoff releases claims": "handed-off: <branch> @ <worktree> <time>",
        "claim re-reads to settle a race": "The earliest live claim wins.",
        "resume creates nothing": "`resume` creates nothing",
        "handoff template heading": "## Handoff — <date> — <branch> @ <worktree>",
        "handoff fields never blank": "Every line is filled in",
        "handoff carries the session id": "<!-- session:<session id> -->",
        "one main issue per feature": "A feature has exactly one main issue",
        "tickets hang under the map": "uses the map as the parent",
        "resume registers the branch": "branch: <branch> @ <worktree>",
        "one ticket for clear small work": "### ticket — one ticket for clear, small work",
        "doc links stay on the code repo": "still point at the **code** repo",
        "tracker comes from coworker first": "coworker tracker resolve --project",
        "fallback when coworker cannot answer": "has no `tracker` command, exits non-zero",
        "issues carry the host label": "--label \"<host>\"",
        "old issues without a host label are still found": "include no label starting with `host:`",
        "local tracker outside the repo": "`<path>/<f>/issues/`",
    },
    "wayfinder": {
        "feature, branch, session": "**Feature, branch, session.**",
        "map only with open decisions": "Only when the work has open decisions",
        "spec-ticket owns the shared operations": "spec-ticket owns the tracker setting and the operations",
        "a handed-off claim can be taken over": "newer `handed-off:` comment exists",
        "frontier ignores not-planned blockers": "a blocker closed as not planned still",
        "queries filter by feature": "**Every query filters by `feature:<f>`**",
        "handoff before stopping": "run spec-ticket `handoff` on the map",
        "a parent ticket becomes the map": "turn that issue into the\nmap",
        "tracker comes from coworker first": "coworker tracker resolve --project",
        "maps and briefs carry the host label": "`host_label` label",
        "queries keep old issues with no host label": "no `host:` label at all",
        "local layout under the coworker tracker": "`<path>/<f>/issues/NN-<slug>.md`",
    },
    "implement": {
        "resume first": "run spec-ticket\n  `resume`",
        "claim via spec-ticket": "spec-ticket `claim`",
        "handoff when stopping": "Run spec-ticket `handoff`",
        "no edit without a feature": "names no feature (SDD ARD-DB)",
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
                  "- phase", "- 本次做了", "- 还没做的", "- 已认领没做完", "- 已决定还没写进 spec",
                  "- 没提交、没推送或没合并的改动", "- 重要决定和原因", "- 阻塞中的问题", "- 文件在哪",
                  "- 怎么运行和测试", "- 容易踩的坑", "- 下一步")]
    assert len(fields) == 12, fields
    for field in fields:
        assert f"\n{field}:" in skill, field


def test_no_skill_names_the_tracker_of_one_person():
    """The skills are public: a reader who follows a literal name writes to somebody else's tracker."""
    roots = (SKILLS, IMPORTED, SKILLS.parent / "personal-skills")
    named = [str(p) for r in roots for p in r.glob("*/*.md") if "agent-job-tracker" in p.read_text(encoding="utf-8")]
    assert not named
