#!/usr/bin/env python3
"""Run TST-B mechanical checks on a docs/features tree.

  python3 tools/run_spec_checks.py [--summary] [docs/features/<path>]
  python3 tools/run_spec_checks.py --ready docs/features/<f>/

Without a path it reads docs/features of the repository of the current folder. Every document below the path is
checked on its own; what needs the whole repository (names, INDEX, ids, requirements, links to struck decisions)
is checked in all of docs/features, whatever the path. One line per finding: check id, path, message. A line that
starts with `nice` is a reminder. `--summary` prints the number of findings only. Exit 1 when there is a finding.

--ready says whether the test-plan and the impl-plan of a feature may be written (Downstream). It names every
question marked blocking in the feature and in the sub-features below it, every document that is missing, and each
of the five items (limits, preferences, time, resources, tools) that `## Resources Needed` of the PRD leaves out.
A PRD or decision-history that stands in the feature above a sub-feature counts. An item that says UNKNOWN is
named and does not stop it. Exit 1 when something stops it.
Whether the design says enough to build from (PIPE-E-C) stays a judgment.
"""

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
from checks.test_trace import check_test_trace_tree  # noqa: E402
from checks.frontmatter import Finding  # noqa: E402
from checks.collision import check_collision  # noqa: E402
from checks.doc_types import RESEARCH_REQUIRED_TYPES  # noqa: E402
from checks.figure_tree import check_figure_tree  # noqa: E402
from checks.ids import check_feature_ids  # noqa: E402
from checks.index_book import check_index_book  # noqa: E402
from checks.no_commit import check_no_commit_tree  # noqa: E402
from checks.open_questions import blocking_questions  # noqa: E402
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


# The five items of `## Resources Needed` (PIPE-E-B), in English and Chinese.
ITEMS = {
    "Limits": "limits?|限制", "Preferences": "preferences?|偏好", "Time": "time|时间",
    "Resources": "resources?|资源", "Tools": "tools?|工具",
}


def _items(needs: str) -> dict[str, str]:
    """item -> the first word stated for it. The label stands at the start of a line, a cell or a sentence, as in
    `- **Limits.** one`, `| 工具（tools） | git |`; the text follows on that line or indented on the next."""
    label = rf"[ \t*-]*(?:{'|'.join(ITEMS.values())})(?:[(（][^)）\n]*[)）])?[ \t*]*[：:]"  # the next item is no text of this one
    found = {item: re.search(rf"(?im)(?:^|[|。.;；])[ \t*-]*(?:{words})(?:[(（][^)）\n]*[)）])?[ \t*]*[：:|.。]"
                             rf"[ \t*]*(?:\n(?!{label})[ \t]+[*-]?[ \t]*)?([^\s*|]+)", needs) for item, words in ITEMS.items()}
    return {item: m[1] for item, m in found.items() if m}


def _documents(feature: Path, kind: str) -> list[Path]:
    """The documents of one type. A sub-feature without a PRD or a decision-history has those of the feature above it."""
    found = sorted((feature / kind).glob(f"{feature.name}-{kind}*.md"))
    above = feature.parent.parent
    if found or kind not in ("prd", "decision-history") or above.parent.name != "features":
        return found
    return _documents(above, kind)


def ready(feature: Path) -> tuple[list[tuple[Path, str]], list[str]]:
    """(path, what is missing) for each thing that stops Downstream, and the items of Resources Needed that say UNKNOWN."""
    kinds = RESEARCH_REQUIRED_TYPES if is_research_feature(feature) else ("prd", "design", "decision-history")
    documents = {kind: _documents(feature, kind) for kind in kinds}
    stops = [(path, f"{ident} is marked blocking: {question}; ask its owner, write the answer in the table and set Blocking to `no`")
             for path, ident, question in blocking_questions(feature)]
    stops += [(feature / kind, f"there is no {kind}; write it with spec-write first") for kind in kinds if not documents[kind]]
    stated = _items("\n".join(
        section
        for path in documents[kinds[0]]
        for section in re.findall(r"(?ms)^## Resources Needed[ \t]*$(.*?)(?=^## |\Z)", path.read_text(encoding="utf-8"))
    ))
    stops += [(documents[kinds[0]][0], f"`## Resources Needed` has no line `{item}: …`; ask the user when the text does not say it, and write `not apply` when it does not apply")
              for item in ITEMS if documents[kinds[0]] and item not in stated]
    return stops, [item for item, text in stated.items() if "UNKNOWN" in text]


def _print_ready(feature: Path) -> None:
    if not feature.is_dir() or feature.parent.name != "features":
        sys.exit(f"{feature} is not the folder of a feature. Give docs/features/<f>/, or docs/features/<f>/features/<sub>/ for a sub-feature.")
    stops, unknown = ready(feature)
    for path, why in stops:
        print(f"ready\t{path}\t{why}")
    if unknown:
        print(f"# still UNKNOWN in Resources Needed: {', '.join(unknown)}; ask the user when nobody has asked yet")
    print(f"\n# not ready: {len(stops)}" if stops else "# ready: check by reading that the design states the interfaces and boundaries needed to build it (PIPE-E-C)")
    sys.exit(1 if stops else 0)


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    flags = {a for a in sys.argv[1:] if a.startswith("-")}
    summary_only = "--summary" in flags
    target = Path(args[0]) if args else current_repo() / "docs/features"
    if "--ready" in flags:
        _print_ready(target.resolve())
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
            findings.extend(check_feature_ids(features_root))
            findings.extend(check_test_trace_tree(features_root))
            findings.extend(check_struck_links(features_root))
        if root == TOOLS.parent or (root / "docs/INDEX.md").is_file():  # another repository may keep no index
            findings.extend(check_index_book(root))
        findings.extend(check_book(root))
        findings.extend(check_build_version(root))
        findings.extend(check_publish_nav(root))
        findings.extend(check_paired_html(root))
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
        if path.name.startswith("._") or "raw" in inside or ".scratch" in inside or not path.is_file():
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
