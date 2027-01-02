"""What the commands of sdd_tracker.py share: who holds an issue, what it waits for, and the main issue of a feature."""
from __future__ import annotations

import re
import sys
import time
from collections import Counter
from pathlib import Path

import ww_folder
from sdd_tracker_docs import parent_body, web_base
from sdd_tracker_store import NO_FEATURE, checkout, private_files, run

HOURS = 24  # a claim ends after that
SESSION_PREFIX = re.compile(r"(\S+) \S+ @ ")  # alias, then branch and checkout separator
LEGACY_CLAIM = re.compile(r"(\S+ @ .+) \S+")  # branch and checkout, then time
LEGACY_HANDOFF = re.compile(r"(\S+ @ .+) \S+ — (?:see|见) .+")


# ── what an issue is ────────────────────────────────────────────────────────


def is_main(issue: dict) -> bool:
    return "wayfinder:map" in issue["labels"] or bool(re.fullmatch(r"\[[^\]]+\] feature", issue["title"].strip()))


def is_brief(issue: dict) -> bool:
    return not is_main(issue) and any(label.startswith("wayfinder:") for label in issue["labels"])


def named(issue: dict) -> str:
    return f"{issue['ref']} {issue['title']}"


def live_claims(issue: dict) -> list[str]:
    """`<alias> <branch> @ <worktree> <time>` of each claim that still counts, the earliest first."""
    live = []
    legacy_claims = Counter()
    for at, text in issue["comments"]:
        if handoff := re.match(r"\s*handed-off:\s*(.*)", text):
            if actor := SESSION_PREFIX.match(handoff[1]):
                live = [c for c in live if not c[1].startswith(f"{actor[1]} ") or not SESSION_PREFIX.match(c[1])]
            elif (legacy := LEGACY_HANDOFF.fullmatch(handoff[1])) and legacy_claims[legacy[1]] == 1:
                # A reused context cannot distinguish a delayed handoff from the current claim.
                live = [c for c in live if c[1].rpartition(" ")[0] != legacy[1]]
        elif re.match(r"\s*done:", text):
            live = []
        elif gone := re.match(r"\s*released:\s*(.*)", text):
            live = [c for c in live if not f"{c[1]} ".startswith(f"{gone[1].strip()} ")]
        elif claim := re.match(r"\s*claimed-by:\s*(.*)", text):
            owner = claim[1].strip()
            if legacy := LEGACY_CLAIM.fullmatch(owner):
                legacy_claims[legacy[1]] += 1
            live.append((at, owner))
    return [text for at, text in live if time.time() - at < HOURS * 3600]


def holds(issue: dict) -> str:
    """The claim that keeps others off the issue, or ""."""
    return next(iter(live_claims(issue)), "")


def waits_for(issue: dict) -> str:
    """Why its blockers hold it up, with the repair for one that will never be done."""
    said = []
    for ref, state in issue["waits"]:
        if state in ("NOT_PLANNED", "DUPLICATE"):
            # The tracker is seldom the repository of the code, so the command names it.
            way = (f"gh issue edit {issue['id']} --remove-blocked-by {ref.lstrip('#')} --repo {'/'.join(issue['url'].split('/')[3:5])}, with gh 2.94.0 or newer"
                   if issue["ref"].startswith("#") else "the `Blocked by:` line of its file")
            said.append(f"{ref}, which was closed as not planned: change what {issue['ref']} asks and drop the blocker ({way}), "
                        "or rule it out of scope too")
        else:
            said.append(f"{ref}, which is open")
    return "waits for " + "; ".join(said) if said else ""


# ── the main issue ──────────────────────────────────────────────────────────


def active_feature(root: Path) -> tuple[str, str]:
    """The active feature in the private files and its `Tracker issue:`; "" for what they do not say."""
    feature = ""
    for path in private_files(root):
        block = re.search(r"(?m)^## Active Feature: *(\S+)[^\n]*\n((?:(?!## ).*\n?)*)", path.read_text(encoding="utf-8")) if path.is_file() else None
        if not block or feature not in ("", block[1]):
            continue
        feature = block[1]
        if line := re.search(r"(?m)^Tracker issue:[ \t]*(\S+)", block[2]):
            return feature, line[1]
    return feature, ""


def need_feature(tracker) -> None:
    if not tracker.feature:
        sys.exit(NO_FEATURE)


def _recorded(root: Path, feature: str) -> str:
    """The main issue that the feature's record names: the private files for the active feature, else walter-worker's own file."""
    active, issue = active_feature(root)
    file = ww_folder.folder() / f"features/{feature}.yaml"
    if active == feature or not file.is_file():
        return issue if active == feature else ""
    found = re.search(r"""(?m)^tracker_issue:[ \t]*["']?([^\s"']+)""", file.read_text(encoding="utf-8"))
    return found[1] if found else ""


def open_parent(tracker, base: str) -> dict:
    main = tracker.issue(tracker.create("feature", f"[{tracker.feature}] feature", parent_body(checkout(), tracker.feature, base)))
    print(f"The parent ticket is new: {main['url']}")
    return main


def main_issue(tracker, create: bool = False) -> dict | None:
    """The one main issue of the feature (ARD-DC): the recorded one, its open map, else its parent ticket, else a closed one.

    With `create` a parent ticket is opened when there is none, and the one found is recorded in the feature.
    """
    root = checkout()
    if not tracker.repo:
        name = "map" if tracker.is_map() else "_feature"
        if name == "_feature" and not (tracker.dir / "issues/_feature.md").is_file():
            if not create:
                return None
            open_parent(tracker, "")
        return tracker.issue(name)
    if recorded := _recorded(root, tracker.feature):
        return tracker.issue(recorded)
    found = [i for i in tracker.items() if is_main(i)]
    opened = [i for i in found if i["open"]]
    picked = [i for i in opened if "wayfinder:map" in i["labels"]] or opened
    if len(picked) > 1:
        sys.exit(f"The feature {tracker.feature} has more than one open main issue: {'; '.join(map(named, picked))}. "
                 "Ask the user which one stays, and close the other.")
    main = next(iter(picked or found[-1:]), None)
    if create:
        main = main or open_parent(tracker, web_base(root))
        record(tracker, main["id"])
    return main


def must_be_open(main: dict | None) -> None:
    """Nothing new goes under a main issue that was closed, and no second one is made for the feature."""
    if main and not main["open"]:
        sys.exit(f"The main issue of the feature is closed: {named(main)}. Reopening it is the user's call; ask.")


def record(tracker, number: str) -> None:
    """Keep the main issue in the feature's record: a search for a label misses an issue made a moment ago."""
    if not tracker.repo:
        return  # the record takes a GitHub issue only
    kept = run("ww", "feature", "edit", tracker.feature, "--tracker-issue", f"{tracker.repo}#{number}")
    if kept.returncode:
        print(f"The main issue #{number} is not recorded in the feature: {(kept.stderr or kept.stdout).strip()}")
    elif active_feature(checkout())[0] in ("", tracker.feature):  # never switch the checkout to another feature
        run("ww", "feature", "activate", tracker.feature, "-p", str(checkout()))


def tracker_line(tracker, issue: dict) -> str:
    return f"Tracker: {tracker.repo}#{issue['id']}" if tracker.repo else f"Tracker: local:{issue['url'].replace(str(Path.home()), '~', 1)}"
