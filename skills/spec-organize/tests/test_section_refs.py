"""Section references need a numbered heading or an anchor defined in the document."""

from pathlib import Path

import pytest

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
