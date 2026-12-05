"""Decision Log shape (SPEC-STANDARD / DSGN-E).

Header columns, rows newest first, and an Evidence Appendix entry (`### <ID>`)
for every row that is not struck. A log whose header is already wrong gets
that one finding only.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from checks.frontmatter import _parse_frontmatter


# type -> (section heading, third column)
LOGS = {
    "decision-history": ("Decision Log", "Decision"),
    "judgment-log": ("Judgment Log", "Judgment"),
}


# a log row: | ARD-AB | 2026-11-05 | ... |   or struck: | ~~ARD-AB~~ | ...
_ROW = re.compile(r"^\|[ \t]*(~~)?([A-Z]+-[A-Z]+)(?:~~)?[ \t]*\|([^|\n]*)\|", re.M)
_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")


@dataclass(frozen=True)
class Finding:
    check: str
    path: str
    message: str


def check_decision_log(path: Path, text: str | None = None) -> list[Finding]:
    raw = text if text is not None else path.read_text(encoding="utf-8")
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
    header = ""
    for line in raw.splitlines():
        if re.search(r"\|\s*ID\s*\|", line):
            header = line
            break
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

    body = re.search(rf"^## {section}[ \t]*\n(.*?)(?=^## |\Z)", raw, re.S | re.M)
    rows = _ROW.findall(body.group(1)) if body else []
    dated = [(row_id, found.group(0)) for _, row_id, cell in rows if (found := _DATE.search(cell))]
    for (above, newer), (below, older) in zip(dated, dated[1:]):
        if newer < older:
            findings.append(Finding("decision_log", rel, f"{section} runs newest first: {below} ({older}) is below {above} ({newer})"))
            break
    entries = set(re.findall(r"^#{2,4}[ \t]+(?:~~)?([A-Z]+-[A-Z]+)\b", raw, re.M))
    missing = [row_id for struck, row_id, _ in rows if not struck and row_id not in entries]
    if missing:
        more = f" and {len(missing) - 5} more" if len(missing) > 5 else ""
        findings.append(Finding("decision_log", rel, f"no Evidence Appendix entry (### <ID>) for: {', '.join(missing[:5])}{more}"))
    return findings
