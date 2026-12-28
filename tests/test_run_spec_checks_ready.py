"""`run_spec_checks.py --ready <feature>`: what still stops the test-plan and the impl-plan."""
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "tools/run_spec_checks.py"
FIVE = "## Resources Needed\n\n- Limits: UNKNOWN\n- **Preferences:** not apply\n- 时间：无期限\n- Resources: a disk\n\n| Item | Text |\n|---|---|\n| Tools | git |\n"


def table(blocking: str, header: str = "Blocking") -> str:
    return f"## Open Questions\n\n| ID | Question | Answer so far | Owner | {header} |\n|---|---|---|---|---|\n| QUES-A | Who pays? | decided: us | user | {blocking} |\n"


def write(repo: Path, feature: str, **docs: str) -> None:
    for kind, body in docs.items():
        kind = kind.replace("_", "-")
        path = repo / "docs/features" / feature / kind / f"{Path(feature).name}-{kind}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")


def ready(repo: Path, feature: str) -> tuple[int, list[str]]:
    run = subprocess.run([sys.executable, str(SCRIPT), "--ready", f"docs/features/{feature}/"], cwd=repo, capture_output=True, text=True)
    return run.returncode, [line.split("\t")[2] for line in run.stdout.splitlines() if line.startswith("ready\t")] or [run.stderr]


def test_a_complete_feature_is_ready(tmp_path):
    write(tmp_path, "demo", prd=FIVE, design=table("no"), decision_history="x")
    assert ready(tmp_path, "demo") == (0, [""])


def test_a_blocking_question_here_or_below_stops_it_and_one_above_or_beside_does_not(tmp_path):
    write(tmp_path, "demo", prd=FIVE, design=table("yes: before we start"), decision_history="x")
    write(tmp_path, "demo/features/one", design=table("是", "阻塞"))
    write(tmp_path, "demo/features/two", design=table("no"))
    code, stops = ready(tmp_path, "demo")
    assert code == 1 and [s.split(":")[0] for s in stops] == ["QUES-A is marked blocking"] * 2
    assert ready(tmp_path, "demo/features/two")[0] == 0  # its PRD and decision-history are those of demo


def test_the_header_of_a_second_table_is_no_question(tmp_path):
    write(tmp_path, "demo", prd=FIVE, design=table("no") + "\n| 编号 | 问题 | 答案 | 谁 | 是否阻塞 |\n|---|---|---|---|---|\n| QUES-B | q | open | user | 否 |\n", decision_history="x")
    assert ready(tmp_path, "demo")[0] == 0


def test_each_missing_document_is_named(tmp_path):
    write(tmp_path, "demo", prd=FIVE)
    assert [s.split(";")[0] for s in ready(tmp_path, "demo")[1]] == ["there is no design", "there is no decision-history"]


def test_each_missing_or_blank_item_is_named(tmp_path):
    prd = FIVE.replace("- Limits: UNKNOWN\n", "").replace("Resources: a disk", "Resources:").replace("| git |", "| |")
    write(tmp_path, "demo", prd=prd, design="x", decision_history="x")
    assert [s.split(" has no line `")[1].split(":")[0] for s in ready(tmp_path, "demo")[1]] == ["Limits", "Resources", "Tools"]


def test_the_forms_in_which_real_prds_state_the_five_items(tmp_path):
    prd = "## Resources Needed\n\n- **Limits.** One machine.\n- **偏好（preferences）**：不超过 3 层\n- Time:\n  - no date\n- **Resources:** `UNKNOWN`\n\n| 工具（tools） | git |\n"
    write(tmp_path, "demo", prd=prd, design="x", decision_history="x")
    assert ready(tmp_path, "demo")[0] == 0


def test_the_next_label_is_no_text_of_an_empty_item(tmp_path):
    prd = "## Resources Needed\n\n  - Limits:\n  - **Preferences:**\n  - Time:\n  - Resources:\n  - Tools: git\n"
    write(tmp_path, "demo", prd=prd, design="x", decision_history="x")
    assert len(ready(tmp_path, "demo")[1]) == 4


def test_an_item_that_is_unknown_is_named_and_does_not_stop(tmp_path):
    write(tmp_path, "demo", prd=FIVE, design="x", decision_history="x")
    out = subprocess.run([sys.executable, str(SCRIPT), "--ready", "docs/features/demo"], cwd=tmp_path, capture_output=True, text=True).stdout
    assert "still UNKNOWN in Resources Needed: Limits; " in out


def test_a_blocking_row_with_a_cell_too_few_or_too_many_still_stops_it(tmp_path):
    write(tmp_path, "demo", prd=FIVE, design=table("yes").replace("| user ", ""), decision_history="x")
    assert ready(tmp_path, "demo")[0] == 1
    write(tmp_path, "demo", design=table("yes").replace("Who pays?", "a | b?"))
    assert ready(tmp_path, "demo")[0] == 1


def test_a_research_feature_is_judged_by_its_three_types(tmp_path):
    write(tmp_path, "study", proposal=FIVE, synthesis=table("yes"))
    assert [s.split(";")[0].split(":")[0] for s in ready(tmp_path, "study")[1]] == ["QUES-A is marked blocking", "there is no judgment-log"]


def test_a_folder_that_is_no_feature_is_refused(tmp_path):
    write(tmp_path, "demo", prd=FIVE)
    code, [error] = ready(tmp_path, "demo/prd")
    assert code == 1 and "is not the folder of a feature" in error
    assert "is not the folder of a feature" in ready(tmp_path, "typo")[1][0]


def test_the_requirement_and_link_checks_read_every_feature_of_another_repository(tmp_path):
    write(tmp_path, "demo", prd="## Functional Requirements\n\n**PRD-A** x\n", design="## Design\n")
    out = subprocess.run([sys.executable, str(SCRIPT)], cwd=tmp_path, capture_output=True, text=True).stdout
    assert "demo-prd.md\tPRD-A is in no design document" in out
