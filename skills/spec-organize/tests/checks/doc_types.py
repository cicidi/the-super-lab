"""Document types and id prefixes: software set, research set (ARD-CM), and `report` (ARD-CU).

A research type follows the rules of the software type it maps to unless
SPEC-STANDARD.md, Research topics, says otherwise (research-standard DSGN-C).
"""

from __future__ import annotations

from pathlib import Path

SOFTWARE_TYPES = ("prd", "design", "impl-plan", "test-plan", "decision-history", "how-to")

# research type -> the software type whose rules it inherits
RESEARCH_TO_SOFTWARE = {
    "proposal": "prd",
    "synthesis": "design",
    "judgment-log": "decision-history",
    "monitoring-plan": "impl-plan",
    "verification": "test-plan",
}
RESEARCH_TYPES = tuple(RESEARCH_TO_SOFTWARE)
# One incident, one file; fits in a software and in a research feature (document-standard DSGN-O).
REPORT_TYPE = "report"
ALL_TYPES = SOFTWARE_TYPES + RESEARCH_TYPES + (REPORT_TYPE,)

SOFTWARE_ID_PREFIXES = ("PRD", "DSGN", "ARD", "IMPL", "TST", "QUES")
RESEARCH_ID_PREFIXES = ("RQ", "SYN", "KJ", "MON", "VER", "EV")
# REF: the id of a passage that has none of its own; it belongs to no document type (ARD-EF, checks/refs.py).
ALL_ID_PREFIXES = SOFTWARE_ID_PREFIXES + RESEARCH_ID_PREFIXES + ("HYP", "REF")

# Research features need these three; monitoring-plan and verification only
# when the study makes predictions (research-standard DSGN-I).
RESEARCH_REQUIRED_TYPES = ("proposal", "synthesis", "judgment-log")


def feature_dirs(features_root: Path) -> list[Path]:
    """Every feature and sub-feature that holds a document type folder, raw notes left out."""
    return sorted({
        p.parent
        for p in features_root.rglob("*")
        if p.name in ALL_TYPES and p.is_dir() and p.parent != features_root and not {"raw", ".scratch"} & set(p.relative_to(features_root).parts)
    })
