"""Tracker counts match the rows (ARD-BB).

The total: every `all N questions` is compared with the number of QUES rows.

The count per status is read from one fixed form only, a sentence that starts a line, a list item
or a sentence:

    All N questions: 1 open, 1 closed.        All N questions (1 open, 1 closed)
    All N questions are open.                 All 2 questions：1 个未决；1 个已决。

After the phrase, a colon or an opening bracket, then counts `<n> [question(s)] [is/are] <status>
[question(s)]` divided by commas, semicolons, `and` or 和, and nothing else up to the end of the
sentence, the closing bracket or the end of the block (a list may wrap); a `?` there, or right
after it, makes it a question that declares nothing. Counts of one status are added. Code fences
are left out. Any other sentence, and every later one, gives no count. A status is what the
tracker plainly says (`resolved_refs`); a row that says neither may be either, so only a count
that no reading of it makes true is reported.
"""

from __future__ import annotations

import re
from pathlib import Path

from checks.frontmatter import Finding, _parse_frontmatter, without_fences
from checks.open_questions import table_rows
from checks.resolved_refs import _tracker_status

_ALL = re.compile(r"all\s+(\d+)\s+questions", re.I)
_ROW = re.compile(r"^###\s+QUES-[A-Z]+\b", re.M)
_OPEN = r"open|unresolved|undecided|未决|未定|待定"
_STATUS = rf"{_OPEN}|closed|resolved|settled|decided|answered|已决|已定|已解决|已回答|已关闭"
_COUNT = re.compile(rf"(\d+)\s*(?:个\s*)?(?:questions?\s+|问题\s*)?(?:(?:is|are)\s+)?({_STATUS})(?:\s*questions?\b|\s*问题)?", re.I)
_SEP = r"(?:\s*[,;，；、]\s*(?:and\s+|和\s*)?|\s+and\s+|\s*和\s*)"
_FORM = re.compile(
    r"(?:^[ \t]*(?:[-*+]|\d+[.)])?[ \t]*|(?<=[.!?])[ \t]+|(?<=[。！？])[ \t]*)all\s+(?P<total>\d+)\s+questions"
    rf"(?:\s+are\s+(?P<are>{_STATUS})|\s*[:：(（]\s*(?P<list>{_COUNT.pattern}(?:{_SEP}{_COUNT.pattern})*))"
    # The end: a sentence mark (not `?`: a question declares nothing), the closing bracket, or the end
    # of the block: the text ends, a blank line, or a line that starts a list item, heading or table.
    r"[ \t]*(?:[.!。！)）]|(?=\s*\Z)|(?=\n[ \t]*(?:\n|[-*+][ \t]|\d+[.)][ \t]|#|\|)))"
    r"(?![ \t\"'”’*_.!。！)）]*[?？])",  # `(2 closed)?`, `closed.?`: a question mark after the end asks
    re.I | re.M,
)


def check_counts(path: Path, text: str | None = None) -> list[Finding]:
    raw = text if text is not None else path.read_text(encoding="utf-8")
    fm = _parse_frontmatter(raw)
    body = without_fences(raw, blank=True)  # blank: a fence still ends the block before it
    if fm and fm.get("role") == "open-questions":
        ids = [m[0].split()[-1] for m in _ROW.finditer(body)]
    else:
        table = table_rows(raw)  # the form real docs use: one table row per question
        if not table:
            return []
        ids = [cells[0].strip("~") for cells in table[1:]]
    rows = len(ids)
    findings: list[Finding] = []
    for n in _ALL.findall(body):
        if int(n) != rows:
            findings.append(
                Finding("counts", str(path), f"all {n} questions but {rows} QUES rows", level="nice")
            )
    statuses = [_tracker_status(raw, i) for i in ids]
    unknown = statuses.count(None)
    without = f" and {unknown} without a status" if unknown else ""
    for form in _FORM.finditer(body):
        counts = [(int(form["total"]), form["are"])] if form["are"] else [(int(m[1]), m[2]) for m in _COUNT.finditer(form["list"])]
        said: dict[str, int] = {}
        for n, word in counts:
            status = "open" if re.fullmatch(_OPEN, word, re.I) else "closed"
            said[status] = said.get(status, 0) + n
        for status, n in said.items():  # a row without a status may be either: report only an impossible count
            known = statuses.count(status)
            if not known <= n <= known + unknown:
                findings.append(Finding(
                    "counts", str(path), f"{n} {status} questions but {known} {status} QUES row{'s' if known != 1 else ''}{without}", level="nice"))
    return findings
