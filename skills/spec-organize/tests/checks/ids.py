"""Letter-prefix ID rules (SPEC-STANDARD / DSGN-F)."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from checks.doc_types import ALL_ID_PREFIXES
from checks.frontmatter import without_fences

_PREFIX = "|".join(ALL_ID_PREFIXES + ("OQ",))
# Bare numeric or pseudo-prefix permanent IDs (sample patterns)
# Permanent requirement-style IDs with numeric suffix (not norm examples in prose).
BAD = re.compile(
    rf"^\s*(?:[-*]|\d+\.)?\s*\*\*(?:{_PREFIX})-\d+\*\*"
    rf"|^\s*\|\s*(\*\*)?(?:{_PREFIX})-\d+(?(1)\*\*)\s*\|"
    rf"|^#{{2,6}}\s+(?:\*\*)?(?:{_PREFIX})-\d+\b"
)


@dataclass(frozen=True)
class Finding:
    check: str
    path: str
    message: str


def check_ids(path: Path, text: str | None = None) -> list[Finding]:
    raw = text if text is not None else path.read_text(encoding="utf-8")
    if "docs/features/" not in path.as_posix():
        return []
    findings: list[Finding] = []
    for i, line in enumerate(without_fences(raw, blank=True).splitlines(), 1):
        m = BAD.search(line)
        if m:
            findings.append(
                Finding("ids", str(path), f"line {i}: forbidden ID pattern `{m.group(0)}`")
            )
    return findings
