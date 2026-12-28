"""The checks that need all documents of a feature, and the reminders that go with them.

Each has a bad example in fixtures/neg; here is what must not be reported, and the cases a fixture cannot show.
"""
from datetime import date, timedelta
from pathlib import Path

from checks.doc_types import feature_dirs
from checks.frontmatter import check_frontmatter
from checks.ids import check_feature_ids
from checks.no_commit import check_no_commit_tree
from checks.paths import check_committed_path
from checks.research import check_research_feature
from checks.resolved_refs import check_answer_marks
from checks.sections import check_ownership
from checks.struck_links import check_strikethrough, check_struck_links
from checks.test_trace import check_test_trace, check_test_trace_tree

PRD = "## Functional Requirements\n\n**PRD-A** cancel\n\n**PRD-B** refund\n"
DESIGN = "## Design\n\n### DSGN-A — Money\n\nPRD-A and PRD-B.\n"


def write(root: Path, **docs: str) -> Path:
    """`demo__test_plan__tooling="…"` is docs/features/demo/test-plan/demo-test-plan-tooling.md."""
    tree = root / "docs/features"
    for name, body in docs.items():
        feature, kind, *part = name.replace("_", "-").split("--")
        folder = tree / "parent-one/features" / feature if feature == "sub" else tree / feature
        path = folder / kind / "-".join([feature, kind, *part, ""]).rstrip("-")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.with_name(path.name + ".md").write_text(body, encoding="utf-8")
    return tree


def said(findings) -> list[tuple[str, str]]:
    return [(f.level, f.message.split(" ")[0]) for f in findings]


def test_an_overview_of_ids_is_no_second_definition(tmp_path):
    index = "| Id | About |\n|---|---|\n| DSGN-A | Money |\n\n"
    goals = "## Goals and Success Metrics\n\n- **PRD-A** in one click\n\n"
    tree = write(tmp_path, demo__prd=goals + PRD, demo__design=index + DESIGN + "\n### DSGN-A 的例外\n\nnone\n")
    assert check_feature_ids(tree) == []


def test_a_heading_that_sends_the_reader_to_the_part_is_no_second_definition(tmp_path):
    entry = DESIGN + "\n### DSGN-K to DSGN-M — Settings\n\nIn the part [the settings](demo-design-settings.md): the order of the places.\n"
    part = "## Design\n\n### DSGN-K — One file\n\nx\n\n### DSGN-M\n"
    assert check_feature_ids(write(tmp_path, demo__prd=PRD, demo__design=entry, demo__design__settings=part)) == []
    entry = entry.replace("In the part [the settings](demo-design-settings.md)", "Here")
    assert said(check_feature_ids(write(tmp_path, demo__design=entry))) == [("must", "DSGN-K")]


def test_notes_on_a_case_or_a_table_beside_its_text_do_not_define_the_id_again(tmp_path):
    plan = "## Test Cases\n\n| ID | Case |\n|---|---|\n| TST-A | cancel |\n\n- **TST-A**: ran twice.\n- **TST-A, the order**: later.\n"
    assert check_feature_ids(write(tmp_path, demo__test_plan=plan)) == []


def test_ids_that_moved_or_are_struck_are_not_requirements_of_this_feature(tmp_path):
    prd = PRD + "\n| ~~**PRD-G**~~ | dropped |\n\n## Moved requirements\n\n| Old ids here | Now in |\n|---|---|\n| PRD-Q; PRD-R | other |\n\n| 旧编号 | 现在 |\n|---|---|\n| PRD-S | other |\n"
    write(tmp_path, demo__prd=prd, demo__design=DESIGN)
    assert check_test_trace(tmp_path / "docs/features/demo") == []


def test_a_range_names_every_requirement_between_its_ends(tmp_path):
    prd = PRD + "\n**PRD-C** x\n\n**PRD-D** x\n\n**PRD-AA** x\n"
    for text in ("PRD-A 到 PRD-C，PRD-D 至 PRD-AA", "[PRD-A](x.md#prd-a) to `PRD-D`, PRD-AA", "PRD-A–PRD-AA"):
        write(tmp_path, demo__prd=prd, demo__design=text + "\n", demo__test_plan=f"## Traceability\n\n| PRD | Cases |\n|---|---|\n| {text} | TST-A |\n")
        assert check_test_trace(tmp_path / "docs/features/demo") == [], text
    write(tmp_path, demo__design="PRD-A to PRD-C\n")
    assert said(check_test_trace(tmp_path / "docs/features/demo")) == [("must", "PRD-AA"), ("must", "PRD-D")]


def test_a_feature_with_the_name_of_a_document_type_is_one_feature(tmp_path):
    assert [p.name for p in feature_dirs(write(tmp_path, demo__prd=PRD, verification__prd=PRD))] == ["demo", "verification"]


def test_an_id_in_a_second_part_is_defined_twice(tmp_path):
    case = "## Test Cases\n\n| ID | Case |\n|---|---|\n| TST-A | cancel |\n"
    tree = write(tmp_path, demo__test_plan=case, demo__test_plan__tooling=case)
    [found] = check_feature_ids(tree)
    assert found.level == "must" and "TST-A is already defined at" in found.message


def test_the_same_letter_in_two_features_or_types_is_fine(tmp_path):
    assert check_feature_ids(write(tmp_path, demo__prd=PRD, other__prd=PRD)) == []


def test_an_id_that_may_belong_to_someone_else_is_not_called_undefined(tmp_path):
    text = "The PRD-X of other. parent PRD-X. PRD-X (parent one). 规则见 billing 的 PRD-X。 `PRD-X`. PRD-X was removed. ARD-X.\n\n## Change Log\n\n| 0.1 | PRD-X |\n"
    tree = write(tmp_path, demo__prd=PRD + text, other__prd=PRD, parent_one__prd=PRD, demo__decision_history="### ARD-B\n\nPRD-X is gone.\n")
    assert said(check_feature_ids(tree)) == [("nice", "ARD-X")]


def test_a_sub_feature_may_cite_the_ids_of_its_parent(tmp_path):
    tree = write(tmp_path, parent_one__prd=PRD + "\n**PRD-C** x\n", sub__prd=PRD + "\nPRD-C holds here, PRD-D does not.\n")
    assert said(check_feature_ids(tree)) == [("nice", "PRD-D")]


def test_the_trace_reads_the_entry_and_every_part_of_the_test_plan(tmp_path):
    write(tmp_path, demo__prd=PRD, demo__design=DESIGN,
          demo__test_plan="## Test Cases\n\n| TST-A | covers PRD-A |\n",
          demo__test_plan__tooling="## Traceability\n\n| PRD | Cases |\n|---|---|\n| PRD-B | TST-B |\n")
    assert check_test_trace(tmp_path / "docs/features/demo") == []


def test_beside_a_traceability_table_a_mention_does_not_cover(tmp_path):
    plan = "## Test Cases\n\nPRD-B too.\n\n## Traceability\n\n| PRD | Cases |\n|---|---|\n| PRD-A | TST-A, and PRD-B |\n"
    write(tmp_path, demo__prd=PRD, demo__design=DESIGN, demo__test_plan=plan)
    assert said(check_test_trace(tmp_path / "docs/features/demo")) == [("nice", "PRD-B")]


def test_a_removed_requirement_needs_no_test_and_no_design(tmp_path):
    prd = PRD + "\nPRD-Z is removed.\n\n## Change Log\n\n| Version | Change |\n|---|---|\n| 0.2 | PRD-Y removed |\n"
    write(tmp_path, demo__prd=prd, demo__design=DESIGN, demo__test_plan="## Test Cases\n\nPRD-A, PRD-B\n")
    assert check_test_trace(tmp_path / "docs/features/demo") == []


def test_features_without_a_test_plan_are_named_once(tmp_path):
    tree = write(tmp_path, demo__prd=PRD, demo__design=DESIGN, other__prd=PRD)
    [found] = check_test_trace_tree(tree)
    assert found.level == "nice" and found.message.endswith(": demo, other")


def test_a_link_to_a_struck_decision_of_another_feature_is_reported(tmp_path):
    log = "## Decision Log\n\n| ID | Date | Decision |\n|---|---|---|\n| ~~ARD-A~~ | 2026-12-01 | ~~old~~ |\n"
    tree = write(tmp_path, demo__decision_history=log, other__design="[ARD-A](../../demo/decision-history/demo-decision-history.md#ard-a)\n")
    assert [f.message for f in check_struck_links(tree)] == ["links to struck ARD-A in demo-decision-history.md"]


def test_strikethrough_stays_where_the_standard_allows_it(tmp_path):
    tree = write(tmp_path, demo__decision_history="~~old~~\n", demo__judgment_log="~~old~~\n",
                 demo__design="`~~code~~`, ~5 and ~6\n\n## Change Log\n\n| 0.1 | ~~old~~ |\n")
    assert [f for p in tree.rglob("*.md") for f in check_strikethrough(p)] == []


def test_the_three_owners_and_a_template_row_pass(tmp_path):
    rows = "".join(f"| q | {o} | ARD-A |\n" for o in ("AI 查", "人决定", "`AI 查完人决定`", "AI 查（问学校）", "人决定，2033 年前后")) + "| <question> | one of the three | x |\n"
    text = f"| 子问题 | 归属 | 依据 |\n|---|---|---|\n{rows}\n| a | b |\n|---|---|\n| c | d |\n"
    assert check_ownership(tmp_path / "x.md", text) == []
    assert len(check_ownership(tmp_path / "x.md", text.replace("| 人决定 |", "| 人决定吧 |"))) == 1


def test_raw_notes_and_a_readme_need_no_type_folder():
    for rel in ("demo/raw/research/x.md", "demo/README.md", "INDEX.md"):
        assert check_committed_path(Path("docs/features") / rel) == []


def test_an_old_decision_folder_is_a_reminder(tmp_path):
    tree = write(tmp_path, demo__prd=PRD)
    (tmp_path / "docs/adr").mkdir()
    assert [f.level for f in check_no_commit_tree(tree)] == ["nice"]


def test_an_answer_that_is_open_or_marked_needs_no_reminder(tmp_path):
    head = "## Open Questions\n\n| ID | Question | Answer so far | Owner | Blocking |\n|---|---|---|---|---|\n"
    answers = ("decided (user 2026-12-25): no", "已定：不做", "resolved: yes", "open", "未定", "Not decided.", "none yet", "UNKNOWN")
    text = head + "".join(f"| QUES-A | q | {a} | user | no |\n" for a in answers)
    assert check_answer_marks(tmp_path / "x.md", text) == []


def test_last_verified_is_a_reminder_after_90_days(tmp_path):
    def levels(day):
        text = f"---\nfeature: demo\ntype: prd\nstate: draft\nlast_verified: {day}\n---\n"
        return [f.level for f in check_frontmatter(tmp_path / "x.md", text)]

    assert levels(date.today() - timedelta(days=90)) == [] and levels(date.today() - timedelta(days=91)) == ["nice"]


def test_a_prediction_past_its_day_waits_for_a_verification(tmp_path):
    log = "| KJ-A | 2020-01-01 | rain |\n| KJ-B | 2020-01-01 | ~~sun~~ |\n\n" + "".join(f"### KJ-{x}\n\n- 到期日：{d}\n\n" for x, d in (("A", "2020-02-01"), ("B", "2020-02-01"), ("C", "2999-01-01")))
    write(tmp_path, demo__judgment_log=log)

    def overdue():
        return [f.message for f in check_research_feature(tmp_path / "docs/features/demo") if f.level == "nice"]

    assert [m.split(" and ")[0] for m in overdue()] == ["prediction KJ-A was due on 2020-02-01"]
    write(tmp_path, demo__verification="### VER-A\n\nKJ-A holds.\n")
    assert overdue() == []
