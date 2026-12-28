"""Every requirement of a feature is carried out by its design and covered by its test-plan.

- In no document of the design, its parts and the designs below it: a finding (SPEC-STANDARD, IDs: "Every `PRD-*`
  id must be anchored in at least one design clause").
- In no test-plan document: a reminder, because the standard has no rule for it. A document covers the ids in the
  first column of its Traceability table; one without that table covers the ids its Test Cases section names.

Only ids that the PRD defines count: a removed id that still stands in the prose or in the Change Log does not.
A range such as `PRD-A to PRD-F` names every defined id between its ends.
"""

from __future__ import annotations

import re
from collections.abc import Iterable
from pathlib import Path

from checks.doc_types import feature_dirs
from checks.frontmatter import Finding, without_fences
from checks.ids import cited, definitions
from checks.refs import _md_files


def _body(path: Path) -> list[str]:
    """The lines before the Change Log."""
    text = without_fences(path.read_text(encoding="utf-8", errors="replace"))
    return re.split(r"(?m)^## Change Log\s*$", text)[0].splitlines()


def _section(lines: list[str], title: str) -> list[str]:
    start = next((i for i, line in enumerate(lines) if re.match(rf"## {title}\b", line)), len(lines))
    end = next((i for i, line in enumerate(lines[start + 1 :], start + 1) if line.startswith("## ")), len(lines))
    return lines[start + 1 : end]


def _covered(plan: Path, defined: Iterable[str]) -> set[str]:
    lines = _body(plan)
    table = [line.split("|")[1] for line in _section(lines, "Traceability") if line.startswith("|")]
    return cited("\n".join(table or _section(lines, "Test Cases")), defined)


def check_test_trace(feature: Path) -> list[Finding]:
    defined = {i: places[0][1] for i, places in definitions(feature).items() if i.startswith("PRD-")}
    designs = [p for p in _md_files(feature) if p.parent.name == "design"]
    plans = _md_files(feature / "test-plan")
    out: list[Finding] = []
    if designs:
        named = cited("\n".join(line for p in designs for line in _body(p)), defined)
        out += [Finding("test_trace", str(defined[i]), f"{i} is in no design document; name it in the clause that carries it out") for i in sorted(defined.keys() - named)]
    if plans:
        entry = feature / f"test-plan/{feature.name}-test-plan.md"
        covered = set().union(*(_covered(p, defined) for p in plans))
        out += [Finding("test_trace", str(entry), f"{i} has no test-plan coverage", "nice") for i in sorted(defined.keys() - covered)]
    return out


def check_test_trace_tree(features_root: Path) -> list[Finding]:
    """Every feature; those with requirements and no test-plan of their own are named together, in one reminder."""
    features = feature_dirs(features_root)
    without = [f.name for f in features if (f / "prd").is_dir() and not (f / "test-plan").is_dir()]
    out = [finding for f in features for finding in check_test_trace(f)]
    if without:
        out.append(Finding("test_trace", str(features_root), f"no test-plan of their own, so their requirements are not looked up: {', '.join(without)}", "nice"))
    return out
