"""Body links to struck ARDs: a struck Decision Log row is no longer a live decision.

For every decision-history under a feature tree, collect the ARD ids whose
Decision Log row is struck (`| ~~ARD-X~~ |`), then report each markdown link
`...#ard-x` that resolves to that decision-history from any OTHER file in the
tree. Struck Decision Log rows and Change Log table rows are historical records
and are ignored when checking outgoing links.

Struck text itself stands only in a decision-history, a judgment-log and the evidence files beside it (ARD-BM, ARD-CO).
"""

from __future__ import annotations

import os
import re
from pathlib import Path

from checks.anchors import _prose
from checks.frontmatter import Finding

_STRUCK_ROW = re.compile(r"^\|\s*~~(ARD-[A-Z]+)~~\s*\|")
_LINK = re.compile(r"\]\(([^)\s#]*)#(ard-[a-z]+)\)")
_ATX = re.compile(r"^ {0,3}(#{1,6})(?:[ \t]+(.*?)(?:[ \t]+#+)?)?[ \t]*$")
_SETEXT = re.compile(r"^ {0,3}(?:=+|-+)[ \t]*$")


def _md_files(root: Path) -> list[Path]:
    return [
        p
        for p in sorted(root.rglob("*.md"))
        if not p.name.startswith("._") and "raw" not in p.relative_to(root).parts and p.is_file()
    ]


def _struck_rows(text: str) -> dict[int, str]:
    """Map struck Decision Log row numbers to their ARD anchors."""
    m = re.search(r"(?ms)^## Decision Log\s*$(.*?)(?=^## |\Z)", text)
    if not m:
        return {}
    first = text.count("\n", 0, m.start(1)) + 1
    return {
        n: row.group(1).lower()
        for n, line in enumerate(m.group(1).splitlines(), first)
        if (row := _STRUCK_ROW.match(line.strip()))
    }


def struck_ids(text: str) -> set[str]:
    """ARD ids whose row in the `## Decision Log` section is struck through."""
    return set(_struck_rows(text).values())


def _change_log_start(lines: list[str]) -> int:
    """Index of the last `## Change Log` heading, or len(lines) when absent."""
    for i in range(len(lines) - 1, -1, -1):
        if re.match(r"^##\s+Change Log\s*$", lines[i]):
            return i
    return len(lines)


def _change_log_rows(text: str) -> set[int]:
    """Table line numbers within a Change Log section."""
    rows = set()
    in_change_log = False
    previous_was_paragraph = False
    prose = _prose(text, keep_lines=True, keep_inline_code=True)
    for n, (line, heading_text) in enumerate(zip(text.splitlines(), prose.splitlines()), 1):
        heading = _ATX.fullmatch(heading_text)
        underline = _SETEXT.fullmatch(heading_text)
        if heading and len(heading[1]) <= 2:
            in_change_log = heading.groups() == ("##", "Change Log")
        elif underline and previous_was_paragraph:
            in_change_log = False
        elif in_change_log and line.lstrip().startswith("|"):
            rows.add(n)
        stripped = heading_text.strip()
        previous_was_paragraph = bool(stripped and not (heading or underline or stripped.startswith(("|", ">"))))
    return rows


def check_struck_links(root: Path) -> list[Finding]:
    files = _md_files(root)
    struck: dict[str, set[str]] = {}
    historical_rows: dict[Path, set[int]] = {}
    for p in files:
        if p.parent.name == "decision-history":
            rows = _struck_rows(p.read_text(encoding="utf-8", errors="replace"))
            if rows:
                historical_rows[p] = set(rows)
                struck[os.path.normpath(p.resolve())] = set(rows.values())
    if not struck:
        return []
    findings: list[Finding] = []
    for p in files:
        here = os.path.normpath(p.resolve())
        text = p.read_text(encoding="utf-8", errors="replace")
        historical = historical_rows.get(p, set()) | _change_log_rows(text)
        for n, line in enumerate(text.splitlines(), 1):
            if n in historical:
                continue
            for m in _LINK.finditer(line):
                if not m.group(1):
                    continue
                dest = os.path.normpath((p.parent / m.group(1)).resolve())
                if dest != here and m.group(2) in struck.get(dest, ()):
                    findings.append(
                        Finding(
                            "struck_ard_link",
                            f"{p}:{n}",
                            f"links to struck {m.group(2).upper()} in {Path(dest).name}",
                        )
                    )
    return findings


def check_strikethrough(path: Path, text: str | None = None) -> list[Finding]:
    if path.parent.name in ("decision-history", "judgment-log"):
        return []
    raw = text if text is not None else path.read_text(encoding="utf-8")
    lines = _prose(raw, keep_lines=True).splitlines()
    return [
        Finding("strikethrough", f"{path}:{n}", "strikethrough outside decision-history: write the rule that holds now and link the ARD that changed it")
        for n, line in enumerate(lines[: _change_log_start(lines)], 1)
        if re.search(r"~~[^~\s][^~]*~~", line)
    ]
