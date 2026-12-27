"""TST-V harness (IMPL-Q): question cap, control drop, 2-of-3 verdict — with a fake model."""

import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))

import run_readability as rr  # noqa: E402


def _doc(n: int) -> str:
    return "\n\n".join(f"#### DSGN-{chr(65 + i // 26)}{chr(65 + i % 26)} — rule {i}\n\nBody {i}." for i in range(n))


def test_question_cap_is_twenty():
    assert len(rr.extract_items(_doc(25), 20)) == 20


def test_item_text_stops_at_next_heading_of_same_level():
    items = rr.extract_items("#### PRD-A — a\n\nalpha\n\n#### PRD-B — b\n\nbeta\n", 20)
    assert [i["id"] for i in items] == ["PRD-A", "PRD-B"]
    assert "beta" not in items[0]["text"]


def test_control_correct_questions_are_dropped():
    doc = _doc(5)
    fake = rr.FakeModel(known_without_doc={"DSGN-AA", "DSGN-AB"})
    result = rr.run_once(doc, "", fake, 20)
    assert result["questions"] == 5
    assert result["dropped_by_control"] == 2
    assert result["kept"] == 3
    assert result["accuracy"] == 1.0
    assert result["passed"] is True


def test_unexplained_term_fails_the_run():
    doc = _doc(3) + "\n\nThe HLD comes first."
    result = rr.run_once(doc, "", rr.FakeModel(terms=[{"term": "HLD", "sentence": "The HLD comes first."}]), 20)
    assert result["accuracy"] == 1.0
    assert result["passed"] is False


def test_two_of_three_verdict():
    assert rr.verdict([True, True, False]) is True
    assert rr.verdict([True, False, False]) is False
    assert rr.verdict([True, True, True]) is True


def test_bold_paragraph_ids_are_items():
    doc = "# PRD\n\n**PRD-A**：alpha rule.\n\n**PRD-B**（延后）：beta rule.\n\nTail.\n"
    items = rr.extract_items(doc, 20)
    assert [i["id"] for i in items] == ["PRD-A", "PRD-B"]
    assert items[0]["text"] == "**PRD-A**：alpha rule."


def test_table_row_ids_are_items():
    doc = "| ID | Need |\n|---|---|\n| PRD-A | alpha |\n| PRD-B | beta |\n"
    items = rr.extract_items(doc, 20)
    assert [i["id"] for i in items] == ["PRD-A", "PRD-B"]
    assert items[1]["text"] == "| PRD-B | beta |"


def test_heading_beats_index_table_row_for_same_id():
    doc = "| DSGN-A | overview |\n\n## Design\n\n### DSGN-A — rule\n\nfull body\n"
    items = rr.extract_items(doc, 20)
    assert len(items) == 1 and "full body" in items[0]["text"]


def test_zero_items_fails_not_perfect():
    result = rr.run_once("# Title\n\nNo numbered items.\n", "", rr.FakeModel(), 20)
    assert result["questions"] == 0
    assert result["accuracy"] == 0.0
    assert result["passed"] is False
    assert result["flag"] == "no numbered items or ## sections"


def test_sub_clause_ids_are_not_truncated():
    doc = "### DSGN-N — page\n\nintro\n\n#### DSGN-N-A — paths\n\nalpha\n\n#### DSGN-N-F — rebuild\n\nfoxtrot\n"
    items = rr.extract_items(doc, 20)
    assert [i["id"] for i in items] == ["DSGN-N", "DSGN-N-A", "DSGN-N-F"]
    assert "alpha" not in items[0]["text"]  # parent stops at the more specific child heading
    assert items[2]["text"].startswith("#### DSGN-N-F") and "foxtrot" in items[2]["text"]


def test_multi_part_ids_in_bold_and_rows():
    doc = "**PIPE-A-D**：rule.\n\n| PIPE-E-A | row |\n"
    assert [i["id"] for i in rr.extract_items(doc, 20)] == ["PIPE-A-D", "PIPE-E-A"]


def test_no_ids_falls_back_to_h2_sections():
    doc = "# Title\n\nlead\n\n## Scope\n\nscope body\n\n### Detail\n\nd\n\n## Rules\n\nrules body\n"
    items = rr.extract_items(doc, 20)
    assert [i["id"] for i in items] == ["Scope", "Rules"]
    assert "d" in items[0]["text"] and "rules body" not in items[0]["text"]
    result = rr.run_once(doc, "", rr.FakeModel(), 20)
    assert result["questions"] == 2 and result["passed"] is True and "flag" not in result


def test_h2_fallback_samples_evenly_with_cap():
    doc = "\n\n".join(f"## Section {i}\n\nbody {i}" for i in range(40))
    ids = [i["id"] for i in rr.extract_items(doc, 20)]
    assert len(ids) == 20 and ids[0] == "Section 0" and ids[-1] == "Section 38"


def test_ids_win_over_h2_sections():
    doc = "## Intro\n\nx\n\n### PRD-A — rule\n\nalpha\n"
    assert [i["id"] for i in rr.extract_items(doc, 20)] == ["PRD-A"]


def test_over_cap_samples_evenly_across_doc():
    ids = [i["id"] for i in rr.extract_items(_doc(40), 20)]
    assert len(ids) == 20
    assert ids[0] == "DSGN-AA" and ids[-1] == "DSGN-BM"  # item 38 of 0..39, not item 19
    assert ids == [i["id"] for i in rr.extract_items(_doc(40), 20)]  # deterministic


def _terms(doc: str, glossary: str = "", *listed: tuple[str, str]) -> list[str]:
    answer = {"terms": [{"term": t, "sentence": s} for t, s in listed]}
    return rr.unexplained_terms(doc, glossary, lambda _prompt: answer)[0]


@pytest.mark.parametrize("term", ["ARD-A", "DSGN-N-F", "REF-KQT", "tools/run_x.py", "eval.yaml", "--dry-run", "judge_claude"])
def test_ids_files_and_commands_are_not_terms(term):
    line = f"见 {term} 的规则。"
    assert _terms(line, "", (term, line)) == []


def test_a_term_needs_the_sentence_it_stands_in():
    doc = "先做 **回潮**，再发提醒。"
    assert _terms(doc, "", ("回潮", "先做回潮，再发提醒。")) == ["回潮"]  # markdown marks do not matter
    assert _terms(doc, "", ("回潮", "这句话文档里没有回潮。")) == []
    assert _terms(doc, "", ("回潮", "再发提醒。")) == []


@pytest.mark.parametrize(
    "line",
    [
        "先做回潮（把旧价格重新算一遍）。",
        "先做回潮，也就是把旧价格重新算一遍。",
        "回潮是指把旧价格重新算一遍。",
        "把旧价格重新算一遍，下面叫「回潮」。",
        "把旧价格重新算一遍（回潮）。",
        "| 术语 | 意思 |\n|---|---|\n| `回潮`、重算 | 把旧价格重新算一遍 |",
    ],
)
def test_a_term_explained_in_the_document_or_glossary_is_dropped(line):
    use = "每月做一次回潮。"
    assert _terms(f"{use}\n\n{line}", "", ("回潮", use)) == []
    assert _terms(use, line, ("回潮", use)) == []


@pytest.mark.parametrize("line", ["先做回潮（ARD-A）。", "先做回潮（见 [ARD-A](x.md#ard-a)）。", "回潮指定在月底做。", "回潮是空的。",
                                  "以前不叫回潮。", "做一次回潮（每月最后一天）。", "回潮 (see the runbook)."])
def test_a_mention_is_not_an_explanation(line):
    assert _terms(line, "", ("回潮", line)) == ["回潮"]


def test_a_word_without_its_sentence_does_not_stop_the_run():
    kept, dropped = rr.unexplained_terms("做回潮。", "", lambda _: {"terms": ["回潮", {"term": "近店"}, {"sentence": "x"}]})
    assert kept == [] and set(dropped) == {"回潮", "近店"}


def test_control_text_keeps_exactly_its_two_unexplained_terms():
    judged = Path(__file__).parent / "fixtures/judged"
    doc = (judged / "readability-control.md").read_text(encoding="utf-8")
    listed = {"灰键": "灰键商品不发提醒", "回潮": "每个月最后一天做一次回潮", "ARD-A": "上限的理由见 ARD-A。",
              "近店": "先提醒「近店」", "logs/price.log": "写进当天的日志 `logs/price.log`", "缓存": "查价格之前先读缓存"}
    expected = yaml.safe_load((judged / "readability-control.expected.yaml").read_text(encoding="utf-8"))["terms"]
    assert _terms(doc, "", *listed.items()) == expected


def test_the_glossary_sent_to_the_model_has_its_rows():
    glossary = rr.glossary_text()
    assert "| gold |" in glossary and "| oracle |" in glossary
    assert "## 未决问题" not in glossary
    assert rr.explained("tracker", glossary) and rr.explained("MCP", glossary)
