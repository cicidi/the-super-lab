"""TST-B: mechanical checks vs fixtures."""

import subprocess
import sys
from pathlib import Path

import pytest

from checks.change_log import check_change_log
from checks.collision import check_collision
from checks.index_book import check_index_book
from checks.parent_complete import check_parent_complete
from checks.decision_log import check_decision_log
from checks.frontmatter import check_frontmatter
from checks.ids import check_ids
from checks.paths import check_committed_path
from checks.sections import check_sections
from checks.size import check_size

ROOT = Path(__file__).resolve().parent
FIX = ROOT / "fixtures"


def test_neg_missing_frontmatter():
    p = FIX / "neg" / "missing-frontmatter" / "bad-entry.md"
    assert any(f.check == "frontmatter" for f in check_frontmatter(p))


def test_neg_bad_filename():
    p = (
        FIX
        / "neg"
        / "bad-filename"
        / "docs"
        / "features"
        / "demo"
        / "design"
        / "wrong-name.md"
    )
    assert any(f.check == "paths" for f in check_committed_path(p))


def test_neg_bad_ids():
    p = (
        FIX / "neg" / "bad-ids" / "docs" / "features" / "demo" / "prd" / "demo-prd.md"
    )
    assert any(f.check == "ids" for f in check_ids(p))


def test_neg_bad_decision_log():
    p = (
        FIX
        / "neg"
        / "bad-decision-log"
        / "docs"
        / "features"
        / "demo"
        / "decision-history"
        / "demo-decision-history.md"
    )
    assert any(f.check == "decision_log" for f in check_decision_log(p))


def test_pos_sdd_parent_design():
    repo = ROOT.parents[2]
    p = repo / "docs/features/spec-driven-development/design/spec-driven-development-design.md"
    assert not check_frontmatter(p)
    assert not check_committed_path(p)


def test_pos_sdd_test_plan_sections():
    repo = ROOT.parents[2]
    p = repo / "docs/features/spec-driven-development/test-plan/spec-driven-development-test-plan.md"
    assert not check_sections(p)


def test_pos_sdd_parent_five_docs():
    repo = ROOT.parents[2]
    p = repo / "docs/features/spec-driven-development"
    assert not check_parent_complete(p)


def test_pos_sdd_decision_history():
    repo = ROOT.parents[2]
    p = repo / "docs/features/spec-driven-development/decision-history/spec-driven-development-decision-history.md"
    assert not check_decision_log(p)
    assert not check_sections(p)


def test_neg_collision_fixture():
    root = FIX / "neg" / "collision-pair" / "docs" / "features"
    assert any(f.check == "collision" for f in check_collision(root))


def test_neg_index_dead_link(tmp_path):
    docs = tmp_path / "docs"
    target = "features/demo/prd/demo-prd.md"
    missing = "features/other/prd/other-prd.md"
    (docs / target).parent.mkdir(parents=True)
    (docs / target).write_text("# Demo\n", encoding="utf-8")
    (docs / "INDEX.md").write_text(
        f"[Demo]({target})\n[Other]({missing})\n", encoding="utf-8"
    )

    findings = check_index_book(tmp_path)
    assert [(f.check, f.path, f.message) for f in findings] == [
        ("index_book", "docs/INDEX.md", f"dead link: {missing}")
    ]


def test_pos_sdd_index_book():
    repo = ROOT.parents[2]
    assert not check_index_book(repo)


@pytest.mark.parametrize("fragment", ["", "#overview"])
def test_index_target_file_with_optional_fragment(tmp_path, fragment):
    repo = ROOT.parents[2]
    target = Path("features/demo/prd/demo-prd.md")
    docs = tmp_path / "docs"
    (docs / target).parent.mkdir(parents=True)
    (docs / "INDEX.md").write_text(f"[Demo]({target}{fragment})\n", encoding="utf-8")

    def index_findings():
        result = subprocess.run(
            [sys.executable, str(repo / "tools/run_spec_checks.py"), "docs/features/demo"],
            cwd=tmp_path,
            capture_output=True,
            text=True,
        )
        assert result.returncode in (0, 1), result.stderr
        return [line for line in result.stdout.splitlines() if line.startswith("index_book\t")]

    assert index_findings() == [f"index_book\tdocs/INDEX.md\tdead link: {target}"]
    (docs / target).write_text("## Overview\n", encoding="utf-8")
    assert index_findings() == []


def test_must_registry_coverage_script():
    repo = ROOT.parents[2]
    r = subprocess.run(
        [sys.executable, str(repo / "tools/must_registry_coverage.py")],
        cwd=repo,
        capture_output=True,
        text=True,
    )
    assert r.returncode == 0, r.stdout + r.stderr


def _doc(tmp_path, rel, doc_type=None):
    p = tmp_path / "docs" / "features" / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    front = f"---\nfeature: pay\ntype: {doc_type}\nstate: draft\n---\n" if doc_type else ""
    p.write_text(front + "# Doc\n", encoding="utf-8")
    return p


def test_paths_wrong_feature_prefix_flagged(tmp_path):
    p = _doc(tmp_path, "pay/prd/shop-prd.md", "prd")
    assert any(f.check == "paths" for f in check_committed_path(p))


def test_paths_wrong_type_flagged(tmp_path):
    p = _doc(tmp_path, "pay/prd/pay-design.md", "prd")
    assert any(f.check == "paths" for f in check_committed_path(p))


def test_paths_numbered_noun_part_flagged(tmp_path):
    p = _doc(tmp_path, "pay/design/pay-design-01-auth.md", "design")
    assert any(f.check == "paths" for f in check_committed_path(p))


def test_paths_prd_aspect_part_ok(tmp_path):
    assert not check_committed_path(_doc(tmp_path, "pay/prd/pay-prd-refunds.md", "prd"))


def test_paths_decision_history_sequence_part_ok(tmp_path):
    p = _doc(tmp_path, "pay/decision-history/pay-decision-history-01-launch.md", "decision-history")
    assert not check_committed_path(p)


def _cite(tmp_path, rel, target):
    """Write a design doc in the same feature that links to `target` (DSGN-B)."""
    p = _doc(tmp_path, rel, "design")
    p.write_text(p.read_text(encoding="utf-8") + f"\nSee [notes]({target}).\n", encoding="utf-8")
    return p


def test_paths_supporting_file_ok(tmp_path):
    _cite(tmp_path, "pay/design/pay-design.md", "stripe-api-notes.md")
    assert not check_committed_path(_doc(tmp_path, "pay/design/stripe-api-notes.md"))


def test_paths_supporting_file_with_type_word_ok(tmp_path):
    # Negative control: the name looks like an entry (`...-design-guide.md`), but no
    # committed `type:` in frontmatter and a citing doc make it supporting (DSGN-B).
    _cite(tmp_path, "pay/design/pay-design.md", "./google-api-design-guide.md#intro")
    p = _doc(tmp_path, "pay/design/google-api-design-guide.md")
    assert not check_committed_path(p)


def test_run_file_supporting_file_clean(tmp_path):
    from checks.runners import run_file

    _cite(tmp_path, "pay/design/pay-design.md", "stripe-api-notes.md")
    p = _doc(tmp_path, "pay/design/stripe-api-notes.md")
    assert run_file(p, p.read_text(encoding="utf-8")) == []


def test_run_file_supporting_file_keeps_folder_size_cap(tmp_path):
    from checks.runners import run_file

    _cite(tmp_path, "pay/design/pay-design.md", "stripe-api-notes.md")
    p = tmp_path / "docs" / "features" / "pay" / "design" / "stripe-api-notes.md"
    p.write_text("line\n" * 1001, encoding="utf-8")
    assert [f.check for f in run_file(p, p.read_text(encoding="utf-8"))] == ["size"]


def test_uncited_stale_slug_without_frontmatter_is_document(tmp_path):
    # Regression: a wrongly named doc with no `type:` and no citing doc is not
    # supporting; it is flagged by paths and checked as a document (DSGN-B).
    from checks.paths import is_supporting_file
    from checks.runners import run_file

    _doc(tmp_path, "demo/prd/demo-prd.md", "prd")
    p = _doc(tmp_path, "demo/prd/olddemo-prd.md")
    assert not is_supporting_file(p)
    assert any(f.check == "paths" for f in check_committed_path(p))
    checks = {f.check for f in run_file(p, p.read_text(encoding="utf-8"))}
    assert {"paths", "frontmatter"} <= checks


def test_supporting_file_cited_from_other_feature_not_counted(tmp_path):
    _cite(tmp_path, "shop/design/shop-design.md", "../../pay/design/stripe-api-notes.md")
    p = _doc(tmp_path, "pay/design/stripe-api-notes.md")
    assert any(f.check == "paths" for f in check_committed_path(p))


def test_supporting_file_cited_only_from_raw_notes_flagged(tmp_path):
    # A citer under raw/ is a note, not a committed document (DSGN-B).
    _doc(tmp_path, "pay/design/pay-design.md", "design")
    notes = tmp_path / "docs" / "features" / "pay" / "raw" / "notes.md"
    notes.parent.mkdir(parents=True, exist_ok=True)
    notes.write_text("See [n](../design/stripe-api-notes.md).\n", encoding="utf-8")
    p = _doc(tmp_path, "pay/design/stripe-api-notes.md")
    assert any(f.check == "paths" for f in check_committed_path(p))


def test_supporting_file_cited_from_sub_feature_not_counted(tmp_path):
    _cite(tmp_path, "pay/features/refund/design/refund-design.md", "../../../design/stripe-api-notes.md")
    p = _doc(tmp_path, "pay/design/stripe-api-notes.md")
    assert any(f.check == "paths" for f in check_committed_path(p))


def test_neg_stale_slug_no_frontmatter():
    p = FIX / "neg" / "stale-slug-no-frontmatter" / "docs" / "features" / "demo" / "prd" / "olddemo-prd.md"
    assert any(f.check == "paths" for f in check_committed_path(p))


def test_canonical_name_without_frontmatter_is_document(tmp_path):
    from checks.runners import run_file

    p = _doc(tmp_path, "pay/design/pay-design.md")
    assert any(f.check == "frontmatter" for f in run_file(p, p.read_text(encoding="utf-8")))


def _impl_plan(tmp_path, body):
    p = tmp_path / "docs" / "features" / "pay" / "impl-plan" / "pay-impl-plan.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("---\nfeature: pay\ntype: impl-plan\nstate: draft\n---\n" + body, encoding="utf-8")
    return p


def _task(ident, deps, blocks):
    return f"\n## {ident} — t\n\n**依赖：** {deps}。**挡住：** {blocks}。\n\n完成标准：ok。\n"


def test_impl_edges_two_way_ok(tmp_path):
    from checks.impl_tasks import check_impl_tasks

    body = _task("IMPL-A", "无", "IMPL-B 的语义部分、IMPL-C") + _task("IMPL-B", "IMPL-A", "无")
    body += _task("IMPL-C", "无；报告部分还依赖 IMPL-A", "无")
    assert check_impl_tasks(_impl_plan(tmp_path, body)) == []


def test_impl_blocks_without_depends_flagged(tmp_path):
    from checks.impl_tasks import check_impl_tasks

    body = _task("IMPL-A", "无", "IMPL-B") + _task("IMPL-B", "无", "无")
    msgs = [f.message for f in check_impl_tasks(_impl_plan(tmp_path, body))]
    assert msgs == ["IMPL-A blocks IMPL-B, but IMPL-B Depends on does not name IMPL-A"]


def test_impl_depends_without_blocks_flagged(tmp_path):
    from checks.impl_tasks import check_impl_tasks

    body = _task("IMPL-A", "无", "无") + _task("IMPL-B", "IMPL-A", "无")
    msgs = [f.message for f in check_impl_tasks(_impl_plan(tmp_path, body))]
    assert msgs == ["IMPL-B depends on IMPL-A, but IMPL-A Blocks does not name IMPL-B"]


def _task_en(ident, deps, blocks):
    return f"\n## {ident} — t\n\nDepends on: {deps}. **Blocks:** {blocks}.\n\nDone when: ok.\n"


def test_impl_edges_english_labels(tmp_path):
    from checks.impl_tasks import check_impl_tasks

    ok = _task_en("IMPL-A", "none", "IMPL-B") + _task_en("IMPL-B", "IMPL-A", "none")
    assert check_impl_tasks(_impl_plan(tmp_path, ok)) == []
    bad = _task_en("IMPL-A", "none", "IMPL-B") + _task_en("IMPL-B", "none", "none")
    msgs = [f.message for f in check_impl_tasks(_impl_plan(tmp_path, bad))]
    assert msgs == ["IMPL-A blocks IMPL-B, but IMPL-B Depends on does not name IMPL-A"]


def test_impl_id_followed_by_cjk_matches(tmp_path):
    from checks.impl_tasks import check_impl_tasks

    body = _task("IMPL-A", "无", "IMPL-B的语义部分") + _task("IMPL-B", "无", "无")
    msgs = [f.message for f in check_impl_tasks(_impl_plan(tmp_path, body))]
    assert msgs == ["IMPL-A blocks IMPL-B, but IMPL-B Depends on does not name IMPL-A"]


def test_neg_impl_blocks_one_way():
    from checks.impl_tasks import check_impl_tasks

    p = FIX / "neg/impl-blocks-one-way/docs/features/demo/impl-plan/demo-impl-plan.md"
    assert any("blocks IMPL-B" in f.message for f in check_impl_tasks(p))


def test_impl_missing_depends_or_blocks_line_flagged(tmp_path):
    """MUST-K: every IMPL names its dependency and what it blocks (write 无 when none)."""
    from checks.impl_tasks import check_impl_tasks

    body = "## IMPL-A — x\n\n**Verify:** ok.\n\n## IMPL-B — y\n\n**依赖：** 无。\n\n**Verify:** ok.\n"
    msgs = [f.message for f in check_impl_tasks(_impl_plan(tmp_path, body))]
    assert "IMPL-A needs a **Depends on:** line (write none if there is none)" in msgs
    assert "IMPL-A needs a **Blocks:** line (write none if there is none)" in msgs
    assert "IMPL-B needs a **Blocks:** line (write none if there is none)" in msgs


def test_registry_provenance_splits_check_lists(tmp_path):
    from checks.registry_provenance import STANDARD_REL, check_registry_provenance

    tests = tmp_path / "skills/spec-organize/tests"
    (tests / "checks").mkdir(parents=True)
    for name in ("index_book", "anchors"):
        (tests / "checks" / f"{name}.py").write_text("", encoding="utf-8")
    standard = tmp_path / STANDARD_REL
    standard.parent.mkdir(parents=True)
    standard.write_text("# d\n", encoding="utf-8")
    (tests / "must_registry.yaml").write_text(
        "items:\n"
        "  - id: MUST-A\n    method: python\n    check: 'index_book,anchors'\n"
        "  - id: MUST-B\n    method: python\n    check: 'index_book, nope'\n",
        encoding="utf-8",
    )
    msgs = [f.message for f in check_registry_provenance(tmp_path)]
    assert msgs == ["MUST-B: no module checks/nope.py"]


def test_registry_provenance_reports_a_must_section_without_an_item(tmp_path):
    """A rule section that the scanner no longer reads must not leave the registry in silence (ARD-EL)."""
    from checks.registry_provenance import STANDARD_REL, check_registry_provenance

    (tmp_path / "skills/spec-organize/tests/checks").mkdir(parents=True)
    standard = tmp_path / STANDARD_REL
    standard.parent.mkdir(parents=True)
    standard.write_text(
        "## A (MUST)\n\n**One (MUST).** x\n\n## B (MUST, ARD-X)\n\ntext\n\n## Sub-problem ownership (MUST)\n\n## C\n", encoding="utf-8"
    )
    (tmp_path / "skills/spec-organize/tests/must_registry.yaml").write_text(
        f"items:\n  - id: MUST-A\n    source: {STANDARD_REL}:3\n    method: llm\n    check: ''\n", encoding="utf-8"
    )
    assert [f.message for f in check_registry_provenance(tmp_path)] == ["no registry item comes from section `B (MUST, ARD-X)`"]


def test_a_dead_link_in_a_supporting_file_is_reported(tmp_path):
    from checks.runners import run_file

    folder = tmp_path / "docs/features/demo/design"
    folder.mkdir(parents=True)
    (folder / "demo-design.md").write_text("---\nfeature: demo\ntype: design\n---\n[n](notes.md)\n", encoding="utf-8")
    notes = folder / "notes.md"
    notes.write_text("# N\n\n[gone](gone.md)\n", encoding="utf-8")
    assert [f.check for f in run_file(notes, notes.read_text(encoding="utf-8"))] == ["anchors"]


def test_parent_complete_skips_subfeature_and_accepts_relative_path(tmp_path, monkeypatch):
    """TST-N: a parent missing a type is flagged even via a relative path; a sub-feature
    with only a design is not (parent design DSGN-E)."""
    from checks.parent_complete import check_parent_complete

    parent = tmp_path / "docs/features/demo"
    for t in ("prd", "design", "impl-plan", "test-plan"):  # decision-history missing
        (parent / t).mkdir(parents=True)
        (parent / t / f"demo-{t}.md").write_text("x", encoding="utf-8")
    sub = parent / "features/sub/design"
    sub.mkdir(parents=True)
    (sub / "sub-design.md").write_text("x", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    msgs = [f.message for f in check_parent_complete(Path("docs/features/demo"))]
    assert msgs == ["missing directory `decision-history/`"]
    assert check_parent_complete(Path("docs/features/demo/features/sub")) == []


# ---- trackers and logs as real docs write them (the checks used to return early on all of them)

_OQ = """---
feature: demo
type: design
---

## Open Questions

| ID | Question | Answer so far | Owner | Blocking |
|---|---|---|---|---|
{rows}

## Reversibility
"""


def test_a_design_may_leave_out_the_optional_sections():
    core = ["Problem Statement", "Solution", "Design", "Out of Scope", "Open Questions"]

    def missing(names):
        text = "---\nfeature: demo\ntype: design\n---\n" + "".join(f"\n## {n}\n\nx\n" for n in names)
        return [f.message for f in check_sections(Path("demo-design.md"), text)]

    assert missing(core) == []
    for one in core:
        assert missing([n for n in core if n != one]) == [f"missing required section: ## {one}"]


def test_an_entry_design_without_a_tracker_table_gets_a_reminder():
    from checks.open_questions import check_open_questions

    entry = Path("docs/features/demo/design/demo-design.md")
    part = Path("docs/features/demo/design/demo-design-api.md")
    none = "---\nfeature: demo\ntype: design\n---\n\n## Open Questions\n\nNone.\n"
    assert [f.level for f in check_open_questions(entry, none)] == ["nice"]
    assert not check_open_questions(part, none)
    assert not check_open_questions(entry, _OQ.format(rows="").replace("\n\n\n", "\n\n"))


@pytest.mark.parametrize("old, new", [("| Question |", "| Topic |"), ("| ID |", "| No. |"), ("| no |", "| no: later |")])
def test_neg_tracker_that_ww_lead_cannot_read(old, new):
    from checks.open_questions import check_open_questions

    text = _OQ.format(rows="| QUES-A | a | b | c | no |")
    assert not check_open_questions(Path("x.md"), text)
    assert len(check_open_questions(Path("x.md"), text.replace(old, new))) == 1


@pytest.mark.parametrize("column", ["阻塞", "是否阻塞"])
def test_neg_tracker_header_is_not_english(column):
    from checks.open_questions import check_open_questions

    text = _OQ.format(rows="| QUES-A | a | b | c | no |").replace("| Blocking |", f"| {column} |")
    assert ["in English" in f.message for f in check_open_questions(Path("x.md"), text)] == [True]


@pytest.mark.parametrize(
    "rows",
    [
        "| QUES-A | Which store? | undecided | human | no |",
        "| QUES-A | 哪家店？ | 未定 | 人决定 | 否 |\n| ~~QUES-B~~ | 已解决 | 用 A | 人 | 否 |",
        "| QUES-C | 判断修改 | 未定 | 人 | 是：本研究定稿前要先决定 |",
        "| QUES-D | Uses `a \\| b`? | yes | human | Yes (until the pilot ends) |",
    ],
)
def test_open_question_table_as_real_docs_write_it_passes(rows):
    from checks.open_questions import check_open_questions

    assert not check_open_questions(Path("x.md"), _OQ.format(rows=rows))


@pytest.mark.parametrize(
    "rows, word",
    [
        ("| OQ-1 | Which store? | undecided | human | no |", "QUES-<letter>"),
        ("| QUES-1 | Which store? | undecided | human | no |", "QUES-<letter>"),
        ("| QUES-A | Which store? | undecided | human |", "cells"),
        ("| QUES-A | Which store? | undecided | human | maybe |", "blocking"),
    ],
)
def test_open_question_table_with_a_bad_row_is_reported(rows, word):
    from checks.open_questions import check_open_questions

    findings = check_open_questions(Path("x.md"), _OQ.format(rows=rows))
    assert any(word in f.message for f in findings)


def test_open_question_section_that_only_links_to_the_tracker_passes():
    from checks.open_questions import check_open_questions

    text = "---\nfeature: demo\ntype: design\n---\n\n## Open Questions\n\nSee the [tracker](demo-design.md#open-questions).\n"
    assert not check_open_questions(Path("x.md"), text)


def test_tracker_count_in_prose_is_compared_with_the_table_rows():
    from checks.counts import check_counts

    text = _OQ.format(rows="| QUES-A | a | b | c | no |\n| QUES-B | a | b | c | no |")
    assert not check_counts(Path("x.md"), text + "\nall 2 questions are open.\n")
    assert check_counts(Path("x.md"), text + "\nall 3 questions are open.\n")


_OQ_ROLE = """---
feature: demo
type: design
role: open-questions
---

## Open Questions

{declared}

### QUES-A

Status: closed.

### QUES-B

Status: open.
"""


@pytest.mark.parametrize(
    "declared, found",
    [
        # the form, read and right
        ("All 2 questions: 1 open, 1 closed.", []),
        ("all 2 questions: 1 个未决, 1 个已决.", []),
        ("All 2 questions: 1 open and 1 closed.", []),
        ("All 2 questions：1 个未决；1 个已决。", []),
        ("All 2 questions: 1 open,\n  1 closed", []),  # a list wraps to the next line
        ("All 2 questions: 1 open question, 1 closed question.", []),
        ("- All 2 questions (1 open, 1 closed)", []),
        ("Checked today. All 2 questions: 1 open, 1 closed.", []),
        # the form, read and wrong (#158)
        ("All 2 questions: 2 closed.", ["2 closed questions but 1 closed QUES row"]),
        ("All 2 questions are open.", ["2 open questions but 1 open QUES row"]),
        ("All 2 questions\nare open", ["2 open questions but 1 open QUES row"]),
        ("All 2 questions: 2 open questions.", ["2 open questions but 1 open QUES row"]),
        ("All 2 questions: 2 个未决问题.", ["2 open questions but 1 open QUES row"]),
        ("All 2 questions: 1 open question, 2 closed questions.", ["2 closed questions but 1 closed QUES row"]),
        ("All 2 questions: 0 closed.", ["0 closed questions but 1 closed QUES row"]),
        ("All 3 questions: 1 open, 1 closed.", ["all 3 questions but 2 QUES rows"]),  # the total, as before
        ("All 3 questions are open.", ["all 3 questions but 2 QUES rows", "3 open questions but 1 open QUES row"]),
        # not the form: no count per status is read (#165 review)
        ("all 2 questions.", []),
        ("We checked all 2 questions. 2 are closed.", []),
        ("We checked all 2 questions. 3 open and 4 closed tickets remain.", []),
        ("If all 2 questions are closed, we can proceed.", []),
        ("Of the 9 tickets 3 are open; all 2 questions: 2 closed.", []),
        ("All 2 questions: 3 open issues.", []),
        ("All 2 questions: 3 个未决工单.", []),
        ("All 2 questions: 2 open **issues**.", []),
        ("All 2 questions are open, and 5 open pull requests wait.", []),
        ("All 2 questions: 1 open, then the tickets, 3 closed.", []),
        ("All 2 questions, of which 2 are closed.", []),
        ("All 2 questions: 1 open. 5 are closed.", []),  # a later sentence is never read
        # the line end ends the form only where the block ends (#165 review)
        ("All 2 questions: 3 open\nissues.", []),
        ("All 2 questions: 2 open,\n1 closed", ["2 open questions but 1 open QUES row"]),
        ("All 2 questions: 2 closed\n- the next item", ["2 closed questions but 1 closed QUES row"]),
        ("All 2 questions: 2 closed\n## Next", ["2 closed questions but 1 closed QUES row"]),
        ("All 2 questions: 2 closed\n| a | b |", ["2 closed questions but 1 closed QUES row"]),
        # a question declares nothing
        ("All 2 questions are closed?", []),
        ("All 2 questions: 2 closed？", []),
        ("All 2 questions (2 closed)?", []),  # a question mark after the bracket (#165 review)
        ("All 2 questions（2 个已决）？", []),
        ("All 2 questions (2 closed) ?", []),
        ("All 2 questions: 2 closed.?", []),
        ("All 2 questions: 2 closed!?", []),
        ("All 2 questions: 2 closed**?", []),
        ("All 2 questions: 2 closed. Right?", ["2 closed questions but 1 closed QUES row"]),  # a new sentence
        ("All 2 questions: 2 closed\n```\ncode\n```\nprose", ["2 closed questions but 1 closed QUES row"]),  # a fence ends the block
    ],
)
def test_tracker_count_per_status_is_compared_with_the_rows(declared, found):
    """ARD-BB: the count per status is checked like the total, at the same `nice` level (#158)."""
    from checks.counts import check_counts

    findings = check_counts(Path("x.md"), _OQ_ROLE.format(declared=declared))
    assert [f.message for f in findings] == found
    assert all(f.level == "nice" for f in findings)


@pytest.mark.parametrize(
    "status, declared, found",
    [
        ("closed", "All 2 questions: 1 decided, 1 answered.", []),  # counts of one status are added
        ("closed", "All 2 questions: 2 closed, 1 answered.", ["3 closed questions but 2 closed QUES rows"]),
        ("closed", "All 2 questions: 1 is closed. 1 is closed.", ["1 closed questions but 2 closed QUES rows"]),
        ("closed", "All 2 questions：1 个已决。1 个已决。", ["1 closed questions but 2 closed QUES rows"]),
        ("closed", "All 2 questions: 2 closed. 1 is answered.", []),
        ("open", "All 2 questions: 1 is open. 1 is open.", ["1 open questions but 2 open QUES rows"]),
        ("open", "All 2 questions：1 个未决，1 个待定。", []),
    ],
)
def test_tracker_count_per_status_with_rows_of_one_status(status, declared, found):
    from checks.counts import check_counts

    text = _OQ_ROLE.format(declared=declared).replace("Status: open.", f"Status: {status}.").replace("Status: closed.", f"Status: {status}.")
    assert [f.message for f in check_counts(Path("x.md"), text)] == found


def test_tracker_count_per_status_in_a_table_is_compared_with_the_answers():
    from checks.counts import check_counts

    text = _OQ.format(rows="| QUES-A | a | decided: yes | c | no |\n| QUES-B | a | open, waiting on Ada | c | no |")
    assert not check_counts(Path("x.md"), text + "\nAll 2 questions: 1 open, 1 decided.\n")
    assert [f.message for f in check_counts(Path("x.md"), text + "\nAll 2 questions: 2 open.\n")] == [
        "2 open questions but 1 open QUES row"
    ]
    assert not check_counts(Path("x.md"), text + "\nWe checked all 2 questions. There are 3 open issues.\n")
    assert [f.message for f in check_counts(Path("x.md"), text + "\nAll 2 questions: 2 open")] == [
        "2 open questions but 1 open QUES row"  # the end of the text ends the form
    ]


def test_tracker_counts_leave_code_fences_out():
    """An example in a code fence is no row and no total (#165 review)."""
    from checks.counts import check_counts

    text = _OQ_ROLE.format(declared="All 2 questions: 1 open, 1 closed.")
    assert not check_counts(Path("x.md"), text + "\n```\n### QUES-C\n\nall 5 questions\n```\n")


@pytest.mark.parametrize(
    "field, cited, says",
    [
        ("Status: closed (was open).", "[QUES-A](tracker.md) 未决。", "QUES-A is open here and closed in the tracker"),
        ("状态：已决（原来未决）", "[QUES-A](tracker.md) 未决。", "QUES-A is open here and closed in the tracker"),
        ("Status: not yet closed", "[QUES-A](tracker.md) 未决。", None),  # not closed is open
        ("状态：不是已决", "[QUES-A](tracker.md) 已决。", "QUES-A is closed here and open in the tracker"),
    ],
)
def test_resolved_refs_reads_the_status_field_by_its_beginning(tmp_path, field, cited, says):
    from checks.resolved_refs import check_resolved_refs

    (tmp_path / "tracker.md").write_text(f"### QUES-A\n\n**Question.** Can we open the gate?\n\n{field}\n", encoding="utf-8")
    doc = tmp_path / "doc.md"
    doc.write_text(cited + "\n", encoding="utf-8")
    assert [f.message for f in check_resolved_refs(doc)] == ([says] if says else [])


@pytest.mark.parametrize(
    "field, status",
    [
        ("Status: closed (was open).", "closed"),
        ("状态：已决（原来未决）", "closed"),
        ("Status: not yet closed", "open"),  # every value that does not begin closed is open
    ],
)
def test_tracker_count_per_status_reads_the_status_field_by_its_beginning(field, status):
    from checks.counts import check_counts

    right, wrong = ("All 2 questions: 1 open, 1 closed.", "All 2 questions: 2 open.")[:: 1 if status == "closed" else -1]
    assert not check_counts(Path("x.md"), _OQ_ROLE.format(declared=right).replace("Status: closed.", field))
    assert check_counts(Path("x.md"), _OQ_ROLE.format(declared=wrong).replace("Status: closed.", field))


def test_an_answered_question_is_closed_through_both_callers(tmp_path):
    """Point 15: a question that names a status word, with an answer that begins `decided`."""
    from checks.counts import check_counts
    from checks.resolved_refs import check_resolved_refs

    entry = "**Question.** Can we open the gate?\n\n**Answer.** decided: yes."
    text = _OQ_ROLE.format(declared="All 2 questions: 1 open, 1 closed.").replace("Status: closed.", entry)
    assert not check_counts(Path("x.md"), text)
    (tmp_path / "tracker.md").write_text(f"### QUES-A\n\n{entry}\n", encoding="utf-8")
    doc = tmp_path / "doc.md"
    doc.write_text("[QUES-A](tracker.md) 未决。\n", encoding="utf-8")
    assert [f.message for f in check_resolved_refs(doc)] == ["QUES-A is open here and closed in the tracker"]


_CLOSED_ENTRIES = [
    "### QUES-A\n\n**Question.** Can we open the gate?\n\n**Answer.**\n\ndecided: yes.",  # the value on the next line
    "### QUES-A\n\nStatus:\n\nclosed.",
    "### QUES-A\n\n**Question.** Can we\nopen the gate?\n\nWe closed it.",  # a wrapped question says nothing
    "### QUES-A — Can we open the gate?\n\nWe closed it.",  # nor a heading that is the question
    "### QUES-A — closed",  # a heading that is no question is read, as on master
]


@pytest.mark.parametrize("entry", _CLOSED_ENTRIES)
def test_a_closed_entry_is_closed_through_both_callers(tmp_path, entry):
    from checks.counts import check_counts
    from checks.resolved_refs import _tracker_status, check_resolved_refs

    assert _tracker_status(entry + "\n", "QUES-A") == "closed"
    text = _OQ_ROLE.format(declared="All 2 questions: 1 open, 1 closed.").replace("### QUES-A\n\nStatus: closed.", entry)
    assert not check_counts(Path("x.md"), text)
    (tmp_path / "tracker.md").write_text(entry + "\n", encoding="utf-8")
    doc = tmp_path / "doc.md"
    doc.write_text("[QUES-A](tracker.md) 未决。\n", encoding="utf-8")
    assert [f.message for f in check_resolved_refs(doc)] == ["QUES-A is open here and closed in the tracker"]


@pytest.mark.parametrize(
    "entry, status",
    [
        ("### QUES-A\n\n**Answer.**\n\n**Owner.** Ada", "open"),  # the next field is no closed word
        ("### QUES-A — Can we open the gate?", None),
        ("### QUES-A — Is it closed？\n\n还没定。", "open"),
    ],
)
def test_tracker_status_of_an_entry_across_lines(entry, status):
    from checks.resolved_refs import _tracker_status

    assert _tracker_status(entry + "\n", "QUES-A") == status


def test_tracker_count_per_status_reads_the_status_field_of_an_entry():
    from checks.counts import check_counts

    text = _OQ_ROLE.format(declared="All 2 questions: 1 open, 1 closed.")
    asked = text.replace("Status: closed.", "**Question.** Can we open the gate?\n\nStatus: closed.")
    assert not check_counts(Path("x.md"), asked)


def test_tracker_count_per_status_reads_no_status_past_the_last_entry():
    """The last `### QUES` entry ends at the next heading: `## Summary` is not part of it (#165 review)."""
    from checks.counts import check_counts

    text = _OQ_ROLE.format(declared="All 2 questions: 2 closed.").replace("Status: open.", "Status: closed.")
    assert not check_counts(Path("x.md"), text + "\n## Summary\n\nThe board still has open tickets.\n")


def test_tracker_status_of_an_entry_ends_at_the_next_heading():
    from checks.resolved_refs import _tracker_status

    raw = "### QUES-A\n\nStatus: closed.\n\n## Summary\n\nThe board still has open tickets.\n"
    assert _tracker_status(raw, "QUES-A") == "closed"
    assert _tracker_status("### QUES-A\n\n# Notes\n\nstill open\n", "QUES-A") is None
    # a heading inside a code fence is an example, not the end of the entry
    assert _tracker_status("### QUES-A\n\n```\n# example\n```\n\nStatus: closed.\n", "QUES-A") == "closed"


# What a reader gives as the status of `Status: <value>` (#165 review, point 14).
_FIELD_VALUES = [
    ("closed.", "closed"),
    ("open", "open"),
    ("still open.", "open"),
    ("2026-12-01 **open**.", "open"),
    ("**closed**", "closed"),
    ("_resolved_", "closed"),
    ("`closed`", "closed"),
    ("✅ closed", "closed"),
    ("- closed", "closed"),
    ("(still) open", "open"),
    ("currently open", "open"),
    ("is open", "open"),
    ("already answered", "closed"),
    ("now closed, was open", "closed"),  # a remark behind the first status word changes nothing
    ("closed (was open).", "closed"),
    ("not closed", "open"),  # only a value that begins closed is closed; all else is open
    ("no longer open", "open"),
    ("not yet decided", "open"),
    ("not yet closed", "open"),
    ("waits for the owner", "open"),
    ("", "open"),
    ("2026-12-01 — **open**.", "open"),
    ("2026-12-01 — **closed**.", "closed"),
    ("已决", "closed"),
    ("仍未决", "open"),
    ("还没定", "open"),
    ("目前是已决", "closed"),
    ("现在：已解决", "closed"),
    ("2026-12-01 已决（原来未决）", "closed"),
    ("未定", "open"),
    ("没定", "open"),
    ("不是已决", "open"),
    ("未解决", "open"),
    ("未关闭", "open"),
    ("仍然未决", "open"),
    ("尚未定", "open"),
]


@pytest.mark.parametrize("value, status", _FIELD_VALUES)
def test_tracker_status_of_a_field_value(value, status):
    from checks.resolved_refs import _tracker_status

    assert _tracker_status(f"### QUES-A\n\n**Question.** Can we open the gate?\n\nStatus: {value}\n", "QUES-A") == status


@pytest.mark.parametrize("value", ["still open.", "2026-12-01 **open**.", "仍未决", "仍然未决", "尚未定", "2026-12-01 — **open**."])
def test_an_open_field_value_reaches_both_callers(tmp_path, value):
    from checks.counts import check_counts
    from checks.resolved_refs import check_resolved_refs

    wrong = _OQ_ROLE.format(declared="All 2 questions: 2 closed.").replace("Status: open.", f"Status: {value}")
    assert [f.message for f in check_counts(Path("x.md"), wrong)] == ["2 closed questions but 1 closed QUES row"]
    (tmp_path / "tracker.md").write_text(f"### QUES-A\n\nStatus: {value}\n", encoding="utf-8")
    doc = tmp_path / "doc.md"
    doc.write_text("[QUES-A](tracker.md) 已决。\n", encoding="utf-8")
    assert [f.message for f in check_resolved_refs(doc)] == ["QUES-A is closed here and open in the tracker"]


@pytest.mark.parametrize(
    "entry, status",
    [
        ("**Question.** Can we open the gate?\n\nStatus: closed.", "closed"),  # only the field decides
        ("**Question.** Is it settled?\n\n**Status.** open", "open"),
        ("**Question.** Open or not?\n\n**Status:** resolved", "closed"),
        ("**问题。** 要不要打开？\n\n状态：已决", "closed"),
        ("**Question.** Can we open the gate?\n\nStatus: see below.", "open"),
        ("Status: closed (was open).", "closed"),  # the value decides by how it begins (#165 review)
        ("Status: open (was closed).", "open"),
        ("**Status:** 2026-12-01 closed", "closed"),
        ("Status: not yet closed", "open"),
        ("状态：已决（原来未决）", "closed"),
        ("状态：还没定，原来以为已决", "open"),
        ("状态：不是已决", "open"),
        ("```\nStatus: open\n```\nStatus: closed.", "closed"),  # a field in a fence right after the heading is an example
        ("Status: open\n\n**Answer.** decided: yes.", "open"),  # the status field comes before the answer
        # without a status field the answer field decides, in the forms the templates use
        ("**Question.** Can we open the gate?\n\n**Answer.** decided: yes.", "closed"),
        ("**Question.** Is it settled?\n\n**Answer so far.** 已定（用户 2026-12-25）：不做", "closed"),
        ("**Question.** Is it settled?\n\nAnswer so far: waits for the owner", "open"),
        ("Answer: decided, closed", "closed"),
        ("答案：已定", "closed"),
        ("回答：还没定", "open"),
        ("目前的答案：尚未定", "open"),
        ("**Answer.** We have not closed it.", "open"),
        # without either field the entry decides, as on master, but not the question's own text
        ("still open", "open"),
        ("**Question.** Can we open the gate?\n\nWe closed it.", "closed"),
        ("**问题。** 要不要打开？\n\n已决。", "closed"),
        ("**Question.** Can we open the gate?", None),
    ],
)
def test_tracker_status_of_an_entry_with_a_status_field(entry, status):
    from checks.resolved_refs import _tracker_status

    assert _tracker_status(f"### QUES-A\n\n{entry}\n", "QUES-A") == status


_LIST_ENTRY = "### QUES-A\n\n- **Question.** Can we\n  open the gate?\n- **Answer.** decided: yes.\n- **Owner.** Ada."


@pytest.mark.parametrize(
    "entry, status",
    [
        (_LIST_ENTRY, "closed"),  # fields as a Markdown list (#165 review, point 15)
        ("### QUES-A\n\n* **Answer so far.** still open\n* **Owner.** Ada.", "open"),
        ("### QUES-A\n\n1. **Question.** Is it closed?\n2. **Answer.**\n3. **Owner.** Ada.", "open"),
        ("### QUES-A\n\n+ **Status:** resolved", "closed"),
        ("### QUES-A\n\n- **Question.** Can we open the gate?\n- We closed it.", "closed"),  # the question ends at the next item
    ],
)
def test_tracker_status_of_fields_in_a_list(entry, status):
    from checks.resolved_refs import _tracker_status

    assert _tracker_status(entry + "\n", "QUES-A") == status


def test_fields_in_a_list_reach_both_callers(tmp_path):
    from checks.counts import check_counts
    from checks.open_questions import check_open_questions
    from checks.resolved_refs import check_resolved_refs

    text = _OQ_ROLE.format(declared="All 2 questions: 1 open, 1 closed.").replace("### QUES-A\n\nStatus: closed.", _LIST_ENTRY)
    assert not check_open_questions(Path("x.md"), text)  # the tracker check accepts this form
    assert not check_counts(Path("x.md"), text)
    (tmp_path / "tracker.md").write_text(_LIST_ENTRY + "\n", encoding="utf-8")
    doc = tmp_path / "doc.md"
    doc.write_text("[QUES-A](tracker.md) 未决。\n", encoding="utf-8")
    assert [f.message for f in check_resolved_refs(doc)] == ["QUES-A is open here and closed in the tracker"]


def _rows(closed: int, open_: int, unknown: int) -> str:
    cells = ["decided: yes"] * closed + ["open, waiting"] * open_ + ["用户说尽量用 Mermaid"] * unknown
    return "\n".join(f"| QUES-{chr(65 + i)} | a | {c} | c | no |" for i, c in enumerate(cells))


@pytest.mark.parametrize(
    "declared, found",
    [
        # as the tracker of document-standard-design.md: 8 closed, 3 open, 1 without a status (point 16)
        ("All 12 questions: 12 open, 0 closed.", [
            "12 open questions but 3 open QUES rows and 1 without a status",
            "0 closed questions but 8 closed QUES rows and 1 without a status",
        ]),
        ("All 12 questions: 4 open, 8 closed.", []),  # possible: the unknown row may be open
        ("All 12 questions: 3 open, 9 closed.", []),
        # Both statuses together must account for every row.
        ("All 12 questions: 4 open, 9 closed.", ["4 open and 9 closed questions but 12 QUES rows"]),
        ("All 12 questions: 3 open, 8 closed.", ["3 open and 8 closed questions but 12 QUES rows"]),
        ("All 12 questions: 3 open.", []),  # the unknown row may be closed
        ("All 12 questions: 8 closed.", []),  # the unknown row may be open
        ("All 12 questions: 5 open, 9 closed.", ["5 open questions but 3 open QUES rows and 1 without a status"]),  # once
        ("All 12 questions: 2 open, 10 closed.", [
            "2 open questions but 3 open QUES rows and 1 without a status",
            "10 closed questions but 8 closed QUES rows and 1 without a status",
        ]),
    ],
)
def test_a_row_without_a_status_leaves_the_possible_counts(declared, found):
    from checks.counts import check_counts

    text = _OQ.format(rows=_rows(8, 3, 1)) + f"\n{declared}\n"
    assert [f.message for f in check_counts(Path("x.md"), text)] == found


@pytest.mark.parametrize(
    "declared, read",
    [
        # the form starts only where a sentence starts (#165 review, point 18)
        ("The owner has not yet confirmed whether\nall 2 questions are closed.", False),  # a soft wrap is no start
        ("The owner has not yet confirmed whether all 2 questions are closed.", False),
        ("We looked at\nAll 2 questions: 2 closed.", False),
        ("All 2 questions: 2 closed.", True),  # after an empty line
        ("#### Notes\nAll 2 questions: 2 closed.", True),  # after a heading
        ("#158 asks whether\nall 2 questions are closed.", False),  # `#158` is no heading
        ("#158 asks whether all 2 questions are closed.", False),
        ("All 2 questions: 2 closed\n#158 says more.", False),  # nor does it end the form
        ("Notes\n---\nAll 2 questions: 2 closed.", True),  # after an underlined heading
        ("| a | b |\nAll 2 questions: 2 closed.", True),  # after a table row
        ("```\ncode\n```\nAll 2 questions: 2 closed.", True),  # after a fence
        ("- All 2 questions: 2 closed.", True),  # a list item
        ("Checked today. All 2 questions: 2 closed.", True),  # after a sentence mark and a space
        ("Checked today.\nAll 2 questions: 2 closed.", True),  # after a sentence mark and a line break
        ("检查过了。\nAll 2 questions: 2 closed.", True),
        ("All 2 questions:\n1 open, 2 closed.", True),  # the declaration may wrap
        ("All 2 questions: 1 open,\n2 closed.", True),
        ("All 2 questions:\n\n1 open, 2 closed.", False),  # nor across a blank line
        ("All 2 questions: 2 closed\nand more text.", False),  # the end may not wrap into other words
    ],
)
def test_the_form_starts_where_a_sentence_starts(declared, read):
    from checks.counts import check_counts

    found = [f.message for f in check_counts(Path("x.md"), _OQ_ROLE.format(declared=declared))]
    assert found == (["2 closed questions but 1 closed QUES row"] if read else [])


def test_the_form_at_the_start_of_the_text():
    from checks.counts import check_counts

    body = _OQ.split("---\n", 2)[2].format(rows="| QUES-A | a | decided: yes | c | no |\n| QUES-B | a | open, waiting | c | no |")
    assert [f.message for f in check_counts(Path("x.md"), "All 2 questions: 2 open.\n" + body)] == ["2 open questions but 1 open QUES row"]


def test_tracker_count_per_status_with_a_row_without_a_plain_status():
    from checks.counts import check_counts

    text = _OQ.format(rows="| QUES-A | a | decided: yes | c | no |\n| QUES-B | a | b | c | no |")
    assert not check_counts(Path("x.md"), text + "\nall 2 questions: 2 closed.\n")
    assert [f.message for f in check_counts(Path("x.md"), text + "\nAll 2 questions: 0 closed.\n")] == [
        "0 closed questions but 1 closed QUES row and 1 without a status"
    ]


_LOG = """---
feature: demo
type: decision-history
---

## Decision Log

| ID | Date | Decision |
|---|---|---|
{rows}

## Evidence Appendix

{appendix}

## Change Log

| Date | Change |
|---|---|
| 2026-11-01 | first |
| 2026-11-09 | later |
"""


def test_decision_log_newest_first_with_appendix_passes():
    rows = "| ARD-C | 2026-11-07 | c |\n| ARD-B | 2026-11-07 | b |\n| ~~ARD-A~~ | 2026-11-05 | a, replaced by ARD-C |"
    appendix = "### ARD-C — c\n\nreason\n\n<a id=\"ard-b\"></a>\n\n### ARD-B — b\n\nreason"
    assert not check_decision_log(Path("x.md"), _LOG.format(rows=rows, appendix=appendix))


def test_a_struck_decision_names_the_one_that_replaces_it():
    log = ("---\ntype: decision-history\n---\n## Decision Log\n\n| ID | Date | Decision |\n|---|---|---|\n"
           "| ARD-C | 2026-12-28 | new |\n| ~~ARD-B~~ | 2026-12-27 | {} |\n\n## Evidence Appendix\n\n### ARD-C\n\nx\n")
    for good in ("~~old~~ replaced by [ARD-C](#ard-c)", "~~old~~ replaced by [other ARD-B](../../other/decision-history/other-decision-history.md#ard-b)"):
        assert check_decision_log(Path("x-decision-history.md"), log.format(good)) == [], good
    for bad in ("old, still holds", "~~old, as ARD-A said~~", "~~old~~ see [ARD-B](#ard-b)"):
        found = check_decision_log(Path("x-decision-history.md"), log.format(bad))
        assert len(found) == 1 and "ARD-B" in found[0].message, bad


def test_decision_log_oldest_first_is_reported():
    rows = "| ARD-A | 2026-11-05 | a |\n| ARD-B | 2026-11-07 | b |"
    findings = check_decision_log(Path("x.md"), _LOG.format(rows=rows, appendix="### ARD-A\n\n### ARD-B"))
    assert any("newest first" in f.message for f in findings)


def test_decision_log_row_without_an_appendix_entry_is_reported():
    rows = "| ARD-B | 2026-11-07 | b |\n| ARD-A | 2026-11-05 | a |"
    findings = check_decision_log(Path("x.md"), _LOG.format(rows=rows, appendix='<a id="ard-b"></a>\n\n### ARD-A — a'))
    assert any("ARD-B" in f.message and "Appendix" in f.message for f in findings)


def test_decision_log_with_a_wrong_header_gets_only_the_header_finding():
    text = _LOG.format(rows="| ARD-A | 2026-11-05 | a |\n| ARD-B | 2026-11-07 | b |", appendix="").replace("| ID | Date | Decision |", "| ID | When | What |")
    findings = check_decision_log(Path("x.md"), text)
    assert len(findings) == 1 and "must have ID | Date" in findings[0].message


# ---- holes the 2026-12-05 review found in the checks above


def test_open_question_example_in_a_code_fence_is_not_the_tracker():
    from checks.open_questions import check_open_questions

    fenced = "```markdown\n## Open Questions\n\n| ID | Q |\n|---|---|\n| OQ-1 | example |\n```\n\n"
    good = _OQ.format(rows="| QUES-A | a | b | c | no |")
    bad = _OQ.format(rows="| OQ-1 | a | b | c | no |")
    head, rest = good.split("## Open Questions", 1)
    assert not check_open_questions(Path("x.md"), head + fenced + "## Open Questions" + rest)
    head, rest = bad.split("## Open Questions", 1)
    assert check_open_questions(Path("x.md"), head + fenced + "## Open Questions" + rest)


def test_open_question_section_with_two_tables_reads_both():
    from checks.open_questions import check_open_questions

    second = "\n\nResolved:\n\n| ID | Question | Answer so far | Owner | Blocking |\n|---|---|---|---|---|\n{row}"
    ok = "| QUES-A | a | b | c | no |" + second.format(row="| ~~QUES-B~~ | a | b，已解决 | c | 否 |")
    assert not check_open_questions(Path("x.md"), _OQ.format(rows=ok))
    bad = "| QUES-A | a | b | c | no |" + second.format(row="| OQ-2 | a | b | c | no |")
    assert check_open_questions(Path("x.md"), _OQ.format(rows=bad))


@pytest.mark.parametrize("row", ["| QUES-A | a |  |  | no |", "| QUES-A | a | b | c | none yet |"])
def test_open_question_row_with_an_empty_cell_or_no_yes_no_is_reported(row):
    from checks.open_questions import check_open_questions

    assert check_open_questions(Path("x.md"), _OQ.format(rows=row))


@pytest.mark.parametrize(
    "rows, word",
    [
        ("| [ARD-B](#ard-b) | 2026-11-07 | b |\n| ARD-A | 2026-11-05 | a |", "plain ID"),
        ("| **ARD-B** | 2026-11-07 | b |\n| ARD-A | 2026-11-05 | a |", "plain ID"),
        ("| ARD-B | Nov 7 | b |\n| ARD-A | 2026-11-05 | a |", "needs a date"),
    ],
)
def test_decision_log_row_that_cannot_be_read_is_reported(rows, word):
    findings = check_decision_log(Path("x.md"), _LOG.format(rows=rows, appendix="### ARD-B\n\n### ARD-A"))
    assert any(word in f.message for f in findings)


def test_decision_log_appendix_heading_of_a_longer_id_does_not_count():
    rows = "| ARD-A | 2026-11-05 | a |"
    findings = check_decision_log(Path("x.md"), _LOG.format(rows=rows, appendix="### ARD-A-B — a sub-point"))
    assert any("ARD-A" in f.message and "Appendix" in f.message for f in findings)


def test_decision_log_example_in_a_code_fence_is_not_the_log():
    text = _LOG.format(rows="| ARD-A | 2026-11-05 | a |", appendix="### ARD-A")
    fenced = "```markdown\n## Decision Log\n\n| ID | When | What |\n|---|---|---|\n| 1 | x | y |\n```\n\n"
    head, rest = text.split("## Decision Log", 1)
    assert not check_decision_log(Path("x.md"), head + fenced + "## Decision Log" + rest)


def test_judgment_log_oldest_first_and_without_an_appendix_entry_is_reported():
    text = (
        "---\nfeature: demo\ntype: judgment-log\n---\n\n## Judgment Log\n\n| ID | Date | Judgment |\n|---|---|---|\n"
        "| KJ-A | 2026-11-05 | a |\n| KJ-B | 2026-11-07 | b |\n\n## Evidence Appendix\n\n### KJ-A — a\n"
    )
    messages = " ".join(f.message for f in check_decision_log(Path("x.md"), text))
    assert "newest first" in messages and "KJ-B" in messages and "Appendix" in messages


def _marks(kind, body):
    from checks.marks import check_marks

    return [f.message.split("`")[1] for f in check_marks(Path("x.md"), f"---\nfeature: pay\ntype: {kind}\n---\n{body}")]


def test_marks_every_form_of_the_standard_passes():
    """ARD-CY: the forms DSGN-E lists, in both languages; a task or case without a mark is no finding."""
    status = ["**状态：** 未开始", "**状态：** 进行中", "**状态：** 进行中：还差测试", "**状态：** 已完成 2026-12-13（PR #81）",
              "**状态：** 不做 2026-12-13（ARD-B）", "Status: todo", "Status: in progress", "Status: done 2026-12-13 (PR #81)",
              "Status: dropped 2026-12-13 (ARD-B)", "no mark here"]
    assert _marks("impl-plan", "".join(f"\n## IMPL-{chr(65 + i)} — t\n\n{s}\n" for i, s in enumerate(status))) == []
    result = ["未跑", "通过 2026-12-13", "失败 2026-12-13：数错了", "不适用：没有这个系统", "not run", "pass 2026-12-13",
              "fail 2026-12-13: wrong count", "n/a: no such system", ""]
    rows = "".join(f"| TST-{chr(65 + i)} | c | {r} |\n" for i, r in enumerate(result))
    assert _marks("test-plan", "| ID | Case | **Result** |\n|---|---|---|\n" + rows) == []
    assert _marks("test-plan", "".join(f"\n### TST-{chr(65 + i)} — t\n\n结果：{r}\n" for i, r in enumerate(result[:-1]))) == []


def test_marks_other_forms_are_flagged():
    wrong = ["已完成", "已完成 2026-12-13", "✅ done", "blocked", "部分完成"]
    assert _marks("impl-plan", "".join(f"\n## IMPL-{chr(65 + i)} — t\n\n**状态：** {s}\n" for i, s in enumerate(wrong))) == wrong
    wrong = ["通过", "fail 2026-12-13", "跳过", "通过率 90% 以上"]
    rows = "".join(f"| TST-{chr(65 + i)} | {r} |\n" for i, r in enumerate(wrong))
    assert _marks("test-plan", "| ID | 结果 |\n|---|---|\n" + rows) == wrong
    assert _marks("impl-plan", "## IMPL-A — t\n\n```\nStatus: whatever\n```\n") == []


def test_neg_open_questions_table_in_a_design_part():
    # ARD-DJ: the tracker is in the entry design, where spec-ticket's blocking gate reads it.
    from checks.open_questions import check_open_questions

    head = "---\nfeature: demo\ntype: design\nstate: draft\n---\n\n"
    table = "## Open Questions\n\n| ID | Question | Answer so far | Owner | Blocking |\n|---|---|---|---|---|\n| QUES-A | q | a | o | no |\n"
    part = Path("docs/features/demo/design/demo-design-scope.md")
    entry = Path("docs/features/demo/design/demo-design.md")
    assert any("entry design" in f.message for f in check_open_questions(part, head + table))
    assert not check_open_questions(entry, head + table)
    assert not check_open_questions(part, head + "## Open Questions\n\nSee the entry design.\n")


def test_neg_open_questions_table_outside_the_entry_design():
    # ARD-DJ decides by where the file is, not by its frontmatter.
    from checks.open_questions import check_open_questions
    from checks.runners import run_file

    table = "## Open Questions\n\n| ID | Question | Answer so far | Owner | Blocking |\n|---|---|---|---|---|\n| QUES-A | q | a | o | yes |\n"
    def doc(feature, typ):
        return f"---\nfeature: {feature}\ntype: {typ}\nstate: draft\n---\n\n" + table
    sub_part = Path("docs/features/p/features/sub/design/sub-design-scope.md")
    assert any("entry design" in f.message for f in check_open_questions(sub_part, doc("p", "design")))
    prd = Path("docs/features/demo/prd/demo-prd.md")
    assert any("entry design" in f.message for f in check_open_questions(prd, doc("demo", "prd")))
    supporting = Path("docs/features/demo/design/questions.md")
    assert any("entry design" in f.message for f in run_file(supporting, table))
    assert not check_open_questions(Path("docs/features/p/features/sub/design/sub-design.md"), doc("sub", "design"))
    assert not check_open_questions(Path("docs/features/r/synthesis/r-synthesis.md"), doc("r", "synthesis"))


_TRACKER = """---
feature: {f}
type: design
state: draft
---

# {f}

{body}

## Open Questions

| ID | Question | Answer so far | Owner | Blocking |
|---|---|---|---|---|
| ~~QUES-A~~ | ~~Which store?~~ | the first one | human | no |
| QUES-B | 用哪个接口？ | 已定（用户 2026-12-25）：用新的 | human | no |
| QUES-C | 要不要改名？ | 还没定 | human | no |
| QUES-D | 图怎么画？ | 用户说尽量用 Mermaid | human | no |
| QUES-E | 原意是什么？ | 只有复述。留着：只有用户知道 | human | no |

## Reversibility
"""


def _status_findings(tmp_path, body: str, *, own: str = "", type_dir: str = "impl-plan") -> list[str]:
    from checks.resolved_refs import check_resolved_refs

    features = tmp_path / "docs/features"
    for rel, f in (("demo", "demo"), ("top/features/other", "other")):
        design = features / rel / "design" / f"{f}-design.md"
        design.parent.mkdir(parents=True, exist_ok=True)
        design.write_text(_TRACKER.format(f=f, body=own), encoding="utf-8")
    doc = features / "demo" / type_dir / f"demo-{type_dir}.md"
    doc.parent.mkdir(parents=True, exist_ok=True)
    if type_dir != "design":
        doc.write_text(body, encoding="utf-8")
    return [f.message for f in check_resolved_refs(doc)]


@pytest.mark.parametrize(
    "body, says",
    [
        ("[QUES-A](../design/demo-design.md#open-questions) 未决。", "QUES-A is open"),
        ("[QUES-C](../design/demo-design.md) 已决。", "QUES-C is closed"),
        ("QUES-B 还没定。", "QUES-B is open"),
        ("归谁还没有定（QUES-B），这次先不动。", "QUES-B is open"),
        ("用户还没有定，见 design 的 QUES-B。", "QUES-B is open"),
        ("这两件事还没定（QUES-C、QUES-B）。", "QUES-B is open"),
        ("怎么接还没有定，这是一个阻塞问题（other 的 QUES-B）。", "QUES-B is open"),
        ("见 other/QUES-B (still open).", "QUES-B is open"),
        ("按 [other 的 QUES-C](../../top/features/other/design/other-design.md)（2026-12-07 已定）。", "QUES-C is closed"),
        ("QUES-E 已解决。", "QUES-E is closed"),
        ("QUES-C is resolved.", "QUES-C is closed"),
    ],
)
def test_neg_a_question_cited_with_the_wrong_status(tmp_path, body, says):
    found = _status_findings(tmp_path, body)
    assert len(found) == 1 and says in found[0], found


@pytest.mark.parametrize(
    "body",
    [
        "QUES-A 已决，QUES-B 已定，QUES-C 还没定。",
        "QUES-B 已定，QUES-C 见 design。",  # the status belongs to the question before it
        "名字还没定。细节见 QUES-B。",  # another sentence
        "工具已定，细节见 QUES-C。",  # something else is settled
        "QUES-D 已定。QUES-D 未决。",  # the tracker does not say
        "QUES-B 写在 design 的未决问题里。见 design 的未决问题（QUES-B）。",  # the name of the list
        "See the open questions (QUES-B).",
        "条目写成 `QUES-B` 未决。",  # an example in code
        "```\nQUES-B 未决\n```\n",
        "~~还没定（QUES-B）~~",
        "walter-worker 的 QUES-B 未决。SDD 的 QUES-B 未决。",  # a tracker that is not known here
        "QUES-Z 未决。",
        "等 QUES-B 已定以后再做。等 QUES-B 已定，再开工。",  # a condition is not a status
        "在 QUES-C 没定之前先不做。",
        "after QUES-B is resolved, start. If QUES-C is still open, ask.",
        "如果还没定（QUES-C），先问。",
        "QUES-B 已定后动手。QUES-B 已定才开工。",
        "这一步做 QUES-C\n\n还没定的见下。",  # another paragraph
        "格式未定义（QUES-B）。QUES-B 未定义格式。",  # undefined, not undecided
        "其余没定（QUES-B 除外）。都已定（QUES-C 除外）。",
        "原来是什么是 UNKNOWN，见 QUES-B。",
        "QUES-B 当时是怎么定的，未决问题表里有。",
        "正文。\n\n## Change Log\n\n| 2026-11-24 | QUES-B 未决 |\n",  # what was true that day
    ],
)
def test_pos_no_false_alarm_about_a_cited_question(tmp_path, body):
    assert not _status_findings(tmp_path, body)


def test_the_entry_design_is_checked_against_its_own_table(tmp_path):
    assert not _status_findings(tmp_path, "", own="QUES-B 已定。", type_dir="design")
    assert _status_findings(tmp_path, "", own="QUES-B 未决。", type_dir="design")
