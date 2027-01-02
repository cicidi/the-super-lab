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
# Scan in source order so an opening delimiter inside either span stays literal.
_INLINE = re.compile(f"{_COMMENT.pattern}|{_CODE.pattern}", re.S)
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


def _prose(raw: str, keep_lines: bool = False, *, keep_inline_code: bool = False) -> str:
    """Remove code and comments, optionally preserving line numbers or inline heading titles."""
    kept, in_list, code, after_blank = [], False, False, True
    for line in without_fences(raw, blank=keep_lines).splitlines():
        blank = not line.strip()
        if not blank:
            if _LIST.match(line):
                in_list = True
            elif not line[0].isspace():
                in_list = False
            code = not in_list and line.startswith(("    ", "\t")) and (code or after_blank)
        kept.append("" if code else line)
        after_blank = blank
    def replace_inline(match: re.Match[str]) -> str:
        if keep_inline_code and match.group(1) is not None:
            return match.group()
        return "\n" * match.group().count("\n") if keep_lines else ""

    return _INLINE.sub(replace_inline, "\n".join(kept))


def _exists(dest: Path) -> bool:
    try:
        return dest.exists()
    except (OSError, ValueError):  # no file can have this name
        return False


def _ids(text: str) -> set[str]:
    text = _prose(text, keep_inline_code=True)
    found: set[str] = {"top"}
    for m in _H.finditer(text):
        base = slug = _slug(m.group(1) or m.group(2))
        n = 0
        while slug in found:  # the second "Notes" is #notes-1
            n += 1
            slug = f"{base}-{n}"
        found.add(slug)
    found.update(_AID.findall(_CODE.sub("", text)))
    return found


def link_problem(path: Path, target: str, cache: dict[Path, set[str]]) -> str | None:
    """Why the link `target` in `path` does not open, or None. `cache` holds the anchors of the files read so far."""
    if not target or _ELSEWHERE.match(target):
        return None
    file_part, _, frag = target.partition("#")
    file_part, frag = unquote(file_part.partition("?")[0]), unquote(frag)
    if "raw" in Path(file_part).parts or "…" in target or "..." in target:
        return None
    dest = path if not file_part else path.parent / file_part
    if file_part.startswith("/"):  # from the root of the repository
        root, specs, _ = path.absolute().as_posix().rpartition("/docs/features/")
        if not specs:
            return None
        dest = Path(root + file_part)
    if file_part and not _exists(dest):
        return f"missing {'anchor' if frag else 'linked'} file: {file_part}"
    dest = dest.resolve() if file_part else dest
    if not frag or dest.suffix != ".md":
        return None
    if dest.is_dir():  # a folder named like a page has no headings (#156)
        return f"missing anchor file: {file_part}"
    if dest not in cache:
        cache[dest] = _ids(dest.read_text(encoding="utf-8", errors="replace"))
    return None if frag in cache[dest] else f"dead anchor: {frag}"


def check_anchors(path: Path, text: str | None = None) -> list[Finding]:
    raw = text if text is not None else path.read_text(encoding="utf-8")
    cache: dict[Path, set[str]] = {path: _ids(raw)}
    targets = (m.group(1) or m.group(2) or "" for m in _LINK.finditer(_prose(raw)))
    return [Finding("anchors", str(path), why) for target in targets if (why := link_problem(path, target, cache))]
