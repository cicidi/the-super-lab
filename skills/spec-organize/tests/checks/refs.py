"""A passage without an id gets a reference id, and other documents cite it by that id (ARD-EF).

The id is `REF-` plus three capital letters. Its home is an anchor on a line of its own above the passage, with
an empty line above it and below it: `<a id="ref-kqt"></a>`. A citation is a markdown link whose label is the
id and whose target ends in the lower-case fragment: `[REF-KQT](../design/foo-design.md#ref-kqt)`. An id has
one home in the whole `docs/features/` tree. Text in code and in comments is an example.

One mistake in a citation link is one finding. Which check reports it:
- `anchors` owns the link that does not open: the file is missing, or the fragment is not in that file. `refs`
  is then silent about the fragment, also when it is missing or does not fit the label.
- `refs` owns the label, and the link that opens and does not lead to the home, which `anchors` cannot see: it
  has no fragment, the fragment opens on another anchor or on a heading, the file is not the file of a home of
  that id, the target is a URL, or the id has no home in the tree.

The check also reports every link from a spec into a skill's files, citation or not (`_skill_links`). Such a
citation gets that finding alone.
"""

from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import unquote

from checks.anchors import _ELSEWHERE, _LINK, _ids, _prose, link_problem
from checks.frontmatter import Finding
from checks.translation_banner import _NAME as _TRANSLATION

_SKIP = {"raw", ".scratch"}
_SKILL_ROOTS = ("skills", "import-skills", "personal-skills")  # at the root of the repository, beside docs/
# An element with an id that starts with `ref-`, in any case.
_ANCHOR = re.compile(r"""<[a-z][a-z0-9]*\s(?:[^>]*\s)?(?:id|name)=["'](ref-[^"']*)["']""", re.I)
# The page builder keeps an anchor only when the whole line is anchors, and when no paragraph line stands
# directly above it (tools/build_sdd_reader.py, md_to_html; tests/test_sdd_site_render.py holds the two together).
_ANCHOR_LINE = re.compile(r'^\s*(?:<a id="[\w-]+"></a>)+\s*$')
# A link whose label looks like a REF id: [REF-KQT](x.md#ref-kqt), (<x y.md#ref-kqt>), (x.md#ref-kqt "title").
# The label is `ref-` in any case and what follows it, or `REF_`: [REF-KQT-A], [REF-], [REF_KQT] are ids written wrongly.
_CITATION = re.compile(
    r"""(?<!\\)\[((?i:ref)-[\w-]*|REF_[\w-]*)\]\((?:<([^>\n]*)>|((?:[^()\s]|\([^()\s]*\))*))(?:\s+(?:"[^"\n]*"|'[^'\n]*'))?\s*\)"""
)
# In running text; Chinese text puts no space before an id. What stands inside an HTML tag is not running text,
# and neither is the target of a link.
_BARE = re.compile(r"(?<![A-Za-z0-9_-])REF-[A-Z]{3}(?![A-Za-z0-9_-])")
# Known gap: prose with a `<` before a letter and a `>` later on the line (`if a <b and REF-ABC holds> then`)
# looks like a tag, and an id in between is not seen. No pattern tells the two apart, so it stays.
_TAG = re.compile(r"</?[A-Za-z][^>]*>")

Place = tuple[Path, int]  # file, line


def _md_files(root: Path) -> list[Path]:
    """Without raw notes, scratch files and local translations: a translation repeats the anchors of its source.
    A folder or a dead link named `*.md` is no file to read."""
    return [
        p
        for p in sorted(root.rglob("*.md"))
        if p.is_file() and not p.name.startswith("._") and not _TRANSLATION.match(p.name) and not _SKIP & set(p.relative_to(root).parts)
    ]


def _homes(path: Path, raw: list[str], prose: list[str], homes: dict[str, list[Place]]) -> list[Finding]:
    """The anchors of one file: a well-formed id goes into `homes`, also when its line is written wrongly."""
    findings: list[Finding] = []
    for n, line in enumerate(prose, 1):
        for ident in _ANCHOR.findall(line):
            if not re.fullmatch(r"ref-[a-z]{3}", ident):
                findings.append(Finding("refs", f"{path}:{n}", f"anchor id `{ident}` is not `ref-` plus three lower-case letters"))
                continue
            homes.setdefault(ident.upper(), []).append((path, n))
            if not _ANCHOR_LINE.match(raw[n - 1]):
                why = f'must stand on a line of its own, written `<a id="{ident}"></a>`'
            elif n > 1 and raw[n - 2].strip():  # the builder would join it into the paragraph above
                why = "must have an empty line above it"
            elif n < len(raw) and raw[n].strip():
                why = "must be followed by an empty line"
            else:
                continue
            findings.append(Finding("refs", f"{path}:{n}", f"the anchor of {ident.upper()} {why}"))
    return findings


def _citations(path: Path, prose: list[str], cited: list[tuple[Place, str, str]], ids: dict[Path, set[str]]) -> list[Finding]:
    """The citations and the bare ids of one file: a well-formed citation goes into `cited` with its target."""
    findings: list[Finding] = []
    for n, line in enumerate(prose, 1):
        for m in _CITATION.finditer(line):
            label, target = m.group(1), m.group(2) or m.group(3) or ""
            fragment = unquote(target.partition("#")[2])
            if not re.fullmatch(r"REF-[A-Z]{3}", label):
                findings.append(Finding("refs", f"{path}:{n}", f"`{label}` is not a REF id: `REF-` plus three capital letters"))
            elif fragment == label.lower():
                cited.append(((path, n), label, target))
            elif link_problem(path, target, ids) is None:  # a link that does not open is the finding of `anchors`
                findings.append(Finding("refs", f"{path}:{n}", f"[{label}]({target}): the link must end in `#{label.lower()}`"))
        for ident in _BARE.findall(_TAG.sub("", _LINK.sub(_label, _CITATION.sub("", line)))):
            findings.append(Finding("refs", f"{path}:{n}", f"bare {ident}: cite it as a link, `[{ident}](<relative path>#{ident.lower()})`"))
    return findings


def _label(link: re.Match) -> str:
    """A link without its target: `[the note](notes/REF-ABC.md)` becomes `[the note]`."""
    return link.group(0)[: link.start(link.lastindex) - link.start()].rstrip("(<")


def _dest(path: Path, target: str, repo: Path | None = None) -> Path | None:
    """The file that the link `target` in `path` names, or None: a URL, or a name that no file can have. The page
    builder reads every path from the folder of `path`. With `repo`, a path that starts with `/` is read from the
    root of the repository, as GitHub reads it."""
    file_part = unquote(target.partition("#")[0].partition("?")[0])
    dest = path.parent / file_part if file_part else path
    if repo and file_part.startswith("/"):
        dest = repo / file_part.lstrip("/")
    try:
        return None if _ELSEWHERE.match(target) else dest.resolve()
    except (OSError, ValueError):
        return None


def _into_skill(path: Path, target: str, repo: Path) -> bool:
    """True when the link leads into one of the skill folders at the root of the repository, if it has any."""
    dest = _dest(path, target, repo)
    return dest is not None and any(dest.is_relative_to(repo / name) and (repo / name).is_dir() for name in _SKILL_ROOTS)


def _skill_links(path: Path, prose: str, repo: Path) -> list[Finding]:
    """A spec does not link into a skill's files: the two do not stay in one place, so what both need is written
    out on both sides. A path in backticks is not a link."""
    findings: list[Finding] = []
    for m in _LINK.finditer(prose):
        target = m.group(1) or m.group(2)
        if _into_skill(path, target, repo):
            n = prose.count("\n", 0, m.start()) + 1
            findings.append(Finding("refs", f"{path}:{n}", f"link into a skill: {target}; a spec does not link into a skill's files, write the text out"))
    return findings


def _at(place: Place, features_root: Path) -> str:
    return f"{place[0].relative_to(features_root).as_posix()}:{place[1]}"


def _astray(cited: list[tuple[Place, str, str]], homes: dict[str, list[Place]], ids: dict[Path, set[str]], features_root: Path, repo: Path) -> list[Finding]:
    """The citations that open and do not lead home. A link that does not open is the finding of `anchors`, and
    a link into a skill is reported as that."""
    findings: list[Finding] = []
    for (path, n), ident, target in cited:
        if link_problem(path, target, ids) is not None or _into_skill(path, target, repo):
            continue
        places = homes.get(ident)
        if not places:
            findings.append(Finding("refs", f"{path}:{n}", f'{ident} has no home under docs/features: no `<a id="{ident.lower()}"></a>` there'))
        elif _dest(path, target) not in {home.resolve() for home, _ in places}:
            findings.append(Finding("refs", f"{path}:{n}", f"[{ident}]({target}) does not lead to the home of {ident}, {_at(places[0], features_root)}"))
    return findings


def check_refs(features_root: Path) -> list[Finding]:
    """Every markdown file under `docs/features/`: an id is unique in the whole tree, not in one feature."""
    findings: list[Finding] = []
    homes: dict[str, list[Place]] = {}
    cited: list[tuple[Place, str, str]] = []
    ids: dict[Path, set[str]] = {}  # the anchors of the files read so far, for `link_problem`
    repo = features_root.resolve().parent.parent  # docs/features stands in it
    for path in _md_files(features_root):
        text = path.read_text(encoding="utf-8", errors="replace")
        ids[path] = _ids(text)
        prose = _prose(text, keep_lines=True)
        findings += _homes(path, text.splitlines(), prose.splitlines(), homes) + _citations(path, prose.splitlines(), cited, ids)
        findings += _skill_links(path, prose, repo)
    for ident, places in homes.items():
        for path, n in places[1:]:
            findings.append(Finding("refs", f"{path}:{n}", f"{ident} has a second home; the first is {_at(places[0], features_root)}"))
    return findings + _astray(cited, homes, ids, features_root, repo)
