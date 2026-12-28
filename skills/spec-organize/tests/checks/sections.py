"""Required section headings by type (DSGN-E summary). The optional ones may be left out (ARD-DY)."""

from __future__ import annotations

import re
from pathlib import Path

from checks.frontmatter import Finding, _parse_frontmatter, without_fences

REQUIRED: dict[str, tuple[str, ...]] = {
    "prd": (
        "Overview",
        "Goals and Success Metrics",
        "Functional Requirements",
        "Out of Scope",
        "Resources Needed",
    ),
    "design": (
        "Problem Statement",
        "Solution",
        "Design",
        "Out of Scope",
        "Open Questions",
    ),
    "impl-plan": ("Global Constraints", "Acceptance Criteria"),
    "test-plan": (
        "Test Cases",
        "Test Execution Order",
        "Expected Pass Threshold",
    ),
    "decision-history": ("Decision Log", "Evidence Appendix"),
    # document-standard DSGN-O.
    "report": (
        "Summary",
        "Timeline",
        "Hypotheses",
        "Root Cause",
        "Fix",
        "Prevention",
        "Unknowns",
        "Evidence Appendix",
    ),
    # Research types (research-standard DSGN-D).
    "proposal": (
        "Overview",
        "Research Questions",
        "Goals and Success Metrics",
        "Constraints",
        "Out of Scope",
        "Resources Needed",
    ),
    "synthesis": (
        "Summary",
        "Background",
        "Method",
        "Analysis",
        "Conclusions",
        "Limitations",
        "Open Questions",
    ),
    "judgment-log": ("Judgment Log", "Evidence Appendix"),
    "monitoring-plan": ("Schedule",),
    "verification": ("Verification Schedule", "Verification Log", "Follow-up"),
}
# Types whose parts carry no required sections; a part links back to its entry (ARD-AV).
ENTRY_ONLY = ("design", "synthesis")


RAW_H2 = re.compile(r"^##\s+(.+?)\s*$", re.M)
_NUM = re.compile(r"^(?:\d+(?:\.\d+)*[.)]?\s+)(.+)$")
_PART = re.compile(rf"^(.+)-({'|'.join(ENTRY_ONLY)})-.+\.md$")


def _bare(title: str) -> tuple[bool, str]:
    m = _NUM.match(title.strip())
    if m:
        return True, m.group(1).strip()
    return False, title.strip()


def _headings(raw: str) -> list[tuple[bool, str]]:
    return [_bare(h) for h in RAW_H2.findall(raw)]


def check_sections(path: Path, text: str | None = None) -> list[Finding]:
    raw = text if text is not None else path.read_text(encoding="utf-8")
    fm = _parse_frontmatter(raw)
    if not fm:
        return []
    t = fm.get("type", "")
    if fm.get("role") == "open-questions":
        need = ("Open Questions",)
    else:
        need = REQUIRED.get(t)
    if not need:
        return []
    heads = _headings(without_fences(raw))
    rel = str(path)
    findings: list[Finding] = []
    part = _PART.match(path.name)
    if t in ENTRY_ONLY and part and part.group(2) == t:
        entry = f"{part.group(1)}-{t}.md"
        if entry not in raw:
            findings.append(Finding("sections", rel, f"{t} part must link back to {entry}"))
        return findings
    bare = [title for _numbered, title in heads]
    for numbered, title in heads:
        if numbered and title in need:
            findings.append(Finding("sections", rel, f"numbered required heading: ## {title}"))
    for title in need:
        if title not in bare:
            findings.append(Finding("sections", rel, f"missing required section: ## {title}"))
    return findings


OWNERS = ("AI 查", "人决定", "AI 查完人决定")
_OWNER = re.compile(rf"(?:{'|'.join(OWNERS)})(?![^\s，。；：（,;:(])")  # a remark may follow: `AI 查（问学校）`


def check_ownership(path: Path, text: str | None = None) -> list[Finding]:
    """The owner in a `子问题归属` table is one of three values (PRD-L, PIPE-L)."""
    raw = text if text is not None else path.read_text(encoding="utf-8")
    findings: list[Finding] = []
    inside = False
    for n, line in enumerate(without_fences(raw, blank=True).splitlines(), 1):
        cells = [c.strip("`* ") for c in line.strip().strip("|").split("|")] if line.startswith("|") else []
        if cells[:2] == ["子问题", "归属"]:
            inside = True
        elif not cells:
            inside = False
        elif inside and len(cells) > 1 and cells[1].strip("-:") and not _OWNER.match(cells[1]) and not cells[0].startswith("<"):  # `<…>` is a template row
            findings.append(Finding("ownership", f"{path}:{n}", f"owner `{cells[1]}` is none of: {', '.join(OWNERS)}"))
    return findings
