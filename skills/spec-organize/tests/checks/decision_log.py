"""Decision Log shape (SPEC-STANDARD / DSGN-E).

Header columns, rows newest first, and an Evidence Appendix entry (`### <ID>`)
for every row that is not struck. A struck row names the decision that replaces
it, so that one which still holds is not struck by mistake. A row is reported when its ID cell is not a
plain ID or its Date cell holds no date, because the two rules above cannot be
checked on it. A log whose header is already wrong gets that one finding only.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from checks.frontmatter import _parse_frontmatter, without_fences


# type -> (section heading, third column)
LOGS = {
    "decision-history": ("Decision Log", "Decision"),
    "judgment-log": ("Judgment Log", "Judgment"),
}


# the ID cell of a log row: ARD-AB, or struck: ~~ARD-AB~~
_ID_CELL = re.compile(r"(~~)?([A-Z]+-[A-Z]+)(?:~~)?")
_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
_RULE = re.compile(r"\|[\s:|-]+")  # the |---|---| line under a header


def _some(ids: list[str]) -> str:
    return ", ".join(ids[:5]) + (f" and {len(ids) - 5} more" if len(ids) > 5 else "")


@dataclass(frozen=True)
class Finding:
    check: str
    path: str
    message: str


def check_decision_log(path: Path, text: str | None = None) -> list[Finding]:
    raw = without_fences(text if text is not None else path.read_text(encoding="utf-8"))
    rel = str(path)
    fm = _parse_frontmatter(raw)
    # judgment-log is the research counterpart: same shape, third column Judgment.
    names = LOGS.get(fm.get("type", "")) if fm else None
    if not names:
        return []
    section, column = names
    findings: list[Finding] = []
    if f"## {section}" not in raw:
        findings.append(Finding("decision_log", rel, f"missing ## {section} section"))
        return findings
    body = re.search(rf"^## {section}[^\n]*\n(.*?)(?=^## |\Z)", raw, re.S | re.M)
    lines = [line for line in (body.group(1) if body else raw).splitlines() if line.startswith("|")]
    header = next((line for line in lines if re.search(r"\|\s*ID\s*\|", line)), "")
    if not header or not re.search(r"\|\s*Date\s*\|", header) or not re.search(rf"\|\s*{column}\s*\|", header):
        findings.append(
            Finding("decision_log", rel, f"{section} table must have ID | Date | {column}")
        )
        return findings
    cells = [c.strip().lower() for c in header.strip().strip("|").split("|")]
    if any(c in {"status", "supersedes"} for c in cells):
        findings.append(Finding("decision_log", rel, "Status and Supersedes columns are forbidden"))
    if len(cells) > 4 or (len(cells) == 4 and cells[3] != "ready"):
        findings.append(Finding("decision_log", rel, "optional 4th column must be Ready"))

    rows: list[tuple[bool, str, str | None]] = []  # struck, ID, date
    unreadable: list[str] = []
    alone: list[str] = []  # struck, and no other decision is named
    for line in lines[lines.index(header) + 1 :]:
        if _RULE.fullmatch(line.strip()) or line == header:
            continue
        row = [c.strip() for c in line.strip().strip("|").split("|")]
        plain = _ID_CELL.fullmatch(row[0])
        if not plain:
            unreadable.append(repr(row[0]))
            continue
        date = _DATE.search(row[1]) if len(row) > 1 else None
        rest = re.sub(r"~~.*?~~", "", line)  # a decision of another feature can have the same letters: its link leaves this file
        if plain.group(1) and not set(re.findall(r"\b[A-Z]+-[A-Z]+\b", rest)) - {plain.group(2)} and not re.search(r"\]\([^)#\s]+\.md", rest):
            alone.append(plain.group(2))
        rows.append((bool(plain.group(1)), plain.group(2), date.group(0) if date else None))
    if unreadable:
        findings.append(Finding("decision_log", rel, f"{section} row ID must be a plain ID such as ARD-AB, no link or bold: {_some(unreadable)}"))
    if alone:
        findings.append(Finding("decision_log", rel, f"{section} strikes a row that names no newer decision; link the one that replaces it, "
                                                     f"or take the strike off when it still holds: {_some(alone)}"))
    ids = [row_id for _, row_id, _ in rows]
    twice = sorted({i for i in ids if ids.count(i) > 1})
    if twice:
        findings.append(Finding("decision_log", rel, f"{section} uses an ID for more than one row: {_some(twice)}"))
    undated = [row_id for _, row_id, date in rows if not date]
    if undated:
        findings.append(Finding("decision_log", rel, f"{section} row needs a date (YYYY-MM-DD) in the Date cell: {_some(undated)}"))
    dated = [(row_id, date) for _, row_id, date in rows if date]
    for (above, newer), (below, older) in zip(dated, dated[1:]):
        if newer < older:
            findings.append(Finding("decision_log", rel, f"{section} runs newest first: {below} ({older}) is below {above} ({newer})"))
            break
    entries = set(re.findall(r"^#{2,4}[ \t]+(?:~~)?([A-Z]+-[A-Z]+)(?![-A-Za-z0-9])", raw, re.M))
    missing = [row_id for struck, row_id, _ in rows if not struck and row_id not in entries]
    if missing:
        findings.append(Finding("decision_log", rel, f"no Evidence Appendix entry (### <ID>) for: {_some(missing)}"))
    return findings
