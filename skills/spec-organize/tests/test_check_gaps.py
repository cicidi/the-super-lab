"""Faults that the spec checks used to miss, and good text that they used to report."""

import subprocess
import sys
from pathlib import Path

import pytest

from checks.anchors import check_anchors
from checks.change_log import check_change_log
from checks.code_citation_base import check_code_citation_base
from checks.decision_log import check_decision_log
from checks.frontmatter import check_frontmatter
from checks.ids import check_ids
from checks.impl_tasks import check_impl_tasks
from checks.sections import check_sections

ROOT = Path(__file__).resolve().parents[3]
HEAD = "---\nfeature: f\ntype: {}\nstate: draft\n---\n"


@pytest.fixture
def doc(tmp_path):
    folder = tmp_path / "docs/features/f/design"
    folder.mkdir(parents=True)
    (folder / "there.md").write_text("# There\n", encoding="utf-8")
    (folder / "the-(old)-plan.md").write_text("# Old\n", encoding="utf-8")
    return folder / "f-design.md"


@pytest.mark.parametrize("link", [
    "[x](gone.md)", "[x](../../../../tools/gone.py)", "[x](gone.md 'title')", "[x](<gone file.md>)", "![x](gone.svg)",
    "[x](" + "a" * 300 + ")", "[x](a%00b.md)", "[x](/gone.md)", "[![x](there.md)](gone.md)", "- a\n\n    [x](gone.md)",
    '[x](#nowhere "title")', "[x](there.md#nowhere)", "[x](#only-in-code)",
])
def test_a_link_that_does_not_open_is_reported(doc, link):
    assert len(check_anchors(doc, f"# A\n\n```bash\n# only in code\n```\n\n{link}\n")) == 1


@pytest.mark.parametrize("text", [
    "[x](there.md)", "[x](there.md#there)", "[x](../design)", "[x](https://a.example/gone.md)", "[x](mailto:a@example.com)",
    "[x](../raw/notes.md)", "write `[x](gone.md)`", "~~~md\n[x](gone.md)\n~~~", "[x](there%2Emd)", "[x](the-(old)-plan.md)",
    "1. x\n\n   ```md\n   [x](gone.md)\n   ```", "> ```md\n> [x](gone.md)\n> ```", "a\n\n    [x](gone.md)",
    "see `foo\n[x](gone.md)` ok", "<!-- [x](gone.md) -->", "\\[x](gone.md)", "[x](/docs/features/f/design/there.md)",
    "[x](there.md?plain=1)", "## Foo ##\n\n[x](#foo)", "  ## Foo\n\n[x](#foo)", "## _Foo_ bar\n\n[x](#foo-bar)",
    '## Setup <a id="s"></a>\n\n[x](#setup) [x](#s)', "Old\n---\n\n[x](#old)", "[x](#top)", "<a name='n'></a>\n\n[x](#n)",
    "## Cats & dogs\n\n[x](#cats--dogs)", "## In / out\n\n[x](#in--out)", "## Two\n\n## Two\n\n[x](#two-1)",
    "## See [the plan](there.md)\n\n[x](#see-the-plan)", '<a id="old"></a>\n\n[x](#old)', "## `a_b` 中文：标题\n\n[x](#a_b-中文标题)",
])
def test_a_link_that_opens_is_not_reported(doc, text):
    assert check_anchors(doc, f"# A\n\n{text}\n") == []


def test_a_folder_named_like_a_page_is_no_anchor_file(doc):
    """#156: the folder `target.md` was read as a file, and the IsADirectoryError stopped the check."""
    (doc.parent / "target.md").mkdir()
    found = [f.message for f in check_anchors(doc, "# A\n\n[a](target.md#heading) [b](missing.md) [c](there.md#there)\n")]
    assert found == ["missing anchor file: target.md", "missing linked file: missing.md"]


def test_a_heading_in_a_code_block_is_no_section(doc):
    example = "\n  ```md\n## Out of Scope\n## Change Log\n  ```\n"
    prd = HEAD.format("prd") + "## Overview\n\n## Change Log\n"
    assert check_change_log(doc, prd + example) == []
    assert check_change_log(doc, HEAD.format("prd") + "## Overview\n" + example)
    assert any("Out of Scope" in f.message for f in check_sections(doc, prd + example))


def test_a_yaml_comment_is_not_part_of_the_value(doc):
    assert check_frontmatter(doc, "---\nfeature: f\ntype: design  # the entry\nstate: \"draft\"  # c\n---\n") == []


def test_an_id_with_a_number_is_reported_wherever_it_is_defined(doc):
    for line in ("| **PRD-1** | x |", "| PRD-1 | x |", "### DSGN-12 — x", "### **PRD-1** x", "- **PRD-1** x"):
        assert len(check_ids(doc, line)) == 1, line
    for line in ("| **PRD-F1** | x |", "The old PRD-1 is PRD-A now.", "### DSGN-A — PRD-1 is gone", "```md\n### PRD-1 x\n```"):
        assert check_ids(doc, line) == [], line


def test_an_id_that_is_used_twice_is_reported(doc):
    log = HEAD.format("decision-history") + (
        "## Decision Log\n\n| ID | Date | Decision |\n|---|---|---|\n| ARD-B | 2026-01-02 | x |\n| ARD-A | 2026-01-01 | y |\n{}\n"
        "## Evidence Appendix\n\n### ARD-B\n\n### ARD-A\n")
    assert check_decision_log(doc, log.format("")) == []
    assert ["ARD-A" in f.message for f in check_decision_log(doc, log.format("| ARD-A | 2026-01-01 | z |\n"))] == [True]
    task = "## IMPL-A — x\n\nDepends on: nothing\n\nBlocks: nothing\n\nVerify: y\n\n"
    assert check_impl_tasks(doc, HEAD.format("impl-plan") + task) == []
    assert check_impl_tasks(doc, HEAD.format("impl-plan") + task + f"```md\n{task}```\n") == []
    assert ["IMPL-A" in f.message for f in check_impl_tasks(doc, HEAD.format("impl-plan") + task * 2)] == [True]


def test_every_task_is_checked_whatever_its_heading_or_id(doc):
    def said(text):
        return [f.message for f in check_impl_tasks(doc, HEAD.format("impl-plan") + text)]

    def task(head, deps, blocks):
        return f"{head} — x\n\n**Depends on:** {deps}\n**Blocks:** {blocks}\n\nVerify: y\n\n"
    for a, b in (("### IMPL-A", "### IMPL-B"), ("## IMPL-N-A", "## IMPL-N-B"), ("## **IMPL-A**", "## IMPL-B")):
        first, second = a.strip("#* "), b.strip("#* ")
        assert said(f"## Phase 1\n\n{task(a, 'none', second)}{task(b, first, 'none')}") == []
        assert said(task(a, "none", second) + task(b, "none", "none")) == [
            f"{first} blocks {second}, but {second} Depends on does not name {first}"]
        assert len(said(f"{a} — x\n\ntext\n")) == 3
    # The done line of a later section is not the task's.
    assert said("## IMPL-A — x\n\nDepends on: none\nBlocks: none\n\n## Notes\n\nVerify: all\n") == ["IMPL-A needs a Verify: line"]


def test_a_date_is_not_the_commit_of_a_citation(doc):
    said = HEAD.format("design") + "See src/a.py:12, read {}.\n"
    for commit in ("at 1cc5737b", "at 1234567", "on 20261224 at 59ff678b"):
        assert check_code_citation_base(doc, said.format(commit)) == [], commit
    assert len(check_code_citation_base(doc, said.format("on 20261224"))) == 1


def _run(target):
    return subprocess.run([sys.executable, str(ROOT / "tools/run_spec_checks.py"), str(target)], capture_output=True, text=True).stdout


def test_the_runner_checks_one_file_and_a_project_under_a_folder_named_raw(tmp_path):
    doc = tmp_path / "raw/project/docs/features/f/design/f-design.md"
    doc.parent.mkdir(parents=True)
    doc.write_text("no frontmatter\n", encoding="utf-8")
    note = doc.parent.parent / "raw/note.md"
    note.parent.mkdir()
    note.write_text("a draft\n", encoding="utf-8")
    outside = tmp_path / "outside.md"
    outside.write_text("no frontmatter\n", encoding="utf-8")
    (doc.parent / "f-design-more.md").symlink_to(outside)
    assert "note.md" not in _run(note)
    for target in (doc, doc.parents[1]):
        said = _run(target)
        assert "missing YAML frontmatter" in said and "note.md" not in said
