"""Only the home page shows the repo's build number (ARD-CN, ARD-CX, reader design DSGN-N-F)."""

from __future__ import annotations

import re
from pathlib import Path

from checks.frontmatter import Finding

HTML_REL = "docs/book/html"
VERSION_FILE = "build-version.txt"
HOME = "index.html"
# The footer form the builder prints; prose that mentions a build does not match.
PRINTED = re.compile(r"· build \d+</")


def check_build_version(repo_root: Path) -> list[Finding]:
    out_dir = repo_root / HTML_REL
    if not out_dir.is_dir():
        return []
    version_file = out_dir / VERSION_FILE
    try:
        number = int(version_file.read_text(encoding="utf-8").strip())
    except (OSError, ValueError):
        return [Finding("build_version", str(version_file), "missing or not a number; run tools/build_sdd_site.py")]
    findings = []
    home = out_dir / HOME
    if home.is_file() and f"build {number}<" not in home.read_text(encoding="utf-8"):
        findings.append(Finding("build_version", str(home), f"page does not show `build {number}`; rebuild the site"))
    findings += [
        Finding("build_version", str(page), "only the home page prints the build number; rebuild the site")
        for page in sorted(out_dir.rglob("*.html"))
        if page != home and PRINTED.search(page.read_text(encoding="utf-8"))
    ]
    return findings
