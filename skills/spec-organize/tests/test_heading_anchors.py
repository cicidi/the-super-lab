"""Every heading gets an id, so a markdown link `page.md#heading` also lands in the HTML page."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))

from build_sdd_reader import md_to_html  # noqa: E402


def test_plain_heading_gets_github_style_id():
    html = md_to_html("## Open Questions\n\n### 放榜后怎么选\n")
    assert '<h3 id="open-questions">' in html
    assert '<h4 id="放榜后怎么选">' in html


def test_punctuation_dropped_and_duplicates_numbered():
    html = md_to_html("## A — B, `c`\n\n## Notes\n\n## Notes\n")
    assert 'id="a--b-c"' in html
    assert 'id="notes"' in html and 'id="notes-1"' in html


def test_id_headings_keep_their_id_and_prefix_applies():
    html = md_to_html("### PRD-G 小学入口\n\n## Overview\n", id_prefix="x-")
    assert 'id="x-PRD-G"' in html
    assert 'id="x-overview"' in html


def test_documents_on_one_page_share_the_ids_already_given_out():
    seen: set[str] = set()
    first = md_to_html("## Open Questions\n", seen_ids=seen)
    second = md_to_html("## Open Questions\n\n## Open Questions\n", seen_ids=seen)
    assert 'id="open-questions"' in first
    assert 'id="open-questions"' not in second
    assert 'id="open-questions-1"' in second and 'id="open-questions-2"' in second


def test_a_numbered_id_steps_over_a_heading_of_that_name():
    html = md_to_html("## Notes\n\n## Notes-1\n\n## Notes\n")
    assert 'id="notes"' in html and 'id="notes-1"' in html and 'id="notes-2"' in html


def test_the_reader_has_no_id_twice():
    """The reader puts every document on one page. validate_sdd_reader.py fails the
    Pages build on a duplicate id; this fails earlier, from the sources."""
    import re

    import build_sdd_reader

    ids = re.findall(r'\bid="([^"]+)"', build_sdd_reader.render())
    assert sorted({i for i in ids if ids.count(i) > 1}) == []


def test_an_id_heading_with_a_title_has_githubs_anchor_too():
    html = md_to_html("### ARD-T — What it builds\n\n### ARD-U\n")
    assert '<a id="ard-t--what-it-builds"></a><h4 id="ARD-T">' in html
    assert html.count("<a id=") == 1  # a bare id gets its lowercase alias from the site builder
