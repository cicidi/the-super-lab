#!/usr/bin/env python3
"""Commit gates for spec docs (ARD-CQ, ARD-CT, pipeline design PIPE-A-D).

A commit that stages a spec doc under docs/features/ needs two lines in its
commit message:

  tracker  a `Tracker:` line naming the map issue or ticket this work belongs
           to: `owner/repo#12` (or `#12`), a GitHub issue URL, a Jira key such as
           `SDD-12`, or `local:<path>` of an existing local map or ticket file, inside
           the repo or under the local tracker `~/.coworker/tracker/` (walter-worker
           install-and-uninstall DSGN-E)
  review   a `Spec-Review:` line: the path of a review report under a
           `raw/review/` directory, or `skipped by user`

Adding, changing, renaming and deleting a spec doc all count. A doc whose only
change is its frontmatter `version:` line does not: tools/build_spec_skills.py
stamps that line on every build. A commit that only sets the status of tasks and
the results of tests (DSGN-E) needs no `Spec-Review:` line (ARD-DE); it still
needs the `Tracker:` line. The gates check that the record exists, not
that it is good.

A third check only warns, its exit code is always 0 (ARD-DO):

  deps     when a decision-history is staged, name the decisions that rest on one that
           was struck or changed and whose appendix entry does not say what was decided

Usage (called by tools/git-hooks/commit-msg):
  check_commit_gates.py tracker <commit-message-file>
  check_commit_gates.py review <commit-message-file>
  check_commit_gates.py deps <commit-message-file>
Bypass, only when the user says so: git commit --no-verify
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

FEATURES = Path("docs/features")
TRACKER_LINE = re.compile(r"^Tracker:[ \t]*(\S.*?)[ \t]*$", re.M)
TRACKER_REF = re.compile(
    r"^(?:(?:[\w.-]+/[\w.-]+)?#\d+"  # owner/repo#12, or #12 for `tracker: github`
    r"|https://github\.com/[\w.-]+/[\w.-]+/issues/\d+(?:#issuecomment-\d+)?"  # issue URL
    r"|[A-Z][A-Z0-9]+-\d+)$"  # Jira key (spec ids such as TST-12 look the same; not told apart offline)
)
REVIEW_LINE = re.compile(r"^Spec-Review:[ \t]*(\S.*?)[ \t]*$", re.M)
SKIPPED = "skipped by user"


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout.strip()


def staged_spec_docs() -> list[Path]:
    """Staged markdown under docs/features/, leaving out local-only raw/ material."""
    # -z: git quotes non-ASCII names otherwise, and a quoted name does not end in .md
    # --no-renames: of a renamed file git names only the new path, which need not be a spec doc any more
    names = _git("diff", "--cached", "--name-only", "-z", "--no-renames", "--", str(FEATURES)).split("\0")
    docs = [Path(n) for n in names if n.endswith(".md")]
    return [d for d in docs if "raw" not in d.parts and not _only_version_stamp(d)]


def _only_version_stamp(doc: Path) -> bool:
    """True when the staged `doc` differs from HEAD only in its frontmatter `version:` value."""
    try:
        old, new = _git("show", f"HEAD:{doc}"), _git("show", f":{doc}")
    except subprocess.CalledProcessError:
        return False  # added, deleted or renamed
    return old != new and _without_version(old) == _without_version(new)


def _only_marks(doc: Path) -> bool:
    """True when the staged `doc` differs from HEAD only in task status and test results, and the new ones are well formed."""
    try:
        old, new = _git("show", f"HEAD:{doc}"), _git("show", f":{doc}")
    except subprocess.CalledProcessError:
        return False  # added, deleted or renamed
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/spec-organize/tests"))
    from checks.marks import without_marks

    return without_marks(_without_version(old)) == without_marks(_without_version(new), well_formed=True)


def _without_version(text: str) -> str:
    front = re.match(r"---\n(.*?\n)---(\n|$)", text, re.S)
    if not front:
        return text
    stripped = re.sub(r'(?m)^version:[ \t]*"?[\w.]+"?[ \t]*\n', "", front.group(1), count=1)
    return text[: front.start(1)] + stripped + text[front.end(1):]


def _message_body(message: str) -> str:
    return "\n".join(line for line in message.splitlines() if not line.startswith("#"))


def check_tracker(root: Path, message: str) -> list[str]:
    if not staged_spec_docs():
        return []
    found = TRACKER_LINE.search(_message_body(message))
    hint = [
        "add a line naming the map issue or ticket this work belongs to (ARD-CT):",
        "  Tracker: <owner>/<tracker repo>#12",
        "  Tracker: local:<path of an existing local map or ticket file>   (offline only;",
        "           in the repo or under ~/.ww/tracker/ or ~/.coworker/tracker/)",
    ]
    if not found:
        return ["this commit changes spec docs and its message has no `Tracker:` line.", *hint]
    value = found.group(1)
    if TRACKER_REF.match(value):
        return []
    if value.startswith("local:"):
        path = Path(value[len("local:"):].strip()).expanduser()
        if path.parts and not path.is_absolute():
            full = (root / path).resolve()
            if full.is_relative_to(root.resolve()) and full.is_file():  # may be gitignored, never outside the repo
                return []
        if path.is_absolute():
            # the local tracker folder (DSGN-E), under its new or its old name
            trackers = [(Path.home() / d / "tracker").resolve() for d in (".ww", ".coworker")]
            if path.is_file() and any(path.resolve().is_relative_to(t) for t in trackers):
                return []
    return [f"`Tracker: {value}`: not an issue reference or an existing local file.", *hint]


def check_review(root: Path, message: str) -> list[str]:
    if all(_only_marks(doc) for doc in staged_spec_docs()):
        return []
    found = REVIEW_LINE.search(_message_body(message))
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
    if report.is_absolute() or ".." in report.parts or "raw/review/" not in report.as_posix() or not (root / report).is_file():
        return [f"`Spec-Review: {value}`: not a report under raw/review/. Give the report path, or `{SKIPPED}`."]
    return []


def dependency_warnings(root: Path) -> list[str]:
    if not any("decision-history" in doc.parts for doc in staged_spec_docs()):
        return []
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/spec-organize/tests"))
    from checks.decision_deps import check_staged_decision_deps

    return [f"{f.path}: {f.message}" for f in check_staged_decision_deps(root)]


def main(argv: list[str]) -> int:
    root = Path(_git("rev-parse", "--show-toplevel"))
    # A merge, cherry-pick or rebase in progress replays commits that already passed.
    # Not REBASE_HEAD: git can leave that file behind after the rebase has finished.
    for replay in ("MERGE_HEAD", "CHERRY_PICK_HEAD", "rebase-merge", "rebase-apply"):
        if Path(_git("rev-parse", "--git-path", replay)).exists():
            return 0
    if len(argv) == 3 and argv[1] == "deps":
        warnings = dependency_warnings(root)
        if warnings:
            print("commit warning (ARD-DO): decisions to look at again; the commit goes through.", file=sys.stderr)
        for line in warnings:
            print(f"  {line}", file=sys.stderr)
        return 0
    checks = {"tracker": check_tracker, "review": check_review}
    if len(argv) == 3 and argv[1] in checks:
        problems = checks[argv[1]](root, Path(argv[2]).read_text(encoding="utf-8"))
    else:
        print(__doc__, file=sys.stderr)
        return 2
    for line in problems:
        print(f"commit gate (ARD-CQ, ARD-CT): {line}" if line is problems[0] else f"  {line}", file=sys.stderr)
    if problems:
        print("  bypass, only when the user says so: git commit --no-verify", file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    import cli_help

    cli_help.show(__doc__)
    sys.exit(main(sys.argv))
