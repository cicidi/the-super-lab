"""Document types and id prefixes: software set, research set (ARD-CM), and `report` (ARD-CU).

A research type follows the rules of the software type it maps to unless
research-standard design says otherwise (its DSGN-C).
"""

from __future__ import annotations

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
