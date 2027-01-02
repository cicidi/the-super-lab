#!/usr/bin/env python3
"""The tracker side of SDD work (spec-ticket, wayfinder): claim, finish, hand over and open tickets and briefs.

Usage, in the checkout the work is in:
  sdd_tracker.py resume [--goal "<goal>"]     what was done and where things stand; --goal also registers this branch
  sdd_tracker.py next [<feature> | <map>]     the tickets of a feature, or the briefs of a map, that may be taken, and why the rest waits
  sdd_tracker.py claim <n>                    before the first edit: take a ticket or brief, or say who holds it
  sdd_tracker.py done <n>                     a ticket: name the last commit in it and close it
          [--commit <sha>]                      name another commit
          [--no-commit "<what was done>"]       work that has no commit
          [--answer-file <file> --gist "<line>"]  a brief: its answer, and one line for the map
          [--out-of-scope "<why>"]              it will not be done
  sdd_tracker.py add "<title>" --type ticket|map|research|prototype|grilling|task --body-file <file> [--blocked-by <n>,<n>]
                                              the last four types are briefs
  sdd_tracker.py open <feature> [--yes]       the tickets of an impl-plan: lists them; on GitHub only --yes opens them
  sdd_tracker.py handoff --start              print the handoff form with the known facts filled in
  sdd_tracker.py handoff --file <file>        check the finished form, send it and release the claims it lists

The feature is the active one in AGENTS.local.md (old name: CLAUDE.local.md); --feature <name> takes another.
The tracker is the one `ww tracker resolve` names: GitHub issues or local files, where <n> is how the file name starts:
TICKET-01, or 01 for a brief.
Exit code: 0 done, 1 refused (the text says why and what to do), 2 wrong usage.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import cli_help
from sdd_tracker_store import BRIEFS, checkout, code_repo, git, now, open_tracker, owns, session_alias, who, written  # first: it finds the checks
from sdd_tracker_handoff import handoff, resume
from sdd_tracker_issues import (HOURS, active_feature, holds, is_brief, is_main, main_issue, must_be_open, named, need_feature,
                                record, tracker_line, waits_for)
from sdd_tracker_open import open_plan


A_COMMENT = re.compile(r"<!--.*?-->", re.S)
A_MAP = re.compile(r"map|(?:.*[#/])?\d+")  # what `next` takes for a map and not for the name of a feature


# ── the commands ────────────────────────────────────────────────────────────


def _workable(tracker, said: str) -> dict:
    issue = tracker.issue(said)
    if is_main(issue):
        sys.exit(f"{named(issue)} is the main issue of the feature. It stays open until the feature ends, and nobody claims it. "
                 "Take a ticket or brief below it: `next` lists them.")
    return issue


def claim(tracker, args) -> None:
    with tracker.mutation(args.issue):
        _claim(tracker, args)


def _claim(tracker, args) -> None:
    issue = _workable(tracker, args.issue)
    if not issue["open"]:
        sys.exit(f"{named(issue)} is closed. Tell the user; reopening it is the user's call.")
    if issue["waits"]:
        sys.exit(f"{named(issue)} {waits_for(issue)}. Do not start it; `next` lists what may be taken.")
    if not session_alias():
        sys.exit("No session identity. Set a unique SDD_SESSION_ID for this session before claiming.")
    me = f"{session_alias()} {who()}"
    held = holds(issue)
    if held and not owns(held):
        sys.exit(f"{named(issue)} is held by another session: {held}. Do not work on it; `next` lists what may be taken. "
                 f"The claim ends when that session hands off, or {HOURS} hours after it was made.")
    if held:
        print(f"This session holds it already: {held}")
    else:
        if "claimed" in issue["labels"]:
            print(f"Taken over: the earlier claim was handed off or is older than {HOURS} hours. Say so in the report.")
        tracker.claim(issue["id"], f"{me} {now()}")
        first = holds(tracker.issue(issue["id"]))
        if not owns(first):
            tracker.lost(issue["id"], me)
            if not first:
                sys.exit(f"Could not confirm the claim for {named(issue)}. Do not work on it yet; retry the claim.")
            sys.exit(f"Another session claimed {named(issue)} first: {first}. Do not work on it; `next` lists what may be taken.")
    print(f"Claimed: {named(issue)}\n{issue['url']}\n{tracker_line(tracker, issue)}\n\n{issue['body'].strip()}")


def _commit(issue: dict, sha: str) -> str:
    """The `done:` text for a commit of this repository, or for the last one when none is named."""
    found = "" if sha.startswith("-") else git("show", "-s", "--format=%ct %h %s", f"{sha or 'HEAD'}^{{commit}}")
    if not found:
        sys.exit(f"There is no commit {sha or 'HEAD'} in this repository. Name one with --commit <sha>.")
    made, short, subject = (found + " ").split(" ", 2)
    claimed = max((at for at, text in issue["comments"] if re.match(r"\s*claimed-by:", text)), default=0)
    if not sha and int(made) < claimed:
        sys.exit(f"The last commit ({short} {subject.strip()}) is older than the claim, so it is not the work of {issue['ref']}. "
                 'Commit the work first, name its commit with --commit <sha>, or, when the work has none, say --no-commit "<what was done>".')
    print(f"The commit it names: {short} {subject.strip()}")
    return f"done: {code_repo()}@{short}"


def _into_section(body: str, heading: str, line: str) -> str:
    """The body with one line more at the end of a section, which is added when it is not there."""
    parts = re.split(rf"(?m)^{re.escape(heading)}[ \t]*$", body, maxsplit=1)
    if len(parts) == 1:
        return f"{body.rstrip()}\n\n{heading}\n\n{line}\n"
    section, *rest = re.split(r"(?m)^(?=## )", parts[1], maxsplit=1)
    gap = "\n" if section.rstrip().rpartition("\n")[2].startswith("- ") else "\n\n"
    return f"{parts[0]}{heading}{section.rstrip()}{gap}{line}\n" + "".join("\n" + r for r in rest)


def done(tracker, args) -> None:
    with tracker.mutation(args.issue):
        _done(tracker, args)


def _done(tracker, args) -> None:
    issue = _workable(tracker, args.issue)
    if (held := holds(issue)) and not owns(held):
        sys.exit(f"Cannot finish {named(issue)}: held by another session: {held}.")
    if args.out_of_scope:
        text, how, gist = f"out-of-scope: {args.out_of_scope}", "out-of-scope", args.out_of_scope
    elif is_brief(issue):
        if not (args.answer_file and args.gist):
            sys.exit(f"{named(issue)} is a brief: it ends with an answer. "
                     'Give --answer-file <file> and --gist "<one line for the map>", or --out-of-scope "<why>".')
        text, how, gist = written(args.answer_file), "resolved", args.gist
    elif args.answer_file or args.gist:
        sys.exit(f"{named(issue)} is a ticket, not a brief: it ends with a commit. Leave --answer-file and --gist out.")
    elif not (issue["open"] or args.commit or args.no_commit) and any(re.match(r"\s*done:", text) for _, text in issue["comments"]):
        tracker.unclaim(issue)
        print(f"{named(issue)} was done already.")
        return
    else:
        text, how, gist = f"done: {args.no_commit}" if args.no_commit else _commit(issue, args.commit), "done", ""
    if not issue["open"] and issue["dropped"] != (how == "out-of-scope"):
        sys.exit(f"{named(issue)} was closed already, as {'not planned' if issue['dropped'] else 'completed'}. Reopening it is the user's call; ask.")
    tracker.close(issue, text, how)
    print(f"Closed: {named(issue)}\n{issue['url']}")
    if is_brief(issue) and issue["parent"]:
        home = tracker.issue(issue["parent"])  # read again just before it is changed
        heading = "## Out of scope" if how == "out-of-scope" else "## Decisions so far"
        line = f"- [{issue['title']}]({issue['link']}) — "
        if line in home["body"]:
            print(f"{named(home)} has its line already.")
        else:
            tracker.set_body(home["id"], _into_section(home["body"], heading, line + " ".join(gist.split())))
            print(f"One line is added under `{heading}` of {named(home)}.")
    if how == "out-of-scope":
        for other in tracker.waiting_for(issue):
            print(f"It blocks {other}: change what that one asks and drop the blocker, or rule it out of scope too.")


def add(tracker, args) -> None:
    need_feature(tracker)
    body = written(args.body_file)
    if args.type == "ticket" and not re.search(r"(?m)^\W*Verify:(?:(?!\n\s*#)\W)*\w", body):
        sys.exit("A ticket needs a line `Verify: <how to check that it is done>`. Add it to the body file.")
    if args.type == "map" and not re.search(r"(?m)^phase:", body):
        sys.exit("A map starts with the lines `phase: <Create | Map | Converge | Downstream>`, `feature:` and `last_action:`. Add them to the body file.")
    blockers = [tracker.number(n.strip()) for n in args.blocked_by.split(",") if n.strip()]
    title = args.title
    if args.type == "ticket":
        title = f"[{tracker.feature}] {title.removeprefix(f'[{tracker.feature}] ')}"
        body += "" if "Generated by spec-ticket." in body else "\n\nGenerated by spec-ticket."
    twin = next((i for i in tracker.items() if i["open"] and i["title"] == title), None)
    if twin:
        sys.exit(f"{named(twin)} is open already. Work on that one, or give the new one another title.")
    main = main_issue(tracker, create=args.type == "ticket")
    must_be_open(main)
    is_map = bool(main) and "wayfinder:map" in main["labels"]
    if args.type == "map":
        if is_map:
            sys.exit(f"The feature {tracker.feature} has its map: {named(main)}. A feature has one main issue (ARD-DC): add briefs to that one.")
        if main:
            tracker.to_map(main["id"], title, body)
            number = main["id"] if tracker.repo else "map"
        else:
            number = tracker.create("map", title, body + "\n")
        record(tracker, number)
    else:
        if args.type in BRIEFS:
            if not is_map:
                sys.exit(f"The feature {tracker.feature} has no map, and a brief stands below one. Make it first: add \"<title>\" --type map.")
            if not re.search(r"(?m)^## Question", body):
                body = f"## Question\n\n{body}"
        number = tracker.create(args.type, title, body + "\n", main["id"], blockers)
    print(f"Opened: {tracker.issue(number)['url']}" if args.type != "map" else f"The map: {tracker.issue(number)['url']}")
    if args.type in BRIEFS and re.search(r"(?m)^## Not yet specified[ \t]*\n+(?!## )\S", A_COMMENT.sub("", main["body"])):
        print("When its question stood under `## Not yet specified` of the map, take it out there.")


def next_up(tracker, args) -> None:
    briefs = bool(A_MAP.fullmatch(args.of))
    if not briefs:
        need_feature(tracker)
    found = tracker.children(tracker.number(args.of)) if briefs else tracker.items()
    what = "brief" if briefs else "ticket"
    found = [i for i in found if i["open"] and not is_main(i) and is_brief(i) == briefs]
    if not found:
        print(f"No open {what}.")
        return
    free = [i for i in found if not i["waits"] and not holds(i)]
    print(f"May be taken, the first one first (`claim <n>`):{'' if free else ' none'}")
    for i in free:
        print(f"  {named(i)}{' (its claim was handed off or is over 24 hours old)' if 'claimed' in i['labels'] else ''}  {i['url']}")
    if len(free) < len(found):
        print("Wait:")
    for i in found:
        if i not in free:
            print(f"  {named(i)} — " + "; ".join(x for x in (f"held by {holds(i)}" if holds(i) else "", waits_for(i)) if x))


def arguments(argv: list[str] | None) -> argparse.Namespace:
    every = argparse.ArgumentParser(add_help=False)
    every.add_argument("--feature", default="")
    parser = argparse.ArgumentParser(prog="sdd_tracker.py", usage="sdd_tracker.py --help", add_help=False)
    commands = parser.add_subparsers(dest="command", required=True, prog="sdd_tracker.py")

    def command(name: str, does) -> argparse.ArgumentParser:
        made = commands.add_parser(name, parents=[every], add_help=False)
        made.set_defaults(does=does)
        return made

    command("claim", claim).add_argument("issue")
    one = command("done", done)
    one.add_argument("issue")
    ways = one.add_mutually_exclusive_group()
    for name in ("--commit", "--no-commit", "--answer-file", "--out-of-scope"):
        ways.add_argument(name, default="")
    one.add_argument("--gist", default="")
    one = command("add", add)
    one.add_argument("title")
    one.add_argument("--type", required=True, choices=("ticket", "map", *BRIEFS))
    one.add_argument("--body-file", required=True)
    one.add_argument("--blocked-by", default="")
    command("next", next_up).add_argument("of", nargs="?", default="")
    one = command("open", open_plan)
    one.add_argument("of")
    one.add_argument("--yes", action="store_true")
    command("resume", resume).add_argument("--goal", default="")
    way = command("handoff", handoff).add_mutually_exclusive_group(required=True)
    way.add_argument("--start", action="store_true")
    way.add_argument("--file", default="")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    args = arguments(argv)
    of = getattr(args, "of", "")
    if of.endswith(".md"):  # the path of an impl-plan
        of = Path(of).resolve().parents[1].name
    args.does(open_tracker(args.feature or ("" if A_MAP.fullmatch(of) else of) or active_feature(checkout())[0]), args)


if __name__ == "__main__":
    cli_help.show(__doc__)
    main()
