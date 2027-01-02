"""Where a document says a QUES is open or settled, the tracker says the same (ARD-BC).

Only a status written right at the citation counts: `QUES-A 已定`, `还没定（QUES-A）`,
`还没有定，见 design 的 QUES-A`. The tracker is the file a Markdown link names, the entry design
of a feature named before the id (`other 的 QUES-A`, `other/QUES-A`), or that of the document's
own feature. When either side does not say plainly, nothing is reported.
"""

from __future__ import annotations

import re
from pathlib import Path

from checks.frontmatter import Finding, without_fences
from checks.open_questions import table_rows

# 未决问题 and "open questions" name the list, and 未定义 is "undefined": none of them is a status.
_OPEN_WORD = r"(?:未决|未定|没有?定|待定|\b(?:unresolved|undecided|open)\b)(?!问题|清单|义|-| questions?)"
_CLOSED_WORD = r"(?:已决|已定|已解决|已回答|已关闭|\b(?:closed|resolved|settled|decided|answered)\b)(?!义)"
_OPEN = re.compile(_OPEN_WORD, re.I)
_CLOSED = re.compile(_CLOSED_WORD, re.I)

# An answer is settled when it starts by saying so; `留着：` gives the reason a question stays open.
_LEAD = r"\W*(?:\d{4}-\d\d-\d\d\s*)?"
_OPEN_ANSWER = re.compile(rf"{_LEAD}还?{_OPEN_WORD}|(?s:.*)留着[：:]", re.I)
_CLOSED_ANSWER = re.compile(_LEAD + _CLOSED_WORD, re.I)

_ONE = r"(?:\[[^\]\n]*?QUES-[A-Z]+[^\]\n]*\]\([^)\s]*\)|QUES-[A-Z]+(?![A-Z-]))"
_CITED = re.compile(rf"{_ONE}(?:\s*(?:[、,/和与到]|and|or)\s*{_ONE})*")
_ID = re.compile(r"QUES-[A-Z]+")
_LINK = re.compile(r"\[([^\]]*)\]\(([^)#]*)[^)]*\)")
# Words that may stand between a question, or a status field, and its status word.
_MODIFIERS = r"is|are|still|now|already|currently|仍|还|现在|目前|是"
_AFTER = re.compile(
    rf"[ \t）)（(：:]*(?:\d{{4}}-\d\d-\d\d\s*)?(?:(?:was|{_MODIFIERS})\s*)*(?:({_OPEN_WORD})|{_CLOSED_WORD})", re.I)
_OWNER = r"(?:[\w\0 -]{1,60}(?:的\s*|/))?"  # `other 的 `, `skill-factory design 的 `, `other/`
_BEFORE = re.compile(
    rf"(?:({_OPEN_WORD})[^。；|\n]{{0,12}}?|{_CLOSED_WORD})(?:[（(]|[，,]\s*(?:见|see)\s*)(?:见|see)?\s*{_OWNER}$", re.I)
# `等 QUES-A 已定以后`, `if QUES-A is open`: a condition says nothing about today.
_IF = r"(?:等到?|如果|若是?|假如|一旦|不管|即使|\b(?:after|before|once|if|when|until|unless|whether)\b)"
_CONDITION = re.compile(rf"(?:{_IF}[^。；;，,|\n]*|在\s*{_OWNER})$", re.I)
_THEN = re.compile(r"[ \t]*(?:之?前|之?后|以[前后]|才|时|的时候|的话|就|吗|[?？])")
_ENDS = re.compile(r"\s*(?:[）)。；;，,、|]|$)", re.M)  # `已定（QUES-A 除外）` says nothing about QUES-A
_NAMED = re.compile(r"([A-Za-z\0][A-Za-z0-9_\0 -]*?)\s*(?:的\s*|/)$")
# An entry's Status field, else its answer field, is closed when it begins with a closed word (after
# marks, dates and `_MODIFIERS`; SPEC-STANDARD: an answer starts with `decided`); any other value is open.
_ITEM = r"(?:(?:[-*+]|\d+[.)])[ \t]+)?"  # a field may stand in a list item, as check_open_questions allows
_FIELD = r"^[ \t]*" + _ITEM + r"(?:\*\*)?(?:{})[ \t]*(?:\*\*)?[ \t]*[:：.。](?P<value>(?s:.*))"  # the value may start on the next line
_STATUS_FIELD = re.compile(_FIELD.format("status|状态"), re.I | re.M)
_ANSWER_FIELD = re.compile(_FIELD.format("answer(?: so far)?|目前的答案|答案|回答"), re.I | re.M)
# The question's own text, up to an empty line or the next list item, and a heading that ends in ? or ？.
_QUESTION = re.compile(
    r"^[ \t]*" + _ITEM + r"(?:\*\*)?(?:question|问题)[ \t]*(?:\*\*)?[ \t]*[:：.。].*?(?=\n[ \t]*(?:\n|(?:[-*+]|\d+[.)])[ \t])|\Z)"
    r"|\A[^\n]*[?？][ \t]*$", re.I | re.M | re.S)
_CLOSED_VALUE = re.compile(rf"(?:\W|\d{{4}}-\d\d-\d\d|(?:{_MODIFIERS})(?![a-z]))*{_CLOSED_WORD}", re.I)
_TYPES = {"prd", "design", "impl-plan", "test-plan", "decision-history", "how-to", "synthesis"}


def _tracker_status(raw: str, ident: str) -> str | None:
    for cells in table_rows(raw) or []:
        if cells[0].strip("~") == ident:
            answer = cells[2] if len(cells) > 2 else ""
            if cells[0].startswith("~~") or _CLOSED_ANSWER.match(answer):
                return "closed"
            return "open" if _OPEN_ANSWER.match(answer) else None
    # An entry ends at the next heading of level 1 to 3; a heading in a code fence is an example.
    entry = re.search(rf"(?ms)^###\s+{ident}\b.*?(?=^#{{1,3}}\s|\Z)", without_fences(raw))
    if not entry:
        return None
    field = _STATUS_FIELD.search(entry[0]) or _ANSWER_FIELD.search(entry[0])
    if field:
        return "closed" if _CLOSED_VALUE.match(field["value"].replace("_", " ")) else "open"  # `_resolved_`
    said = _QUESTION.sub("", entry[0])  # the question's own text says nothing about its status
    return "open" if _OPEN.search(said) else "closed" if _CLOSED.search(said) else None


def _entry_of(feature: Path) -> Path | None:
    found = [p for t in ("design", "synthesis") if (p := feature / t / f"{feature.name}-{t}.md").is_file()]
    return found[0] if found else None


def _tracker(path: Path, before: str) -> Path | None:
    """The entry design that holds the question cited after `before`; None when it is not known."""
    named = _NAMED.search(before)
    words = [w for w in named[1].split() if w not in _TYPES] if named else []
    if not words:
        return _entry_of(path.parent.parent)
    root = next((p for p in path.parents if p.name == "features" and p.parent.name == "docs"), None)
    homes = [p for g in (words[-1], f"*/features/{words[-1]}") for p in root.glob(g)] if root and "\0" not in words[-1] else []
    return _entry_of(homes[0]) if len(homes) == 1 else None


def check_resolved_refs(path: Path, text: str | None = None) -> list[Finding]:
    raw = text if text is not None else path.read_text(encoding="utf-8")
    raw = without_fences(raw).split("\n## Change Log")[0]  # a log row tells what was so on its day
    raw = re.sub(r"`[^`\n]*`|~~[^~\n]*~~", "\0", raw)
    findings: list[Finding] = []
    end = 0
    for m in _CITED.finditer(raw):
        before, end = raw[max(end, m.start() - 120) : m.start()], m.end()
        after = _AFTER.match(raw, end)
        said = after or (_ENDS.match(raw, end) and _BEFORE.search(before))
        if not said or _CONDITION.search(before if after else before[: said.start()]) or (after and _THEN.match(raw, after.end())):
            continue
        here = "open" if said[1] else "closed"
        links = {i: href for label, href in _LINK.findall(m[0]) for i in _ID.findall(label)}
        for ident in _ID.findall(m[0]):
            dest = (path.parent / links[ident]) if links.get(ident) else path if ident in links else _tracker(path, before)
            if not dest or not dest.is_file():
                continue
            there = _tracker_status(dest.read_text(encoding="utf-8", errors="replace"), ident)
            if there and there != here:
                findings.append(Finding("resolved_refs", str(path), f"{ident} is {here} here and {there} in the tracker"))
    return findings


# An answer that says it is not there yet, or which task will find it, needs no mark.
_NO_ANSWER = re.compile(r"\W*(?:(?:none|nothing|no answer|not (?:yet|decided)|tbd|无|没有|待)|$)|.*(?:UNKNOWN|未提供|没有答案|还没有|由 IMPL-)", re.I | re.S)


def check_answer_marks(path: Path, text: str | None = None) -> list[Finding]:
    """An answer starts with `decided` once it is settled, or says that the question is open (ARD-EH). A reminder:
    a script cannot tell which of the two a plain answer is."""
    raw = text if text is not None else path.read_text(encoding="utf-8")
    return [
        Finding("answer_mark", str(path), f"{cells[0]}: start the answer with `decided` when it is settled, else say that it is open", "nice")
        for cells in (table_rows(raw) or [])[1:]
        if len(cells) > 2 and not cells[0].startswith("~~") and not any(p.match(cells[2]) for p in (_CLOSED_ANSWER, _OPEN_ANSWER, _NO_ANSWER))
    ]
