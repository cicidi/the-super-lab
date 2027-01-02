"""Tracker counts match the rows (ARD-BB): the total, and each count per status declared in the
sentence of `all N questions` or in the sentences right after it that begin with one (`1 open,
1 closed.`, `2 个已决。`). A status is what the tracker plainly
says (`resolved_refs`); when a row says neither, the counts per status are not checked."""

from __future__ import annotations

import re
from pathlib import Path

from checks.frontmatter import Finding, _parse_frontmatter
from checks.open_questions import table_rows
from checks.resolved_refs import _tracker_status

_ALL = re.compile(r"all\s+(\d+)\s+questions", re.I)
_ROW = re.compile(r"^###\s+QUES-[A-Z]+\b", re.M)
_OPEN = r"open|unresolved|undecided|未决|未定|待定"
_STATUS = re.compile(
    rf"(?<![\w-])(\d+)\s*个?\s*(?:questions?\s+)?(?:(?:are|is|still)\s+)*(?:({_OPEN})|closed|resolved|settled|decided|answered|已决|已定|已解决|已回答|已关闭)"
    # A count of questions ends the paragraph or a clause, or goes on to the next count; anything else
    # (`3 open issues`, `3 open **issues**`, `3 个未决工单`) counts something else and is not read.
    r"(?=\s*(?:questions?(?![a-z])|问题)?\s*(?:\Z|[,.;:)|，。；：）、]|(?:and|or|和|或)\s*\d))",
    re.I,
)
# A sentence ends at `.` `?` `!` before white space, or at 。；;？！: not at the dot of `a.md` or `1.2`.
_END = re.compile(r"(?<=[.?!])\s+|(?<=[。；;？！])")


def check_counts(path: Path, text: str | None = None) -> list[Finding]:
    raw = text if text is not None else path.read_text(encoding="utf-8")
    fm = _parse_frontmatter(raw)
    if fm and fm.get("role") == "open-questions":
        ids = [m[0].split()[-1] for m in _ROW.finditer(raw)]
    else:
        table = table_rows(raw)  # the form real docs use: one table row per question
        if not table:
            return []
        ids = [cells[0].strip("~") for cells in table[1:]]
    rows = len(ids)
    findings: list[Finding] = []
    for n in _ALL.findall(raw):
        if int(n) != rows:
            findings.append(
                Finding("counts", str(path), f"all {n} questions but {rows} QUES rows", level="nice")
            )
    statuses = [_tracker_status(raw, i) for i in ids]
    if None in statuses:
        return findings
    for para in re.split(r"\n\s*\n", raw):
        for total in _ALL.finditer(para):
            declared: dict[str, int] = {}
            for i, sentence in enumerate(_END.split(para[total.start():])):
                if i and not _STATUS.match(sentence.lstrip()):
                    break  # the first sentence that does not begin with a count ends the declaration
                for n, open_word in _STATUS.findall(sentence):
                    status = "open" if open_word else "closed"
                    declared[status] = declared.get(status, 0) + int(n)
            for status, n in declared.items():
                actual = statuses.count(status)
                if n != actual:
                    findings.append(Finding(
                        "counts", str(path), f"{n} {status} questions but {actual} {status} QUES row{'s' if actual != 1 else ''}", level="nice"))
    return findings
