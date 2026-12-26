"""Every local link opens: the file exists, and the anchor stands in it (ARD-AP).

A link into `raw/` is not a dead link (ARD-BW). Links in code are examples.
"""

from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import unquote

from checks.frontmatter import Finding, without_fences

_CODE = re.compile(r"(?<!`)(`+)(?!`)(?:(?!\n[ \t]*\n).)+?(?<!`)\1(?!`)", re.S)
_COMMENT = re.compile(r"<!--.*?-->", re.S)
_LIST = re.compile(r"\s*(?:[-*+]|\d+[.)])\s")
_LINK = re.compile(r"""(?<!\\)\[(?:[^\[\]]|\[[^\[\]]*\])*\]\((?:<([^>\n]*)>|((?:[^()\s]|\([^()\s]*\))+))(?:\s+(?:"[^"\n]*"|'[^'\n]*'))?\s*\)""")
_H = re.compile(r"^ {0,3}#{1,6}[ \t]+(.+?)(?:[ \t]+#+)?[ \t]*$|^(\S.*)\n(?:=+|-+)[ \t]*$", re.M)
_AID = re.compile(r"""<[a-z][a-z0-9]*\s(?:[^>]*\s)?(?:id|name)=["']([^"']+)["']""", re.I)
_ELSEWHERE = re.compile(r"[a-z][a-z0-9+.-]*:|//", re.I)


def _slug(title: str) -> str:
    """GitHub's anchor of a heading: link text kept, markup and punctuation dropped, each space a hyphen."""
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", title.strip().lower())
    text = re.sub(r"<[^>]*>|(?<!\w)_+(?=\S)|(?<=\S)_+(?!\w)", "", text).strip()
    return re.sub(r"[^\w\- ]", "", text).replace(" ", "-")


def _prose(raw: str) -> str:
    """The text without code and comments."""
    kept, in_list, code, after_blank = [], False, False, True
    for line in without_fences(raw).splitlines():
        blank = not line.strip()
        if not blank:
            if _LIST.match(line):
                in_list = True
            elif not line[0].isspace():
                in_list = False
            code = not in_list and line.startswith(("    ", "\t")) and (code or after_blank)
        kept.append("" if code else line)
        after_blank = blank
    return _CODE.sub("", _COMMENT.sub("", "\n".join(kept)))


def _exists(dest: Path) -> bool:
    try:
        return dest.exists()
    except (OSError, ValueError):  # no file can have this name
        return False


def _ids(text: str) -> set[str]:
    text = without_fences(text)
    found: set[str] = {"top"}
    for m in _H.finditer(text):
        base = slug = _slug(m.group(1) or m.group(2))
        n = 0
        while slug in found:  # the second "Notes" is #notes-1
            n += 1
            slug = f"{base}-{n}"
        found.add(slug)
    found.update(_AID.findall(text))
    return found


def check_anchors(path: Path, text: str | None = None) -> list[Finding]:
    raw = text if text is not None else path.read_text(encoding="utf-8")
    findings: list[Finding] = []
    cache: dict[Path, set[str]] = {path: _ids(raw)}
    for m in _LINK.finditer(_prose(raw)):
        target = m.group(1) or m.group(2) or ""
        if not target or _ELSEWHERE.match(target):
            continue
        file_part, _, frag = target.partition("#")
        file_part, frag = unquote(file_part.partition("?")[0]), unquote(frag)
        if "raw" in Path(file_part).parts or "…" in target or "..." in target:
            continue
        dest = path if not file_part else path.parent / file_part
        if file_part.startswith("/"):  # from the root of the repository
            root, specs, _ = path.absolute().as_posix().rpartition("/docs/features/")
            if not specs:
                continue
            dest = Path(root + file_part)
        if file_part and not _exists(dest):
            findings.append(Finding("anchors", str(path), f"missing {'anchor' if frag else 'linked'} file: {file_part}"))
            continue
        dest = dest.resolve() if file_part else dest
        if not frag or dest.suffix != ".md":
            continue
        if dest not in cache:
            cache[dest] = _ids(dest.read_text(encoding="utf-8", errors="replace"))
        if frag not in cache[dest]:
            findings.append(Finding("anchors", str(path), f"dead anchor: {frag}"))
    return findings
