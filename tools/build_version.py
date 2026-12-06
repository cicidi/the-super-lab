#!/usr/bin/env python3
"""Per-repo build number for generated HTML (parent ARD-CN).

Every build of the site or the reader adds 1 and prints the number on each
page. The number lives beside the pages, separate from the skill bundle
version (ARD-CK). A check or a CI rebuild passes --no-bump and keeps it.
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILE = ROOT / "docs/book/html/build-version.txt"


def current() -> int:
    """The committed build number; 0 before the first build."""
    try:
        return int(FILE.read_text(encoding="utf-8").strip())
    except (OSError, ValueError):
        return 0


def bump() -> int:
    number = current() + 1
    FILE.parent.mkdir(parents=True, exist_ok=True)
    FILE.write_text(f"{number}\n", encoding="utf-8")
    return number


def label() -> str:
    """Text printed on every page; the build_version check looks for it."""
    return f"build {current()}"
