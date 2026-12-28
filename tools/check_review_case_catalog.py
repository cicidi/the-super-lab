#!/usr/bin/env python3
"""Ensure spec-review cases with expected.yaml match the list in cases/README.md, and that each
`semantic:` block is well formed. Calls no model: run_semantic_cases.py does, when a person starts it."""

from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT / "skills/spec-review/tests/cases"
README = CASES / "README.md"

CASE_ROW = re.compile(r"^\| `([\w-]+)` \|", re.M)


def documented() -> set[str]:
    """Case slugs listed in the cases/README.md table (the one list of cases)."""
    return set(CASE_ROW.findall(README.read_text(encoding="utf-8")))


def semantic_cases() -> dict[str, dict]:
    """The `semantic:` block of every case that has one, by case name."""
    blocks = {p.parent.name: (yaml.safe_load(p.read_text(encoding="utf-8")) or {}).get("semantic")
              for p in sorted(CASES.glob("*/expected.yaml"))}
    return {name: block for name, block in blocks.items() if block is not None}


def semantic_problems(cases: dict[str, dict]) -> list[str]:
    out, seen = [], {}
    for name, block in cases.items():
        for key in ("planted", "rubric", "expected_fix"):
            if not isinstance(block.get(key), str) or not block[key].strip():
                out.append(f"{name}: semantic.{key} is missing or empty")
        if block.get("severity") not in (3, 4, 5):
            out.append(f"{name}: semantic.severity must be 3, 4 or 5")
        ident = str(block.get("finding_id"))
        if not re.fullmatch(r"REV-SEM-[A-Z]+", ident):
            out.append(f"{name}: semantic.finding_id must look like REV-SEM-A")
        if ident in seen:
            out.append(f"{name}: {ident} is already used by {seen[ident]}")
        seen[ident] = name
    return out


def main() -> None:
    if not README.is_file():
        print(f"missing: {README}", file=sys.stderr)
        sys.exit(1)
    on_disk = {
        p.name
        for p in CASES.iterdir()
        if p.is_dir() and (p / "expected.yaml").is_file()
    }
    listed = documented()
    if on_disk != listed:
        extra = on_disk - listed
        missing = listed - on_disk
        if extra:
            print(f"cases not in README: {sorted(extra)}", file=sys.stderr)
        if missing:
            print(f"README cases missing: {sorted(missing)}", file=sys.stderr)
        sys.exit(1)
    semantic = semantic_cases()
    problems = semantic_problems(semantic)
    if problems:
        print("\n".join(problems), file=sys.stderr)
        sys.exit(1)
    print(f"ok: {len(on_disk)} review cases synced with README, {len(semantic)} semantic blocks well formed")


if __name__ == "__main__":
    import cli_help

    cli_help.show(__doc__)
    main()
