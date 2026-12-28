"""Research-type documents (SPEC-STANDARD.md, Research topics; ARD-CM; parent impl-plan IMPL-AC)."""

from pathlib import Path

from checks.decision_log import check_decision_log
from checks.frontmatter import check_frontmatter
from checks.ids import check_ids
from checks.index_book import check_index_book
from checks.parent_complete import check_parent_complete
from checks.paths import check_committed_path, is_supporting_file
from checks.research import (
    check_judgment_evidence,
    check_monitoring_items,
    check_research_feature,
)
from checks.runners import run_file
from checks.sections import check_sections
from checks.size import check_size

FIX = Path(__file__).resolve().parent / "fixtures"
POS = FIX / "pos/research-feature"
STUDY = POS / "docs/features/demo-study"


def _fm(doc_type: str) -> str:
    return f"---\nfeature: demo-study\ntype: {doc_type}\nstate: draft\n---\n\n"


def _copy(tmp_path: Path) -> Path:
    import shutil

    dst = tmp_path / "docs/features/demo-study"
    shutil.copytree(STUDY, dst)
    return dst


def test_pos_research_feature_passes_every_check():
    findings = check_index_book(POS)
    for path in sorted(STUDY.rglob("*.md")):
        findings += run_file(path, path.read_text(encoding="utf-8"))
    findings += check_research_feature(STUDY)
    assert not findings, findings


def test_evidence_file_is_a_supporting_file():
    assert is_supporting_file(STUDY / "judgment-log/evidence-filings.md")


def test_research_types_are_valid_frontmatter_types():
    for doc_type in ("proposal", "synthesis", "judgment-log", "monitoring-plan", "verification"):
        path = Path(f"docs/features/demo-study/{doc_type}/demo-study-{doc_type}.md")
        assert not check_frontmatter(path, _fm(doc_type) + "## Change Log\n")


def test_sequence_parts_for_log_plan_and_verification():
    base = Path("docs/features/demo-study")
    for doc_type in ("judgment-log", "monitoring-plan", "verification"):
        good = base / doc_type / f"demo-study-{doc_type}-01-2026q4.md"
        assert not check_committed_path(good)


def test_neg_synthesis_missing_required_section():
    text = (STUDY / "synthesis/demo-study-synthesis.md").read_text(encoding="utf-8")
    text = text.replace("## Limitations", "## Caveats")
    findings = check_sections(Path("demo-study-synthesis.md"), text)
    assert any("Limitations" in f.message for f in findings)


def test_synthesis_part_only_links_back_to_entry():
    text = _fm("synthesis") + "Part of [entry](demo-study-synthesis.md).\n\n## Change Log\n"
    assert not check_sections(Path("demo-study-synthesis-method.md"), text)


def test_neg_judgment_log_table_shape():
    text = _fm("judgment-log") + "## Judgment Log\n\n| ID | Date | Status |\n|---|---|---|\n\n## Evidence Appendix\n"
    assert any(f.check == "decision_log" for f in check_decision_log(Path("x.md"), text))


def test_neg_numeric_research_id():
    text = "| KJ-1 | 2026-11-26 | numeric id |\n"
    path = Path("docs/features/demo-study/judgment-log/demo-study-judgment-log.md")
    assert any(f.check == "ids" for f in check_ids(path, text))


def test_neg_proposal_over_cap():
    text = _fm("proposal") + "\n".join(f"line {i}" for i in range(801))
    assert any(f.check == "size" for f in check_size(Path("oversize-proposal.md"), text))


def test_neg_monitoring_item_missing_trigger():
    text = (STUDY / "monitoring-plan/demo-study-monitoring-plan.md").read_text(encoding="utf-8")
    text = text.replace("**触发：**", "**时间：**")
    findings = check_monitoring_items(Path("demo-study-monitoring-plan.md"), text)
    assert any("MON-A" in f.message and "触发" in f.message for f in findings)


def test_monitoring_item_does_not_need_dependency_lines():
    path = STUDY / "monitoring-plan/demo-study-monitoring-plan.md"
    assert not [f for f in run_file(path, path.read_text(encoding="utf-8")) if f.check == "impl_tasks"]


def test_neg_judgment_without_evidence_or_unknown():
    text = (STUDY / "judgment-log/demo-study-judgment-log.md").read_text(encoding="utf-8")
    text = text.replace("- 依据：EV-A\n- 反面证据：none found", "- 依据：trust me\n- 反面证据：none found")
    findings = check_judgment_evidence(Path("demo-study-judgment-log.md"), text)
    assert any("KJ-A" in f.message for f in findings)
    assert not any("KJ-B" in f.message for f in findings)


def test_neg_research_question_missing_from_conclusions(tmp_path):
    study = _copy(tmp_path)
    syn = study / "synthesis/demo-study-synthesis.md"
    syn.write_text(syn.read_text(encoding="utf-8").replace("- RQ-B: the study predicts growth (KJ-B).\n", ""), encoding="utf-8")
    findings = check_research_feature(study)
    assert any("RQ-B" in f.message for f in findings)
    assert not any("RQ-A" in f.message for f in findings)


def test_neg_duplicate_evidence_id_across_files(tmp_path):
    study = _copy(tmp_path)
    first = study / "judgment-log/evidence-filings.md"
    (study / "judgment-log/evidence-news.md").write_text(first.read_text(encoding="utf-8"), encoding="utf-8")
    assert any("EV-A" in f.message and "more than once" in f.message for f in check_research_feature(study))


def test_neg_evidence_row_without_locator(tmp_path):
    study = _copy(tmp_path)
    ev = study / "judgment-log/evidence-filings.md"
    ev.write_text(ev.read_text(encoding="utf-8").replace("https://example.com/filing", "the filing"), encoding="utf-8")
    assert any("EV-A" in f.message and "URL" in f.message for f in check_research_feature(study))


def test_neg_judgment_cites_unknown_evidence_id(tmp_path):
    study = _copy(tmp_path)
    log = study / "judgment-log/demo-study-judgment-log.md"
    log.write_text(log.read_text(encoding="utf-8").replace("- 依据：EV-A\n- 反面证据：none found", "- 依据：EV-Z\n- 反面证据：none found"), encoding="utf-8")
    assert any("EV-Z" in f.message for f in check_research_feature(study))


def test_neg_feature_mixes_research_and_software_names(tmp_path):
    study = _copy(tmp_path)
    (study / "prd").mkdir()
    assert any("prd" in f.message and "proposal" in f.message for f in check_research_feature(study))


def test_parent_complete_for_research_feature(tmp_path):
    study = _copy(tmp_path)
    assert not check_parent_complete(study)
    import shutil

    shutil.rmtree(study / "synthesis")
    findings = check_parent_complete(study)
    assert any("synthesis" in f.message for f in findings)
    assert not any("impl-plan" in f.message for f in findings)


def test_software_feature_is_not_a_research_feature():
    assert not check_research_feature(FIX / "pos/clean-feature/docs/features/demo")


# --- ARD-CO: confirmation, prediction lines, source level, struck evidence (TST-AD) ---

from checks.research import check_judgment_confirmation, check_prediction_lines  # noqa: E402

LOG = "judgment-log/demo-study-judgment-log.md"
EVID = "judgment-log/evidence-filings.md"


def _edit(study: Path, rel: str, old: str, new: str) -> Path:
    path = study / rel
    text = path.read_text(encoding="utf-8")
    assert old in text, old
    path.write_text(text.replace(old, new), encoding="utf-8")
    return path


def _msgs(findings) -> str:
    return " | ".join(f.message for f in findings)


def test_judgment_without_confirmation_line_is_reported(tmp_path):
    path = _edit(_copy(tmp_path), LOG, "- 确认：用户 2026-11-26", "")
    assert "KJ-A needs a `- 确认：` line" in _msgs(check_judgment_confirmation(path))


def test_confirmation_needs_a_date_or_pending(tmp_path):
    path = _edit(_copy(tmp_path), LOG, "- 确认：用户 2026-11-26", "- 确认：用户")
    assert "KJ-A 确认 names no date" in _msgs(check_judgment_confirmation(path))


def test_final_log_with_pending_judgment_is_reported(tmp_path):
    path = _edit(_copy(tmp_path), LOG, "state: draft", "state: final\nfinal_date: 2026-11-27")
    assert "state is final while a judgment is still 待确认" in _msgs(check_judgment_confirmation(path))


def test_final_synthesis_with_pending_judgment_is_reported(tmp_path):
    study = _copy(tmp_path)
    _edit(study, "synthesis/demo-study-synthesis.md", "state: draft", "state: final\nfinal_date: 2026-11-27")
    assert "state is final while a judgment is still 待确认" in _msgs(check_research_feature(study))


def test_prediction_due_date_must_be_a_full_date(tmp_path):
    path = _edit(_copy(tmp_path), LOG, "- 到期日：2027-02-28", "- 到期日：2027-02")
    assert "KJ-B 到期日 is not a full date" in _msgs(check_prediction_lines(path))


def test_prediction_needs_both_lines(tmp_path):
    study = _copy(tmp_path)
    path = _edit(study, LOG, "- 什么结果算错：reported revenue is lower than the prior quarter", "")
    assert "KJ-B has 到期日 but no `- 什么结果算错：` line" in _msgs(check_prediction_lines(path))
    path = _edit(study, LOG, "- 到期日：2027-02-28", "- 什么结果算错：revenue falls")
    assert "KJ-B has 什么结果算错 but no `- 到期日：` line" in _msgs(check_prediction_lines(path))


def test_prediction_without_monitoring_item_is_reported(tmp_path):
    study = _copy(tmp_path)
    _edit(study, "monitoring-plan/demo-study-monitoring-plan.md", "**关联：** KJ-B", "**关联：** 无")
    assert "prediction KJ-B has no MON-* whose 关联 names it" in _msgs(check_research_feature(study))


def test_sub_study_prediction_may_be_watched_by_the_parent_plan(tmp_path):
    import shutil

    parent = tmp_path / "docs/features/big-study"
    sub = parent / "features/demo-study"
    shutil.copytree(STUDY, sub)
    shutil.rmtree(sub / "monitoring-plan")
    plan = parent / "monitoring-plan/big-study-monitoring-plan.md"
    plan.parent.mkdir(parents=True)
    plan.write_text(_fm("monitoring-plan") + "## MON-A — x\n\n**关联：** KJ-B\n", encoding="utf-8")
    assert "prediction KJ-B has no MON-*" in _msgs(check_research_feature(sub))
    plan.write_text(_fm("monitoring-plan") + "## MON-A — x\n\n**关联：** demo-study 的 KJ-B\n", encoding="utf-8")
    assert "prediction KJ-B" not in _msgs(check_research_feature(sub))


def test_evidence_table_needs_source_level_column(tmp_path):
    study = _copy(tmp_path)
    _edit(study, EVID, "| ID | Source | 来源级别 |", "| ID | Source | Level |")
    assert "evidence table has no 来源级别 column" in _msgs(check_research_feature(study))


def test_source_level_has_three_values(tmp_path):
    study = _copy(tmp_path)
    _edit(study, EVID, "| 原文 |", "| 二手 |")
    assert "EV-A 来源级别 is not one of 原文、转述、百科" in _msgs(check_research_feature(study))


def test_struck_evidence_names_its_replacement_and_is_not_cited(tmp_path):
    study = _copy(tmp_path)
    _edit(study, EVID, "| Revenue rose from the prior quarter. |", "| ~~Revenue rose from the prior quarter.~~ |")
    msgs = _msgs(check_research_feature(study))
    assert "EV-A is struck but names no EV-* that replaces it" in msgs
    assert "KJ-A still cites struck evidence EV-A as basis" in msgs
    _edit(study, EVID, "~~ |", "~~ 已被 EV-B 取代 |\n| EV-B | Company filing, corrected | 原文 | https://example.com/filing-2 | 2026-11-27 | Revenue rose. |")
    _edit(study, LOG, "- 依据：EV-A\n- 反面证据：UNKNOWN", "- 依据：EV-B\n- 反面证据：UNKNOWN")
    _edit(study, LOG, "- 依据：EV-A\n- 反面证据：none found", "- 依据：EV-B\n- 反面证据：none found")
    assert not check_research_feature(study), _msgs(check_research_feature(study))


def test_struck_evidence_inside_a_range_is_a_basis_too(tmp_path):
    study = _copy(tmp_path)
    _edit(study, EVID, "| Revenue rose from the prior quarter. |", "| Revenue rose from the prior quarter. |\n"
          "| EV-B | Company filing | 原文 | https://example.com/b | 2026-11-27 | ~~Margin rose.~~ 已被 EV-C 取代 |\n"
          "| EV-C | Company filing | 原文 | https://example.com/c | 2026-11-27 | Margin fell. |")
    _edit(study, LOG, "- 依据：EV-A\n- 反面证据：UNKNOWN", "- 依据：EV-A 到 EV-C\n- 反面证据：UNKNOWN")
    msgs = _msgs(check_research_feature(study))
    assert "KJ-B still cites struck evidence EV-B as basis" in msgs
    assert "KJ-A still cites" not in msgs


def test_a_monitoring_line_written_as_a_list_item_names_its_prediction(tmp_path):
    study = _copy(tmp_path)
    _edit(study, "monitoring-plan/demo-study-monitoring-plan.md", "**关联：** KJ-B", "- **关联：** KJ-B")
    assert not check_research_feature(study), _msgs(check_research_feature(study))
