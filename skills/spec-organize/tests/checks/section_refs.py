"""§ links and non-overlapping step ranges (ARD-AZ)."""

from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import unquote

from checks.anchors import _ids, _prose
from checks.frontmatter import Finding

_RANGE = re.compile(r"(?m)^##\s+.*?steps\s+(\d+)\s*[–-]\s*(\d+)")
_SEC = re.compile(r"\[§\s*(\d+)\]\(#([^)]+)\)")
_NUMBERED_HEADING = re.compile(r"(?m)^ {0,3}#{1,6}[ \t]+(\d+)[.)]?[ \t]+\S")


def check_section_refs(path: Path, text: str | None = None) -> list[Finding]:
    raw = text if text is not None else path.read_text(encoding="utf-8")
    rel = str(path)
    findings: list[Finding] = []
    ranges = [(int(a), int(b)) for a, b in _RANGE.findall(raw)]
    ranges.sort()
    for (a1, b1), (a2, b2) in zip(ranges, ranges[1:]):
        if a2 <= b1:
            findings.append(Finding("section_refs", rel, f"step ranges overlap: {a1}-{b1} and {a2}-{b2}", level="nice"))
    prose = _prose(raw)
    section_links = _SEC.findall(prose)
    if not section_links:
        return findings
    numbers = set(_NUMBERED_HEADING.findall(_prose(raw, keep_inline_code=True)))
    anchors = _ids(raw)
    for num, frag in section_links:
        if num not in numbers and unquote(frag) not in anchors:
            findings.append(Finding("section_refs", rel, f"§{num} does not land on a heading", level="nice"))
    return findings
