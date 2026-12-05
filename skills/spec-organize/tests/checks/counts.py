"""Tracker row counts match the prose (ARD-BB)."""

from __future__ import annotations

import re
from pathlib import Path

from checks.frontmatter import Finding, _parse_frontmatter
from checks.open_questions import table_rows

_ALL = re.compile(r"all\s+(\d+)\s+questions", re.I)
_ROW = re.compile(r"^###\s+QUES-[A-Z]+\b", re.M)


def check_counts(path: Path, text: str | None = None) -> list[Finding]:
    raw = text if text is not None else path.read_text(encoding="utf-8")
    fm = _parse_frontmatter(raw)
    if fm and fm.get("role") == "open-questions":
        rows = len(_ROW.findall(raw))
    else:
        table = table_rows(raw)  # the form real docs use: one table row per question
        if not table:
            return []
        rows = len(table) - 1
    findings: list[Finding] = []
    for n in _ALL.findall(raw):
        if int(n) != rows:
            findings.append(
                Finding("counts", str(path), f"all {n} questions but {rows} QUES rows", level="nice")
            )
    return findings
