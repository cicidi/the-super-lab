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
