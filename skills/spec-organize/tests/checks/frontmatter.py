"""Frontmatter MUST checks (SPEC-STANDARD)."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

from checks.doc_types import ALL_TYPES

REQUIRED = ("feature", "type", "state")
VALID_TYPES = frozenset(ALL_TYPES)
VALID_STATE = frozenset({"draft", "final"})
VALID_AUDIENCE = frozenset({"internal", "external"})


@dataclass(frozen=True)
class Finding:
    check: str
    path: str
    message: str
    level: str = "must"


def _parse_frontmatter(text: str) -> dict[str, str] | None:
    if not text.startswith("---"):
        return None
    end = text.find("\n---", 3)
    if end == -1:
        return None
    block = text[3:end]
    out: dict[str, str] = {}
    for line in block.splitlines():
        m = re.match(r"^([a-zA-Z0-9_]+):\s*(.*)$", line.strip())
        if m:
            quoted = re.match(r"""(["'])(.*?)\1\s*(?:#.*)?$""", m.group(2))
            value = quoted.group(2) if quoted else re.sub(r"(?:^|\s+)#.*$", "", m.group(2))  # without a YAML comment
            out[m.group(1)] = value.strip().strip('"').strip("'")
    return out


def check_frontmatter(path: Path, text: str | None = None) -> list[Finding]:
    # INDEX is a book, not a typed spec. Spec frontmatter does not apply.
    if path.name in {"INDEX.md", "README.md", "CONTEXT.md"}:
        return []
    raw = text if text is not None else path.read_text(encoding="utf-8")
    rel = str(path)
    fm = _parse_frontmatter(raw)
    findings: list[Finding] = []
    if fm is None:
        findings.append(Finding("frontmatter", rel, "missing YAML frontmatter block"))
        return findings
    for key in REQUIRED:
        if key not in fm or not fm[key]:
            findings.append(Finding("frontmatter", rel, f"missing required key: {key}"))
    if "status" in fm:
        findings.append(Finding("frontmatter", rel, "use health not status"))
    t = fm.get("type", "")
    if t and t not in VALID_TYPES:
        findings.append(Finding("frontmatter", rel, f"invalid type: {t}"))
    st = fm.get("state", "")
    if st and st not in VALID_STATE:
        findings.append(Finding("frontmatter", rel, f"invalid state: {st}"))
    if fm.get("state") == "final" and not fm.get("final_date"):
        findings.append(Finding("frontmatter", rel, "final state requires final_date"))
    audience = fm.get("audience", "")
    if audience and audience not in VALID_AUDIENCE:
        findings.append(
            Finding("frontmatter", rel, "audience must be internal or external")
        )
    seen = fm.get("last_verified", "")
    if re.fullmatch(r"\d{4}-\d\d-\d\d", seen) and seen < str(date.today() - timedelta(days=90)):
        findings.append(Finding("frontmatter", rel, f"last_verified is {seen}, more than 90 days ago; compare the document with the code, then set the new date", "nice"))
    return findings


_FENCE = re.compile(r"(`{3,}|~{3,})(.*)$")


def fence_end(lines: list[str], i: int) -> int | None:
    """None when line `i` opens no code fence; else the index of its closing line, or len(lines) when it never closes."""
    opener = _FENCE.match(lines[i])
    if not opener:
        return None
    mark = opener.group(1)
    for end in range(i + 1, len(lines)):
        closer = _FENCE.match(lines[end])
        if closer and closer.group(1)[0] == mark[0] and len(closer.group(1)) >= len(mark) and not closer.group(2).strip():
            return end
    return len(lines)


_BEFORE_FENCE = re.compile(r"^[ \t>]*(?:(?:[-*+]|\d+[.)])[ \t]+)?(?=`{3}|~{3})")


def without_fences(raw: str, blank: bool = False) -> str:
    """The text with closed code fences removed: an example in a fence is not a section of the doc.

    A fence may stand in a list or in a quote. `blank` leaves empty lines, so that line numbers stay right.
    """
    lines, kept, i = raw.splitlines(), [], 0
    bare = [_BEFORE_FENCE.sub("", line) for line in lines]
    while i < len(lines):
        end = fence_end(bare, i)
        if end is None or end == len(lines):
            kept.append(lines[i])
            i += 1
        else:
            kept += [""] * (end + 1 - i) if blank else []
            i = end + 1
    return "\n".join(kept) + "\n"
