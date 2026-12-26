"""TST-B: every negative fixture fails its check; the positive fixture passes all."""

from pathlib import Path

from checks.change_log import check_change_log
from checks.frontmatter import check_frontmatter
from checks.ids import check_ids
from checks.index_book import check_index_book
from checks.no_commit import check_no_commit_tree
from checks.sections import check_sections
from checks.size import check_size

ROOT = Path(__file__).resolve().parent
FIX = ROOT / "fixtures"

NEG = [
    ("bad-sections", "sections", FIX / "neg/bad-sections/docs/features/demo/design/demo-design.md"),
    ("bad-change-log", "change_log", FIX / "neg/bad-change-log/docs/features/demo/prd/demo-prd.md"),
]


def test_neg_sections_and_change_log():
    file_checks = {"sections": check_sections, "change_log": check_change_log}
    for name, check, path in NEG:
        findings = file_checks[check](path)
        assert any(f.check == check for f in findings), f"{name} did not fail {check}"


def test_neg_index_orphan():
    root = FIX / "neg/bad-index"
    findings = check_index_book(root)
    assert any(f.check == "index_book" for f in findings)


def test_neg_index_dead_link():
    root = FIX / "neg/bad-index-dead-link"
    findings = check_index_book(root)
    assert any("dead link" in f.message for f in findings)


def test_neg_frontmatter_missing_state():
    path = FIX / "neg/bad-frontmatter-key/docs/features/demo/prd/demo-prd.md"
    findings = check_frontmatter(path)
    assert any("state" in f.message for f in findings)


def test_neg_reference_dir_is_not_committable():
    root = FIX / "neg/no-commit-reference/docs/features"
    findings = check_no_commit_tree(root)
    assert any(f.check == "no_commit" for f in findings)


def test_neg_size_overflow_by_type():
    text = "---\nfeature: demo\ntype: design\nstate: draft\n---\n\n## Change Log\n\n"
    text += "\n".join(f"line {i}" for i in range(1005))
    findings = check_size(Path("oversize-design.md"), text)
    assert any(f.check == "size" for f in findings)


_HEAD = "---\nfeature: demo\ntype: design\nstate: draft\n---\n\n"
_FLOW = "```mermaid\nflowchart TD\n" + "\n".join(f"    n{i}[\"step\"]" for i in range(600)) + "\n```\n"


def test_pos_size_does_not_count_flowchart_blocks():
    # ARD-DH: the lines of a Mermaid flowchart block are not counted towards the cap.
    text = _HEAD + "\n".join(f"line {i}" for i in range(900)) + "\n" + _FLOW
    assert len(text.splitlines()) > 1000
    assert check_size(Path("flow-design.md"), text) == []


def test_neg_size_counts_everything_outside_flowchart_blocks():
    # Other code blocks still count, and so does prose beside a flowchart block.
    code = "```python\n" + "x = 1\n" * 600 + "```\n"
    text = _HEAD + "\n".join(f"line {i}" for i in range(500)) + "\n" + code
    assert any(f.check == "size" for f in check_size(Path("code-design.md"), text))
    text = _HEAD + "\n".join(f"line {i}" for i in range(1005)) + "\n" + _FLOW
    messages = [f.message for f in check_size(Path("long-design.md"), text)]
    assert messages and "1011 lines" in messages[0], messages


def test_neg_size_counts_mermaid_blocks_that_are_not_flowcharts():
    # ARD-DH covers flowcharts only: a sequence diagram counts like any other code.
    seq = "```mermaid\nsequenceDiagram\n" + "    A->>B: hi\n" * 600 + "```\n"
    text = _HEAD + "\n".join(f"line {i}" for i in range(500)) + "\n" + seq
    assert any(f.check == "size" for f in check_size(Path("seq-design.md"), text))


def test_pos_size_flowchart_after_init_line_and_graph_keyword():
    body = "\n".join(f"    n{i} --> n{i + 1}" for i in range(600))
    init = '%%{init: {"flowchart": {"wrappingWidth": 400}}}%%\n'
    for first in (init + "flowchart TD", "%% a comment\ngraph LR", "  flowchart LR"):
        text = _HEAD + "\n".join(f"line {i}" for i in range(900)) + f"\n```mermaid\n{first}\n{body}\n```\n"
        assert check_size(Path("flow-design.md"), text) == [], first


def _prose(n):
    return "\n".join(f"line {i}" for i in range(n)) + "\n"


def test_neg_size_unclosed_flowchart_fence_exempts_nothing():
    # A lost closing fence must not hide the prose after it.
    text = _HEAD + "```mermaid\nflowchart TD\n    a --> b\n" + _prose(1100)
    assert any(f.check == "size" for f in check_size(Path("open-design.md"), text))


def test_neg_size_flowchart_shown_inside_another_code_block_counts():
    # A Mermaid example quoted in a longer fence is a code sample, not a figure.
    text = _HEAD + _prose(500) + "````markdown\n" + _FLOW + "````\n"
    assert any(f.check == "size" for f in check_size(Path("sample-design.md"), text))


def test_neg_size_only_the_exact_mermaid_fence_is_a_figure():
    text = _HEAD + _prose(500) + _FLOW.replace("```mermaid", "```mermaid-example", 1)
    assert any(f.check == "size" for f in check_size(Path("example-design.md"), text))


def test_pos_size_exemption_holds_for_other_types_and_two_blocks():
    text = _HEAD.replace("type: design", "type: prd") + _prose(700) + _FLOW + _prose(50) + _FLOW
    assert check_size(Path("flow-prd.md"), text) == []


def test_pos_clean_feature_passes_every_check():
    root = FIX / "pos/clean-feature"
    features = root / "docs/features"
    findings = check_index_book(root) + check_no_commit_tree(features)
    for path in (features / "demo").rglob("*.md"):
        findings += check_frontmatter(path)
        findings += check_sections(path)
        findings += check_change_log(path)
        findings += check_ids(path)
        findings += check_size(path)
    assert not findings, findings


_OQ_TABLE = "## Open Questions\n\n| ID | Question | Answer so far | Owner | Blocking |\n|---|---|---|---|---|\n" + "".join(
    f"| QUES-{chr(65 + i // 26)}{chr(65 + i % 26)} | q | a | o | no |\n" for i in range(60)
)


def test_pos_size_does_not_count_the_open_questions_table():
    # ARD-DJ: the rows of the tracker table under `## Open Questions` are not counted towards the cap.
    text = _HEAD + "\n".join(f"line {i}" for i in range(980)) + "\n\n" + _OQ_TABLE
    assert len(text.splitlines()) > 1000
    assert check_size(Path("demo-design.md"), text) == []


def test_neg_size_counts_other_tables_and_the_prose_under_open_questions():
    # Only table lines, and only in that section: a table elsewhere and prose in the section count.
    elsewhere = _HEAD + "\n".join(f"line {i}" for i in range(980)) + "\n\n" + _OQ_TABLE.replace("## Open Questions", "## Design")
    assert check_size(Path("demo-design.md"), elsewhere)
    prose = _HEAD + "\n".join(f"line {i}" for i in range(980)) + "\n\n## Open Questions\n\n" + "\n".join(f"note {i}" for i in range(60)) + "\n"
    assert check_size(Path("demo-design.md"), prose)


def _size_doc(tail: str) -> str:
    return _HEAD + "\n".join(f"line {i}" for i in range(940)) + "\n\n" + tail


_PIPES = "".join(f"| row {i} | x |\n" for i in range(70))


def test_neg_size_open_questions_exemption_ends_with_the_section():
    # ARD-DJ exempts the tracker table only: a table in the next section counts again.
    assert check_size(Path("demo-design.md"), _size_doc(_OQ_TABLE)) == []
    assert check_size(Path("demo-design.md"), _size_doc(_OQ_TABLE + "\n## Change Log\n\n" + _PIPES))


def test_neg_size_open_questions_exemption_needs_the_exact_first_heading():
    fenced = "```\n## Open Questions\n```\n\n" + _PIPES
    assert check_size(Path("demo-design.md"), _size_doc(fenced))
    assert check_size(Path("demo-design.md"), _size_doc("## Open Questions (old)\n\n" + _PIPES))
    second = _OQ_TABLE + "\n## Reversibility\n\ntext\n\n## Open Questions\n\n" + _PIPES
    assert check_size(Path("demo-design.md"), _size_doc(second))
