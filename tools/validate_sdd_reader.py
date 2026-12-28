#!/usr/bin/env python3
"""Smoke-check spec-driven-development-reader.html after build (DSGN-N deliverable)."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
READER = ROOT / "docs/book/html/spec-driven-development/spec-driven-development-reader.html"

REQUIRED_PANELS = (
    "p-prd",
    "p-design",
    "p-impl",
    "p-test",
    "p-dh",
    "c-pipeline",
    "c-standard",
)

REQUIRED_SNIPPETS = (
    "<!-- SDD reader",
    "SDD reader ·",
    "SPEC-HTML-STANDARD",
    "mermaid.min.js",
    "Human-readable spec",
    'id="p-prd"',
    "Canonical:",
    "document-standard-prd-spec-reader-html.md",
    "document-standard-design-spec-reader-html.md",
)


def main() -> None:
    if not READER.is_file():
        print(f"missing: {READER}", file=sys.stderr)
        sys.exit(1)
    html = READER.read_text(encoding="utf-8")
    missing = [s for s in REQUIRED_SNIPPETS if s not in html]
    for pid in REQUIRED_PANELS:
        if f'id="{pid}"' not in html:
            missing.append(f"panel {pid}")
    ids = re.findall(r'\bid="([^"]+)"', html)
    missing += sorted({f"duplicate id {i}" for i in ids if ids.count(i) > 1})
    for href in re.findall(r'href="([^"#][^"]*)"', html):
        if href.startswith(("http://", "https://", "mailto:")):
            continue
        if not (READER.parent / href.split("#", 1)[0]).exists():
            missing.append(f"dead link {href}")
    if missing:
        for m in missing:
            print(f"missing in reader: {m}", file=sys.stderr)
        sys.exit(1)
    print(f"ok: {READER.relative_to(ROOT)} ({READER.stat().st_size} bytes)")


if __name__ == "__main__":
    import cli_help

    cli_help.show(__doc__)
    main()
