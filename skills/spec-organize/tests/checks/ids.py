"""Letter-prefix ID rules (SPEC-STANDARD / DSGN-F).

`check_ids` reads one file: no numeric ids. `check_feature_ids` reads every feature of a tree: an id defined
twice in one document type breaks the rule that ids are unique there. An id that is cited and defined nowhere
is a reminder, because prose does not always say plainly whose id it means.
"""

from __future__ import annotations

import re
from collections.abc import Iterable
from pathlib import Path

from checks.anchors import _LINK, _prose
from checks.doc_types import ALL_ID_PREFIXES, feature_dirs
from checks.frontmatter import Finding, without_fences
from checks.refs import _md_files

_PREFIX = "|".join(ALL_ID_PREFIXES + ("OQ",))
# Bare numeric or pseudo-prefix permanent IDs (sample patterns)
# Permanent requirement-style IDs with numeric suffix (not norm examples in prose).
BAD = re.compile(
    rf"^\s*(?:[-*]|\d+\.)?\s*\*\*(?:{_PREFIX})-\d+\*\*"
    rf"|^\s*\|\s*(\*\*)?(?:{_PREFIX})-\d+(?(1)\*\*)\s*\|"
    rf"|^#{{2,6}}\s+(?:\*\*)?(?:{_PREFIX})-\d+\b"
)


ID = re.compile(rf"(?<![A-Za-z0-9-])(?:PIPE|{_PREFIX})-[A-Z]+\d*(?:-[A-Z]{{1,2}})*(?![A-Za-z0-9-])")
# Where an id may be defined: a heading, a bold start of a paragraph or list item, the first cell of a row.
_DEFINED = re.compile(rf"\s*(#{{2,6}}\s[\W\d]*|\|[^\w|]*|(?:(?:[-*]|\d+\.)\s+)?\*\*\W*)({ID.pattern})(?!\s*的)")
# The type that defines ids of a prefix. EV has its own check, HYP belongs to one report, REF to `refs`.
_HOME = {
    "PRD": "prd", "DSGN": "design", "PIPE": "design", "QUES": "design synthesis", "IMPL": "impl-plan", "TST": "test-plan",
    "ARD": "decision-history", "RQ": "proposal", "SYN": "synthesis", "KJ": "judgment-log", "MON": "monitoring-plan", "VER": "verification",
}
# Outside these sections a row or a bold start is an overview of ids, not their definition.
_HOME_SECTION = re.compile(r"## (?:.*Requirements|Test Cases|(?:Open|Research) Questions|Design|.* Log)\s*$")
_OLD_IDS = re.compile(r"\|\s*(?:旧|Old\b)")  # the header of an old-to-new table: its ids are gone from here
_RANGE = re.compile(r"([A-Z]+-[A-Z]+)[`*\s]*(?:到|至|–|~|to|through)[`*\s]*([A-Z]+-[A-Z]+)(?![A-Za-z0-9-])")


def body_lines(path: Path) -> list[str]:
    """The lines before the Change Log, without code, comments and tags; line numbers stay right."""
    text = _prose(path.read_text(encoding="utf-8", errors="replace"), keep_lines=True)
    return re.sub(r"<[^>\n]+>", "", re.split(r"(?m)^## Change Log\s*$", text)[0]).splitlines()


def cited(text: str, defined: Iterable[str]) -> set[str]:
    """The ids that `text` names. A range such as `PRD-A to PRD-F` names each defined id between its ends."""
    order = lambda i: (len(i), i)  # Z comes before AA
    ranges = _RANGE.findall(re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text))
    return set(ID.findall(text)) | {i for i in defined for a, b in ranges if i.split("-")[0] == a.split("-")[0] and order(a) <= order(i) <= order(b)}


def definitions(feature: Path) -> dict[str, list[tuple[int, Path, int]]]:
    """id -> (rank, file, line) of every place that may define it; rank 0 heading, 1 bold start, 2 table row, 9 an overview.
    A struck row and the old ids of an old-to-new table define nothing."""
    found: dict[str, list[tuple[int, Path, int]]] = {}
    for folder in {f for homes in _HOME.values() for f in homes.split()}:
        for path in _md_files(feature / folder):
            section = header = ""
            lines = body_lines(path)
            for n, line in enumerate(lines, 1):
                section = line if line.startswith("## ") else section
                header = "" if not line.startswith("|") else header or line
                if (m := _DEFINED.match(line)) and folder in _HOME.get(m[2].split("-")[0], "").split():
                    if _OLD_IDS.match(header) or "~~" in m[1] and folder not in ("decision-history", "judgment-log"):
                        continue
                    if m[1].startswith("#"):  # an entry may hold only the heading and a link to the part
                        rank = 9 if re.search(rf"\]\({re.escape(feature.name)}-{folder}-[^/)]*\.md\)", "\n".join(lines[n : n + 2])) else 0
                    else:
                        rank = 9 if not _HOME_SECTION.match(section) else 2 if m[1].startswith("|") else 1
                    found.setdefault(m[2], []).append((rank, path, n))
    return found


def _repeated(defined: dict[str, list[tuple[int, Path, int]]]) -> list[Finding]:
    """An id that stands once as a heading, once as a bold start or in one row is defined there; the rest are notes on it."""
    out: list[Finding] = []
    for ident, places in sorted(defined.items()):
        forms = [[(path, n) for rank, path, n in places if rank == form] for form in (0, 1, 2)]
        homes = min(filter(None, forms), key=len, default=[])
        if ident.startswith("IMPL-"):  # twice in one file is the finding of `impl_tasks`
            homes = [h for i, h in enumerate(homes) if h[0] not in {path for path, _ in homes[:i]}]
        for path, n in homes[1:]:
            first = f"{homes[0][0].name}:{homes[0][1]}"
            out.append(Finding("ids", f"{path}:{n}", f"{ident} is already defined at {first}; give this one the next free id"))
    return out


def _undefined(feature: Path, defined: set[str], known: set[str], elsewhere: re.Pattern[str]) -> list[Finding]:
    """Ids that are not in `known`, of the prefixes this feature defines. A sentence that names another feature
    or a removal says nothing about this one, and a decision-history tells about ids that are gone."""
    prefixes = {i.split("-")[0] for i in defined}
    out: dict[tuple[Path, str], Finding] = {}
    for path in _md_files(feature):
        if path.parent.parent != feature or path.parent.name in ("decision-history", "judgment-log", "report"):
            continue
        for n, line in enumerate(body_lines(path), 1):
            for sentence in re.split(r"[。；;]|\. ", _LINK.sub("", line)):
                if elsewhere.search(sentence):
                    continue
                for ident in ID.findall(re.sub(rf"(?:的\s*|/){ID.pattern}", "", sentence)):
                    if ident not in known and ident.split("-")[0] in prefixes and not re.search(r"\d", ident):
                        out.setdefault((path, ident), Finding("ids", f"{path}:{n}", f"{ident} is defined nowhere in this feature; correct the id, or name the feature it belongs to", "nice"))
    return list(out.values())


def check_feature_ids(features_root: Path) -> list[Finding]:
    features = feature_dirs(features_root)
    defined = {f: definitions(f) for f in features}
    names = "|".join(re.escape(f.name).replace(r"\-", "[- ]") for f in features)  # prose may write `the billing api`
    elsewhere = re.compile(rf"(?<![A-Za-z0-9-])(?:parent|SDD|removed|{names})(?![A-Za-z0-9-])|已删")
    out: list[Finding] = []
    for f in features:
        family = [g for g in features if g in f.parents or f in g.parents or g == f]
        out += _repeated(defined[f]) + _undefined(f, set(defined[f]), {i for g in family for i in defined[g]}, elsewhere)
    return out


def check_ids(path: Path, text: str | None = None) -> list[Finding]:
    raw = text if text is not None else path.read_text(encoding="utf-8")
    if "docs/features/" not in path.as_posix():
        return []
    findings: list[Finding] = []
    for i, line in enumerate(without_fences(raw, blank=True).splitlines(), 1):
        m = BAD.search(line)
        if m:
            findings.append(
                Finding("ids", str(path), f"line {i}: forbidden ID pattern `{m.group(0)}`")
            )
    return findings
