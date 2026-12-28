"""MUST provenance: registry items resolve, and every MUST section of the standard gives at least one (ARD-EL)."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

STANDARD_REL = "docs/features/spec-driven-development/features/document-standard/design/SPEC-STANDARD.md"
MUST_HEAD = re.compile(r"## .*\(MUST")
# Sections that repeat a rule of another design: their items come from there, or that design is no source.
ELSEWHERE = ("## Sub-problem ownership", "## Research topics")


@dataclass(frozen=True)
class Finding:
    check: str
    path: str
    message: str


def _items(text: str) -> list[dict[str, str]]:
    items, cur = [], {}
    for line in text.splitlines():
        if line.startswith("  - id:"):
            if cur:
                items.append(cur)
            cur = {"id": line.split(":", 1)[1].strip()}
        elif cur and line.strip().startswith(("method:", "check:", "source:")):
            key, value = line.strip().split(":", 1)
            cur[key] = value.strip().strip("'\"")
    if cur:
        items.append(cur)
    return items


def _sections_without_item(lines: list[str], cited: set[int]) -> list[str]:
    """The MUST headings of the standard under which no cited line stands."""
    heads = [i for i, line in enumerate(lines, 1) if line.startswith("## ")] + [len(lines) + 1]
    return [
        lines[start - 1]
        for start, end in zip(heads, heads[1:])
        if MUST_HEAD.match(lines[start - 1])
        and not lines[start - 1].startswith(ELSEWHERE)
        and not any(start < n < end for n in cited)
    ]


def check_registry_provenance(repo_root: Path) -> list[Finding]:
    registry = repo_root / "skills/spec-organize/tests/must_registry.yaml"
    standard = repo_root / STANDARD_REL
    checks_dir = repo_root / "skills/spec-organize/tests/checks"
    if not registry.is_file() or not standard.is_file():
        return []
    implemented = {p.stem for p in checks_dir.glob("*.py") if not p.name.startswith("._") and p.stem != "__init__"}
    findings: list[Finding] = []
    cited: set[int] = set()
    for item in _items(registry.read_text(encoding="utf-8")):
        ident = item["id"]
        source = item.get("source", "")
        if ":" in source:
            rel, _, line_no = source.rpartition(":")
            target = repo_root / rel
            if not target.is_file():
                findings.append(Finding("registry_provenance", rel, f"{ident}: source file missing"))
            elif line_no.isdigit():
                usable = target.read_text(encoding="utf-8").splitlines()
                if int(line_no) > len(usable):
                    findings.append(Finding("registry_provenance", rel, f"{ident}: source line out of range"))
                elif target == standard:
                    cited.add(int(line_no))
        if item.get("method") == "python":
            # `check:` may list several modules: `index_book,anchors`.
            for check in (c.strip() for c in item.get("check", "").split(",")):
                if check and check not in implemented:
                    findings.append(
                        Finding("registry_provenance", "must_registry.yaml", f"{ident}: no module checks/{check}.py")
                    )
    for head in _sections_without_item(standard.read_text(encoding="utf-8").splitlines(), cited):
        findings.append(Finding("registry_provenance", STANDARD_REL, f"no registry item comes from section `{head[3:]}`"))
    return findings
