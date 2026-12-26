#!/usr/bin/env python3
"""Per-repo build number for generated HTML (parent ARD-CN).

Every build of the site or the reader adds 1. Only the home page prints the
number (ARD-CX): on every page it made all pages conflict when two rebuilt
branches merged. The number lives beside the pages, separate from the skill
bundle version (ARD-CK). A check or a CI rebuild passes --no-bump and keeps it.
"""

from __future__ import annotations

import os
from pathlib import Path

# Which project is built, and where its pages go. The default is the repo this
# script sits in, with the pages under docs/book/html. build_sdd_site.py
# --root/--out sets these two variables to build another project's specs, or to
# write the pages outside the project. The site builder and the reader both
# take their paths from here.
ROOT = Path(os.environ.get("SDD_SITE_ROOT") or Path(__file__).resolve().parents[1]).resolve()
OUT = Path(os.environ.get("SDD_SITE_OUT") or ROOT / "docs/book/html").resolve()
FILE = OUT / "build-version.txt"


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
    """Text printed on the home page; the build_version check looks for it."""
    return f"build {current()}"
