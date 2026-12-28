"""tools/sdd_tracker.py open: tickets from an impl-plan."""

import re
import shutil
import subprocess
import sys

import pytest
from test_sdd_tracker_fakes import ROOT, run, world  # noqa: F401

FIXTURES = ROOT / "skills/spec-ticket/tests/fixtures"
PLAN = "docs/features/{0}/impl-plan/{0}-impl-plan.md"


def put(world, name: str):
    shutil.copytree(FIXTURES / name, world.repo / "docs/features" / name)
    return world.repo / PLAN.format(name)


def compare(issues, expected) -> str:
    """What tools/check_spec_ticket_fixture.py finds wrong."""
    done = subprocess.run([sys.executable, "-B", str(ROOT / "tools/check_spec_ticket_fixture.py"), str(issues), str(expected)], capture_output=True, text=True)
    return "" if done.returncode == 0 else done.stdout


# ── the fixtures, in local files ────────────────────────────────────────────


@pytest.mark.parametrize("name", ["basic", "add-edge", "links"])
def test_the_fixtures_give_the_expected_files(world, run, name):
    world.use_local()
    plan = put(world, name)
    code, said = run("open", name)
    issues = world.local.parent / name / "issues"
    assert f"The parent ticket is new: {issues / '_feature.md'}" in said
    assert code == 0 and not compare(issues, FIXTURES / name / "expected.txt")
    if name != "links":
        with plan.open("a") as f:
            f.write((FIXTURES / name / "added-section.md").read_text())
        assert run("open", name)[0] == 0
        assert not compare(issues, FIXTURES / name / "expected-added.txt")
        before = {p: p.read_text() for p in issues.iterdir()}
        code, said = run("open", name)
        assert code == 0 and "Nothing new" in said and before == {p: p.read_text() for p in issues.iterdir()}


def test_the_real_plan_of_this_repository(world, run):
    old = subprocess.run(["git", "show", f"0eb2437:{PLAN.format('spec-driven-development')}"], cwd=ROOT, capture_output=True, text=True)
    if old.returncode:
        pytest.skip("a shallow clone lacks the commit")
    world.use_local()
    world.file(PLAN.format("spec-driven-development"), old.stdout)
    code, said = run("open", "spec-driven-development")
    assert code == 0 and "本批 spec 修改完成" in said and "报告部分" not in said and "No Open Questions table" in said
    assert not compare(world.local.parent / "spec-driven-development/issues", FIXTURES / "sdd-real/expected.txt")


@pytest.mark.parametrize("name, places", [("blocking-ques", ["QUES-A"]), ("blocking-sub", ["blocking-sub-design.md", "blocked-child-design.md"]),
                                          ("cycle", ["IMPL-A", "IMPL-B"])])
def test_what_stops_it(world, run, name, places):
    world.use_local()
    put(world, name)
    code, said = run("open", name)
    assert code == 1 and all(p in said for p in places) and "clean-child" not in said and "QUES-B" not in said
    assert not (world.local.parent / name).exists()


def test_a_sub_feature_is_not_stopped_by_its_parent_or_sibling(world, run):
    world.use_local()
    put(world, "blocking-sub")
    assert run("open", "clean-child")[0] == 0
    assert not compare(world.local.parent / "clean-child/issues", FIXTURES / "blocking-sub/features/clean-child/expected.txt")


def test_no_plan_and_a_task_that_stands_twice(world, run):
    world.use_local()
    code, said = run("open", "demo")
    assert code == 1 and "spec-write" in said
    assert "Demo" in run("open", "Demo")[1]  # never the active feature instead
    world.file(PLAN.format("demo"), "## IMPL-A — x\n\n## IMPL-A — y\n")
    code, said = run("open", "demo")
    assert code == 1 and "IMPL-A" in said


def test_the_path_of_the_plan_names_the_feature(world, run):
    world.use_local()
    plan = put(world, "links")
    assert run("open", str(plan))[0] == 0 and (world.local.parent / "links/issues/_feature.md").is_file()


def test_a_file_whose_title_somebody_changed_is_still_the_ticket(world, run):
    world.use_local()
    world.file(PLAN.format("demo"), "## IMPL-B — b\n\n## IMPL-AA — aa\n")
    said = run("open", "demo")[1]
    assert said.index("IMPL-B ->") < said.index("IMPL-AA ->")
    file = world.local / "issues/IMPL-B-b.md"
    file.write_text(file.read_text().replace("# [demo] IMPL-B — b", "# My own title"))
    code, said = run("open", "demo")
    assert code == 0 and "Nothing new" in said and file.read_text().startswith("# My own title")


def test_only_the_mark_is_left_out_of_a_ticket(world, run):
    world.use_local()
    world.file(PLAN.format("demo"), "## IMPL-A — a\n\n**Status:** todo\n\nVerify:\n\n- Status: 200 for each page\n")
    run("open", "demo")
    text = (world.local / "issues/IMPL-A-a.md").read_text()
    assert "todo" not in text and "- Status: 200 for each page" in text


def test_the_report_names_what_was_left_out(world, run):
    world.use_local()
    world.file(PLAN.format("demo"), """## IMPL-A — a

**状态：** 已完成 2026-12-01（PR #1）
**依赖：** 无。**挡住：** 无。

## IMPL-B — b

**状态：** 进行中
**依赖：** IMPL-A、IMPL-Z、the vendor's answer。**挡住：** IMPL-C。

```
## IMPL-X — an example
```

## IMPL-C — c

**Depends on:** none. **Blocks:** none

## IMPL-D — d

Status: dropped 2026-12-01 (ARD-B)
""")
    code, said = run("open", "demo")
    assert code == 0 and sorted(p.stem for p in (world.local / "issues").iterdir()) == ["IMPL-B-b", "IMPL-C-c", "_feature"]
    assert re.search(r"(?m)finished.*IMPL-A.*IMPL-D", said) and "IMPL-Z" in said and "the vendor's answer" in said
    assert "IMPL-B blocks IMPL-C, but" in said and "IMPL-X" not in said
    text = (world.local / "issues/IMPL-B-b.md").read_text()
    assert "进行中" not in text and "## IMPL-X — an example" in text
    world.file(PLAN.format("demo"), "## IMPL-C — c\n")
    assert "IMPL-B" in run("open", "demo")[1]


def test_a_word_done_further_down_does_not_finish_a_task(world, run):
    world.use_local()
    world.file(PLAN.format("demo"), "## IMPL-A — a\n\nStatus: todo\n\n- parser\n  - Status: done\n")
    code, said = run("open", "demo")
    assert code == 0 and "finished" not in said and (world.local / "issues/IMPL-A-a.md").is_file()


def test_a_range_of_dependencies_waits_for_each_task_in_it(world, run):
    world.use_local()
    others = "".join(f"## IMPL-{x} — t\n\n**Depends on:** none\n**Blocks:** IMPL-F\n\n" for x in "BCDE")
    world.file(PLAN.format("demo"), others + "## IMPL-F — f\n\n**Depends on:** IMPL-B to IMPL-D, [IMPL-E](#e)\n**Blocks:** none\n")
    code, said = run("open", "demo")
    waits = re.search(r"(?m)^Blocked by:.*$", (world.local / "issues/IMPL-F-f.md").read_text())[0]
    assert code == 0 and all(f"IMPL-{x}" in waits for x in "BCDE")


# ── links ───────────────────────────────────────────────────────────────────


def test_links_open_from_the_ticket(world, run):
    world.use_local()
    put(world, "links")
    run("open", "links")
    a, b = ((world.local.parent / "links/issues" / f).read_text() for f in ("IMPL-A-store.md", "IMPL-B-write-path-v2.md"))
    plan = PLAN.format("links")
    assert f"Source: {plan}#impl-a--读侧-store\n" in a and "(docs/features/links/design/links-design.md#cache)" in a
    assert f"Source: {plan}#impl-b--write-path-v2\n" in b
    assert f"[IMPL-A]({plan}#impl-a--读侧-store)" in b and "[standard](skills/spec-organize/SPEC-STANDARD.md)" in b


def test_links_in_code_and_to_the_web_stay(world, run):
    world.file(PLAN.format("demo"), "## IMPL-A — a\n\n[w](https://x.org/a) `[c](../x.md)` [d](../design/x.md \"t\")\n\n```\n[e](../y.md)\n```\n")
    assert run("open", "demo", "--yes")[0] == 0
    base = "https://github.com/me/code/blob/main/docs/features/demo/"
    body = world.issues()["2"]["body"]
    assert f'[w](https://x.org/a) `[c](../x.md)` [d]({base}design/x.md "t")' in body and "[e](../y.md)" in body
    assert f"Source: {base}impl-plan/demo-impl-plan.md#impl-a--a\n" in body


# ── GitHub ──────────────────────────────────────────────────────────────────


def test_github_lists_first_and_opens_only_with_yes(world, run):
    put(world, "basic")
    code, said = run("open", "basic")
    assert code == 0 and "--yes" in said and "IMPL-D" in said and "IMPL-A blocks IMPL-C" in said and not world.writes()
    code, said = run("open", "basic", "--yes")
    issues = world.issues()
    assert code == 0 and [i["title"] for i in issues.values()] == [
        "[basic] feature", "[basic] IMPL-A — Schema first", "[basic] IMPL-B — Read API", "[basic] IMPL-C — Write API", "[basic] IMPL-D — UI page"]
    assert issues["1"]["labels"] == ["feature:basic", "host:box"]
    assert issues["5"]["waits"] == ["3", "4"] and issues["5"]["parent"] == "1"
    assert issues["5"]["labels"] == ["feature:basic", "host:box", "project:code", "ready-for-agent"]
    rows = (world.repo / "docs/features/basic/raw/state/spec-ticket-map.md").read_text().splitlines()
    assert rows[0] == "| IMPL | tracker | ticket | title | created |"
    assert re.fullmatch(r"\| IMPL-A \| github \| #2 \| \[basic\] IMPL-A — Schema first \| \d{4}-\d\d-\d\d \|", rows[3])
    world.set(world.gh_file, calls=[])
    code, said = run("open", "basic")
    assert code == 0 and "Nothing new" in said and "--yes" not in said
    assert run("open", "basic", "--yes")[0] == 0 and not world.writes()


def test_without_the_label_for_agents_it_is_said(world, run):
    world.set(world.gh_file, labels=[])
    put(world, "links")
    assert "ready-for-agent" in run("open", "links", "--yes")[1]
    assert "ready-for-agent" not in world.issues()["2"]["labels"]


def test_another_worktree_finds_the_tickets_also_when_the_search_lags(world, run):
    put(world, "add-edge")
    run("open", "add-edge", "--yes")
    shutil.rmtree(world.repo / "docs/features/add-edge/raw")
    world.set(world.gh_file, lag=1, calls=[])
    assert run("open", "add-edge", "--yes")[0] == 0
    assert len(world.issues()) == 3 and not world.writes()
    assert "found " in (world.repo / "docs/features/add-edge/raw/state/spec-ticket-map.md").read_text()


def test_stopped_half_way_it_goes_on_without_a_duplicate(world, run):
    plan = put(world, "basic")
    whole = plan.read_text()
    plan.write_text(whole[:whole.index("## IMPL-C")])
    run("open", "basic", "--yes")
    plan.write_text(whole)
    assert run("open", "basic", "--yes")[0] == 0
    assert sorted(i["title"] for i in world.issues().values()) == sorted({i["title"] for i in world.issues().values()}) and len(world.issues()) == 5


def test_a_new_task_that_blocks_an_old_ticket_adds_that_edge_and_two_old_ones_are_named(world, run):
    plan = put(world, "add-edge")
    run("open", "add-edge", "--yes")
    with plan.open("a") as f:
        f.write((FIXTURES / "add-edge/added-section.md").read_text())
    code, said = run("open", "add-edge")
    assert "IMPL-C" in said and re.search(r"IMPL-B.*waits.*IMPL-C", said)
    run("open", "add-edge", "--yes")
    assert world.issues()["3"]["waits"] == ["2", "4"]
    plan.write_text(plan.read_text().replace("**依赖：** 无。**挡住：** IMPL-B。\n\n**Verify:** the second", "**依赖：** IMPL-A。**挡住：** IMPL-B。\n\n**Verify:** the second"))
    code, said = run("open", "add-edge", "--yes")
    assert code == 0 and "gh issue edit 4 --add-blocked-by 2" in said and not world.issues()["4"]["waits"]


def test_a_small_ticket_about_a_task_is_not_the_ticket_of_the_task(world, run):
    put(world, "links")
    world.issue("[links] IMPL-A follow-up", "feature:links")
    world.issue("[links] IMPL-B — an older title", "feature:links")
    said = run("open", "links")[1]
    assert "To open: IMPL-A" in said and "Tickets that are there: IMPL-B" in said


def test_an_open_map_is_the_parent(world, run):
    put(world, "links")
    n = world.issue("the map", "wayfinder:map", "feature:links")
    run("open", "links", "--yes")
    assert len(world.issues()) == 3 and world.issues()["2"]["parent"] == n


def test_a_map_made_later_is_the_parent_and_not_the_one_in_the_map_file(world, run):
    plan = put(world, "add-edge")
    run("open", "add-edge", "--yes")
    n = world.issue("the map", "wayfinder:map", "feature:add-edge")
    with plan.open("a") as f:
        f.write((FIXTURES / "add-edge/added-section.md").read_text())
    assert run("open", "add-edge", "--yes")[0] == 0
    assert world.issues()[str(int(n) + 1)]["parent"] == n
