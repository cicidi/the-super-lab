#!/usr/bin/env python3
"""Run TST-B mechanical checks on a docs/features tree."""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path[:0] = [str(TOOLS.parent / "skills/spec-organize/tests"), str(TOOLS)]

from build_version import current_repo  # noqa: E402
from checks.book import check_book  # noqa: E402
from checks.build_version import check_build_version  # noqa: E402
from checks.publish_nav import check_publish_nav  # noqa: E402
from checks.registry_provenance import check_registry_provenance  # noqa: E402
from checks.test_trace import check_test_trace  # noqa: E402
from checks.frontmatter import Finding  # noqa: E402
from checks.collision import check_collision  # noqa: E402
from checks.figure_tree import check_figure_tree  # noqa: E402
from checks.index_book import check_index_book  # noqa: E402
from checks.no_commit import check_no_commit_tree  # noqa: E402
from checks.parent_complete import check_parent_complete  # noqa: E402
from checks.paired_html import check_paired_html  # noqa: E402
from checks.refs import check_refs  # noqa: E402
from checks.research import check_research_feature, is_research_feature  # noqa: E402
from checks.runners import run_file  # noqa: E402
from checks.struck_links import check_struck_links  # noqa: E402
from checks.decision_deps import check_decision_deps  # noqa: E402
from checks.wording import check_wording  # noqa: E402

# No grandfathered paths: the standard applies to every committed document (IMPL-M).
EXEMPT: set[Path] = set()

# Slug pairs allowed: tracked for rename, or a name the user chose (research, its ARD-X)
COLLISION_ALLOW = {frozenset({"delivery-pipeline", "pipeline"}), frozenset({"research", "youtube-research"})}


def _filter_collision(findings: list) -> list:
    out = []
    for f in findings:
        if f.check != "collision":
            out.append(f)
            continue
        m = re.match(r"feature `([^`]+)` vs `([^`]+)`", f.message)
        if m and frozenset(m.groups()) in COLLISION_ALLOW:
            continue
        out.append(f)
    return out


def _repo_of(target: Path) -> Path:
    """The folder that holds the target's `docs/features`; the tree checks look at that repository (ARD-DU)."""
    path = target.resolve()
    return next((p for p in path.parents if path.is_relative_to(p / "docs/features")), current_repo())


def _inside(path: Path) -> tuple[str, ...]:
    """The folders of a path inside its project. The project itself may stand under a folder named raw."""
    whole = Path(os.path.abspath(path)).as_posix()  # not resolve(): a link may point out of the project
    return Path(whole.rpartition("/docs/features/")[2]).parts


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    flags = {a for a in sys.argv[1:] if a.startswith("-")}
    if "--help" in flags or "-h" in flags:
        print("usage: run_spec_checks.py [--summary] [docs/features/path]")
        print("  Without a path: docs/features of the repository of the current folder")
        print("  Per-file: frontmatter, paths, sections, decision_log, change_log, ids, size")
        print("  Tree (under docs/features/): collision, index_book, no_commit, refs; parent five-doc when linting a feature root")
        print("  Research features (proposal/synthesis/judgment-log/...): evidence ids, RQ coverage, no mixed type names")
        sys.exit(0)
    summary_only = "--summary" in flags
    target = Path(args[0]) if args else current_repo() / "docs/features"
    if not target.exists():
        print(f"missing: {target}", file=sys.stderr)
        sys.exit(1)
    findings = []
    root = _repo_of(target)
    features_root = root / "docs/features"
    if "docs/features" in target.as_posix():
        if features_root.is_dir():
            findings.extend(_filter_collision(check_collision(features_root)))
            findings.extend(check_no_commit_tree(features_root))
            findings.extend(check_refs(features_root))  # the whole tree, whatever the target: a REF id is unique in it
        if root == TOOLS.parent or (root / "docs/INDEX.md").is_file():  # another repository may keep no index
            findings.extend(check_index_book(root))
        findings.extend(check_book(root))
        findings.extend(check_build_version(root))
        findings.extend(check_publish_nav(root))
        findings.extend(check_paired_html(root))
        findings.extend(check_test_trace(root / "docs/features/spec-driven-development"))
        findings.extend(check_struck_links(root / "docs/features/spec-driven-development"))
        findings.extend(check_registry_provenance(root))
        findings.extend(check_figure_tree(root))
        findings.extend(check_wording(root))
        findings.extend(check_decision_deps(root))
    findings.extend(check_parent_complete(target))  # parent only; relative paths ok
    # Research features under the target, the target itself included (research-standard design).
    for feature in [target, *sorted(p for p in target.rglob("*") if p.is_dir())] if target.is_dir() else []:
        if "raw" not in _inside(feature) and is_research_feature(feature):
            findings.extend(check_research_feature(feature))
    for path in [target] if target.is_file() else sorted(target.rglob("*.md")):
        inside = _inside(path)
        if path.name.startswith("._") or "raw" in inside or ".scratch" in inside:
            continue
        if path.resolve() in EXEMPT:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            findings.append(Finding("encoding", str(path), "not utf-8"))
            continue
        findings.extend(run_file(path, text))
    nice = [f for f in findings if getattr(f, "level", "must") == "nice"]
    findings = [f for f in findings if getattr(f, "level", "must") != "nice"]
    if summary_only:
        print(len(findings))
    else:
        for f in findings:
            print(f"{f.check}\t{f.path}\t{f.message}")
        for f in nice:
            print(f"nice\t{f.check}\t{f.path}\t{f.message}")
        print(f"\n# findings: {len(findings)}")
        print(f"# nice: {len(nice)}")
    sys.exit(1 if findings else 0)


if __name__ == "__main__":
    import cli_help

    cli_help.show(__doc__)
    main()
