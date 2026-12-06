#!/usr/bin/env python3
"""Commit gates for spec docs (ARD-CQ, pipeline design PIPE-A-D).

A commit that stages a spec doc under docs/features/ needs two things:

  map     a wayfinder map for the doc's feature or a parent feature; the map
          starts with the SDD header (`phase:` line)
  review  a `Spec-Review:` line in the commit message: the path of a review
          report under a `raw/review/` directory, or `skipped by user`

Adding, changing, renaming and deleting a spec doc all count. A doc whose only
change is its frontmatter `version:` line does not: tools/build_spec_skills.py
stamps that line on every build. The gates check that the record exists, not
that it is good.

Usage (called by tools/git-hooks/pre-commit and commit-msg):
  check_commit_gates.py map
  check_commit_gates.py review <commit-message-file>
Bypass, only when the user says so: git commit --no-verify
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

FEATURES = Path("docs/features")
MAP = Path("raw/state/wayfinder/map.md")
REVIEW_LINE = re.compile(r"^Spec-Review:[ \t]*(\S.*?)[ \t]*$", re.M)
SKIPPED = "skipped by user"


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout.strip()


def staged_spec_docs() -> list[Path]:
    """Staged markdown under docs/features/, leaving out local-only raw/ material."""
    # -z: git quotes non-ASCII names otherwise, and a quoted name does not end in .md
    names = _git("diff", "--cached", "--name-only", "-z", "--diff-filter=ACMRD", "--", str(FEATURES)).split("\0")
    docs = [Path(n) for n in names if n.endswith(".md")]
    return [d for d in docs if "raw" not in d.parts and not _only_version_stamp(d)]


def _only_version_stamp(doc: Path) -> bool:
    """True when the staged `doc` differs from HEAD only in its frontmatter `version:` value."""
    try:
        old, new = _git("show", f"HEAD:{doc}"), _git("show", f":{doc}")
    except subprocess.CalledProcessError:
        return False  # added, deleted or renamed
    return old != new and _without_version(old) == _without_version(new)


def _without_version(text: str) -> str:
    front = re.match(r"---\n(.*?\n)---(\n|$)", text, re.S)
    if not front:
        return text
    stripped = re.sub(r'(?m)^version:[ \t]*"?[\w.]+"?[ \t]*\n', "", front.group(1), count=1)
    return text[: front.start(1)] + stripped + text[front.end(1):]


def has_map(root: Path, doc: Path) -> bool:
    """True when the doc's feature, or a feature above it, has a wayfinder map with its header."""
    for parent in doc.parents:
        if parent == FEATURES:
            return False
        path = root / parent / MAP
        if path.is_file() and re.search(r"^phase:", path.read_text(encoding="utf-8"), re.M):
            return True
    return False


def check_map(root: Path) -> list[str]:
    missing = [str(d) for d in staged_spec_docs() if not has_map(root, d)]
    if not missing:
        return []
    return [
        "no wayfinder map for these spec docs:",
        *[f"  {m}" for m in missing],
        f"create docs/features/<feature>/{MAP} first, starting with a `phase:` line",
        "(wayfinder skill, SDD progress record).",
    ]


def check_review(root: Path, message: str) -> list[str]:
    if not staged_spec_docs():
        return []
    body = "\n".join(line for line in message.splitlines() if not line.startswith("#"))
    found = REVIEW_LINE.search(body)
    if not found:
        return [
            "this commit changes spec docs and its message has no `Spec-Review:` line.",
            "ask the user whether to run spec-review, then add one of:",
            "  Spec-Review: <path of the review report under raw/review/>",
            f"  Spec-Review: {SKIPPED}        (only when the user said to skip)",
        ]
    value = found.group(1)
    if value == SKIPPED:
        return []
    report = Path(value)
    if report.is_absolute() or "raw/review/" not in report.as_posix() or not (root / report).is_file():
        return [f"`Spec-Review: {value}`: not a report under raw/review/. Give the report path, or `{SKIPPED}`."]
    return []


def main(argv: list[str]) -> int:
    root = Path(_git("rev-parse", "--show-toplevel"))
    # A merge, cherry-pick or rebase in progress replays commits that already passed.
    # Not REBASE_HEAD: git can leave that file behind after the rebase has finished.
    for replay in ("MERGE_HEAD", "CHERRY_PICK_HEAD", "rebase-merge", "rebase-apply"):
        if Path(_git("rev-parse", "--git-path", replay)).exists():
            return 0
    if argv[1:] == ["map"]:
        problems = check_map(root)
    elif len(argv) == 3 and argv[1] == "review":
        problems = check_review(root, Path(argv[2]).read_text(encoding="utf-8"))
    else:
        print(__doc__, file=sys.stderr)
        return 2
    for line in problems:
        print(f"commit gate (ARD-CQ): {line}" if line is problems[0] else f"  {line}", file=sys.stderr)
    if problems:
        print("  bypass, only when the user says so: git commit --no-verify", file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
