#!/usr/bin/env python3
"""Assert every fixtures/neg/<name>/ tree triggers at least one TST-B finding."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "skills/spec-organize/tests/fixtures/neg"
TESTS = ROOT / "skills/spec-organize/tests"
sys.path.insert(0, str(TESTS))

from checks.change_log import check_change_log  # noqa: E402
from checks.collision import check_collision  # noqa: E402
from checks.decision_log import check_decision_log  # noqa: E402
from checks.frontmatter import check_frontmatter  # noqa: E402
from checks.ids import check_feature_ids, check_ids  # noqa: E402
from checks.index_book import check_index_book  # noqa: E402
from checks.no_commit import check_no_commit_tree  # noqa: E402
from checks.paths import check_committed_path  # noqa: E402
from checks.sections import check_ownership, check_sections  # noqa: E402
from checks.struck_links import check_strikethrough, check_struck_links  # noqa: E402
from checks.test_trace import check_test_trace_tree  # noqa: E402
from checks.parent_complete import check_parent_complete  # noqa: E402
from checks.size import check_size  # noqa: E402
from checks.paired_html import check_paired_html  # noqa: E402
from checks.refs import check_refs  # noqa: E402
from checks.audience_authority import check_audience_authority  # noqa: E402
from checks.open_questions import check_open_questions  # noqa: E402
from checks.anchors import check_anchors  # noqa: E402
from checks.code_citation_base import check_code_citation_base  # noqa: E402
from checks.impl_tasks import check_impl_tasks  # noqa: E402
from checks.translation_banner import check_translation_banner  # noqa: E402
from checks.section_refs import check_section_refs  # noqa: E402
from checks.counts import check_counts  # noqa: E402
from checks.resolved_refs import check_answer_marks, check_resolved_refs  # noqa: E402
from checks.diagram_steps import check_diagram_steps  # noqa: E402
from checks.figures import check_figures  # noqa: E402
from checks.figure_tree import check_figure_tree  # noqa: E402
from checks.decision_deps import check_decision_deps  # noqa: E402
from checks.wording import check_wording  # noqa: E402

# neg folder name → (expected check id, runner)
CASES: list[tuple[str, str, object]] = [
    ("missing-frontmatter", "frontmatter", check_frontmatter),
    ("bad-filename", "paths", check_committed_path),
    ("stale-slug-no-frontmatter", "paths", check_committed_path),
    ("bad-frontmatter-key", "frontmatter", check_frontmatter),
    ("bad-index", "index_book", check_index_book),
    ("bad-index-dead-link", "index_book", check_index_book),
    ("no-commit-reference", "no_commit", check_no_commit_tree),
    ("bad-ids", "ids", check_ids),
    ("bad-decision-log", "decision_log", check_decision_log),
    ("bad-decision-log-order", "decision_log", check_decision_log),
    ("bad-change-log", "change_log", check_change_log),
    ("bad-sections", "sections", check_sections),
    ("bad-size", "size", check_size),
    ("bad-no-commit", "no_commit", check_no_commit_tree),
    ("collision-pair", "collision", check_collision),
    ("bad-parent-incomplete", "parent_complete", check_parent_complete),
    ("paired-html-stale", "paired_html_stale", check_paired_html),
    ("bad-audience", "audience_authority", check_audience_authority),
    ("bad-open-questions", "open_questions", check_open_questions),
    ("bad-open-questions-table", "open_questions", check_open_questions),
    ("dead-anchor", "anchors", check_anchors),
    ("unanchored-citation", "code_citation_base", check_code_citation_base),
    ("impl-task-no-done", "impl_tasks", check_impl_tasks),
    ("impl-blocks-one-way", "impl_tasks", check_impl_tasks),
    ("translation-no-banner", "translation_banner", check_translation_banner),
    ("stale-section-ref", "section_refs", check_section_refs),
    ("bad-tracker-counts", "counts", check_counts),
    ("stale-question-status", "resolved_refs", check_resolved_refs),
    ("stale-question-status-table", "resolved_refs", check_resolved_refs),
    ("diagram-step-mismatch", "diagram_steps", check_diagram_steps),
    ("figures/missing", "figures", check_figures),
    ("figures/badname", "figures", check_figures),
    ("figures/script", "figures", check_figures),
    ("figures/orphan", "figure_tree", check_figure_tree),
    ("bad-change-log-version", "change_log", check_change_log),
    ("bad-wording", "wording", check_wording),
    ("decision-deps", "decision_deps", check_decision_deps),
    ("ref-two-homes", "refs", check_refs),
    ("ref-bare-id", "refs", check_refs),
    ("ref-link-into-skill", "refs", check_refs),
    ("id-defined-twice", "ids", check_feature_ids),
    ("id-defined-nowhere", "ids", check_feature_ids),
    ("requirement-not-in-design", "test_trace", check_test_trace_tree),
    ("struck-decision-link", "struck_ard_link", check_struck_links),
    ("struck-body-text", "strikethrough", check_strikethrough),
    ("unknown-owner", "ownership", check_ownership),
    ("wrong-type-folder", "paths", check_committed_path),
    ("answer-without-mark", "answer_mark", check_answer_marks),
]


def _run_case(name: str, check: str, fn) -> list:
    base = FIX / name
    if not base.is_dir():
        return [f"missing fixture dir {name}"]
    if fn in (check_paired_html, check_figure_tree, check_wording, check_decision_deps):
        findings = fn(base)
        return [] if any(f.check == check for f in findings) else [f"{name}: no {check} finding"]
    if fn is check_index_book:
        findings = fn(base)
        return [] if any(f.check == check for f in findings) else [f"{name}: no {check} finding"]
    if fn is check_parent_complete:
        for feat in (base / "docs" / "features").iterdir():
            if feat.is_dir():
                findings = fn(feat)
                if any(f.check == check for f in findings):
                    return []
        return [f"{name}: no {check} finding"]
    if fn in (check_no_commit_tree, check_collision, check_refs, check_feature_ids, check_test_trace_tree, check_struck_links):
        root = base / "docs" / "features"
        if not root.is_dir():
            return [f"{name}: missing docs/features"]
        findings = fn(root)
        return [] if any(f.check == check for f in findings) else [f"{name}: no {check} finding"]
    findings = []
    for path in base.rglob("*.md"):
        if path.name.startswith("._"):
            continue
        text = path.read_text(encoding="utf-8")
        findings.extend(fn(path, text) if fn is not check_committed_path else fn(path))
    if any(f.check == check for f in findings):
        return []
    return [f"{name}: no {check} finding"]


def main() -> None:
    errors: list[str] = []
    for name, check, fn in CASES:
        errors.extend(_run_case(name, check, fn))
    if errors:
        for e in errors:
            print(e, file=sys.stderr)
        sys.exit(1)
    print(f"ok: {len(CASES)} neg fixtures")


if __name__ == "__main__":
    import cli_help

    cli_help.show(__doc__)
    main()
