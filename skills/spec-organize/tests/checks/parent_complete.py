"""Parent initiative five committed types (parent HLD §8 / TST-N)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from checks.doc_types import REPORT_TYPE, RESEARCH_REQUIRED_TYPES, RESEARCH_TYPES, SOFTWARE_TYPES

TYPES = ("prd", "design", "impl-plan", "test-plan", "decision-history")


@dataclass(frozen=True)
class Finding:
    check: str
    path: str
    message: str


def is_parent_feature(path: Path) -> bool:
    """True for `docs/features/<f>/`; False for a sub-feature `docs/features/<p>/features/<f>/`
    (parent design DSGN-E: a sub-feature need not have all five types). Works for relative
    and absolute paths."""
    p = path.resolve()
    return p.is_dir() and p.parent.name == "features" and p.parent.parent.name == "docs"


def check_parent_complete(feature_root: Path) -> list[Finding]:
    """`<f>` = `docs/features/<f>/` parent (may contain `features/` subdir)."""
    if not is_parent_feature(feature_root):
        return []
    feature_root = feature_root.resolve()
    # A feature that only holds reports, its own or its sub-features', needs no other type (document-standard DSGN-O).
    if not any((feature_root / t).is_dir() for t in SOFTWARE_TYPES + RESEARCH_TYPES) and any(
        feature_root.rglob(f"{REPORT_TYPE}/*-{REPORT_TYPE}-*.md")
    ):
        return []
    rel = feature_root.as_posix()
    findings: list[Finding] = []
    slug = feature_root.name
    # A research feature needs three types, not five (research-standard DSGN-I).
    research = any((feature_root / t).is_dir() for t in RESEARCH_TYPES)
    for t in RESEARCH_REQUIRED_TYPES if research else TYPES:
        dirp = feature_root / t
        if not dirp.is_dir():
            findings.append(Finding("parent_complete", rel, f"missing directory `{t}/`"))
            continue
        if not any(dirp.glob(f"{slug}-{t}*.md")):
            findings.append(
                Finding("parent_complete", rel, f"missing entry `{t}/{slug}-{t}.md` (or part)")
            )
    return findings
