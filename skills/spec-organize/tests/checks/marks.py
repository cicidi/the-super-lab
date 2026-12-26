"""The status of an `IMPL-*` task and the result of a `TST-*` case have the forms of
DSGN-E (ARD-CY). Only a mark that is there is checked: an old task or case without one
is left alone."""

from __future__ import annotations

import re
from pathlib import Path

from checks.frontmatter import Finding, _parse_frontmatter

_DATE = r"\d{4}-\d\d-\d\d"
_STATUS = re.compile(r"(?m)^[\s*-]*(?:状态|Status)[*\s]*[：:][*\s]*(.*)$")
_RESULT = re.compile(r"(?m)^[\s*-]*(?:结果|Result)[*\s]*[：:][*\s]*(.*)$")
_STATUS_FORM = re.compile(
    rf"(?:未开始|进行中|todo|in progress)(?:$|[\s：:。,，(（])"
    rf"|(?:已完成|done) {_DATE}\s*[（(].+[)）]|(?:不做|dropped) {_DATE}\s*[（(].+[)）]")
_RESULT_FORM = re.compile(
    rf"(?:未跑|not run)(?:$|[\s：:。,，(（])|(?:通过|pass) {_DATE}"
    rf"|(?:失败|fail) {_DATE}\s*[：:]\s*\S|(?:不适用|n/a)\s*[：:]\s*\S")
_FENCE = re.compile(r"(?ms)^(```|~~~).*?^\1[^\n]*$")
_STATUS_HINT = "未开始/todo, 进行中/in progress, 已完成/done <date> (<commit or PR>), 不做/dropped <date> (<ARD>)"
_RESULT_HINT = "未跑/not run, 通过/pass <date>, 失败/fail <date>: <reason>, 不适用/n/a: <reason>"


def _sections(text: str, prefix: str):
    parts = re.split(rf"(?m)^#{{2,4}} \**({prefix}-[A-Z]+(?:-[A-Z]+)?)\b", text)
    for ident, body in zip(parts[1::2], parts[2::2]):
        yield ident, re.split(r"(?m)^#{1,4} ", body, maxsplit=1)[0]


def _result_cells(text: str):
    """(the case, its result) of every row under a header with a result column."""
    at, before = None, ""
    for line in text.splitlines():
        if not line.startswith("|"):
            at = None
        elif re.fullmatch(r"[|\s:-]+", line):
            names = [c.strip(" *").lower() for c in before.strip("|").split("|")]
            at = next((i for i, name in enumerate(names) if name in ("结果", "result")), None)
        elif at is not None:
            cells = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]
            found = re.match(r"\W*(TST-[A-Z]+(?:-[A-Z]+)?)\b", cells[0])
            if found and not cells[0].startswith("~~"):
                yield found[1], cells[at] if at < len(cells) else ""
        before = line


def without_marks(text: str, well_formed: bool = False) -> str:
    """The text with the status of each task and the result of each case taken out, to see what else changed.

    With `well_formed`, a mark of another form than DSGN-E stays in, so it counts as a change.
    Text in a code block is no mark and stays too.
    """
    kind = (_parse_frontmatter(text) or {}).get("type")
    if kind not in ("impl-plan", "test-plan"):
        return text
    line_mark, form = (_STATUS, _STATUS_FORM) if kind == "impl-plan" else (_RESULT, _RESULT_FORM)
    prefix = "IMPL" if kind == "impl-plan" else "TST"

    def is_mark(said: str) -> bool:
        return not well_formed or bool(form.match(said.strip()))

    kept, fence, waiting, at, before = [], "", False, None, ""
    for line in text.splitlines():
        if re.match(r"```|~~~", line) and (not fence or line.startswith(fence)):
            fence = "" if fence else line[:3]
        elif fence:
            pass
        elif re.match(r"#{1,4} ", line):
            waiting = bool(re.match(rf"#{{2,4}} \**{prefix}-[A-Z]", line))  # its first mark is still to come
        elif waiting and (found := line_mark.match(line)):
            waiting = False
            if is_mark(found[1]):
                continue
        elif not line.startswith("|"):
            at = None
        elif re.fullmatch(r"[|\s:-]+", line):
            names = [c.strip(" *").lower() for c in before.strip("|").split("|")]
            at = next((i for i, name in enumerate(names) if name in ("结果", "result")), None)
        elif at is not None and kind == "test-plan":
            cells = re.split(r"(?<!\\)\|", line.strip().strip("|"))
            if at < len(cells) and re.match(r"\W*TST-[A-Z]", cells[0]) and (not cells[at].strip() or is_mark(cells[at])):
                cells[at] = ""
                line = "|".join(cells)
        before = line
        kept.append(line.rstrip())
    return re.sub(r"\n{3,}", "\n\n", "\n".join(kept)).strip()


def check_marks(path: Path, text: str | None = None) -> list[Finding]:
    raw = text if text is not None else path.read_text(encoding="utf-8")
    kind = (_parse_frontmatter(raw) or {}).get("type")
    raw = _FENCE.sub("", raw)
    if kind == "impl-plan":
        marks = [(i, m[1]) for i, body in _sections(raw, "IMPL") if (m := _STATUS.search(body))]
        form, what, hint = _STATUS_FORM, "status", _STATUS_HINT
    elif kind == "test-plan":
        marks = [(i, m[1]) for i, body in _sections(raw, "TST") if (m := _RESULT.search(body))]
        marks += [(i, cell) for i, cell in _result_cells(raw) if cell]
        form, what, hint = _RESULT_FORM, "result", _RESULT_HINT
    else:
        return []
    return [Finding("marks", str(path), f"{ident} {what} `{said.strip()}` is none of: {hint}")
            for ident, said in marks if not form.match(said.strip())]
