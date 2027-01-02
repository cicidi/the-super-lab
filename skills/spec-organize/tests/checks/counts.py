"""Tracker counts match the rows (ARD-BB): the total, and each count per status declared right at
`all N questions`: a chain of counts that follows the phrase in its sentence, or begins one of the
sentences right after it, with only white space, punctuation or linking words between two counts
(`all 2 questions: 1 open, 1 closed.`, `2 个已决。`). A status is what the tracker plainly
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
    rf"(?<![\w-])(\d+)\s*个?\s*(?:questions?\s+)?(?:(?:are|is|still)\s+)*({_OPEN}|closed|resolved|settled|decided|answered|已决|已定|已解决|已回答|已关闭)"
    # A count of questions ends the paragraph or a clause, or goes on to the next count; anything else
    # (`3 open issues`, `3 open **issues**`, `3 个未决工单`) counts something else and is not read.
    r"(?=\s*(?:questions?(?![a-z])|问题)?\s*(?:\Z|[,.;:)|，。；：）、]|(?:and|or|和|或)\s*\d))",
    re.I,
)
# A sentence ends at `.` `?` `!` before white space, or at 。；;？！: not at the dot of `a.md` or `1.2`.
_END = re.compile(r"(?<=[.?!])\s+|(?<=[。；;？！])")
_SPACE = re.compile(r"\s*")
_GAP = re.compile(r"(?:[\s,;:，、：；()（）]|\b(?:are|is|still|of which|of them|namely|with|and|or)\b|其中|现有|有|和|或)*", re.I)


def _chain(sentence: str, pos: int, skip: re.Pattern[str]) -> list[tuple[str, str]]:
    """The counts from `pos` on, each after the one before with only `_GAP` between."""
    found = []
    while m := _STATUS.match(sentence, skip.match(sentence, pos).end()):
        found.append(m.groups())
        pos, skip = m.end(), _GAP
    return found


def _wrong(sentences: list[dict[str, int]], actual: int) -> int | None:
    """The number to report, or None. A word said again repeats its number; the words of one
    sentence are parts, so they may not say more than the rows; the words of different sentences
    may be parts or the whole, so together they must say at least as many as the rows."""
    first: dict[str, int] = {}
    for words in sentences:
        for word, n in words.items():
            if first.setdefault(word, n) != n:
                return next(x for x in (first[word], n) if x != actual)
    for words in sentences:
        if sum(words.values()) > actual:
            return sum(words.values())
    return sum(first.values()) if sum(first.values()) < actual else None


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
            declared: dict[str, list[dict[str, int]]] = {}
            first, *rest = _END.split(para[total.start():])
            # `all 2 questions are open` counts with the total's own number; else counts follow the phrase.
            chains = [_chain(first, total.start(1) - total.start(), _SPACE) or _chain(first, total.end() - total.start(), _GAP)]
            for sentence in rest:
                if not (counts := _chain(sentence, 0, _SPACE)):
                    break  # the first sentence that does not begin with a count ends the declaration
                chains.append(counts)
            for chain in chains:  # per status, one {word: number} per sentence
                said: dict[str, dict[str, int]] = {}
                for n, word in chain:
                    words = said.setdefault("open" if re.fullmatch(_OPEN, word, re.I) else "closed", {})
                    words[word.lower()] = words.get(word.lower(), 0) + int(n)
                for status, words in said.items():
                    declared.setdefault(status, []).append(words)
            for status, sentences in declared.items():
                actual = statuses.count(status)
                if (n := _wrong(sentences, actual)) is not None:
                    findings.append(Finding(
                        "counts", str(path), f"{n} {status} questions but {actual} {status} QUES row{'s' if actual != 1 else ''}", level="nice"))
    return findings
