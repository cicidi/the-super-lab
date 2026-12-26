"""Hard line caps by type (DSGN-B summary in SPEC-STANDARD)."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from checks.frontmatter import _parse_frontmatter
from checks.paths import supporting_type

CAPS: dict[str, int] = {
    "prd": 800,
    "design": 1000,
    "impl-plan": 1000,
    "test-plan": 800,
    "how-to": 600,
    "report": 800,
    # Research types (research-standard DSGN-B); judgment-log has no cap.
    "proposal": 800,
    "synthesis": 1000,
    "monitoring-plan": 1000,
    "verification": 800,
}


_FENCE = re.compile(r"(`{3,}|~{3,})(.*)$")


def counted_lines(text: str) -> int:
    """Lines that count towards the cap: all but Mermaid flowchart blocks (ARD-DH)
    and the table lines under `## Open Questions` (ARD-DJ).

    A flowchart block opens with a line that is exactly three backticks and
    `mermaid`, closes with a line of three backticks, and its first line that is
    neither blank nor starts with `%%` (a comment or an init line) begins with
    `flowchart` or `graph`. Such a block is not counted, fences included.
    Everything else counts: other Mermaid diagrams, other code blocks (a
    flowchart quoted inside one too), and a flowchart block that never closes.
    """
    lines = text.splitlines()
    count, i = 0, 0
    tracker = seen = False  # inside the first `## Open Questions` section; one was seen
    while i < len(lines):
        opener = _FENCE.match(lines[i])
        if not opener:
            if lines[i].startswith("## "):
                tracker = lines[i].strip() == "## Open Questions" and not seen
                seen = seen or tracker
            if not (tracker and lines[i].startswith("|")):
                count += 1
            i += 1
            continue
        mark, info = opener.group(1), opener.group(2).strip()
        end = i + 1
        while end < len(lines):
            closer = _FENCE.match(lines[end])
            if closer and closer.group(1)[0] == mark[0] and len(closer.group(1)) >= len(mark) \
                    and not closer.group(2).strip():
                break
            end += 1
        closed = end < len(lines)
        body = [s.strip() for s in lines[i + 1:end]]
        first = next((s for s in body if s and not s.startswith("%%")), "")
        if closed and mark == "```" and info == "mermaid" and first.split(" ")[0] in ("flowchart", "graph"):
            i = end + 1
            continue
        count += min(end, len(lines) - 1) - i + 1
        i = end + 1
    return count


@dataclass(frozen=True)
class Finding:
    check: str
    path: str
    message: str


def check_size(path: Path, text: str | None = None) -> list[Finding]:
    raw = text if text is not None else path.read_text(encoding="utf-8")
    # A supporting file has no type of its own; it takes its folder's cap (DSGN-B).
    t = supporting_type(path, raw)
    if t is None:
        fm = _parse_frontmatter(raw)
        if not fm:
            return []
        t = fm.get("type", "")
    cap = CAPS.get(t)
    if cap is None:
        return []
    lines = counted_lines(raw)
    if lines > cap:
        return [
            Finding(
                "size",
                str(path),
                f"{lines} lines (Mermaid flowcharts not counted) exceeds hard cap {cap} for type `{t}`",
            )
        ]
    return []
