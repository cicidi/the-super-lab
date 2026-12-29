"""tools/sdd_tracker.py open: tickets from an impl-plan."""

import re
import shutil
import subprocess
import sys

import pytest
from test_sdd_tracker_fakes import ROOT, run, world  # noqa: F401  (it also puts tools/ on the path)

from sdd_tracker_store import BLOCKER, LINKS, PARENT, GitHub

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


# ── an edge between two tickets that are there ──────────────────────────────


def edge(world, **gh) -> list[list[str]]:
    """Add the edge "2 waits for 1" with a gh in this state; the calls of gh it took."""
    world.issue("first"), world.issue("second")
    tracker = GitHub("me/tracker", "host:box", "demo")
    world.set(world.gh_file, calls=[], **gh)
    tracker.add_blocker("2", "1")
    return world.gh_calls()


def test_a_gh_that_knows_the_flag_adds_the_edge_with_it(world):
    assert edge(world) == [["issue", "edit", "2", "--add-blocked-by", "1", "--repo", "me/tracker"]]
    assert world.issues()["2"]["waits"] == ["1"]


def test_a_gh_without_the_flag_adds_the_edge_through_its_api(world):
    calls = edge(world, old=True)
    assert world.issues()["2"]["waits"] == ["1"] and not world.issues()["1"]["waits"]
    assert all(c[:2] == ["api", "graphql"] for c in calls[1:])


@pytest.mark.parametrize("gh, calls", [({"refuses": "edit"}, 1), ({"old": True, "refuses": "graphql"}, 2)])
def test_another_error_is_said_as_it_is_and_nothing_else_is_tried(world, gh, calls):
    with pytest.raises(SystemExit, match="could not connect"):
        edge(world, **gh)
    assert len(world.gh_calls()) == calls and not world.issues()["2"]["waits"]


# ── a gh before 2.94.0 ──────────────────────────────────────────────────────


def repair(world, said: str) -> int:
    """Run the lines that the message gives, as a person would; how many there are."""
    world.set(world.gh_file, refuses="")
    lines = re.findall(r"(?m)^ +(gh api graphql .*)$", said)
    for line in lines:
        subprocess.run(line, shell=True, check=True)
    return len(lines)


def small(world, run, *blockers: str) -> tuple[int, str]:
    return run("add", "small", "--type", "ticket", "--body-file", str(world.file("b.md", "Verify: it works.\n")), "--blocked-by", ",".join(blockers))


def test_a_newer_gh_gets_the_same_call_as_before(world, run):
    a, b, main = world.issue("a"), world.issue("b"), world.issue("[demo] feature")
    assert small(world, run, a, b)[0] == 0
    assert [c for c in world.writes() if c[0] == "issue"] == [["issue", "create", "--title", "[demo] small", "--body-file", "-", "--label", "feature:demo", "--label", "host:box",
                               "--label", "project:code", "--parent", main, "--blocked-by", f"{a},{b}", "--repo", "me/tracker"]]
    assert not any("mutation" in word for call in world.gh_calls() for word in call)


def test_wayfinder_names_the_same_mutation_and_the_versions():
    skill = (ROOT / "import-skills/wayfinder/SKILL.md").read_text(encoding="utf-8")
    assert re.search(r"(?<=\{)\w+(?=\(input)", LINKS[BLOCKER])[0] in skill and "2.48.0" in skill and "2.94.0" in skill


def test_an_old_gh_opens_the_same_tickets(world, run):
    put(world, "basic")
    assert run("open", "basic", "--yes")[0] == 0
    new = {n: (i["title"], i["body"], i["labels"], i["parent"], i["waits"]) for n, i in world.issues().items()}
    shutil.rmtree(world.repo / "docs/features/basic/raw")
    world.set(world.gh_file, issues={}, old=True)
    assert run("open", "basic", "--yes")[0] == 0
    assert new == {n: (i["title"], i["body"], i["labels"], i["parent"], i["waits"]) for n, i in world.issues().items()}


def test_with_an_old_gh_a_wrong_number_opens_nothing(world, run):
    world.issue("[demo] feature")
    world.set(world.gh_file, old=True)
    code, said = small(world, run, "99")
    assert code == 1 and "number of 99" in said and len(world.issues()) == 1


@pytest.mark.parametrize("old, tries", [(False, 1), (True, 2)])  # an old gh stops at the flag the first time
def test_a_refused_create_is_not_tried_again(world, run, old, tries):
    world.issue("[demo] feature")
    world.set(world.gh_file, old=old, refuses="create")
    code, said = small(world, run, "1")
    assert code == 1 and "could not connect" in said and len(world.issues()) == 1
    assert sum(c[:2] == ["issue", "create"] for c in world.gh_calls()) == tries


@pytest.mark.parametrize("refuses, parent, waits, lines", [("addBlockedBy", "2", [], 1), ("addSubIssue", "", ["1"], 1), ("mutation", "", [], 2)])
def test_an_issue_without_its_links_is_named_with_the_lines_that_repair_it(world, run, refuses, parent, waits, lines):
    world.issue("first"), world.issue("[demo] feature")
    world.set(world.gh_file, old=True, refuses=refuses)
    code, said = small(world, run, "1")
    assert code == 1 and "https://github.com/me/tracker/issues/3" in said and "could not connect" in said
    assert ("its parent #2" in said) == (not parent) and ("its blocker #1" in said) == (not waits)
    assert (world.issues()["3"]["parent"], world.issues()["3"]["waits"]) == (parent, waits)
    assert repair(world, said) == lines
    assert (world.issues()["3"]["parent"], world.issues()["3"]["waits"]) == ("2", ["1"]) and len(world.issues()) == 3


def test_a_blocker_that_is_named_twice_is_added_once(world, run):
    world.issue("first"), world.issue("[demo] feature")
    world.set(world.gh_file, old=True)
    assert small(world, run, "1", "1")[0] == 0 and world.issues()["3"]["waits"] == ["1"]


def test_each_link_that_failed_has_its_own_reason(world, run):
    n = world.issue("[demo] feature")
    world.set(world.gh_file, old=True, refuses="addSubIssue")
    tracker = GitHub("me/tracker", "host:box", "demo")
    world.issue("first"), world.issue("second", waits=["2"])
    with pytest.raises(SystemExit) as stop:
        tracker._link("3", [(PARENT, n), (BLOCKER, "2")])
    said = str(stop.value.code)
    assert "its parent #1: could not connect" in said and re.search(r"its blocker #2: .*already been taken", said)
    assert "were not done" not in said


def test_a_rerun_opens_a_ticket_without_its_parent_no_second_time_and_names_it(world, run):
    put(world, "basic")
    world.set(world.gh_file, old=True, refuses="addSubIssue")
    assert run("open", "basic", "--yes")[0] == 1 and len(world.issues()) == 2
    world.set(world.gh_file, refuses="", lag=2)  # the search does not find the new ticket yet, also after the wait
    assert run("open", "basic", "--yes")[0] == 0 and len(world.issues()) == 5
    for more in (["--yes"], []):
        code, said = run("open", "basic", *more)
        assert code == 0 and "the ticket of IMPL-A has no parent" in said and said.count("has no parent") == 1
    subprocess.run(re.search(r"gh api graphql .*", said)[0], shell=True, check=True)
    assert world.issues()["2"]["parent"] == "1" and "has no parent" not in run("open", "basic", "--yes")[1]


def test_open_that_an_old_gh_stops_half_way_goes_on_and_names_the_missing_edge(world, run):
    put(world, "basic")
    world.set(world.gh_file, old=True, refuses="addBlockedBy")
    code, said = run("open", "basic", "--yes")
    assert code == 1 and "its blocker #2" in said and len(world.issues()) == 3  # the parent, IMPL-A, and IMPL-B without its edge
    world.set(world.gh_file, refuses="")
    code, said = run("open", "basic", "--yes")
    assert code == 0 and "IMPL-B waits for IMPL-A" in said and not world.issues()["3"]["waits"]
    assert [i["title"][8:14] for i in world.issues().values()] == ["featur", "IMPL-A", "IMPL-B", "IMPL-C", "IMPL-D"]
    subprocess.run(re.search(r"gh api graphql .*", said)[0], shell=True, check=True)
    assert world.issues()["3"]["waits"] == ["2"] and "that is not written" not in run("open", "basic", "--yes")[1]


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
