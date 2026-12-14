"""Hard line caps by type (DSGN-B summary in SPEC-STANDARD)."""

from __future__ import annotations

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
    lines = len(raw.splitlines())
    if lines > cap:
        return [
            Finding(
                "size",
                str(path),
                f"{lines} lines exceeds hard cap {cap} for type `{t}`",
            )
        ]
    return []
