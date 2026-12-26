"""Change Log must be last major section (DSGN-E)."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from checks.doc_types import REPORT_TYPE
from checks.frontmatter import _parse_frontmatter, without_fences

HEADING = re.compile(r"^## +(?:\d+(?:\.\d+)*[.)]? +)?(.+)$", re.MULTILINE)


@dataclass(frozen=True)
class Finding:
    check: str
    path: str
    message: str


def check_change_log(path: Path, text: str | None = None) -> list[Finding]:
    raw = text if text is not None else path.read_text(encoding="utf-8")
    fm = _parse_frontmatter(raw)
    if not fm:
        return []
    headings = HEADING.findall(without_fences(raw))
    if not headings:
        return []
    # A report is about one event and may go without a Change Log (document-standard DSGN-O).
    if fm.get("type") == REPORT_TYPE and "Change Log" not in [h.strip() for h in headings]:
        return []
    if headings[-1].strip() != "Change Log":
        return [
            Finding(
                "change_log",
                str(path),
                f"last ## section must be Change Log, got `{headings[-1]}`",
            )
        ]
    return []
