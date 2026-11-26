"""Research-only rules (research-standard design DSGN-A, DSGN-D, DSGN-E, DSGN-F)."""

from __future__ import annotations

import re
from pathlib import Path

from checks.doc_types import RESEARCH_TYPES, SOFTWARE_TYPES
from checks.frontmatter import Finding, _parse_frontmatter

_MON_LINES = ("触发", "关联", "完成标准")
_EV_ID = re.compile(r"EV-[A-Z]+(?![A-Z])")
_EV_ROW = re.compile(r"^\|\s*(EV-[A-Z]+)\s*\|(.*)$", re.M)
_RQ_ROW = re.compile(r"^\|\s*(RQ-[A-Z]+)\s*\|", re.M)
_LOCATOR = re.compile(r"https?://|raw/")


def _h2_sections(raw: str, heading: re.Pattern[str]) -> dict[str, str]:
    """`## <id> …` sections keyed by the id the heading pattern captures."""
    parts = re.split(r"(?m)^(##+ .*)$", raw)
    out: dict[str, str] = {}
    for i in range(1, len(parts), 2):
        m = heading.match(parts[i])
        if m:
            out[m.group(1)] = parts[i + 1] if i + 1 < len(parts) else ""
    return out


def _section(raw: str, title: str) -> str:
    m = re.search(rf"(?ms)^## {re.escape(title)}\s*$(.*?)(?=^## |\Z)", raw)
    return m.group(1) if m else ""


def check_monitoring_items(path: Path, text: str | None = None) -> list[Finding]:
    """Each `## MON-*` item writes 触发, 关联 and 完成标准 (DSGN-D)."""
    raw = text if text is not None else path.read_text(encoding="utf-8")
    fm = _parse_frontmatter(raw)
    if not fm or fm.get("type") != "monitoring-plan":
        return []
    items = _h2_sections(raw, re.compile(r"^## (MON-[A-Z]+)\b"))
    return [
        Finding("research", str(path), f"{ident} needs a **{label}：** line")
        for ident, body in items.items()
        for label in _MON_LINES
        if not re.search(rf"\*\*{label}\s*[：:]\*\*", body)
    ]


def check_judgment_evidence(path: Path, text: str | None = None) -> list[Finding]:
    """Each `### KJ-*` appendix entry cites an `EV-*` or says UNKNOWN (DSGN-F)."""
    raw = text if text is not None else path.read_text(encoding="utf-8")
    fm = _parse_frontmatter(raw)
    if not fm or fm.get("type") != "judgment-log":
        return []
    entries = _h2_sections(raw, re.compile(r"^### (KJ-[A-Z]+)\b"))
    return [
        Finding("research", str(path), f"{ident} cites no EV-* and does not say UNKNOWN")
        for ident, body in entries.items()
        if not _EV_ID.search(body) and "UNKNOWN" not in body
    ]


def is_research_feature(feature: Path) -> bool:
    return any((feature / t).is_dir() for t in RESEARCH_TYPES)


def _evidence_findings(feature: Path) -> list[Finding]:
    log_dir = feature / "judgment-log"
    seen: dict[str, Path] = {}
    out: list[Finding] = []
    for path in sorted(log_dir.glob("evidence-*.md")):
        for m in _EV_ROW.finditer(path.read_text(encoding="utf-8")):
            ident, rest = m.group(1), m.group(2)
            if ident in seen:
                out.append(Finding("research", str(path), f"{ident} appears more than once in this feature"))
            seen[ident] = path
            if not _LOCATOR.search(rest):
                out.append(Finding("research", str(path), f"{ident} has no URL or raw/ path"))
    for path in sorted(log_dir.glob(f"{feature.name}-judgment-log*.md")):
        cited = set(_EV_ID.findall(path.read_text(encoding="utf-8")))
        for ident in sorted(cited - set(seen)):
            out.append(Finding("research", str(path), f"{ident} is cited but is in no evidence file"))
    return out


def _question_findings(feature: Path) -> list[Finding]:
    proposal = feature / f"proposal/{feature.name}-proposal.md"
    synthesis = feature / f"synthesis/{feature.name}-synthesis.md"
    if not proposal.is_file() or not synthesis.is_file():
        return []
    asked = set(_RQ_ROW.findall(_section(proposal.read_text(encoding="utf-8"), "Research Questions")))
    answered = _section(synthesis.read_text(encoding="utf-8"), "Conclusions")
    return [
        Finding("research", str(synthesis), f"{ident} is not answered in ## Conclusions")
        for ident in sorted(asked)
        if not re.search(rf"{ident}(?![A-Z])", answered)
    ]


def check_research_feature(feature: Path) -> list[Finding]:
    """Feature-level research rules; a software feature returns nothing."""
    if not is_research_feature(feature):
        return []
    research = next(t for t in RESEARCH_TYPES if (feature / t).is_dir())
    out = [
        Finding("research", str(feature), f"feature mixes software type `{t}/` with research type `{research}/`")
        for t in SOFTWARE_TYPES
        if t != "how-to" and (feature / t).is_dir()
    ]
    return out + _evidence_findings(feature) + _question_findings(feature)
