"""The documents of this method are called "spec", never by the Chinese word for it (ARD-DN).

The site is generated from the markdown, so only markdown is read. Raw notes are not
committed, and test folders hold bad examples and model output, so both are left out.
Only the-super-lab itself is read: elsewhere the word can mean the data of a product.
"""

from __future__ import annotations

from pathlib import Path

from checks.frontmatter import Finding

_WORD = "规格"
_TREES = ("docs/features", "skills", "import-skills", "personal-skills")
_SKIP = {"raw", "tests"}


def check_wording(repo_root: Path) -> list[Finding]:
    if not (repo_root / "skills/spec-organize/SPEC-STANDARD.md").is_file():
        return []
    findings: list[Finding] = []
    for tree in _TREES:
        for path in sorted((repo_root / tree).rglob("*.md")):
            if not path.is_file() or _SKIP & set(path.relative_to(repo_root).parts) or path.name.startswith("._"):
                continue
            for number, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                if _WORD in line:
                    findings.append(Finding("wording", f"{path}:{number}", f"write spec, not `{_WORD}`"))
    return findings
