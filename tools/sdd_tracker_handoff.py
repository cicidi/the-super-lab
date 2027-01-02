"""sdd_tracker.py handoff and resume: the form of a handoff, sending it, and the facts for a session that goes on."""
from __future__ import annotations

import json
import os
import re
import sys
import time
from pathlib import Path

import ww_folder
from sdd_tracker_docs import blocking, feature_dir, standing
from sdd_tracker_issues import holds, is_brief, is_main, main_issue, named, need_feature, tracker_line
from sdd_tracker_store import NO_FEATURE, Local, checkout, git, now, offline, owns, run, session_alias, who, written

HINT = "<fill in"  # what a line that nobody filled in still holds
FIELDS = {"phase": "Create | Map | Converge | Downstream", "本次做了": "3 to 6 items, results not steps",
          "还没做的": "one item per open piece of work, or 无", "已认领没做完": "", "已决定还没写进 spec": "what, or 无",
          "没提交、没推送或没合并的改动": "", "重要决定和原因": "decision — why, or 无", "阻塞中的问题": "", "文件在哪": "",
          "怎么运行和测试": "commands that can be copied and run", "容易踩的坑": "what, or 无", "下一步": "what to do first, then what"}
SECRET = re.compile(r"\b(?:gh[pousr]_|github_pat_|glpat-|sk-|xox[abeoprs]-|AKIA|AIza)[\w-]{16,}|-----BEGIN [A-Z ]*PRIVATE KEY")
NEXT = {"Create": "research for more background (optional)",
        "Map": "the interview method of research to find unknowns and help with the split (optional); once the user has confirmed name and split, "
               "make its folder docs/features/<name> (must)",
        "Converge": "spec-write when a document changes (must); run_spec_checks.py after one was created, moved or merged (must)",
        "Downstream": "spec-write for the test-plan and the impl-plan, then run_spec_checks.py (must)"}


def _phase(main: dict | None) -> str:
    found = re.search(r"(?m)^phase:[ \t]*(\w+)", main["body"]) if main else None
    return found[1] if found else ""


def _unmerged(tracker, remotes: str) -> list[str]:
    """The open pull requests of this branch. GitHub is asked only when it may be, and when the tracker or a remote is there."""
    if offline():
        return ["open pull requests: UNKNOWN, offline is on"]
    if not tracker.repo and not re.search(r"(?im)^\S+\t(?:[\w+]+://)?(?:[^@/\s]+@)?[^@/:\s]*github[^@/:\s]*[:/]", remotes):
        return ["open pull requests: UNKNOWN, no remote has github in its host name"]
    prs = run("gh", "pr", "list", "--head", who().split(" @ ")[0], "--state", "open", "--json", "url")
    return [f"not merged: {p['url']}" for p in json.loads(prs.stdout)] if prs.returncode == 0 else ["open pull requests: UNKNOWN, gh gave no answer"]


def _unfinished(tracker) -> str:
    """Uncommitted, unpushed and unmerged work, from git and GitHub."""
    changed = len(git("status", "--short").splitlines())
    found = [f"{changed} files not committed"] * bool(changed)
    remotes = git("remote", "-v")
    if not remotes:
        return "; ".join([*found, "no remote"])
    ahead = git("rev-list", "--count", "HEAD", "--not", "--remotes")
    found += [f"{ahead} commits not pushed"] * (ahead not in ("", "0")) + _unmerged(tracker, remotes)
    return "; ".join(found) or "无"


def _form(tracker) -> str:
    root, me = checkout(), who()
    mine = [i for i in tracker.items() if i["open"] and not is_main(i) and owns(holds(i))]
    folder = feature_dir(root, tracker.feature)
    known = {"phase": _phase(main_issue(tracker)), "已认领没做完": "、".join(f"{i['ref']}（Note: {HINT}: what is left>）" for i in mine) or "无",
             "没提交、没推送或没合并的改动": _unfinished(tracker), "阻塞中的问题": "; ".join(blocking(root, folder) if folder else []) or "无",
             "文件在哪": f"branch and worktree {me}, folder {root}" + (f", documents {folder}" if folder else "")}
    lines = [f"- {name}: {known.get(name) or f'{HINT}: {hint}>'}" for name, hint in FIELDS.items()]
    session = os.environ.get("CLAUDE_CODE_SESSION_ID")
    return "\n".join([f"## Handoff — {time.strftime('%Y-%m-%d')} — {me}", *lines] + ([f"<!-- session:{session} -->"] if session else []))


def _values(text: str) -> dict[str, str]:
    """What stands behind each label, over all its lines."""
    found = {}
    for name in FIELDS:
        value = re.search(rf"(?m)^- {re.escape(name)}\s*[:：](.*(?:\n(?!- |<!--|## ).*)*)", text)
        found[name] = value[1].strip() if value else ""
    return found


def _listed(tracker, line: str) -> list[dict]:
    """The issues that the line about claimed work names, without those in a note and those of another repository."""
    if re.match(r"(?:无|none)(?!\w)", line, re.I):
        return []
    deep = 1
    while deep:  # a note can hold brackets of its own
        line, deep = re.subn(r"[（(][^（()）]*[)）]", "", line)
    if tracker.repo:
        found = [m[2] for m in re.finditer(r"(?:([\w.-]+/[\w.-]+)(?:#|/issues/)|#)(\d+)", line, re.A) if (m[1] or tracker.repo).lower() == tracker.repo.lower()]
    else:
        found = re.findall(r"(?:IMPL|TICKET)-[\w-]+|\b\d\d\b[\w-]*", line, re.A)
    if not found:
        sys.exit(f"The line 已认领没做完 names no issue of the tracker. Write each one as {'#<n>' if tracker.repo else 'its file name, such as TICKET-01'}, "
                 "or 无 when there is none. Nothing was sent.")
    return [tracker.issue(x) for x in dict.fromkeys(found)]


def _send(tracker, file: str, text: str, main: dict | None) -> str:
    """Through ww, which keeps a diary, takes secrets out and refuses a public tracker; without it, by the same rules. Where it stands."""
    sent = run("ww", "handoff", "write", tracker.feature, "-p", str(checkout()), "-f", file)
    if sent.returncode == 0:
        print(sent.stdout.strip())
        there = "NOT on the tracker" not in sent.stdout
        return (main["ref"] if main and tracker.repo else "map") if there else "docs/state/handoff.md in that worktree"
    if sent.returncode != 127:
        sys.exit(f"`ww handoff write` failed: {(sent.stderr or sent.stdout).strip()}\nNothing else was done and the text is still in {file}. "
                 f"To send it again: sdd_tracker.py handoff --file {file}")
    if SECRET.search(text):
        sys.exit("The text holds what looks like a secret. Take the key, token or password out and send it again.")
    if tracker.repo and tracker.private:
        tracker.comment(main["id"], text)
        print(f"On the tracker: {main['url']}")
        return main["ref"]
    local = tracker if not tracker.repo else Local(ww_folder.folder() / "tracker" / tracker.feature, tracker.feature)
    local.comment("map", text)
    print(f"In {local.dir / 'map.md'}" + (f", because {tracker.repo} is not private." if tracker.repo else ""))
    return "map" if not tracker.repo else f"{local.dir / 'map.md'}".replace(str(Path.home()), "~", 1)


def handoff(tracker, args) -> None:
    need_feature(tracker)
    if args.start:
        print(_form(tracker))
        return
    text = written(args.file)
    place = re.match(r"## Handoff — .+ — (\S+ @ [^\n]+?)(?: — [^\n]*)?(?:\n|$)", text)
    if not place:
        sys.exit("The first line must be `## Handoff — <date> — <branch> @ <worktree>`. `handoff --start` prints the form.")
    values = _values(text)
    empty = [name for name, value in values.items() if not value or HINT in value]
    if empty:
        sys.exit(f"These lines of the handoff are missing or not filled in: {', '.join(empty)}. "
                 "Fill each one in; write 无 or none where there is nothing.")
    listed = _listed(tracker, values["已认领没做完"])  # first: a wrong number must not stop it after it was sent
    main, me = main_issue(tracker, create=tracker.private), who()
    seen = _send(tracker, args.file, text, main)
    for one in (i for i in listed if i["open"]):
        with tracker.mutation(one["id"]):
            current = tracker.issue(one["id"])
            if not current["open"]:
                continue
            held = holds(current)
            if held and not owns(held):
                print(f"Not released, another session holds it: {named(one)} — {held}")
            else:
                tracker.comment(one["id"], f"handed-off: {session_alias() or 'unclaimed'} {me} {now()} — see {seen}")
                print(f"Released for the next session: {named(one)}")
    if main and _phase(main):
        # On a public tracker no line of the handoff is shown, as its text is not.
        first = re.sub(r"^[-*\s]+", "", values["本次做了"].splitlines()[0]) if tracker.private else "handoff kept off this public tracker"
        body = tracker.issue(main["id"])["body"]  # read again just before it is changed
        tracker.set_body(main["id"], re.sub(r"(?m)^last_action:.*$", lambda _: f"last_action: {time.strftime('%Y-%m-%d')} — {first}", body, count=1))


# ── resume ──────────────────────────────────────────────────────────────────


def _last_handoff(tracker, main: dict | None) -> str:
    shown = run("ww", "handoff", "show", tracker.feature, "-p", str(checkout()), "--session", os.environ.get("CLAUDE_CODE_SESSION_ID", ""))
    if shown.returncode == 0 and shown.stdout.strip():
        return shown.stdout.strip()
    if tracker.repo:
        found = [text for _, text in main["comments"] if text.startswith("## Handoff")] if main else []
    else:
        path = tracker.dir / "map.md"
        found = re.split(r"(?m)^(?=## Handoff\b)", path.read_text(encoding="utf-8"))[1:] if path.is_file() else []
    return found[-1].strip() if found else "There is no handoff yet: where the work stands has to come from the documents and git."


def resume(tracker, args) -> None:
    if not tracker.feature:
        print(NO_FEATURE)
        return
    root, me, main = checkout(), who(), main_issue(tracker)
    print(_last_handoff(tracker, main))
    facts = run("ww", "feature", "facts", tracker.feature, "-p", str(root))
    if facts.returncode == 0:
        print(f"\n{facts.stdout.strip()}")
    folder = feature_dir(root, tracker.feature)
    print("\nDocuments:", *(standing(root, folder) if folder else ["none yet"]), sep="\n")
    questions = blocking(root, folder) if folder else []
    print("Blocking questions, answer them before Downstream (test-plan, impl-plan, tickets):", *([f"- {q}" for q in questions] or ["- none"]), sep="\n")
    if not main:
        print(f"\nThe feature {tracker.feature} has no tracker record yet. The first ticket, map or handoff makes one.")
        return
    items = [i for i in tracker.items() if i["open"] and not is_main(i)]
    print(f"\nMain issue{'' if main['open'] else ', which is closed'}: {named(main)}  {main['url']}\nFor a commit message: {tracker_line(tracker, main)}")
    print(f"Open: {sum(not is_brief(i) for i in items)} tickets, {sum(map(is_brief, items))} briefs. `next` lists what may be taken.")
    for one in (i for i in items if "claimed" in i["labels"]):
        print(f"- claimed: {named(one)} — " + (f"held by {holds(one)}" if holds(one) else "handed off or over 24 hours old, may be taken over"))
    said = [text for _, text in main["comments"]]
    last = max((n for n, text in enumerate(said) if text.startswith("## Handoff")), default=-1)
    # Of local files the handoffs stand in map.md, also when _feature.md is the main issue (ARD-X), and neither line has a time.
    diary = tracker.dir / "map.md" if not tracker.repo else None
    gone = re.findall(r"(?m)^## Handoff — .+ — (\S+ @ [^\s（]+)", diary.read_text(encoding="utf-8")) if diary and diary.is_file() else []
    for text in said[last + 1:]:
        if text.startswith("branch: ") and not text.startswith(tuple(f"branch: {branch} " for branch in (me, *gone))):
            print(f"- may still be active, do not take its claims: {text.splitlines()[0]}")
    phase = _phase(main)
    if phase in NEXT:
        print(f"Phase {phase}. Next: {NEXT[phase]}. Before a commit of spec documents: ask about spec-review.")
    if args.goal and not any(text.startswith(f"branch: {me} ") for text in said):
        tracker.comment(main["id"], f"branch: {me} — {args.goal}")
        print(f"Registered: {me}")
