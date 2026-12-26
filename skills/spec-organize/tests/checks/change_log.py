"""Change Log must be the last major section, and a new row in its Version column is
MAJOR.MINOR.PATCH and higher than the row before it (DSGN-E, ARD-DN)."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from checks.doc_types import REPORT_TYPE
from checks.frontmatter import _parse_frontmatter, without_fences

# Rows from this day on have three parts; an older row may keep two, read as X.Y.0.
THREE_PARTS_FROM = "2026-12-27"
_THREE_PARTS = re.compile(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)")
_TWO_PARTS = re.compile(r"(\d+)\.(\d+)")
_DATE = re.compile(r"\d{4}-\d\d-\d\d")
HEADING = re.compile(r"^## +(?:\d+(?:\.\d+)*[.)]? +)?(.+)$", re.MULTILINE)


@dataclass(frozen=True)
class Finding:
    check: str
    path: str
    message: str


def _is_new(date: str) -> bool:
    """A row of the time since three parts are asked for; a date in another form is not judged."""
    return bool(_DATE.fullmatch(date)) and date >= THREE_PARTS_FROM


def _version_findings(path: Path, raw: str) -> list[Finding]:
    body = re.split(r"(?m)^## +(?:\d+(?:\.\d+)*[.)]? +)?Change Log\s*$", without_fences(raw))[-1]
    rows = [[c.strip() for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))] for line in body.splitlines() if line.startswith("|")]
    names = [c.lower() for c in rows[0]] if rows else []
    version_at = next((i for i, c in enumerate(names) if c in ("version", "版本")), None)
    date_at = next((i for i, c in enumerate(names) if c in ("date", "日期")), None)
    if date_at is None:
        return []
    if version_at is None:
        new = next((r[date_at] for r in rows[2:] if len(r) > date_at and _is_new(r[date_at])), None)
        return [Finding("change_log", str(path), f"Change Log has a row of {new} and no Version column")] if new else []
    findings: list[Finding] = []
    before, before_text = None, ""
    for row in rows[2:]:
        if len(row) <= max(version_at, date_at):
            continue
        version, date = row[version_at], row[date_at]
        three, two = _THREE_PARTS.fullmatch(version), _TWO_PARTS.fullmatch(version)
        parts = tuple(map(int, three.groups())) if three else (*map(int, two.groups()), 0) if two else None
        problem = ""
        if not three and _is_new(date):
            problem = "is not MAJOR.MINOR.PATCH"
        elif three and before and parts <= before:
            problem = f"is not higher than {before_text}"
        if problem:
            findings.append(Finding("change_log", str(path), f"Change Log row {version or '(empty)'} ({date}): the version {problem}"))
        if parts:
            before, before_text = parts, version
    return findings


def check_change_log(path: Path, text: str | None = None) -> list[Finding]:
    raw = text if text is not None else path.read_text(encoding="utf-8")
    fm = _parse_frontmatter(raw)
    if not fm:
        return []
    headings = HEADING.findall(without_fences(raw))
    if not headings:
        return []
    # A report is about one event and may go without a Change Log (document-standard DSGN-O).
    if fm.get("type") == REPORT_TYPE and "Change Log" not in [h.strip() for h in headings]:
        return []
    if headings[-1].strip() != "Change Log":
        return [
            Finding(
                "change_log",
                str(path),
                f"last ## section must be Change Log, got `{headings[-1]}`",
            )
        ]
    return _version_findings(path, raw)
