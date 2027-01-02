"""Section references need a numbered heading or an anchor defined in the document."""

from pathlib import Path

import pytest

from checks.anchors import check_anchors
from checks.section_refs import check_section_refs


@pytest.mark.parametrize("context", ["", "The term missing appears here.\n\n",
                                     "```md\n## 99. Missing\n## Missing\n```\n\n"])
def test_section_link_without_heading_or_anchor(context):
    findings = check_section_refs(Path("demo.md"), f"## 1. Intro\n\n{context}[§99](#missing)\n")
    assert [(f.check, f.message, f.level) for f in findings] == [
        ("section_refs", "§99 does not land on a heading", "nice"),
    ]


def test_section_links_to_existing_headings_and_anchors():
    text = ("## 1. Intro\n\n### Setup\n\n<a id=\"details\"></a>\n\n"
            "[§1](#1-intro), [§2](#setup), [§3](#details).\n")
    assert check_section_refs(Path("demo.md"), text) == []


def test_inline_code_can_be_the_entire_numbered_heading_title():
    path = Path("demo.md")
    text = "## 3. `run_spec_checks`\n\n[§3](#wrong) and [§3](#3-run_spec_checks).\n"
    assert check_section_refs(path, text) == []
    assert [finding.message for finding in check_anchors(path, text)] == ["dead anchor: wrong"]


@pytest.mark.parametrize("example", ['Write `<a id="missing"></a>` here.',
                                     '<!-- <a id="missing"></a> -->'])
def test_html_in_examples_and_comments_does_not_define_an_anchor(example):
    path = Path("demo.md")
    text = f"{example}\n\n[§99](#missing).\n"
    assert [finding.message for finding in check_section_refs(path, text)] == ["§99 does not land on a heading"]
    assert [finding.message for finding in check_anchors(path, text)] == ["dead anchor: missing"]
