"""tools/sdd_tracker.py handoff and resume."""

import re

import pytest
from test_sdd_tracker_fakes import ago, run, world  # noqa: F401

FORM = """## Handoff — 2026-12-28 — work @ code
- phase: Converge
- 本次做了:
  - the reader is written
  - the tests pass
- 还没做的: 无
- 已认领没做完: {claimed}
- 已决定还没写进 spec: none
- 没提交、没推送或没合并的改动: 无
- 重要决定和原因：无
- 阻塞中的问题: 无
- 文件在哪: work, code, a.txt
- 怎么运行和测试: pytest
- 容易踩的坑: 无
- 下一步: open a pull request
<!-- session:s-1 -->
"""
DESIGN = """---
feature: demo
type: design
state: draft
version: "0.3.1"
---
# demo

## Open Questions

| ID | Question | Answer so far | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | Which one? | open | x | yes: first |
| QUES-B | Later? | open | x | no |
"""


@pytest.fixture
def form(world):
    return lambda claimed="无", **other: str(world.file("raw/h.md", FORM.format(claimed=claimed)))


# ── handoff --start ─────────────────────────────────────────────────────────


def test_the_form_has_the_facts_filled_in(world, run):
    world.file("docs/features/demo/design/demo-design.md", DESIGN)
    world.set(world.gh_file, prs=["https://github.com/me/code/pull/7"])
    world.issue("the map", "wayfinder:map", body="phase: Converge\nfeature: demo\nlast_action: x\n")
    world.issue("mine", "claimed", comments=[(ago(2), "claimed-by: work @ code x")])
    world.issue("not mine", "claimed", comments=[(ago(2), "claimed-by: other @ tree x")])
    code, said = run("handoff", "--start")
    assert code == 0
    assert re.search(r"^## Handoff — \d{4}-\d\d-\d\d — work @ code$", said, re.M)
    assert "- phase: Converge\n" in said and "#2（Note: <" in said and "#3" not in said
    changes = re.search(r"- 没提交、没推送或没合并的改动: (.*)", said)[1]
    assert "1 " in changes and "https://github.com/me/code/pull/7" in changes and changes.count("commit") >= 1
    assert "- 阻塞中的问题: QUES-A Which one?" in said and "QUES-B" not in said
    assert str(world.repo) in said and "<!-- session:s-1 -->" in said
    assert len(re.findall(r"(?m)^- ", said)) == 12
    # HEAD, PLACE and OPEN_WORK in walter-worker's ww/handoff.py
    assert re.search(r"(?m)^## Handoff\b[^\n]*— (\S+) @ (\S+)$", said) and re.search(r"(?m)^- 没提交[^:：\n]*[:：].*pull/7", said)
    assert not world.writes()


def test_a_form_that_was_not_filled_in_is_refused_and_each_line_is_named(world, run, form):
    said = run("handoff", "--start")[1]
    file = world.file("raw/h.md", said[said.index("## Handoff"):])
    code, said = run("handoff", "--file", str(file))
    assert code == 1 and all(x in said for x in ("本次做了", "容易踩的坑", "下一步")) and "怎么运行和测试" in said and "文件在哪" not in said
    form()
    text = file.read_text()
    file.write_text(text.replace("- 下一步: open a pull request\n", "").replace("- 还没做的: 无", "- 还没做的:"))
    code, said = run("handoff", "--file", str(file))
    assert code == 1 and "还没做的" in said and "下一步" in said and "本次做了" not in said
    file.write_text(text.replace("## Handoff — 2026-12-28 — work @ code", "# Notes"))
    assert run("handoff", "--file", str(file))[0] == 1
    assert not world.writes() and not world.ww("handoffs")


# ── handoff --file ──────────────────────────────────────────────────────────


def test_it_is_sent_once_the_claims_are_released_and_the_map_says_so(world, run, form):
    m = world.issue("the map", "wayfinder:map", body="phase: Converge\r\nfeature: demo\r\nlast_action: 2026-12-01 — made\r\n\r\n## Notes\r\nlast_action: no\r\n")
    a, b = world.issue("a", "claimed"), world.issue("b")
    closed = world.issue("c", state="CLOSED", reason="COMPLETED")
    code, said = run("handoff", "--file", form(f"#{a}（Note: the tests, see #{b}）、#{closed}（Note: x）"))
    assert code == 0 and "On the tracker" in said
    assert len(world.ww("handoffs")) == 1 and world.ww("handoffs")[0].startswith("## Handoff — 2026-12-28")
    assert re.fullmatch(rf"handed-off: work @ code \S+Z — see #{m}", world.said(a)[0]) and "claimed" in world.issues()[a]["labels"]
    assert not world.said(b) and not world.said(closed)
    body = world.issues()[m]["body"]
    assert re.search(r"(?m)^last_action: \d{4}-\d\d-\d\d — the reader is written$", body) and "## Notes\nlast_action: no\n" in body


def test_only_the_issues_that_the_line_lists_are_released(world, run, form):
    for _ in range(3):
        world.issue("a", "claimed")
    assert run("handoff", "--file", form("me/tracker#1（Note: see（#2）and #3）、me/code#3"))[0] == 0
    assert [len(world.said(n)) for n in "123"] == [1, 0, 0]


def test_a_claim_that_another_session_took_over_stays_its_own(world, run, form):
    n = world.issue("a", "claimed", comments=[(ago(5), "claimed-by: work @ code x"), (ago(4), "handed-off: work @ code x"), (ago(3), "claimed-by: other @ tree x")])
    code, said = run("handoff", "--file", form(f"#{n}"))
    assert code == 0 and "other @ tree" in said and len(world.said(n)) == 3


def test_a_wrong_number_or_none_stops_it_before_it_is_sent(world, run, form):
    for claimed in ("#99", "ticket 12"):
        code, said = run("handoff", "--file", form(claimed))
        assert code == 1 and ("99" in said or "#<n>" in said) and not world.ww("handoffs")


def test_a_release_does_not_point_to_a_handoff_that_is_not_there(world, run, form):
    world.set(world.ww_file, sent="In the diary: x\nNOT on the tracker: me/tracker is not private.")
    n, m = world.issue("a", "claimed"), world.issue("[demo] feature")
    assert run("handoff", "--file", form(f"#{n}"))[0] == 0
    assert "docs/state/handoff.md" in world.said(n)[0] and f"#{m}" not in world.said(n)[0]


def test_the_form_on_no_branch_lists_no_pull_request_of_others(world, run):
    world.set(world.gh_file, prs=["https://github.com/me/code/pull/7"])
    world.git("checkout", "-q", "--detach")
    assert "pull/7" not in run("handoff", "--start")[1]


def test_when_ww_fails_nothing_else_is_done_and_the_way_back_is_told(world, run, form):
    a = world.issue("a", "claimed")
    world.issue("[demo] feature")
    world.set(world.ww_file, fails=1)
    file = form(f"#{a}")
    code, said = run("handoff", "--file", file)
    assert code == 1 and f"handoff --file {file}" in said and not world.said(a)


def test_without_ww_it_goes_to_a_private_tracker(world, run, form):
    (world.base / "bin/ww").unlink()
    world.file("CLAUDE.local.md", "## Active Feature: demo\ntracker: github:me/tracker\n")
    m = world.issue("[demo] feature")
    assert run("handoff", "--file", form())[0] == 0
    assert world.said(m)[0].startswith("## Handoff — 2026-12-28 — work @ code")


def test_without_ww_a_public_tracker_gets_nothing_and_a_token_goes_nowhere(world, run, form):
    (world.base / "bin/ww").unlink()
    world.file("CLAUDE.local.md", "## Active Feature: demo\ntracker: github:me/tracker\n")
    world.set(world.gh_file, visibility="PUBLIC")
    code, said = run("handoff", "--file", form())
    assert code == 0 and str(world.local / "map.md") in said and not world.writes()
    assert (world.local / "map.md").read_text().startswith("# demo\n\n## Handoff")
    code, said = run("handoff", "--file", form("无（ghp_" + "a" * 30 + "）"))
    assert code == 1 and "secret" in said


def test_a_public_map_shows_no_line_of_the_handoff(world, run, form):
    (world.base / "bin/ww").unlink()
    world.file("CLAUDE.local.md", "## Active Feature: demo\ntracker: github:me/tracker\n")
    world.set(world.gh_file, visibility="PUBLIC")
    m = world.issue("the map", "wayfinder:map", body="phase: Converge\nfeature: demo\nlast_action: x\n")
    assert run("handoff", "--file", form())[0] == 0
    body = world.issues()[m]["body"]
    assert "the reader is written" not in body and "last_action: x" not in body


def test_a_local_handoff_releases_the_files_it_lists(world, run, form):
    world.use_local()
    (world.base / "bin/ww").unlink()
    world.file("CLAUDE.local.md", "## Active Feature: demo\ntracker: local\n")
    (world.base / "home/.ww/.walter-worker").touch()
    run("add", "x", "--type", "ticket", "--body-file", str(world.file("b.md", "Do.\n\nVerify: ok\n")))
    run("claim", "TICKET-01")
    assert run("handoff", "--file", form("TICKET-01-x（Note: rest）"))[0] == 0
    assert re.search(r"handed-off: work @ code \S+Z — see map\n$", (world.local / "issues/TICKET-01-x.md").read_text())
    assert (world.local / "map.md").read_text().startswith("# demo\n\n## Handoff — 2026-12-28")
    code, said = run("resume")
    assert code == 0 and "the reader is written" in said and "TICKET-01-x" in said
    run("resume", "--goal", "go on")
    run("resume", "--goal", "go on")
    assert (world.local / "issues/_feature.md").read_text().count("branch: work @ code — go on") == 1


def test_a_local_branch_that_handed_off_is_not_called_active(world, run):
    """The branches are registered in _feature.md and the handoffs stand in map.md."""
    world.use_local()
    world.file("../home/.ww/tracker/demo/issues/_feature.md",
               "# [demo] feature\n\nbranch: gone @ tree — a\n\nbranch: auto @ tree — b\n\nbranch: here @ tree — c\n")
    world.file("../home/.ww/tracker/demo/map.md",
               "# demo\n\n## Handoff — 2026-12-28 — gone @ tree\n- phase: Map\n\n## Handoff — 2026-12-28 — auto @ tree（自动生成）\n- phase: Map\n")
    active = [line for line in run("resume")[1].splitlines() if "may still be active" in line]
    assert len(active) == 1 and "here @ tree" in active[0]


# ── resume ──────────────────────────────────────────────────────────────────


def test_resume_gathers_the_facts_and_writes_nothing(world, run):
    world.file("docs/features/demo/design/demo-design.md", DESIGN)
    world.file("docs/features/demo/impl-plan/demo-impl-plan.md", "---\nfeature: demo\ntype: impl-plan\nstate: draft\n---\n"
               "## IMPL-A — x\n\n**状态：** 已完成 2026-12-01（PR #1）\n\n## IMPL-B — y\n\n**Status:** in progress: half\n\n## IMPL-C — z\n")
    world.file("docs/features/demo/test-plan/demo-test-plan.md", "---\nfeature: demo\ntype: test-plan\nstate: draft\n---\n"
               "| ID | Case | Result |\n|---|---|---|\n| TST-A | x | pass 2026-12-01 |\n| TST-B | y | 未跑 |\n")
    m = world.issue("the map", "wayfinder:map", body="phase: Downstream\n", comments=[
        (ago(9), "branch: old @ gone — x"), (ago(5), "## Handoff — d — other @ tree"), (ago(1), "branch: other @ tree — the site")])
    world.issue("held", "claimed", comments=[(ago(1), "claimed-by: other @ tree x")])
    world.issue("free")
    code, said = run("resume")
    assert code == 0 and "Last handoff" in said and "Fixed facts" in said
    assert "demo-design.md: draft, version 0.3.1" in said and "1 done, 1 in progress, 1 without a mark" in said and "1 pass, 1 not run" in said
    assert "QUES-A" in said and f"Tracker: me/tracker#{m}" in said and "impl-plan" in said
    assert re.search(r"#2 held.*other @ tree", said) and "other @ tree — the site" in said and "gone" not in said
    assert not world.writes() and not any(c[:2] == ["feature", "edit"] for c in world.ww("calls"))


def test_resume_with_a_goal_registers_the_branch_once(world, run):
    n = world.issue("[demo] feature")
    assert run("resume", "--goal", "finish it")[0] == 0 and run("resume", "--goal", "finish the rest")[0] == 0
    assert world.said(n) == ["branch: work @ code — finish it"]


def test_resume_without_a_record_or_a_feature_opens_nothing(world, run):
    world.file("docs/features/demo/prd/demo-prd.md", "---\nfeature: demo\ntype: prd\nstate: final\n---\n# x\n")
    code, said = run("resume", "--goal", "x")
    assert code == 0 and "no tracker record" in said and "demo-prd.md: final" in said
    (world.repo / "CLAUDE.local.md").unlink()
    code, said = run("resume")
    assert code == 0 and "--feature" in said
    assert not world.writes()


def test_resume_says_so_when_ww_shows_nothing(world, run):
    world.set(world.ww_file, show="")
    assert "There is no handoff yet" in run("resume")[1]


def test_resume_without_ww_shows_the_newest_handoff_itself(world, run):
    (world.base / "bin/ww").unlink()
    world.file("CLAUDE.local.md", "## Active Feature: demo\ntracker: github:me/tracker\n")
    world.issue("[demo] feature", comments=[(ago(5), "## Handoff — old"), (ago(3), "## Handoff — new\n- phase: Map"), (ago(1), "claimed-by: x")])
    said = run("resume")[1]
    assert "## Handoff — new" in said and "## Handoff — old" not in said


def test_the_claim_of_a_folder_that_begins_with_the_same_word_is_not_released(world, run, form, monkeypatch):
    n = world.issue("theirs", "claimed", comments=[(ago(1), "claimed-by: work @ my a x")])
    mine = world.issue("mine", "claimed", comments=[(ago(1), "claimed-by: work @ my b x")])
    file = world.file("raw/h.md", FORM.format(claimed=f"#{n}, #{mine}").replace("work @ code", "work @ my b"))
    code, said = run("handoff", "--file", str(file))
    assert code == 0 and "Not released" in said and len(world.said(n)) == 1 and len(world.said(mine)) == 2
