"""tools/sdd_tracker.py claim, done, add and next, on GitHub and in the local folder."""

import fcntl
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from threading import Event, local
from types import SimpleNamespace

import pytest
from test_sdd_tracker_fakes import ROOT, ago, run, world  # noqa: F401

ME = "claude-6a840baf5d8c3ff2 work @ code"
TICKET = "Do it.\n\nVerify: it works.\n"
MAP = "phase: Map\nfeature: demo\nlast_action: 2026-12-01 — made\n\n## Destination\n\nThere.\n\n## Decisions so far\n\n<!-- the index -->\n\n## Out of scope\n"


# ── claim ───────────────────────────────────────────────────────────────────


def test_claim_adds_the_label_and_a_comment_and_shows_the_ticket(world, run):
    n = world.issue("[demo] small", body="The work")
    code, said = run("claim", n)
    assert code == 0 and "The work" in said and f"Tracker: me/tracker#{n}" in said
    assert "claimed" in world.issues()[n]["labels"]
    assert re.fullmatch(rf"claimed-by: {ME} \d{{4}}-\d\d-\d\dT\d\d:\d\d:\d\dZ", world.said(n)[0])


def test_claim_stops_at_a_closed_or_blocked_one(world, run):
    a = world.issue("a", state="CLOSED", reason="COMPLETED")
    b = world.issue("b")
    c = world.issue("c", waits=[a, b])
    assert run("claim", a)[0] == 1 and "reopening" in run("claim", a)[1]
    code, said = run("claim", c)
    assert code == 1 and f"#{b}" in said and f"#{a}" not in said
    assert not world.writes()


@pytest.mark.parametrize("comments, free", [
    ([(ago(1), "claimed-by: other @ tree x")], False),
    ([(ago(1), "claimed-by: 2026 /srv/x PST")], False),                                   # not in the written form
    ([(ago(25), "claimed-by: other @ tree x")], True),
    ([(ago(3), "claimed-by: other @ tree x"), (ago(2), "handed-off: other @ tree x — see #1")], True),
    ([(ago(3), "claimed-by: other @ tree x"), (ago(2), "handed-off: work @ code x — see #1")], False),
    ([(ago(3), "claimed-by: codex-aaaaaaaaaaaaaaaa work @ code x"),
      (ago(2), "handed-off: codex-aaaaaaaaaaaaaaaa @ tree x — see #1")], False),
    ([(ago(3), "handed-off: other @ tree x"), (ago(2), "claimed-by: other @ tree x")], False),
    ([(ago(3), "claimed-by: other @ tree x"), (ago(2), "claimed-by: third @ t x"), (ago(2), "released: third @ t")], False),
    ([], True),
])
def test_only_a_live_claim_stops(world, run, comments, free):
    n = world.issue("a", "claimed", comments=comments)
    code, said = run("claim", n)
    assert (code == 0) == free, said
    assert free or comments[0][1].split(": ", 1)[1] in said or comments[-1][1].split(": ", 1)[1] in said
    assert bool(world.writes()) == free


def test_a_live_claim_counts_also_when_somebody_took_the_label_off(world, run):
    n = world.issue("a", comments=[(ago(1), "claimed-by: other @ tree x")])
    assert "held by other @ tree" in run("next")[1]
    assert run("claim", n)[0] == 1 and not world.writes()


def test_legacy_handoffs_preserve_other_claims_in_mixed_history(world, run):
    current = "codex-aaaaaaaaaaaaaaaa main @ code x"
    comments = [
        (ago(8), "claimed-by: first @ shared tree x"),
        (ago(7), f"claimed-by: {current}"),
        (ago(6), "claimed-by: second @ shared tree x"),
        (ago(5), "handed-off: first @ shared tree x — see #1"),
        (ago(4), "handed-off: unrelated @ shared tree x — see #1"),
    ]
    ticket = world.issue("mixed", comments=comments)
    code, said = run("claim", ticket)
    assert code == 1 and current in said

    comments.append((ago(3), f"handed-off: {current} — see #1"))
    ticket = world.issue("mixed after the Codex handoff", comments=comments)
    code, said = run("claim", ticket)
    assert code == 1 and "second @ shared tree" in said and not world.writes()


def test_late_legacy_handoff_cannot_release_a_reused_context(world, run):
    ticket = world.issue("reused workspace", comments=[
        (ago(5), "claimed-by: other @ tree x"),
        (ago(4), "handed-off: other @ tree x — see #1"),
        (ago(3), "claimed-by: other @ tree x"),
        (ago(2), "handed-off: other @ tree x — see #1"),
    ])
    assert run("claim", ticket)[0] == 1 and not world.writes()


def test_a_claim_left_from_before_a_reopening_does_not_count(world, run):
    n = world.issue("a", comments=[(ago(1), "claimed-by: other @ tree x"), (ago(1), "done: code@abc")])
    assert run("claim", n)[0] == 0


def test_claiming_again_keeps_the_claim(world, run):
    n = world.issue("a")
    run("claim", n)
    assert run("claim", n)[0] == 0
    assert len(world.said(n)) == 1


def test_a_worktree_whose_name_begins_the_same_is_another_one(world, run):
    n = world.issue("a", "claimed", comments=[(ago(1), "claimed-by: work @ code-two x"), (ago(1), "released: work @ code")])
    assert run("claim", n)[0] == 1


def test_ww_watch_reads_every_comment_as_one_of_a_session(world, run):
    word = re.compile(r"\s*(?:claimed-by|released|handed-off|done):(.*)")  # WORD in walter-worker's ww/watch.py; "@" for another account
    n = world.issue("a")
    run("claim", n)
    run("done", n, "--commit", "HEAD")
    assert all("@" in word.match(text)[1] for text in world.said(n)) and len(world.said(n)) == 2


def test_of_two_claims_at_once_the_earlier_wins(world, run):
    n = world.issue("a")
    world.set(world.gh_file, rival="claimed-by: other @ tree x")
    code, said = run("claim", n)
    assert code == 1 and "other @ tree" in said
    assert world.said(n)[-1] == f"released: {ME}"


def test_claim_reports_a_write_that_is_not_yet_visible(world, run, monkeypatch):
    from sdd_tracker_store import GitHub

    read_issue = GitHub.issue

    def delayed_issue(self, number):
        issue = read_issue(self, number)
        issue["comments"] = []
        return issue

    ticket = world.issue("delayed comment")
    monkeypatch.setattr(GitHub, "issue", delayed_issue)
    code, said = run("claim", ticket)
    assert code == 1 and "Could not confirm" in said and "retry" in said
    assert "Another session claimed" not in said
    assert world.said(ticket)[-1] == f"released: {ME}"
    monkeypatch.setattr(GitHub, "issue", read_issue)
    assert run("claim", ticket)[0] == 0


def test_nested_claude_sessions_do_not_share_the_inherited_codex_claim(world, run, monkeypatch):
    monkeypatch.setenv("CODEX_THREAD_ID", "outer-codex")
    ticket = world.issue("nested sessions")
    assert run("claim", ticket)[0] == 0
    code, said = run("claim", ticket)
    assert code == 0 and "This session holds it already" in said

    monkeypatch.setenv("CLAUDE_CODE_SESSION_ID", "inner-claude-two")
    code, said = run("claim", ticket)
    assert code == 1 and "held by another session" in said
    assert len(world.said(ticket)) == 1


@pytest.mark.parametrize("resume_inside_claude", [False, True], ids=["leave-claude", "enter-claude"])
def test_resumed_codex_in_a_different_claude_environment_cannot_take_an_active_claim(
    world, run, monkeypatch, resume_inside_claude,
):
    monkeypatch.setenv("CODEX_THREAD_ID", "resumed-codex")
    if resume_inside_claude:
        monkeypatch.delenv("CLAUDE_CODE_SESSION_ID")
    ticket = world.issue("claimed before changing the surrounding Claude session")
    assert run("claim", ticket)[0] == 0
    original = world.said(ticket)

    if resume_inside_claude:
        monkeypatch.setenv("CLAUDE_CODE_SESSION_ID", "outer-claude")
    else:
        monkeypatch.delenv("CLAUDE_CODE_SESSION_ID")
    code, said = run("claim", ticket)
    assert code == 1 and "held by another session" in said
    assert run("done", ticket, "--no-commit", "work finished")[0] == 1
    assert world.issues()[ticket]["state"] == "OPEN" and world.said(ticket) == original


def test_claim_refuses_the_main_issue(world, run):
    for n in (world.issue("[demo] feature"), world.issue("the map", "wayfinder:map")):
        code, said = run("claim", n)
        assert code == 1 and "next" in said
        assert run("done", n)[0] == 1
    assert not world.writes()


def test_an_issue_of_another_repository_and_a_word_are_refused(world, run):
    n = world.issue("a")
    assert run("claim", f"other/repo#{n}")[0] == 1 and run("claim", "abc")[0] == 1 and run("claim", "99")[0] == 1
    assert run("claim", f"https://github.com/me/tracker/issues/{n}")[0] == 0


# ── done ────────────────────────────────────────────────────────────────────


def test_done_names_the_commit_closes_and_takes_the_label_off(world, run):
    n = world.issue("a", "claimed", comments=[(ago(1), f"claimed-by: {ME} x")])
    code, said = run("done", n)
    assert code == 0 and "first thing" in said
    assert world.said(n)[-1] == f"done: code@{world.git('rev-parse', '--short', 'HEAD')}"
    assert world.issues()[n]["state"] == "CLOSED" and "claimed" not in world.issues()[n]["labels"]
    world.set(world.gh_file, calls=[])
    assert run("done", n)[0] == 0 and not world.writes()


def test_done_on_an_issue_that_a_pull_request_closed(world, run):
    n = world.issue("a", "claimed", state="CLOSED", reason="COMPLETED")
    assert run("done", n)[0] == 0
    assert world.said(n)[-1].startswith("done: code@") and "claimed" not in world.issues()[n]["labels"]


def test_done_takes_another_commit_and_refuses_an_unknown_one(world, run):
    first = world.git("rev-parse", "--short", "HEAD")
    world.git("commit", "-q", "--allow-empty", "-m", "second thing")
    n = world.issue("a")
    assert run("done", n, "--commit", "abcdef1")[0] == 1
    assert run("done", n, "--commit=--output=made")[0] == 1 and not list(world.repo.glob("made*"))
    code, said = run("done", n, "--commit", first)
    assert code == 0 and "first thing" in said and world.said(n) == [f"done: code@{first}"]


def test_done_without_a_commit_since_the_claim_wants_to_know_more(world, run):
    n = world.issue("a", "claimed", comments=[(ago(-1), f"claimed-by: {ME} x")])
    code, said = run("done", n)
    assert code == 1 and "--commit" in said and "--no-commit" in said and not world.writes()
    assert run("done", n, "--no-commit", "asked the vendor")[0] == 0
    assert world.said(n)[-1] == "done: asked the vendor"


def test_the_answer_of_a_brief_goes_to_the_brief_and_its_gist_to_the_map(world, run):
    m = world.issue("the map", "wayfinder:map", body=MAP.replace("\n", "\r\n"))
    n = world.issue("Which one?", "wayfinder:grilling", "claimed", parent=m)
    answer = world.file("answer.md", "The second one, because.\n")
    assert run("done", n)[0] == 1 and run("done", n, "--answer-file", str(answer))[0] == 1
    assert not world.writes()
    assert run("done", n, "--answer-file", str(answer), "--gist", "the second one")[0] == 0
    assert world.said(n) == ["The second one, because."]
    assert world.issues()[n]["reason"] == "COMPLETED" and "claimed" not in world.issues()[n]["labels"]
    line = f"- [Which one?](https://github.com/me/tracker/issues/{n}) — the second one"
    assert f"## Decisions so far\n\n<!-- the index -->\n\n{line}\n\n## Out of scope" in world.issues()[m]["body"]


def test_out_of_scope_closes_as_not_planned_and_names_what_waited(world, run):
    m = world.issue("the map", "wayfinder:map", body=MAP)
    n = world.issue("A?", "wayfinder:grilling", parent=m)
    waits = world.issue("B?", "wayfinder:grilling", parent=m, waits=[n])
    code, said = run("done", n, "--out-of-scope", "past the destination")
    assert code == 0 and f"#{waits} B?" in said
    assert world.said(n) == ["out-of-scope: past the destination"] and world.issues()[n]["reason"] == "NOT_PLANNED"
    assert world.issues()[m]["body"].rstrip().endswith(f"/{n}) — past the destination")
    code, said = run("claim", waits)
    assert code == 1 and f"gh issue edit {waits} --remove-blocked-by {n} --repo me/tracker, with gh 2.94.0 or newer" in said  # the code is in another repository


def test_a_brief_that_ended_half_way_is_finished_by_a_second_run_and_nothing_is_said_twice(world, run):
    m = world.issue("the map", "wayfinder:map", body=MAP)
    n = world.issue("Which one?", "wayfinder:grilling", "claimed", parent=m)
    args = ("done", n, "--answer-file", str(world.file("answer.md", "The second one.\n")), "--gist", "the second one")
    world.set(world.gh_file, refuses="edit")
    assert run(*args)[0] == 1 and world.issues()[n]["state"] == "CLOSED" and "the second one" not in world.issues()[m]["body"]
    world.set(world.gh_file, refuses="")
    for _ in range(2):
        assert run(*args)[0] == 0
        assert world.said(n) == ["The second one."] and world.issues()[m]["body"].count("the second one") == 1
    assert "claimed" not in world.issues()[n]["labels"]


def test_done_corrects_the_commit_it_named(world, run):
    first = world.git("rev-parse", "--short", "HEAD")
    world.git("commit", "-q", "--allow-empty", "-m", "of another session")
    n = world.issue("a")
    run("done", n)
    for _ in range(2):
        assert run("done", n, "--commit", first)[0] == 0
    assert len(world.said(n)) == 2 and world.said(n)[-1] == f"done: code@{first}"


def test_what_was_closed_one_way_is_not_said_to_be_closed_the_other_way(world, run):
    a = world.issue("a", state="CLOSED", reason="COMPLETED", comments=[(ago(1), "done: code@abc")])
    b = world.issue("b", state="CLOSED", reason="NOT_PLANNED")
    for args in (("done", a, "--out-of-scope", "no"), ("done", b)):
        code, said = run(*args)
        assert code == 1 and "user" in said
    assert not world.writes()


def test_done_refuses_another_sessions_claim(world, run):
    n = world.issue("a", "claimed", comments=[(ago(1), "claimed-by: other @ tree x")])
    code, said = run("done", n, "--no-commit", "asked")
    assert code == 1 and "other @ tree" in said and not world.writes()


def test_a_file_that_is_missing_or_empty_is_named(world, run):
    m = world.issue("the map", "wayfinder:map", body=MAP)
    n = world.issue("Which one?", "wayfinder:grilling", parent=m)
    for name in ("none.md", str(world.file("empty.md", "\n"))):
        for args in (("done", n, "--answer-file", name, "--gist", "x"), ("add", "x", "--type", "ticket", "--body-file", name), ("handoff", "--file", name)):
            code, said = run(*args)
            assert code == 1 and name in said
    assert not world.writes()


# ── which tracker ───────────────────────────────────────────────────────────


def test_a_feature_name_that_would_leave_its_folder_is_refused(world, run):
    world.use_local()
    for name in ("../x", "/x", "*", "a/b"):
        code, said = run("next", "--feature", name)
        assert code == 1 and "feature name" in said


def test_without_ww_the_tracker_line_counts_and_that_is_said(world, run):
    (world.base / "bin/ww").unlink()
    (world.base / "home/.ww/machine.yaml").write_text("name: attic\nid: x\n")
    world.file("CLAUDE.local.md", "## Active Feature: demo\n```\ntracker: jira\n```\ntracker: github:me/tracker\n")
    n = world.issue("[demo] feature", "host:attic")
    code, said = run("add", "small", "--type", "ticket", "--body-file", str(world.file("b.md", TICKET)))
    assert code == 0 and "tracker:" in said
    assert "host:attic" in world.issues()["2"]["labels"] and world.issues()["2"]["parent"] == n


def test_jira_and_an_unknown_value_stop(world, run):
    world.set(world.ww_file, tracker={"kind": "jira"})
    code, said = run("claim", "1")
    assert code == 1 and "Jira" in said and "spec-ticket" in said
    world.set(world.ww_file, tracker=None)
    world.file("CLAUDE.local.md", "tracker: gitlab\n")
    code, said = run("claim", "1")
    assert code == 1 and "gitlab" in said


def test_a_public_tracker_works_with_a_warning_and_the_message_of_ww_comes_first(world, run):
    world.set(world.gh_file, visibility="PUBLIC")
    world.set(world.ww_file, tracker={"kind": "github", "repo": "", "path": "", "host_label": "", "message": "Read this."})
    code, said = run("claim", world.issue("a"))
    assert code == 0 and said.startswith("Read this.") and "public" in said and "me/code" in said


def test_github_out_of_reach_is_said(world, run):
    world.set(world.gh_file, down=True)
    code, said = run("next")
    assert code == 1 and "could not connect" in said


def test_a_local_tracker_in_an_sdd_repository_is_not_silent(world, run):
    world.use_local()
    (world.repo / "docs/features/spec-driven-development").mkdir(parents=True)
    assert "ARD-V" in run("next")[1]


# ── add ─────────────────────────────────────────────────────────────────────


def test_add_a_ticket_opens_the_parent_first_and_records_it(world, run):
    world.file("docs/features/demo/prd/demo-prd.md", "# x\n")
    code, said = run("add", "small", "--type", "ticket", "--body-file", str(world.file("b.md", TICKET)))
    parent, ticket = world.issues()["1"], world.issues()["2"]
    assert code == 0 and "https://github.com/me/tracker/issues/2" in said
    assert parent["title"] == "[demo] feature" and parent["labels"] == ["feature:demo", "host:box"]
    assert "- PRD: https://github.com/me/code/blob/main/docs/features/demo/prd/demo-prd.md\n" in parent["body"]
    assert ticket["title"] == "[demo] small" and ticket["parent"] == "1"
    assert ticket["labels"] == ["feature:demo", "host:box", "project:code"]
    assert ticket["body"] == TICKET + "\nGenerated by spec-ticket.\n"
    assert ["feature", "edit", "demo", "--tracker-issue", "me/tracker#1"] in world.ww("calls")
    assert ["feature", "activate", "demo", "-p", str(world.repo)] in world.ww("calls")


def test_add_uses_the_main_issue_that_claude_local_md_names(world, run):
    world.file("CLAUDE.local.md", "## Active Feature: demo\n\nTracker issue: me/tracker#1\n\n> text\n")
    n = world.issue("an old name")
    run("add", "small", "--type", "ticket", "--body-file", str(world.file("b.md", TICKET)), "--blocked-by", n)
    assert world.issues()["2"]["parent"] == n and world.issues()["2"]["waits"] == [n]


def test_a_ticket_for_another_feature_does_not_switch_the_checkout(world, run):
    assert run("add", "small", "--type", "ticket", "--feature", "other", "--body-file", str(world.file("b.md", TICKET)))[0] == 0
    assert ["feature", "edit", "other", "--tracker-issue", "me/tracker#1"] in world.ww("calls")
    assert not any(c[:2] == ["feature", "activate"] for c in world.ww("calls"))


def test_add_refuses_a_ticket_without_verify_a_second_one_and_no_feature(world, run):
    bad, good = str(world.file("bad.md", "Do it.\n")), str(world.file("b.md", TICKET))
    code, said = run("add", "small", "--type", "ticket", "--body-file", bad)
    assert code == 1 and "Verify:" in said and not world.writes()
    empty = str(world.file("empty.md", "Do it.\n\nVerify:\n\n## Notes\n"))
    code, said = run("add", "small", "--type", "ticket", "--body-file", empty)
    assert code == 1 and "Verify:" in said and not world.writes()
    world.issue("[demo] feature")
    n = world.issue("[demo] small")
    code, said = run("add", "small", "--type", "ticket", "--body-file", good)
    assert code == 1 and f"#{n}" in said
    (world.repo / "CLAUDE.local.md").unlink()
    code, said = run("add", "small", "--type", "ticket", "--body-file", good)
    assert code == 1 and "--feature" in said and "`ww feature activate <name>`" in said
    assert not world.writes()


def test_add_uses_the_main_issue_in_the_record_of_a_feature_that_is_not_active(world, run):
    n = world.issue("an old name")
    record = world.base / "home/.ww/features/demo.yaml"
    record.parent.mkdir()
    record.write_text(f"name: demo\ntracker_issue: me/tracker#{n}\n")
    world.file("CLAUDE.local.md", "## Active Feature: another\n\nTracker issue: me/tracker#99\n")
    assert run("add", "small", "--type", "ticket", "--feature", "demo", "--body-file", str(world.file("b.md", TICKET)))[0] == 0
    assert world.issues()["2"]["parent"] == n and not any(c[:2] == ["feature", "edit"] for c in world.ww("calls"))


@pytest.mark.parametrize("recorded", [False, True])
def test_a_closed_main_issue_gets_nothing_new_and_no_second_one(world, run, recorded):
    n = world.issue("the map", "wayfinder:map", state="CLOSED", reason="COMPLETED", body=MAP)
    if recorded:
        world.file("CLAUDE.local.md", f"## Active Feature: demo\n\nTracker issue: me/tracker#{n}\n")
    for kind, text in (("ticket", TICKET), ("map", MAP), ("task", "x")):
        code, said = run("add", "small", "--type", kind, "--body-file", str(world.file("b.md", text)))
        assert code == 1 and f"#{n}" in said and "user" in said
    code, said = run("resume")
    assert code == 0 and "closed" in said and not world.writes()


def test_two_open_maps_are_for_a_person_to_settle(world, run):
    a, b = world.issue("m1", "wayfinder:map"), world.issue("m2", "wayfinder:map")
    code, said = run("add", "small", "--type", "ticket", "--body-file", str(world.file("b.md", TICKET)))
    assert code == 1 and f"#{a}" in said and f"#{b}" in said


def test_an_existing_parent_becomes_the_map_and_a_second_map_is_refused(world, run):
    n = world.issue("[demo] feature", body="- PRD: link")
    body = str(world.file("m.md", MAP))
    assert run("add", "The map", "--type", "map", "--body-file", body)[0] == 0
    assert list(world.issues()) == [n] and "wayfinder:map" in world.issues()[n]["labels"]
    assert world.issues()[n]["body"].startswith("phase: Map") and "- PRD: link" in world.issues()[n]["body"]
    code, said = run("add", "Another", "--type", "map", "--body-file", body)
    assert code == 1 and f"#{n}" in said


def test_a_new_map_and_a_brief_under_it(world, run):
    question = str(world.file("q.md", "Which one?\n"))
    code, said = run("add", "Pick", "--type", "grilling", "--body-file", question)
    assert code == 1 and "--type map" in said
    assert run("add", "The map", "--type", "map", "--body-file", question)[0] == 1  # no phase: line
    assert run("add", "The map", "--type", "map", "--body-file", str(world.file("m.md", MAP)))[0] == 0
    assert run("add", "Pick", "--type", "grilling", "--body-file", question)[0] == 0
    assert world.issues()["1"]["labels"] == ["feature:demo", "host:box", "wayfinder:map"]
    brief = world.issues()["2"]
    assert brief["title"] == "Pick" and brief["parent"] == "1" and brief["body"] == "## Question\n\nWhich one?\n"
    assert brief["labels"] == ["feature:demo", "host:box", "wayfinder:grilling"]


def test_a_new_brief_reminds_of_the_fog_it_came_from(world, run):
    question = str(world.file("q.md", "Which one?\n"))
    fog = MAP.replace("## Out of scope", "## Not yet specified\n\n<!-- fog -->\n\n## Out of scope")
    m = world.issue("the map", "wayfinder:map", body=fog)
    assert "Not yet specified" not in run("add", "One", "--type", "grilling", "--body-file", question)[1]
    db = world.issues()
    db[m]["body"] = fog.replace("<!-- fog -->", "- which one, and why")
    world.set(world.gh_file, issues=db)
    assert "`## Not yet specified` of the map, take it out there" in run("add", "Two", "--type", "grilling", "--body-file", question)[1]


# ── next ────────────────────────────────────────────────────────────────────


def test_next_lists_what_may_be_taken_and_why_the_rest_waits(world, run):
    p = world.issue("[demo] feature")
    done = world.issue("done", state="CLOSED", reason="COMPLETED")
    dropped = world.issue("dropped", state="CLOSED", reason="NOT_PLANNED")
    held = world.issue("held", "claimed", comments=[(ago(1), "claimed-by: other @ tree x")])
    old = world.issue("old", "claimed", comments=[(ago(30), "claimed-by: other @ tree x")])
    waits = world.issue("waits", waits=[done, held])
    stuck = world.issue("stuck", waits=[dropped])
    brief = world.issue("a brief", "wayfinder:grilling")
    free = world.issue("free", "host:box", waits=[done])
    world.issue("of another machine", "host:other")
    code, said = run("next")
    may, _, rest = said.partition("Wait:")
    assert code == 0 and [f"#{n}" in may for n in (p, held, old, waits, stuck, brief, free)] == [False, False, True, False, False, False, True]
    assert may.index(f"#{old}") < may.index(f"#{free}")
    assert re.search(rf"#{held} held.*other @ tree", rest) and re.search(rf"#{waits} waits.*#{held}", rest)
    assert re.search(rf"#{stuck} stuck.*not planned", rest) and "another machine" not in said and f"#{p} " not in rest


def test_next_of_a_map_reads_all_its_briefs_and_no_ticket(world, run):
    m = world.issue("the map", "wayfinder:map")
    code, said = run("next", m)
    assert code == 0 and "No open brief" in said
    world.issue("a ticket", parent=m)
    for k in range(120):
        world.issue(f"b{k}", "wayfinder:research", parent=m)
    said = run("next", f"me/tracker#{m}")[1]
    assert said.count("wayfinder") == 0 and "b119" in said and "b0 " in said and "a ticket" not in said


# ── the local folder ────────────────────────────────────────────────────────


def test_a_machine_without_a_name_is_said(world, run):
    world.set(world.ww_file, tracker={"kind": "github", "repo": "me/tracker", "path": "", "host_label": "", "message": ""})
    code, said = run("add", "x", "--type", "ticket", "--body-file", str(world.file("b.md", TICKET)))
    assert code == 0 and "no `host:` label" in said
    assert not any(label.startswith("host:") for i in world.issues().values() for label in i["labels"])


def test_the_same_in_local_files(world, run):
    world.use_local()
    body = str(world.file("b.md", TICKET))
    code, said = run("add", "Small Thing", "--type", "ticket", "--body-file", body)
    assert code == 0 and f"The parent ticket is new: {world.local / 'issues/_feature.md'}" in said
    assert run("add", "小事", "--type", "ticket", "--body-file", body, "--blocked-by", "TICKET-01")[0] == 0
    issues = world.local / "issues"
    first, second = issues / "TICKET-01-small-thing.md", issues / "TICKET-02.md"
    assert (issues / "_feature.md").read_text().startswith("# [demo] feature\n\nFeature demo.\n")
    assert "\nParent: _feature\nBlocked by: TICKET-01 (TICKET-01-small-thing.md)\n\n" in second.read_text()
    assert first.read_text() == ("# [demo] Small Thing\n\nStatus: open\nParent: _feature\n\nDo it.\n\nVerify: it works.\n\n"
                                 "Generated by spec-ticket.\n")
    code, said = run("next")
    assert code == 0 and said.index("TICKET-01") < said.index("Wait:") < said.index("TICKET-02")
    assert run("claim", "TICKET-02")[0] == 1
    assert run("claim", "TICKET-01")[0] == 0 and "Tracker: local:~/.ww/tracker/demo/issues/TICKET-01-" in run("claim", "TICKET-01-small-thing")[1]
    assert re.search(rf"\n\nStatus: claimed\nClaimed-by: {ME} \S+Z\nParent: _feature\nClaimed-after: 0\n\n", first.read_text())
    world.git("commit", "-q", "--allow-empty", "-m", "the work")  # after the claim: done compares the two times, in seconds
    assert run("done", "TICKET-01")[0] == 0
    assert "Status: done\n" in first.read_text() and first.read_text().rstrip().splitlines()[-1].startswith("done: code@")
    assert run("claim", "TICKET-01")[0] == 1 and run("claim", "TICKET-02")[0] == 0
    assert not world.writes()


def test_a_local_claim_of_another_session(world, run):
    world.use_local()
    file = world.local / "issues/TICKET-01.md"
    file.parent.mkdir(parents=True)
    text = "# [demo] x\n\nStatus: claimed\nClaimed-by: other @ tree {}\nParent: _feature\n\nx\n"
    file.write_text(text.format(ago(2)))
    assert run("claim", "TICKET-01")[0] == 1
    file.write_text(text.format(ago(2)) + f"\nhanded-off: work @ code {ago(1)} — see map\n")
    assert run("claim", "TICKET-01")[0] == 1
    file.write_text(text.format(ago(2)) + f"\nhanded-off: other @ tree {ago(1)} — see map\n")
    assert run("claim", "TICKET-01")[0] == 0
    assert file.read_text().count("Claimed-by:") == 1
    file.write_text(text.format(ago(25)))
    assert run("claim", "TICKET-01")[0] == 0


def test_local_legacy_handoff_matches_the_single_saved_claim(world, run):
    world.use_local()
    file = world.local / "issues/TICKET-01.md"
    file.parent.mkdir(parents=True)
    file.write_text(
        f"# [demo] x\n\nStatus: claimed\nClaimed-by: other @ tree {ago(3)}\nParent: _feature\n\nx\n"
        f"\nhanded-off: other @ tree {ago(4)} — see map\n"
    )
    assert run("claim", "TICKET-01")[0] == 1
    with file.open("a") as stream:
        stream.write(f"\nhanded-off: other @ tree {ago(2)} — see map\n")
    assert run("claim", "TICKET-01")[0] == 0
    assert file.read_text().count("Claimed-by:") == 1


def test_two_local_claims_cannot_both_succeed(world, monkeypatch):
    import sdd_tracker
    import sdd_tracker_store as store

    world.use_local()
    tracker = store.open_tracker("demo")
    ticket = tracker.create("ticket", "[demo] Race", "Verify: ok")
    session = local()
    first_at_write, second_at_lock_or_write, first_finished = Event(), Event(), Event()
    lock, mark = fcntl.flock, tracker._mark

    def alias():
        return session.alias

    def observe_lock(fd, operation):
        if alias() == "second" and operation == fcntl.LOCK_EX:
            second_at_lock_or_write.set()
        return lock(fd, operation)

    def pause_before_write(*args):
        if alias() == "first":
            first_at_write.set()
            assert second_at_lock_or_write.wait(5)
        else:
            second_at_lock_or_write.set()
            assert first_finished.wait(5)
        mark(*args)

    def attempt(name):
        session.alias = name
        try:
            sdd_tracker.claim(tracker, SimpleNamespace(issue=ticket))
        except SystemExit as error:
            return str(error)
        finally:
            if name == "first":
                first_finished.set()
        return "success"

    monkeypatch.setattr(sdd_tracker, "session_alias", alias)
    monkeypatch.setattr(store, "session_alias", alias)
    monkeypatch.setattr(fcntl, "flock", observe_lock)
    monkeypatch.setattr(tracker, "_mark", pause_before_write)
    with ThreadPoolExecutor(max_workers=2) as pool:
        first = pool.submit(attempt, "first")
        assert first_at_write.wait(5)
        second = pool.submit(attempt, "second")
        assert first.result(timeout=6) == "success"
        assert "held by another session: first" in second.result(timeout=6)


def test_a_local_map_keeps_its_handoffs_and_gets_the_gists(world, run):
    world.use_local()
    world.local.mkdir(parents=True)
    (world.local / "map.md").write_text("# demo\n\n## Handoff — 2026-12-01 — work @ code\n- phase: Map\n")
    assert run("add", "The map", "--type", "map", "--body-file", str(world.file("m.md", MAP)))[0] == 0
    text = (world.local / "map.md").read_text()
    assert text.startswith("# The map\n\nphase: Map\n") and text.endswith("## Handoff — 2026-12-01 — work @ code\n- phase: Map\n")
    question = str(world.file("q.md", "Which one?\n"))
    assert run("add", "Pick One", "--type", "grilling", "--body-file", question)[0] == 0
    assert run("add", "Then", "--type", "task", "--body-file", question, "--blocked-by", "01")[0] == 0
    brief = world.local / "issues/01-pick-one.md"
    assert brief.read_text() == "# Pick One\n\nStatus: open\nType: grilling\nBlocked by: none\n\n## Question\n\nWhich one?\n"
    assert "Blocked by: 01\n" in (world.local / "issues/02-then.md").read_text()
    said = run("next", "map")[1]
    assert said.index("01-pick-one") < said.index("Wait:") < said.index("02-then")
    assert run("done", "01", "--answer-file", str(world.file("a.md", "The second.\n")), "--gist", "second")[0] == 0
    assert "Status: resolved\n" in brief.read_text() and brief.read_text().endswith("\n## Answer\n\nThe second.\n")
    text = (world.local / "map.md").read_text()
    assert text.index("- [Pick One](issues/01-pick-one.md) — second") < text.index("## Out of scope") < text.index("## Handoff")
    assert run("done", "02", "--out-of-scope", "no")[0] == 0
    assert "Status: out-of-scope\n" in (world.local / "issues/02-then.md").read_text()
    assert run("add", "x", "--type", "ticket", "--body-file", str(world.file("b.md", TICKET)))[0] == 0
    assert "Parent: map\n" in (world.local / "issues/TICKET-01-x.md").read_text()


# ── the program itself ──────────────────────────────────────────────────────


def test_it_runs_from_an_installed_copy_on_the_repository_of_the_current_folder(world):
    n = world.issue("a", body="The work")
    (world.repo / "deep").mkdir()
    done = subprocess.run([sys.executable, "-B", str(ROOT / "tools/sdd_tracker.py"), "claim", n], cwd=world.repo / "deep", capture_output=True, text=True)
    assert done.returncode == 0 and "The work" in done.stdout
    done = subprocess.run([sys.executable, "-B", str(ROOT / "tools/sdd_tracker.py"), "claim"], cwd=world.repo, capture_output=True, text=True)
    assert done.returncode == 2
    done = subprocess.run([sys.executable, "-B", str(ROOT / "tools/sdd_tracker.py"), "claim", n], cwd=world.base, capture_output=True, text=True)
    assert done.returncode == 1 and "git repository" in done.stderr


def test_missing_identity_and_legacy_claims_fail_closed(world, run, monkeypatch):
    monkeypatch.delenv("CLAUDE_CODE_SESSION_ID")
    free = world.issue("free")
    legacy = world.issue("legacy", comments=[(ago(1), "claimed-by: work @ code x")])
    assert "SDD_SESSION_ID" in run("claim", free)[1]
    assert run("done", legacy, "--no-commit", "test")[0] == 1
    monkeypatch.setenv("SDD_SESSION_ID", "private-fallback")
    assert run("claim", legacy)[0] == 1 and not world.writes()
    assert run("claim", free)[0] == 0
    assert "private-fallback" not in world.said(free)[0]
    monkeypatch.delenv("SDD_SESSION_ID")
    assert run("done", free, "--out-of-scope", "test")[0] == 1
