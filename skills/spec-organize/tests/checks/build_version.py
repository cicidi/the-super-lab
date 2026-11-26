"""Every generated HTML page shows the repo's build number (ARD-CN, reader design DSGN-N-F)."""

from __future__ import annotations

from pathlib import Path

from checks.frontmatter import Finding

HTML_REL = "docs/book/html"
VERSION_FILE = "build-version.txt"


def check_build_version(repo_root: Path) -> list[Finding]:
    out_dir = repo_root / HTML_REL
    if not out_dir.is_dir():
        return []
    version_file = out_dir / VERSION_FILE
    try:
        number = int(version_file.read_text(encoding="utf-8").strip())
    except (OSError, ValueError):
        return [Finding("build_version", str(version_file), "missing or not a number; run tools/build_sdd_site.py")]
    want = f"build {number}<"
    return [
        Finding("build_version", str(page), f"page does not show `build {number}`; rebuild the site")
        for page in sorted(out_dir.rglob("*.html"))
        if want not in page.read_text(encoding="utf-8")
    ]
