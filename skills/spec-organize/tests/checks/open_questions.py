"""Open-question tracker shape (ARD-AO, ARD-AG).

Two forms are checked. Real docs keep the tracker as a five-column table under
`## Open Questions`: ID, question, answer so far, owner, blocking. The older
form, a file with `role: open-questions` and one `### QUES-<letter>` heading
per entry, is still accepted.
"""

from __future__ import annotations

import re
from pathlib import Path

from checks.frontmatter import Finding, _parse_frontmatter, without_fences

_ENTRY = re.compile(r"^###\s+QUES-[A-Z]+\b", re.M)
_Q = re.compile(r"\*\*Question\.\*\*", re.I)
_A = re.compile(r"\*\*Answer(?: so far)?\.\*\*", re.I)
_O = re.compile(r"\*\*(?:Owner|Who answered)(?: \([^)]*\))?\.\*\*", re.I)
_SECTION = re.compile(r"^## Open Questions[ \t]*\n(.*?)(?=^## |\Z)", re.S | re.M)
_ID = re.compile(r"(?:~~)?QUES-[A-Z]+(?:~~)?")
# What `ww lead` reads: yes, with a reason or not ("是：定稿前要先决定"), or a bare no.
_BLOCKING = re.compile(r"(?:yes\b|是).*|no|否", re.I | re.S)
COLUMNS = 5


def table_rows(raw: str) -> list[list[str]] | None:
    """Cells of each line of the `## Open Questions` table, header first; None when there is no table."""
    section = _SECTION.search(without_fences(raw))
    if not section:
        return None
    lines = [line for line in section.group(1).splitlines() if line.startswith("|")]
    rows = [[c.strip() for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))] for line in lines]
    rows = [r for r in rows if not all(re.fullmatch(r":?-+:?", c) for c in r)]  # drop the |---| line
    rows = rows[:1] + [r for r in rows[1:] if r != rows[0]]  # a second table repeats the header
    return rows or None


def _check_table(rel: str, rows: list[list[str]]) -> list[Finding]:
    findings: list[Finding] = []
    if len(rows[0]) != COLUMNS:
        findings.append(Finding("open_questions", rel, f"tracker table needs {COLUMNS} columns: ID, question, answer so far, owner, blocking"))
        return findings
    header = [c.strip("* ").lower() for c in rows[0]]
    if header[0] != "id" or header[1] not in ("question", "问题") or header[-1] != "blocking":
        findings.append(Finding("open_questions", rel, f"the header is `ID | Question | Answer so far | Owner | Blocking`; `ID` and `Blocking` in English (ARD-EA): {' | '.join(rows[0])}"))
    for cells in rows[1:]:
        if not _ID.fullmatch(cells[0]):
            findings.append(Finding("open_questions", rel, f"tracker row ID must be QUES-<letter>: {cells[0]!r}"))
        elif len(cells) != COLUMNS:
            findings.append(Finding("open_questions", rel, f"{cells[0]}: row has {len(cells)} cells, needs {COLUMNS}"))
        elif not all(cells):
            findings.append(Finding("open_questions", rel, f"{cells[0]}: a cell is empty; write the question, answer so far, owner and blocking"))
        elif not _BLOCKING.fullmatch(cells[-1]):
            findings.append(Finding("open_questions", rel, f"{cells[0]}: blocking is yes, with a reason or not, or a bare no: {cells[-1]!r}"))
    return findings


def misplaced_tracker(path: Path, raw: str) -> list[Finding]:
    """ARD-DJ: the tracker table is in the entry design `<f>/design/<f>-design.md` (a research
    feature: its entry synthesis), where spec-ticket's blocking gate reads it. Decided by where
    the file is, so a part, a supporting file or another document type cannot hold it."""
    type_dir, feature = path.parent.name, path.parent.parent.name
    if "features" not in path.parts or not table_rows(raw):
        return []
    if type_dir in ("design", "synthesis") and path.stem == f"{feature}-{type_dir}":
        return []
    return [Finding("open_questions", str(path), f"the tracker table belongs in the entry design {feature}-design.md, not in a part or another file")]


def check_open_questions(path: Path, text: str | None = None) -> list[Finding]:
    raw = text if text is not None else path.read_text(encoding="utf-8")
    fm = _parse_frontmatter(raw)
    rel = str(path)
    if not fm or fm.get("role") != "open-questions":
        rows = table_rows(raw)
        if rows:
            return misplaced_tracker(path, raw) or _check_table(rel, rows)
        if path.parent.name == "design" and path.stem == f"{path.parent.parent.name}-design" and _SECTION.search(without_fences(raw)):
            return [Finding("open_questions", rel, "no table under ## Open Questions: `ww lead` cannot read it; keep the header `ID | Question | Answer so far | Owner | Blocking` even with no row (ARD-DY)", "nice")]
        return []
    findings: list[Finding] = []
    if "## Open Questions" not in raw:
        findings.append(Finding("open_questions", rel, "tracker requires ## Open Questions"))
    if not _ENTRY.search(raw):
        findings.append(Finding("open_questions", rel, "tracker entry must be ### QUES-<letter>"))
    if not _Q.search(raw) or not _A.search(raw) or not _O.search(raw):
        findings.append(
            Finding("open_questions", rel, "tracker entry needs Question, Answer, and Owner")
        )
    return findings


def blocking_questions(feature: Path) -> list[tuple[Path, str, str]]:
    """(design, id, question) of each row marked blocking, in the feature and every sub-feature below it.

    Only the Blocking cell counts, not the answer (spec-ticket DSGN-B). The table of a parent or a sibling is not read.
    """
    below = [p for p in feature.rglob("features/*") if p.is_dir() and "raw" not in p.relative_to(feature).parts]
    out: list[tuple[Path, str, str]] = []
    for home in [feature, *sorted(below)]:
        for entry in (home / f"{t}/{home.name}-{t}.md" for t in ("design", "synthesis")):
            rows = (table_rows(entry.read_text(encoding="utf-8")) if entry.is_file() else None) or [[]]
            # Counted from the end, where the column stands: a row with a cell too few or too many is read too.
            at = next((i - len(rows[0]) for i, name in enumerate(rows[0]) if name.strip("* ").lower() in ("blocking", "阻塞")), -1)
            for cells in rows[1:]:
                if "QUES-" in cells[0] and 1 < len(cells) >= -at and re.match(r"(?:yes\b|是)", cells[at].strip("*` "), re.I):
                    out.append((entry, cells[0].strip("~*` "), cells[1]))
    return out
