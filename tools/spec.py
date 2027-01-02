#!/usr/bin/env python3
"""Write what has a fixed form in the specs of the current repository: files, ids, links, versions, marks, decisions.

usage: spec.py new <feature> <type> [--part NAME] [--topic NAME] [--dry-run] [--clash-accepted]
       spec.py new <feature> sort-table | review --topic NAME [--full]
           make a document from its template and add it to docs/INDEX.md when the repository has one. What is
           left to write says UNKNOWN. sort-table is the table of spec-ingest, review the report of spec-review
           (--full: the user asked for an adversarial review); both stay out of git.
       spec.py index [--check]             bring docs/INDEX.md up to date: titles, new and removed documents
       spec.py id <feature> <PREFIX>       print the next id that was never used, in any branch git knows here;
                                           a branch that was not fetched is not seen
       spec.py cite <from-file> <id>       print the link to paste into from-file; `other-feature/ARD-B` for the
                                           id of another feature
       spec.py cite <from-file> <file>:<line>
                                           the same for a paragraph without an id: it gets a REF id first
       spec.py log <file> --major|--minor|--patch "<what changed>" [--exception]
           add the Change Log row. major: a requirement changed or went, or a decision was superseded.
           minor: only added. patch: the meaning is the same. --exception: the change was over the limit of
           one edit, and the user agreed to it
       spec.py mark <file> <id> <state> [text]
           IMPL: todo | "in progress" [what is left] | done <commit or PR> | dropped <ARD>
           TST:  "not run" [why] | pass [note] | fail <reason> | n/a <reason>
           QUES: decided <answer>          the question no longer blocks
           ARD:  keep|change|drop <the decision that changed> <the user's reason>
                 challenged "<what was said to be wrong>" "<the user's reason to keep it>"
       spec.py decide <feature> --title T --reason R --rejected X --depends-on "ARD-A, other/ARD-B"|none
                      [--supersedes ARD-X | --changes ARD-X]
           write a decision: the row in the log and the entry in the appendix. It names what rests on the old one.

Names, reasons and whether a decision is recorded at all come from the user; the tool refuses to go on without them.
The text of one call is at most 10 lines and 200 characters, as for any edit; add more with Edit afterwards.
The walter-worker dashboard counts marks written here, because it reads the files. It does not learn from this tool
which feature a session works on: that comes from the Edit and Write tools, from commits, and from AGENTS.local.md.
Exit 0: done, or nothing to do. 1: refused with the reason, or `index --check` found a difference. 2: wrong usage.
"""
from __future__ import annotations

import argparse
import difflib
import os
import random
import re
import string
import subprocess
import sys
from datetime import date
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path[:0] = [str(TOOLS.parent / "skills/spec-organize/tests"), str(TOOLS)]

from build_version import current_repo  # noqa: E402
from checks.anchors import _LIST, _ids, _slug  # noqa: E402
from checks.change_log import _THREE_PARTS, _TWO_PARTS  # noqa: E402
from checks.collision import _collision_reason, _entry_stems, _feature_slugs  # noqa: E402
from checks.decision_deps import _REF, _git, _refs, _short, dependency_findings, read_decisions  # noqa: E402
from checks.decision_log import _RULE  # noqa: E402
from checks.doc_types import ALL_TYPES, feature_dirs  # noqa: E402
from checks.frontmatter import _parse_frontmatter, without_fences  # noqa: E402
from checks.ids import _HOME, definitions  # noqa: E402
from checks.index_book import _committed_relative  # noqa: E402
from checks.marks import _RESULT, _STATUS  # noqa: E402
from checks.open_questions import COLUMNS  # noqa: E402
from checks.parent_complete import is_parent_feature  # noqa: E402
from checks.paths import SEQ_TYPES, _canonical_name, is_local_report, is_supporting_file  # noqa: E402
from checks.refs import _ANCHOR, _ANCHOR_LINE, _md_files  # noqa: E402
from checks.sections import ENTRY_ONLY, REQUIRED  # noqa: E402
from checks.struck_links import check_struck_links, struck_ids  # noqa: E402
from sdd_tracker_docs import feature_dir  # noqa: E402

ROOT = current_repo().resolve()
FEATURES = ROOT / "docs/features"
TODAY = date.today().isoformat()
# The folders in which an id of each kind is defined.
HOMES = {prefix: kinds.split() for prefix, kinds in _HOME.items()} | {"EV": ["judgment-log", "report"], "HYP": ["report"]}
# The states of each kind of item, and the text a state cannot do without.
STATES = {
    "IMPL": {"todo": "", "in progress": "", "done": "the commit or the PR", "dropped": "the ARD that gave it up"},
    "TST": {"not run": "", "pass": "", "fail": "the reason", "n/a": "the reason"},
    "QUES": {"decided": "the answer"},
    "ARD": {"keep": "", "change": "", "drop": "", "challenged": ""},
}
_BAR = re.compile(r"(?<!\\)\|")
_LATER = "**后来的修改。**"
LOG_TABLE = "| Version | Date | Change |\n|---|---|---|"


def refuse(why: str):
    sys.exit(f"refused: {why}")


def short(*texts: str) -> list[str]:
    """The texts, each on one line. Together they keep the limit of one edit."""
    lines, characters = sum(len(t.splitlines()) for t in texts), sum(map(len, texts))
    if lines > 10 or characters > 200:
        refuse(f"the text has {lines} lines and {characters} characters; one edit holds 10 lines and 200 characters. "
               "Give a short text here and add the rest with Edit, each edit within the limit.")
    return [" ".join(t.split()) for t in texts]


def document(name: str) -> Path:
    path = Path(name).resolve()
    if not path.is_file() or path.suffix != ".md" or not path.is_relative_to(FEATURES):
        refuse(f"{name} is not a document under docs/features of this repository. Give the path of an .md file there.")
    return path


def find_feature(name: str) -> Path | None:
    """The folder of the feature. feature_dir takes a pattern, and `*` or `..` is no name."""
    return feature_dir(ROOT, name) if re.fullmatch(r"\w[\w.-]*(/\w[\w.-]*)*", name) else None


def feature_or_refuse(name: str) -> Path:
    clashes = [f" The name is close to `{slug}`: {why}." for slug, _ in _feature_slugs(FEATURES) if (why := _collision_reason(name, slug))]
    return find_feature(name) or refuse(
        f"docs/features has no feature `{name}`.{''.join(clashes)} When it is a new one, let the user confirm its name and place, "
        f"then run `ww feature create {name}`. Without walter-worker, or when it knows the name already, `mkdir -p docs/features/{name}` "
        f"makes the folder; for a sub-feature it is docs/features/<parent>/features/{name}. Then run this again.")


# Lines and tables. A line is found in the text without its code blocks and changed in the text itself.

def prose_of(lines: list[str]) -> list[str]:
    return without_fences("\n".join(lines), blank=True).splitlines()


def read(path: Path) -> list[str]:
    """The lines of a document that is going to be changed. `write` ends every line with a newline, so no other line end may be there."""
    with path.open(encoding="utf-8", newline="") as f:
        text = f.read()
    if odd := re.search(r"[\r\v\f\x1c-\x1e\x85\u2028\u2029]", text):
        refuse(f"{path} holds the line end {odd[0]!r}, and this tool would change it all over the file. Replace it with a plain newline or a space, then run this again.")
    return text.splitlines()


def write(path: Path, lines: list[str]) -> None:
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def cells(line: str) -> list[str]:
    return [c.strip() for c in _BAR.split(re.sub(r"^\||(?<!\\)\|$", "", line.strip()))]


def in_cell(text: str) -> str:
    return _BAR.sub(r"\|", text)


def with_cell(line: str, at: int, text: str) -> str:
    """The row with one cell written anew, or added at its end."""
    parts = _BAR.split(line.rstrip())
    parts += [""] * (at + 3 - len(parts))
    parts[at + 1] = f" {in_cell(text)} "
    return "|".join(parts)


def tables(prose: list[str], title: str = ""):
    """(header, first row, end) of every table, or of those below `## <title>`."""
    inside = not title
    for n, line in enumerate(prose):
        if title and line.startswith("## "):
            inside = line.strip() == f"## {title}"
        if inside and n and _RULE.fullmatch(line.strip()) and prose[n - 1].startswith("|"):
            yield n - 1, n + 1, next((i for i in range(n + 1, len(prose)) if not prose[i].startswith("|")), len(prose))


def heading(prose: list[str], ident: str) -> int | None:
    form = re.compile(rf"#{{2,4}}[ \t]+[*~]*{ident}(?![-A-Za-z0-9])")
    return next((n for n, line in enumerate(prose) if form.match(line)), None)


def next_heading(prose: list[str], at: int, depth: int) -> int:
    form = re.compile(rf"#{{1,{depth}}}[ \t]+")
    return next((n for n in range(at + 1, len(prose)) if form.match(prose[n])), len(prose))


def above(lines: list[str], at: int) -> int:
    """The line after the last text above line `at`: empty lines and the anchors of what follows are stepped over."""
    while at and (not lines[at - 1].strip() or _ANCHOR_LINE.match(lines[at - 1])):
        at -= 1
    return at


# log

def next_version(before: tuple[int, ...] | None, kind: str, final: bool) -> str:
    major, minor, patch = before or (0, 0, 0)
    if final and not major:
        return "1.0.0"
    if not before:
        return "0.1.0"
    if kind == "major" and major:
        return f"{major + 1}.0.0"
    return f"{major}.{minor}.{patch + 1}" if kind == "patch" else f"{major}.{minor + 1}.0"


def log(args: argparse.Namespace) -> None:
    path = document(args.file)
    kind = next(k for k in ("major", "minor", "patch") if getattr(args, k) is not None)
    [what] = short(getattr(args, kind))
    if not what:
        refuse("the text is empty. Say in one sentence what changed.")
    if args.exception:
        what += " (one edit over the limit, agreed by the user: SDD ARD-ED)"
    lines = read(path)
    head, first, end = next(tables(prose_of(lines), "Change Log"), None) or refuse(
        f"{path} has no table under `## Change Log`. Add it as the last section, then run this again:\n{LOG_TABLE}")
    if not {"version", "版本"} & {c.lower() for c in cells(lines[head])}:
        lines[head:end] = [cell + line for cell, line in zip(["| Version ", "|---"] + ["| — "] * (end - first), lines[head:end])]
    names = [c.lower() for c in cells(lines[head])]
    version_at = next(i for i, name in enumerate(names) if name in ("version", "版本"))
    date_at = next((i for i, name in enumerate(names) if name in ("date", "日期")), None)
    if date_at is None:
        refuse(f"the Change Log of {path} has no `Date` column. Add it, then run this again.")
    what_at = next(i for i in range(len(names)) if i not in (version_at, date_at))
    rows = [row + [""] * (len(names) - len(row)) for row in map(cells, lines[first:end])]
    if rows and rows[-1][date_at] == TODAY and rows[-1][what_at] == in_cell(what):
        print(f"nothing written: the last row, {rows[-1][version_at]}, already says this")
        return
    versions = [m for row in rows if (m := _THREE_PARTS.fullmatch(row[version_at]) or _TWO_PARTS.fullmatch(row[version_at]))]
    before = max(((*map(int, m.groups()), 0)[:3] for m in versions), default=None)  # not the last: a log can have its newest row first
    final = (_parse_frontmatter("\n".join(lines)) or {}).get("state") == "final"
    version = next_version(before, kind, final)
    row = "|" * (len(names) + 1)
    for at, text in ((version_at, version), (date_at, TODAY), (what_at, what)):
        row = with_cell(row, at, text)
    lines.insert(end, row)
    write(path, lines)
    print(f"{path}: {version}")


# mark

def mark(args: argparse.Namespace) -> None:
    path, ident, state = document(args.file), args.id, args.state
    kind = ident.split("-")[0]
    if state not in STATES.get(kind, ()):
        refuse(f"{ident} cannot be marked `{state}`. The states: " + "; ".join(f"{k}: {', '.join(v)}" for k, v in STATES.items()) + ".")
    if path.parent.name not in HOMES[kind]:
        refuse(f"{ident} is marked where it is defined, in the {' or '.join(HOMES[kind])} of its feature. Give that file.")
    if kind == "ARD":
        return mark_decision(path, args)
    [text] = short(" ".join(args.text))
    if STATES[kind][state] and not text:
        refuse(f"`{state}` needs {STATES[kind][state]}: add it after the state.")
    value = {"done": f"done {TODAY} ({text})", "dropped": f"dropped {TODAY} ({text})", "pass": f"pass {TODAY}: {text}",
             "fail": f"fail {TODAY}: {text}", "decided": f"decided ({TODAY}): {text}"}.get(state, f"{state}: {text}")
    value = value.removesuffix(": ")
    lines = read(path)
    old = {"IMPL": set_status, "TST": set_result, "QUES": set_answer}[kind](lines, prose_of(lines), ident, value)
    if old is None:
        refuse(f"{ident} is not in {path}. Check the id; when the document has parts, give the part that holds it.")
    write(path, lines)
    print(f"{ident}: {old or 'no mark'} -> {value}")


def set_line(lines: list[str], prose: list[str], at: int, form: re.Pattern, new: str, value: str) -> str:
    """Rewrite the first mark below the heading in line `at`, or put `new` there; the old mark is returned."""
    for n in range(at + 1, next_heading(prose, at, 4)):
        if found := form.match(prose[n]):
            label, old = prose[n][: found.start(1)], found[1]
            if label.count("**") % 2:  # `**Status: todo**`: the stars go around the label alone
                label, old = label.rstrip() + "** ", old.removesuffix("**")
            lines[n] = label + value
            return old
    if new:
        lines[at + 1:at + 1] = ["", new] if prose[at + 1:at + 2] == [""] else [new]
    return ""


def set_status(lines: list[str], prose: list[str], ident: str, value: str) -> str | None:
    at = heading(prose, ident)
    return None if at is None else set_line(lines, prose, at, _STATUS, f"Status: {value}", value)


def set_result(lines: list[str], prose: list[str], ident: str, value: str) -> str | None:
    """The result stands in the row of the case, or under its heading. Without either place, the table gets the column."""
    form, old, bare = re.compile(rf"[\s*\[]*{ident}(?![-A-Za-z0-9])"), None, None
    for head, first, end in tables(prose):
        names = [c.strip("* ").lower() for c in cells(prose[head])]
        at = next((i for i, name in enumerate(names) if name in ("result", "结果")), None)
        for n in range(first, end):
            if form.match(cells(prose[n])[0]):
                if at is None:
                    bare = bare or (head, first, end, n, len(names))
                else:
                    old = "".join(cells(prose[n])[at:at + 1])
                    lines[n] = with_cell(lines[n], at, value)
    at = heading(prose, ident)
    if at is not None:
        return set_line(lines, prose, at, _RESULT, f"Result: {value}" if old is None else "", value) or old or ""
    if old is None and bare:
        head, first, end, row, width = bare
        for n in range(head, end):
            lines[n] = with_cell(lines[n], width, {head: "Result", head + 1: "---", row: value}.get(n, ""))
        return ""
    return old


def set_answer(lines: list[str], prose: list[str], ident: str, value: str) -> str | None:
    """The answer of a question. An answered question does not block, and spec-ticket reads only the Blocking cell."""
    for head, first, end in tables(prose, "Open Questions"):
        for n in range(first, end):
            if cells(prose[n])[0] == ident:
                if len(cells(prose[head])) != COLUMNS or cells(prose[head])[-1].strip("* ").lower() not in ("blocking", "阻塞"):
                    refuse("the Open Questions table must have five columns, the last one `Blocking`: ID | Question | Answer so far | Owner | Blocking. "
                           "Put the columns in this order, then run this again.")
                lines[n] = with_cell(with_cell(lines[n], 2, value), len(cells(prose[head])) - 1, "no")
                return cells(prose[n])[2]
    return None


def mark_decision(path: Path, args: argparse.Namespace) -> None:
    """Add what the user chose, for a decision that rests on a changed one or that was challenged, to its entry."""
    first, reason = (args.text + ["", ""])[0], " ".join(args.text[1:])
    if not first.strip() or not reason.strip():
        refuse(f"`{args.state}` needs {'what was said to be wrong' if args.state == 'challenged' else 'the decision that changed'} and "
               "then the reason the user gave. Ask the user when there is none; never write one yourself.")
    first, reason = short(first, reason)
    if args.state == "challenged":
        if len(args.text) > 2:
            refuse("put what was said to be wrong in quotes and the user's reason in quotes; otherwise it cannot be seen where one ends.")
        line = f"**Challenged.** {TODAY}: {first.rstrip('.。')}. keep: {reason}"
    else:
        known_or_refuse(first, path.parent.parent.name, read_decisions(histories()))
        line = f"**Dependency review:** {first} {TODAY} {args.state}: {reason}"
    lines = read(path)
    if not add_to_entry(lines, args.id, line):
        refuse(f"{args.id} has no entry under `## Evidence Appendix` in {path}. Check the id and the file.")
    write(path, lines)
    print(f"{args.id}: {line}")
    if args.state in ("change", "drop"):
        print("now write the new decision: spec.py decide with " + (f"--changes {args.id}" if args.state == "change" else f"--supersedes {args.id}"))


def add_to_entry(lines: list[str], ident: str, line: str) -> bool:
    """Make `line` the last line of the appendix entry, once. False when there is no entry."""
    prose = prose_of(lines)
    at = heading(prose, ident)
    if at is None:
        return False
    end = next_heading(prose, at, len(prose[at].split()[0]))
    if line not in prose[at:end]:
        end = above(lines, end)
        lines[end:end] = ["", line]
    return True


# decide

def histories() -> dict[str, str]:
    return {
        str(path): path.read_text(encoding="utf-8")
        for path in sorted(FEATURES.rglob("decision-history/*.md"))
        if path.is_file() and "raw" not in path.relative_to(FEATURES).parts
    }


def known_or_refuse(text: str, feature: str, known: dict) -> list[tuple[str, str]]:
    """The decisions that `text` names, as (feature, id)."""
    found = _refs(text, feature)
    unknown = [_short(key, (feature, "")) for key in found if key not in known]
    unknown += re.findall(r"[\w./-]*\w[\w./-]*", _REF.sub("", text))  # what is left over names no decision
    if unknown or not found:
        refuse(f"{', '.join(unknown) or repr(text)} is in no Decision Log. Write ARD-A for a decision of {feature}, "
               "other-feature/ARD-A for one of another feature, and none where nothing is meant.")
    return found


def decide(args: argparse.Namespace) -> None:
    folder = feature_or_refuse(args.feature)
    feature = folder.name
    given = {"--title": args.title, "--reason": args.reason, "--rejected": args.rejected, "--depends-on": args.depends_on}
    if missing := [name for name, text in given.items() if not text.strip()]:
        refuse(f"no {', '.join(missing)}. These come from the user or from a source: ask, and never fill them in yourself. A reason "
               "that nobody knows is UNKNOWN; --rejected and --depends-on can be none.")
    title, reason, rejected = short(args.title, args.reason, args.rejected)
    directory = folder / "decision-history"
    parts = sorted(path for path in directory.glob(f"{feature}-decision-history-*.md") if path.is_file())
    path = parts[-1] if parts else directory / f"{feature}-decision-history.md"
    if not path.is_file():
        refuse(f"{feature} has no decision-history. Make it first: spec.py new {args.feature} decision-history")
    before = read_decisions(histories())
    if same := next((i for (f, i), one in before.items() if f == feature and one.title == title and not one.struck), None):
        print(f"nothing written: {same} already has this title")
        return
    deps = [] if args.depends_on.strip().lower() == "none" else known_or_refuse(args.depends_on, feature, before)
    old, named = None, args.changes if args.supersedes is None else args.supersedes
    if named is not None:
        if len(_refs(named, feature)) != 1:
            refuse("--supersedes and --changes take one decision, such as ARD-A. When the new one replaces several, name the first here, "
                   "then strike the row of each other one with Edit and link the new decision there.")
        [old] = known_or_refuse(named, feature, before)
    if old and before[old].struck:
        refuse(f"{old[1]} is struck already. Name the decision that replaced it.")
    if gone := [_short(d, (feature, "")) for d in deps if before[d].struck]:
        refuse(f"{', '.join(gone)} is struck. Name in --depends-on the decision that replaced it.")
    if args.supersedes and old in deps:
        refuse(f"a decision cannot rest on {old[1]}, which it supersedes. Leave it out of --depends-on.")
    lines = read(path)
    prose = prose_of(lines)
    if not next(tables(prose, "Decision Log"), None) or "## Evidence Appendix" not in prose:
        refuse(f"{path} needs a table `| ID | Date | Decision |` under `## Decision Log`, and below it the heading `## Evidence Appendix`. "
               "Add what is missing, then run this again.")
    ident = next_id(folder, "ARD")
    new = (feature, ident)
    entry = [f'<a id="{ident.lower()}"></a>', f"### {ident} — {title}", f"**Reason.** {reason}", f"**Rejected.** {rejected}",
             f"**Depends on:** {', '.join(_short(d, new) for d in deps) or 'none'}"]
    if old:
        entry.insert(2, f"**Supersedes.** {_short(old, new)}" if args.supersedes else f"**Changes.** {_short(old, new)}, this sentence: UNKNOWN")
        change_old(Path(before[old].path), old, new, title, path, bool(args.supersedes))
        lines = read(path)
        prose = prose_of(lines)
    at = above(lines, next_heading(prose, prose.index("## Evidence Appendix"), 4))
    lines[at:at] = [line for text in entry for line in ("", text)]
    head, first, _ = next(tables(prose, "Decision Log"))
    lines.insert(first, with_cell(f"| {ident} | {TODAY} |" + "|" * (len(cells(prose[head])) - 2), 2, title))
    write(path, lines)
    print(f"{path}: {ident}")
    after_decision(path, before, old, bool(args.supersedes))


def change_old(path: Path, old: tuple[str, str], new: tuple[str, str], title: str, home: Path, struck: bool) -> None:
    """Strike the row of the old decision, or say at the end of its entry what changed it."""
    to = link(path, home, new[1].lower(), _short(new, old))
    lines = read(path)
    if not struck:
        if not add_to_entry(lines, old[1], f"{_LATER} {to}: {title}"):
            refuse(f"{old[1]} has no entry under `## Evidence Appendix` in {path}. Write the entry first.")
        return write(path, lines)
    for _, first, end in tables(prose_of(lines), "Decision Log"):
        for n in range(first, end):
            row = cells(lines[n])
            if row[0] == old[1]:
                parts = _BAR.split(lines[n])
                parts[1], parts[3] = f" ~~{row[0]}~~ ", f" ~~{row[2]}~~ → {to} "
                lines[n] = "|".join(parts)
    write(path, lines)


def after_decision(path: Path, before: dict, old: tuple[str, str] | None, struck: bool) -> None:
    """What is left to do, and for the user to choose."""
    now = read_decisions(histories())
    earlier = {f.message for f in dependency_findings(before, before)}
    for f in dependency_findings(now, before):
        if old and f.message not in earlier:
            print(f"ask the user: {f.message}")
    if struck:
        for f in check_struck_links(FEATURES):
            if f.message == f"links to struck {old[1]} in {Path(before[old].path).name}":
                print(f"{f.path}: links to {old[1]}, which is struck now; link the new decision")
    elif old:
        print("the entry says UNKNOWN where the sentence belongs that this decision changes: fill it in")
    print(f'then: spec.py log {path} {"--major" if struck else "--minor"} "<what changed>"')


# id

def next_id(folder: Path, prefix: str) -> str:
    """One after the highest id that a document of the kind defines, now or in any commit of any branch."""
    homes = [folder / kind for kind in HOMES[prefix]]
    text = "\n".join(p.read_text(encoding="utf-8") for home in homes for p in home.glob("*.md") if p.is_file())
    # --diff-merges: an id can enter in the resolution of a merge; **: the feature may have stood below another parent
    past = subprocess.run(["git", "log", "--all", "-p", "-U0", "--no-color", "--no-ext-diff", "--format=", "--diff-merges=first-parent", "--",
                           *(f":(glob)docs/features/**/{folder.name}/{home.name}/*.md" for home in homes)],
                          cwd=ROOT, capture_output=True, encoding="utf-8", errors="replace")  # an old file may not be UTF-8
    if past.returncode and (ROOT / ".git").exists():
        refuse("git cannot read the history of this repository, so an id that was used before would not be seen. "
               "Run `git log --all -p --diff-merges=first-parent` to see why; it needs git 2.31 or newer.")
    text += "\n" + past.stdout
    defined = re.compile(rf'(?m)^[+-]?[ \t]*(?:<a id="{prefix.lower()}-([a-z]{{1,2}})(?![a-z0-9])'
                         rf"|(?:\|\s*|#{{2,6}}\s+(?:[\d.]+\s+)?|(?:[-*]\s+|\d+\.\s+)?\*\*)[~*]*{prefix}-([A-Z]{{1,2}})(?![A-Za-z0-9]))")
    used = [a.upper() or b for a, b in defined.findall(text)]
    if not used:
        return f"{prefix}-A"
    last = max(used, key=lambda s: (len(s), s))
    if last == "Z":
        return f"{prefix}-AA"
    rest = last.rstrip("Z")  # AZ is followed by BA
    return f"{prefix}-{rest[:-1]}{chr(ord(rest[-1]) + 1)}{'A' * (len(last) - len(rest))}"


def new_ref() -> str:
    text = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in FEATURES.rglob("*.md"))
    while f'id="{(ident := "ref-" + "".join(random.choices(string.ascii_lowercase, k=3)))}"' in text:
        pass
    return ident.upper()


def show_id(args: argparse.Namespace) -> None:
    if args.prefix != "REF" and args.prefix not in HOMES:
        refuse(f"{args.prefix} is no prefix of an id. Use one of {', '.join(HOMES)}, REF.")
    folder = feature_or_refuse(args.feature)
    print(new_ref() if args.prefix == "REF" else next_id(folder, args.prefix))


# cite

def link(source: Path, target: Path, anchor: str, label: str) -> str:
    where = "" if source == target and anchor else Path(os.path.relpath(target, source.parent)).as_posix()
    return f"[{label}]({where}{'#' + anchor if anchor else ''})"


def home_of(folder: Path, ident: str) -> tuple[Path, str] | None:
    """The document that defines the id, and its anchor there: "" when it has none."""
    places = definitions(folder).get(ident)
    if not places:
        return None
    _, path, number = min(places)
    line = path.read_text(encoding="utf-8").splitlines()[number - 1]
    slug = _slug(line.lstrip("# ")) if line.startswith("#") else ""
    anchors = _ids(path.read_text(encoding="utf-8"))
    return path, next((a for a in (ident.lower(), slug) if a in anchors), "")


def cite(args: argparse.Namespace) -> None:
    source = document(args.file)
    if passage := re.fullmatch(r"(.+):(\d+)", args.target):
        return cite_passage(source, document(passage[1]), int(passage[2]))
    name, _, ident = args.target.rpartition("/")
    if re.fullmatch(r"REF-[A-Z]{3}", ident):
        found = next((p for p in _md_files(FEATURES) if ident.lower() in _ANCHOR.findall(without_fences(p.read_text(encoding="utf-8")))), None)
        print(link(source, found, ident.lower(), ident) if found else refuse(f"{ident} has no home. Give <file>:<line> of the paragraph instead."))
        return
    if not re.fullmatch(r"[A-Z]+(-[A-Z]+)+", ident) or ident.split("-")[0] not in _HOME:
        refuse(f"`{args.target}` is no id and no <file>:<line>. Write ARD-B, other-feature/ARD-B, or the file and line of a paragraph. "
               "For an EV or HYP id write the link to its file yourself.")
    own = source.parent.parent
    folder = feature_or_refuse(name) if name else own
    if not (home := home_of(folder, ident)):
        others = [f"{other.name}/{ident}" for other in feature_dirs(FEATURES) if ident in definitions(other)]
        refuse(f"{folder.name} does not define {ident}. " + (f"It is defined as {', '.join(others)}; cite that when you mean it." if others else "Check the id."))
    path, anchor = home
    text = path.read_text(encoding="utf-8")
    if path.parent.name == "decision-history" != source.parent.name and ident.lower() in struck_ids(text):
        by = read_decisions({str(path): text})[(folder.name, ident)].replaced_by
        refuse(f"{ident} is struck. Cite the decision that replaced it: {', '.join(_short(k, (own.name, '')) for k in by) or 'see its row'}.")
    print(link(source, path, anchor, ident if folder == own else f"{folder.name}/{ident}"))


def cite_passage(source: Path, path: Path, number: int) -> None:
    """The link to the paragraph in that line, which gets a REF id when it has none."""
    if "raw" in path.relative_to(FEATURES).parts:
        refuse(f"{path} is a local draft under raw/, and a REF id has its home in a committed document. Link to the file, or cite the document that holds the conclusion.")
    lines = read(path)
    prose = prose_of(lines)
    top = number - 1
    while 0 < top < len(prose) and prose[top - 1].strip():
        top -= 1
    block = prose[top:number]
    front = prose.index("---", 1) if prose[0] == "---" and "---" in prose[1:] else -1  # the last line of the frontmatter
    if not 0 < number <= len(prose) or top <= front or not all(line.strip() and line[0] not in "|# \t" and not _LIST.match(line) for line in block):
        refuse(f"line {number} of {path} is in no paragraph; a table row, a list item, a heading, code, the frontmatter and an empty line cannot carry an id. "
               "Cite the numbered item around it, or first move the sentence into a paragraph of its own.")
    if there := _ANCHOR.findall("\n".join(prose[max(top - 2, 0):top + 1])):
        print(link(source, path, there[0], there[0].upper()))
        return
    if own := [i for i, places in definitions(path.parent.parent).items() if any(p == path and top < n <= number for _, p, n in places)]:
        refuse(f"the paragraph has an id of its own: {', '.join(own)}. Cite that: spec.py cite {source} {path.parent.parent.name}/{own[0]}")
    ident = new_ref()
    lines[top:top] = [""] * bool(top and lines[top - 1].strip()) + [f'<a id="{ident.lower()}"></a>', ""]
    write(path, lines)
    print(link(source, path, ident.lower(), ident))
    print(f'{ident} is new. Its home needs a Change Log row: spec.py log {path} --patch "{ident} for <the passage>"')


# index

_ENTRY = re.compile(r"(\s*- )\[.*\]\((features/[^)#]+\.md)\)(.*)")


def index_text(text: str) -> str:
    """The index with today's documents. Its order, its headings and every other line stay as they are."""
    docs = FEATURES.parent
    titles = {}
    for path in sorted(FEATURES.rglob("*.md")):
        if {"raw", ".scratch"} & set(path.relative_to(FEATURES).parts) or not (_committed_relative(path, docs) or is_supporting_file(path)):
            continue
        if not is_local_report(path):
            found = re.search(r"(?m)^# +(.+?)\s*$", without_fences(path.read_text(encoding="utf-8")))
            titles[path.relative_to(docs).as_posix()] = found[1] if found else path.stem
    lines = []
    for line in text.splitlines():
        found = _ENTRY.fullmatch(line) if line.count("](features/") == 1 else None
        if found and found[2] in titles:
            line = f"{found[1]}[{titles[found[2]]}]({found[2]}){found[3]}"
        if not found or (docs / found[2]).is_file():
            lines.append(line)
    there = "\n".join(lines)
    missing = [rel for rel in titles if rel not in there]
    for rel in sorted(missing, key=lambda rel: (rel.split("/")[1], ALL_TYPES.index(rel.split("/")[-2]), rel)):
        place(lines, rel, f"- [{titles[rel]}]({rel})")
    return "\n".join(lines) + "\n"


def place(lines: list[str], rel: str, entry: str) -> None:
    """Put a new document beside its neighbors: of its type in an index grouped by type, else of its feature."""
    *feature, kind, _ = rel.split("/")
    entries = {n: found[2].split("/") for n, line in enumerate(lines) if (found := _ENTRY.fullmatch(line))}
    grouped = not entries or any(re.fullmatch(rf"#+ (?:{'|'.join(ALL_TYPES)})", line) for line in lines)
    family = [n for n, to in entries.items() if to[1] == feature[1]]
    near = [n for n in family if entries[n][-2] == kind] if grouped else (
        [n for n in family if entries[n][:-1] == [*feature, kind]] or [n for n in family if entries[n][:-2] == feature] or family)
    if near:
        lines.insert(near[-1] + 1, entry)
        return
    if not family:
        lines += ["", f"## {feature[1]}"]
    at = family[-1] + 1 if family else len(lines)
    lines[at:at] = ["", f"### {kind}", "", entry] if grouped else ["", entry]


def index(args: argparse.Namespace) -> None:
    path = FEATURES.parent / "INDEX.md"
    if not path.is_file() and (args.check or not FEATURES.is_dir()):
        print("this repository keeps no docs/INDEX.md")
        return
    old = "\n".join(read(path)) + "\n" if path.is_file() else "# Docs Index\n"
    new = index_text(old)
    changes = [line for line in difflib.unified_diff(old.splitlines(), new.splitlines(), n=0, lineterm="") if not line.startswith(("---", "+++", "@@"))]
    print("\n".join(changes) or "docs/INDEX.md is up to date")
    if args.check:
        sys.exit(1 if changes else 0)
    path.write_text(new, encoding="utf-8")


# new

_OWNERS = "UNKNOWN\n\n### 子问题归属\n\n| 子问题 | 归属 | 依据 |\n|---|---|---|"
TABLES = {
    "Resources Needed": "\n".join(f"- {item}: UNKNOWN" for item in ("Limits", "Preferences", "Time", "Resources", "Tools")),
    "Design": _OWNERS,
    "Method": _OWNERS,
    "Open Questions": "| ID | Question | Answer so far | Owner | Blocking |\n|---|---|---|---|---|",
    "Decision Log": "| ID | Date | Decision |\n|---|---|---|",
    "Judgment Log": "| ID | Date | Judgment |\n|---|---|---|",
    "Evidence Appendix": "",
    "Research Questions": "| ID | Question |\n|---|---|",
    "Test Cases": "| ID | Covers | Case | Expected | Test | Result |\n|---|---|---|---|---|---|\n"
                  "| TST-A | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | not run |",
}
MORE = {
    "impl-plan": "## IMPL-A — UNKNOWN\n\nStatus: todo\n\n**Depends on:** none\n\n**Blocks:** none\n\nVerify: UNKNOWN",
    "test-plan": "## Traceability\n\n| Requirement | Cases |\n|---|---|",
    "monitoring-plan": "## MON-A — UNKNOWN\n\n**触发：** UNKNOWN\n\n**关联：** 无\n\n**完成标准：** UNKNOWN",
}
HOW_TO = ("Overview", "Prerequisites", "Steps", "Verification")
SORT_TABLE = """# spec-ingest sort — {date}

Target feature: {feature}
Inputs: UNKNOWN
Rejected inputs: none

| Item | Text | Source | Doc type | Target feature |
|---|---|---|---|---|

UNKNOWN: none
"""
_LEVEL = "| # | Finding | Section | Evidence | Fix |\n|---|---------|---------|----------|-----|\n"
QUICK = f"""# Gap Report — {{topic}}

## Summary
- {{N}} findings: {{critical}} critical, {{important}} important, {{discuss}} worth discussing
- {{skipped}} skipped (level 1-2)
- Verdict: PASS / NEEDS WORK

## Critical (5)
{_LEVEL}
## Important (4)
{_LEVEL}
## Worth Discussing (3)
{_LEVEL}
## Skipped (1-2)
{{N}} minor items skipped.
"""
FULL = """# Review Report — {topic}

## Summary
- Reviewed by: 2 independent reviewers
- Findings (3+): {N} — {critical}C, {important}I, {discuss}D
- Skipped (1-2): {N}
- Debated: {N} issues, {resolved} resolved, {deferred} deferred
- Verdict: APPROVED / NEEDS REVISION / BLOCKED

## Accepted Findings
| # | Level | Section | Finding | Evidence | Fix |
|---|-------|---------|---------|----------|-----|

## Deferred
| # | Issue | Why deferred |
|---|-------|-------------|

## Skipped (1-2)
{N} minor items skipped.
"""


def template(feature: str, kind: str, part: str) -> str:
    title = "PRD" if kind == "prd" else kind.replace("-", " ").title()
    out = [f"---\nfeature: {feature}\ntype: {kind}\nstate: draft\n---", f"# {feature} — {title}" + (f": {part}" if part else "")]
    if part and kind != "report":
        out.append(f"Part of [{feature} — {title}]({feature}-{kind}.md).")
    names = ("UNKNOWN",) if part and kind in ENTRY_ONLY else REQUIRED.get(kind, HOW_TO)
    out += [f"## {name}\n\n{TABLES.get(name, 'UNKNOWN')}".rstrip() for name in names]
    if kind in MORE:
        out.append(MORE[kind])
    if kind != "report":
        out.append(f"## Change Log\n\n{LOG_TABLE}\n| 0.1.0 | {TODAY} | first version |")
    return "\n\n".join(out) + "\n"


def new(args: argparse.Namespace) -> None:
    if args.type in ("sort-table", "review"):
        return new_draft(args)
    folder, kind = feature_or_refuse(args.feature), args.type
    part = f"{TODAY}-{args.topic}" if kind == "report" else args.part
    path = folder / kind / (f"{folder.name}-{kind}" + (f"-{part}" if part else "") + ".md")
    if not _canonical_name(path.name, folder.name, kind):
        refuse(f"{path.name} is no name for this. " + (
            "A report needs --topic with a short name in lower case, such as disk-full." if kind == "report" else
            f"--part is a number and a name, such as 01-{args.part}." if kind in SEQ_TYPES else "--part is a noun in lower case, such as storage."))
    entry = path.with_name(f"{folder.name}-{kind}.md")
    if path.exists():
        refuse(f"{path} is there already. Edit it, or split it with --part when it is over its size limit.")
    if part and kind != "report" and not entry.is_file():
        refuse(f"a part needs its entry file. Make that first: spec.py new {args.feature} {kind}")
    clashes = [f"`{stem}` ({why})" for stem, _ in _entry_stems(folder) if (why := _collision_reason(path.stem, stem))]
    if clashes and not args.clash_accepted:
        refuse(f"the name {path.stem} is too close to {', '.join(clashes)}. Take a more distinct name, or merge the two. "
               "When the user wants both names, run this again with --clash-accepted.")
    print(path)
    if part and kind != "report":
        print(f"link it from {entry.name}: [{part}]({path.name})")
    if args.dry_run:
        return
    path.parent.mkdir(exist_ok=True)
    path.write_text(template(folder.name, kind, part), encoding="utf-8")
    if (FEATURES.parent / "INDEX.md").is_file():
        index(argparse.Namespace(check=False))


def new_draft(args: argparse.Namespace) -> None:
    """The sort table of spec-ingest, or the report of spec-review: local files with a date in their name."""
    if args.type == "sort-table":
        folder = find_feature(args.feature)
        if not folder and not re.fullmatch(r"\w[\w.-]*", args.feature):
            refuse(f"docs/features has no feature `{args.feature}`. For a new one give a short name without a slash, such as garden-shed.")
        home = folder / "raw/state/spec-ingest" if folder else ROOT / f"docs/state/spec-ingest-{args.feature}"
        stem = f"{TODAY}-sort"
        name = folder.relative_to(FEATURES).as_posix() if folder else f"{args.feature} (proposed, not confirmed)"
        text = SORT_TABLE.format(date=TODAY, feature=name)
    else:
        folder = feature_or_refuse(args.feature)
        if not re.fullmatch(r"[\w.-]+", args.topic):
            refuse("a review needs --topic with a short name of what is reviewed, without a space or a slash, such as limits.")
        # a parent spec and the contract of a skill get the full review
        full = args.full or is_parent_feature(folder) or any(ROOT.glob(f"*skills/{folder.name}/SKILL.md"))
        home, stem = folder / "raw/review", f"{TODAY}-spec-review-{args.topic}" + ("" if full else "-gaps")
        text = (FULL if full else QUICK).replace("{topic}", args.topic)
        print("Full Adversarial Review" if full else "Quick Scan")
    path, n = home / f"{stem}.md", 1
    while path.exists():
        n += 1
        path = home / f"{stem}-{n}.md"
    print(path)
    if args.dry_run:
        return
    home.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    keep_out_of_git(path)


def keep_out_of_git(path: Path) -> None:
    """The file is never committed, also where .gitignore does not name its folder; .gitignore is left alone."""
    exclude = _git(ROOT, "rev-parse", "--git-path", "info/exclude")
    if exclude is None or _git(ROOT, "check-ignore", "-q", str(path)) is not None:
        return
    why = "a rule of the repository goes before info/exclude"
    try:
        with open(ROOT / exclude.strip(), "a+", encoding="utf-8") as f:
            f.seek(0)
            if "\ndocs/state/\ndocs/features/**/raw/\n" not in f.read():
                f.write("\ndocs/state/\ndocs/features/**/raw/\n")
    except OSError as error:
        why = str(error)
    if _git(ROOT, "check-ignore", "-q", str(path)) is not None:
        print(f"git did not ignore this file; docs/state/ and docs/features/**/raw/ are in {ROOT / exclude.strip()} now")
    else:
        print(f"git does not ignore this file ({why}). Tell the user, and do not commit it")


def main() -> None:
    parser = argparse.ArgumentParser(prog="spec.py")
    commands = parser.add_subparsers(required=True, metavar="new|index|id|cite|log|mark|decide")

    def command(name: str, run, *places: str) -> argparse.ArgumentParser:
        one = commands.add_parser(name)
        one.set_defaults(run=run)
        for place_ in places:
            one.add_argument(place_)
        return one

    one = command("new", new, "feature")
    one.add_argument("type", choices=(*ALL_TYPES, "sort-table", "review"))
    one.add_argument("--part", default="")
    one.add_argument("--topic", default="")
    for flag in ("--full", "--dry-run", "--clash-accepted"):
        one.add_argument(flag, action="store_true")
    command("index", index).add_argument("--check", action="store_true")
    command("id", show_id, "feature", "prefix")
    command("cite", cite, "file", "target")
    one = command("log", log, "file")
    one.add_argument("--exception", action="store_true")
    kinds = one.add_mutually_exclusive_group(required=True)
    for kind in ("--major", "--minor", "--patch"):
        kinds.add_argument(kind, metavar="TEXT")
    command("mark", mark, "file", "id", "state").add_argument("text", nargs="*")
    one = command("decide", decide, "feature")
    for name in ("--title", "--reason", "--rejected", "--depends-on"):
        one.add_argument(name, default="")
    old = one.add_mutually_exclusive_group()
    old.add_argument("--supersedes")
    old.add_argument("--changes")
    args = parser.parse_args()
    args.run(args)


if __name__ == "__main__":
    import cli_help

    cli_help.show(__doc__)
    main()
