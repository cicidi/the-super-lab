"""sdd_tracker.py open: one ticket for each unfinished IMPL-* task of a feature's impl-plan, under the feature's main issue."""
from __future__ import annotations

import os.path
import re
import sys
import time
from graphlib import CycleError, TopologicalSorter
from pathlib import Path

from checks.anchors import _CODE, _ELSEWHERE, _LINK, _slug
from checks.frontmatter import without_fences
from checks.ids import cited
from checks.impl_tasks import _BLOCKS, _DEPS, _TASK, _edge_findings, _ids
from checks.marks import _FENCE, _STATUS, _STATUS_FORM
from sdd_tracker_docs import blocking, feature_dir, web_base
from sdd_tracker_issues import main_issue, must_be_open, named, open_parent
from sdd_tracker_store import BLOCKER, PARENT, Unlinked, checkout, run

_SAID_DONE = re.compile(r"(?:这一项|本项)已(?:经|于[^。\n]*?)?完成")
_MARK = re.compile(r"(?m)^[\s*-]*(?:状态|现状|Status)[*\s]*[：:][*\s]*(已完成|done|不做|dropped)?", re.I)
_NOTHING = re.compile(r"(?:无|none)(?!\w)", re.I)
MAP_HEAD = "| IMPL | tracker | ticket | title | created |\n|---|---|---|---|---|\n"


# ── the plan ────────────────────────────────────────────────────────────────


def _is_done(body: str) -> bool:
    """Finished or dropped. The first mark counts, as in checks/marks.py; a later one belongs to something inside the task."""
    mark = _MARK.search(body)
    return bool(mark and mark[1] or _SAID_DONE.search(body))


def read_plan(folder: Path) -> dict[str, dict]:
    """Every task: its heading, title, file, text as it is written, and whether it is finished or dropped."""
    tasks = {}
    for path in sorted(folder.glob("impl-plan/*.md")):
        text = path.read_text(encoding="utf-8")
        lines, plain = text.splitlines(), without_fences(text, blank=True)
        bare = plain.splitlines()
        for head in _TASK.finditer(plain):
            start = plain.count("\n", 0, head.start())
            end = next((n for n in range(start + 1, len(lines)) if re.match(rf"#{{1,{len(head[1])}}} ", bare[n])), len(lines))
            if head[2] in tasks:
                sys.exit(f"{head[2]} stands twice in the impl-plan, in {tasks[head[2]]['file']} and in {path}:{start + 1}. "
                         "Give one of them a new id, then run it again.")
            heading, body = lines[start].lstrip("# ").strip(), "\n".join(lines[start + 1:end]).strip()
            tasks[head[2]] = {"heading": heading, "title": heading.partition(head[2])[2].strip(" *—–:：-"), "file": path, "text": body,
                              "plain": without_fences(body), "done": _is_done(without_fences(body))}
    if not tasks:
        sys.exit(f"There is no `## IMPL-X — <title>` in {folder}/impl-plan. Write the impl-plan with spec-write first.")
    return tasks


def _names(pattern: re.Pattern[str], body: str, tasks: dict[str, dict]) -> set[str]:
    """The tasks a line names. A range such as `IMPL-B to IMPL-E` names each task between its ends."""
    return _ids(pattern, body) | {i for m in pattern.finditer(body) for i in cited(m[1], tasks) if i in tasks}


def arrange(tasks: dict[str, dict], notes: list[str]) -> dict[str, list[str]]:
    """The unfinished tasks, blockers first, each with the tasks it waits for. What is left out goes into `notes`."""
    waits = {t: _names(_DEPS, one["plain"], tasks) - {t} for t, one in tasks.items()}
    for t, one in tasks.items():
        for other in _names(_BLOCKS, one["plain"], tasks) - {t}:
            waits.setdefault(other, set()).add(t)
        for said in (m[1] for pattern in (_DEPS, _BLOCKS) for m in pattern.finditer(one["plain"])):
            for part in (p.strip(" *") for p in re.split(r"[。；;，,、]|\.(?:\s|$)", said)):
                if part and "IMPL-" not in part and not _NOTHING.match(part):
                    notes.append(f"{t} names something that is no task: {part}")
    first = next(iter(tasks.values()))["file"]
    notes += [f"stated on one side only: {f.message}" for f in _edge_findings(first, {t: one["plain"] for t, one in tasks.items()})]
    finished = [t for t, one in tasks.items() if one["done"]]
    if finished:
        notes.append(f"finished or dropped, so no ticket: {', '.join(finished)}")
    kept: dict[str, set[str]] = {t: set() for t in tasks if t not in finished}
    dropped = []
    for t in waits:
        for other in sorted(waits[t]):
            if t in kept and other in kept:
                kept[t].add(other)
            elif t not in tasks or other not in tasks:
                notes.append(f"{t} waits for {other}, but the plan has no {t if t not in tasks else other}")
            else:
                dropped.append(f"{t} on {other}")
    if dropped:
        notes.append(f"no edge, because one of the two is finished: {', '.join(dropped)}")

    def by_id(t: str) -> tuple[int, str]:
        return len(t), t

    sorter = TopologicalSorter(kept)
    try:
        sorter.prepare()
    except CycleError as why:
        sys.exit(f"These tasks wait for each other: {' -> '.join(why.args[1])}. "
                 f"Change a `Depends on:` or `Blocks:` line in {first}; nothing was opened.")
    order: dict[str, list[str]] = {}
    while sorter.is_active():
        ready = sorted(sorter.get_ready(), key=by_id)
        order.update({t: sorted(kept[t], key=by_id) for t in ready})
        sorter.done(*ready)
    return order


# ── a ticket ────────────────────────────────────────────────────────────────


def _links(text: str, file: str, base: str) -> str:
    """The text with each relative link written from the root of the repository, or as an address when there is a base."""
    code = [m.span() for pattern in (_FENCE, _CODE) for m in pattern.finditer(text)]

    def rewrite(m: re.Match) -> str:
        group = 1 if m[1] is not None else 2
        path, mark, anchor = m[group].partition("#")
        full = os.path.normpath(path.lstrip("/") if path.startswith("/") else os.path.join(os.path.dirname(file), path)) if path else file
        if not m[group] or _ELSEWHERE.match(m[group]) or full.startswith("..") or any(a <= m.start() < b for a, b in code):
            return m[0]
        return m[0][:m.start(group) - m.start()] + base + full + mark + anchor + m[0][m.end(group) - m.start():]

    return _LINK.sub(rewrite, text)


def ticket_body(task: dict, root: Path, base: str) -> str:
    file = task["file"].relative_to(root).as_posix()
    fenced = [m.span() for m in _FENCE.finditer(task["text"])]
    text = _STATUS.sub(lambda m: "" if _STATUS_FORM.match(m[1]) and not any(a <= m.start() < b for a, b in fenced) else m[0], task["text"])
    text = re.sub(r"\n{3,}", "\n\n", _links(text, file, base)).strip()
    return (f"{text}\n\nSource: {base}{file}#{_slug(task['heading'])}\n"
            "Generated by spec-ticket from the impl-plan, which is the source of truth; edits here are not written back.\n")


# ── the tickets that are there ──────────────────────────────────────────────


def _rows(folder: Path) -> dict[str, str]:
    path = folder / "raw/state/spec-ticket-map.md"
    return dict(re.findall(r"(?m)^\| (\S+) \| github \| #(\d+) \|", path.read_text(encoding="utf-8"))) if path.is_file() else {}


def _keep(folder: Path, task: str, number: str, title: str, how: str = "") -> None:
    """One row of the map file, written at once, so that a run that stops half way makes no ticket twice."""
    path = folder / "raw/state/spec-ticket-map.md"
    if not path.is_file():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(MAP_HEAD, encoding="utf-8")
    with open(path, "a", encoding="utf-8") as f:
        f.write(f"| {task} | github | #{number} | {title} | {how}{time.strftime('%Y-%m-%d')} |\n")


def _existing(tracker, folder: Path) -> tuple[dict[str, str], dict[str, dict]]:
    """The ticket of each task, by the id in its title or file name, and the issues themselves."""
    issues = tracker.items()
    form, of = (re.escape(f"[{tracker.feature}] ") + r"(IMPL-[A-Z-]+) —", "title") if tracker.repo else (r"(IMPL-[A-Z]+(?:-[A-Z]+)?)(?:-|$)", "id")
    found = {m[1]: i["id"] for i in reversed(issues) if (m := re.match(form, i[of]))}
    return {**found, **({t: n for t, n in _rows(folder).items() if t != "_feature"} if tracker.repo else {})}, {i["id"]: i for i in issues}


def _publish(tracker, folder: Path, tasks: dict, order: dict, old: dict[str, str], issues: dict) -> None:
    root, rows = checkout(), _rows(folder) if tracker.repo else {}
    base = web_base(root) if tracker.repo else ""
    if tracker.repo:
        main = main_issue(tracker, create=True)
        if any(t not in old for t in order):
            must_be_open(main)
        parent = main["id"]
        for t, number, title in [("_feature", parent, main["title"]), *((t, n, issues[n]["title"]) for t, n in old.items() if n in issues)]:
            if t not in rows:
                _keep(folder, t, number, title, "found ")
    elif not (tracker.dir / "issues/_feature.md").is_file():
        open_parent(tracker, "")
    parent = parent if tracker.repo else "_feature"
    now = dict(old)
    for t in (t for t in order if t not in old):
        title = f"[{tracker.feature}] {t} — {tasks[t]['title']}"
        try:
            now[t] = tracker.create(t, title, ticket_body(tasks[t], root, base), parent, [now[b] for b in order[t]])
        except Unlinked as half:  # it is there, so it gets its row
            _keep(folder, t, half.number, title)
            raise
        if tracker.repo:
            _keep(folder, t, now[t], title)
        print(f"Opened: {t} -> {tracker.issue(now[t])['url']}")
        for later in (x for x in order if x in old and t in order[x]):
            tracker.add_blocker(old[later], now[t])
            print(f"Added: {later} waits for {t}")


def open_plan(tracker, args) -> None:
    root = checkout()
    folder = feature_dir(root, tracker.feature)
    if not folder or not list(folder.glob("impl-plan/*.md")):
        sys.exit(f"The feature {tracker.feature} has no impl-plan under docs/features. Write the impl-plan with spec-write first.")
    rows = blocking(root, folder)
    if rows:
        sys.exit(f"These open questions block the work: {'; '.join(rows)}. Get the user's answer, write it into the design, "
                 "then run it again. Nothing was opened.")
    asked = any("## Open Questions" in p.read_text(encoding="utf-8") for p in folder.rglob("*-design.md"))
    notes = [] if asked else ["No Open Questions table was found, so nothing blocks."]
    tasks = read_plan(folder)
    order = arrange(tasks, notes)
    old, issues = _existing(tracker, folder)
    if args.yes and tracker.repo and any(t not in old for t in order):
        time.sleep(5)  # a search by label lags a few seconds behind an issue that was just made
        old, issues = _existing(tracker, folder)
    new = [t for t in order if t not in old]
    for t in (t for t in order if t in old and old[t] in issues and issues[old[t]]["open"]):
        for b in (b for b in order[t] if b in old and old[b] not in issues[old[t]]["blockers"]):
            notes.append(f"{t} waits for {b} since both have tickets, and that is not written in the ticket. By hand: " + (
                f"gh issue edit {old[t]} --add-blocked-by {old[b]} --repo {tracker.repo}\n  or, with a gh before 2.94.0: {tracker.by_hand(BLOCKER, old[t], old[b])}"
                if tracker.repo else f"the `Blocked by:` line of {issues[old[t]]['url']}"))
    alone = [t for t in order if tracker.repo and t in old and old[t] in issues and issues[old[t]]["open"] and not issues[old[t]]["parent"]]
    main = main_issue(tracker) if alone else None
    notes += [f"the ticket of {t} has no parent. By hand: " + (
        tracker.by_hand(PARENT, old[t], main["id"]) if main else "`open` with --yes makes the main issue; then run this again for the command") for t in alone]
    notes += [f"no longer in the plan, decide with the user: {named(issues[n])}" for t, n in old.items() if t not in tasks and n in issues and issues[n]["open"]]
    if new and tracker.repo and not tracker.has_label("ready-for-agent"):
        notes.append("the tracker has no label ready-for-agent, so the tickets do not get it")
    print(f"Tickets that are there: {', '.join(t for t in order if t in old) or 'none'}")
    if not new:
        print("Nothing new to open.")
    for t in new:
        print(f"To open: {t} — {tasks[t]['title']}" + (f", waits for {', '.join(order[t])}" if order[t] else ""))
        for later in (x for x in order if x in old and t in order[x]):
            print(f"To add to an old ticket: {later} waits for {t}")
    print(*[f"Note: {note}" for note in notes], sep="\n")
    if args.yes or not tracker.repo:
        _publish(tracker, folder, tasks, order, old, issues)
    elif new:
        print("Show the user this list and ask once. On yes run it again with --yes. On no open nothing; a change goes into the impl-plan first.")
    if (folder / "raw/state/spec-ticket-map.md").is_file() and run("git", "check-ignore", "-q", str(folder / "raw/state/spec-ticket-map.md")).returncode:
        print(f"Do not commit {folder / 'raw'}: this repository does not ignore it, and the map file there is only for this checkout.")
