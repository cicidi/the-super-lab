"""tools/spec.py log, mark and decide: the row, the mark and the decision it writes have the forms the checks ask for."""
import os
import subprocess
import sys
from datetime import date
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "skills/spec-organize/tests"), str(ROOT / "tools")]
from check_commit_gates import _only_marks  # noqa: E402
from checks.change_log import check_change_log  # noqa: E402
from checks.decision_deps import check_decision_deps  # noqa: E402
from checks.decision_log import check_decision_log  # noqa: E402
from checks.marks import check_marks  # noqa: E402
from checks.open_questions import check_open_questions  # noqa: E402
from checks.struck_links import check_struck_links  # noqa: E402

TODAY = date.today().isoformat()
ENV = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
LOG = "\n## Change Log\n\n| Version | Date | Change |\n|---|---|---|\n"


def git(repo, *args):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=repo, env=ENV, check=True, capture_output=True)


def spec(repo, *args, code=0):
    """What the tool said."""
    run = subprocess.run([sys.executable, "-B", str(ROOT / "tools/spec.py"), *args], cwd=repo, env=ENV, capture_output=True, text=True)
    assert run.returncode == code, run.stdout + run.stderr
    assert "Traceback" not in run.stderr, run.stderr
    return run.stdout + run.stderr


def doc(repo, kind, body, feature="demo", state="draft", name=""):
    path = repo / f"docs/features/{feature}/{kind}/{name or f'{feature}-{kind}.md'}"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"---\nfeature: {feature}\ntype: {kind}\nstate: {state}\n---\n\n# {feature} — {kind}\n{body}", encoding="utf-8")
    return path


@pytest.fixture
def repo(tmp_path):
    git(tmp_path, "init", "-q")
    return tmp_path


# log

@pytest.mark.parametrize("before, kind, state, after", [
    ("1.2.3", "major", "final", "2.0.0"),
    ("1.2.3", "minor", "draft", "1.3.0"),
    ("1.2.3", "patch", "draft", "1.2.4"),
    ("0.2.3", "major", "draft", "0.3.0"),  # not final yet: a changed requirement raises MINOR
    ("0.2.3", "patch", "final", "1.0.0"),
    ("1.4", "patch", "draft", "1.4.1"),
    ("—", "patch", "draft", "0.1.0"),
    ("—", "minor", "final", "1.0.0"),
])
def test_the_version_follows_the_kind_of_change(repo, before, kind, state, after):
    path = doc(repo, "prd", f"{LOG}| {before} | 2026-12-01 | first |\n", state=state)
    spec(repo, "log", str(path), f"--{kind}", "said a | b")
    assert path.read_text().endswith(f"| {after} | {TODAY} | said a \\| b |\n")
    assert not check_change_log(path)


def test_a_log_without_the_column_gets_it(repo):
    path = doc(repo, "prd", "\n## Change Log\n\n| 日期 | 改了什么 |\n|---|---|\n| 2026-11-01 | 初版 |\n")
    spec(repo, "log", "docs/features/demo/prd/demo-prd.md", "--minor", "added PRD-B", "--exception")
    head, _, old, new = path.read_text().splitlines()[-4:]
    assert (head, old) == ("| Version | 日期 | 改了什么 |", "| — | 2026-11-01 | 初版 |")
    assert new.startswith(f"| 0.1.0 | {TODAY} | added PRD-B (") and "ARD-ED" in new
    assert not check_change_log(path)


@pytest.mark.parametrize("odd", ["\r\n", "\u2028", "\x0c"])
def test_a_line_end_that_the_tool_would_change_is_refused(repo, odd):
    path = doc(repo, "prd", f"\none{odd}two\n{LOG}")
    with path.open("w", encoding="utf-8", newline="") as f:
        f.write(f"---\ntype: prd\n---\none{odd}two\n{LOG}")
    before = path.read_bytes()
    assert "line end" in spec(repo, "log", str(path), "--minor", "added PRD-B", code=1)
    assert path.read_bytes() == before


def test_the_same_row_is_not_written_twice(repo):
    path = doc(repo, "prd", LOG)
    spec(repo, "log", str(path), "--minor", "added PRD-B")
    once = path.read_text()
    assert "nothing" in spec(repo, "log", str(path), "--minor", "added PRD-B")
    assert path.read_text() == once


@pytest.mark.parametrize("text, said", [("x" * 201, "201 characters"), ("a\n" * 11, "11 lines"), (" ", "empty")])
def test_a_text_over_the_limit_of_an_edit_is_refused(repo, text, said):
    path = doc(repo, "prd", LOG)
    before = path.read_text()
    assert said in spec(repo, "log", str(path), "--minor", text, code=1)
    assert path.read_text() == before


def test_log_refuses_what_it_cannot_write_to(repo):
    assert "docs/features" in spec(repo, "log", "nowhere.md", "--minor", "x", code=1)
    assert "## Change Log" in spec(repo, "log", str(doc(repo, "prd", "\n## Overview\n")), "--minor", "x", code=1)


def test_a_log_with_the_newest_row_first_gives_no_version_twice(repo):
    path = doc(repo, "prd", f"{LOG}| 1.4.0 | 2026-12-02 | second |\n| 1.3.0 | 2026-12-01 | first |\n")
    spec(repo, "log", str(path), "--minor", "third")
    assert path.read_text().endswith(f"| 1.5.0 | {TODAY} | third |\n")


@pytest.mark.parametrize("last", ["| 0.2.0 |", "| 0.2.0 | 2026-12-02 |", "| |"])
def test_a_row_that_lacks_cells_does_not_stop_the_log(repo, last):
    path = doc(repo, "prd", f"{LOG}| 0.1.0 | 2026-12-01 | first |\n{last}\n")
    spec(repo, "log", str(path), "--minor", "third")
    after = "0.3.0" if "0.2.0" in last else "0.2.0"
    assert path.read_text().endswith(f"{last}\n| {after} | {TODAY} | third |\n")


# mark

PLAN = """
## IMPL-A — first

Status: todo

**Depends on:** none

## IMPL-B — second

**状态：** 进行中：还差一步
**依赖：** 无

```
Status: todo
```

### IMPL-C — third
Verify: x
"""


@pytest.mark.parametrize("ident, args, line", [
    ("IMPL-A", ["in progress"], "Status: in progress"),
    ("IMPL-A", ["in progress", "the", "tests"], "Status: in progress: the tests"),
    ("IMPL-A", ["done", "a1b2c3d"], f"Status: done {TODAY} (a1b2c3d)"),
    ("IMPL-B", ["done", "PR #7"], f"**状态：** done {TODAY} (PR #7)"),
    ("IMPL-B", ["dropped", "ARD-C"], f"**状态：** dropped {TODAY} (ARD-C)"),
    ("IMPL-C", ["todo"], "Status: todo"),
])
def test_the_status_of_a_task(repo, monkeypatch, ident, args, line):
    path = doc(repo, "impl-plan", PLAN + LOG)
    git(repo, "add", "."), git(repo, "commit", "-qm", "x")
    spec(repo, "mark", str(path), ident, *args)
    below = path.read_text().split(f"{ident} — ")[1].splitlines()[:4]
    assert line in below
    assert not check_marks(path)
    git(repo, "add", ".")
    monkeypatch.chdir(repo)
    assert _only_marks(path.relative_to(repo))  # so the commit needs no Spec-Review line


@pytest.mark.parametrize("before, after", [("**Status: todo**", "**Status:** in progress"), ("- **状态：未开始**", "- **状态：** in progress"),
                                           ("**Status**: todo", "**Status**: in progress")])
def test_a_status_that_is_bold_as_a_whole_keeps_its_stars_in_pairs(repo, before, after):
    path = doc(repo, "impl-plan", f"\n## IMPL-A — first\n\n{before}\n{LOG}")
    spec(repo, "mark", str(path), "IMPL-A", "in progress")
    assert after in path.read_text().splitlines()
    assert not check_marks(path)


CASES = """
## Test Cases

| ID | 场景 | 结果 |
|---|---|---|
| TST-A | a \\| b   | 未跑 |
| **TST-B** | c | |

| ID | Case |
|---|---|
| TST-C | d |
| TST-D | e |

### TST-E — by hand

Result: pass 2026-01-01

## Test Execution Order

| ID | Why |
|---|---|
| TST-A | first |
"""


@pytest.mark.parametrize("ident, args, line", [
    ("TST-A", ["pass"], f"| TST-A | a \\| b   | pass {TODAY} |"),
    ("TST-A", ["fail", "x | y"], f"| TST-A | a \\| b   | fail {TODAY}: x \\| y |"),
    ("TST-B", ["n/a", "no camera"], "| **TST-B** | c | n/a: no camera |"),
    ("TST-E", ["not run"], "Result: not run"),
])
def test_the_result_of_a_case(repo, monkeypatch, ident, args, line):
    path = doc(repo, "test-plan", CASES + LOG)
    git(repo, "add", "."), git(repo, "commit", "-qm", "x")
    spec(repo, "mark", str(path), ident, *args)
    assert line in path.read_text().splitlines()
    assert "| TST-A | first |" in path.read_text()
    assert not check_marks(path)
    git(repo, "add", ".")
    monkeypatch.chdir(repo)
    assert _only_marks(path.relative_to(repo))


def test_a_table_without_the_column_gets_it(repo):
    path = doc(repo, "test-plan", CASES + LOG)
    spec(repo, "mark", str(path), "TST-C", "pass", "3 of 3")
    assert f"| ID | Case | Result |\n|---|---| --- |\n| TST-C | d | pass {TODAY}: 3 of 3 |\n| TST-D | e |  |\n" in path.read_text()
    assert not check_marks(path)


def test_an_answered_question_no_longer_blocks(repo):
    path = doc(repo, "design", "\n## Open Questions\n\n| ID | 问题 | 目前答案 | Owner | Blocking |\n|---|---|---|---|---|\n"
               "| QUES-A | tiers? | two so far | user | yes |\n" + LOG)
    assert "two so far" in spec(repo, "mark", str(path), "QUES-A", "decided", "no tiers")
    assert f"| QUES-A | tiers? | decided ({TODAY}): no tiers | user | no |" in path.read_text()
    assert not check_open_questions(path)


def test_an_answer_never_lands_in_a_table_of_another_form(repo):
    path = doc(repo, "design", "\n## Open Questions\n\n| ID | Question | Answer so far | Blocking | Owner |\n|---|---|---|---|---|\n"
               "| QUES-A | tiers? | two so far | yes | user |\n" + LOG)
    before = path.read_text()
    assert "Blocking" in spec(repo, "mark", str(path), "QUES-A", "decided", "no tiers", code=1)
    assert path.read_text() == before
    path.write_text(before.replace("| Blocking | Owner |\n|---|---|---|---|---|", "| Blocking |\n|---|---|---|---|").replace("| yes | user |", "| yes |")
                    .replace("Answer so far", "Owner").replace("two so far", "user"))
    assert "Answer so far" in spec(repo, "mark", str(path), "QUES-A", "decided", "no tiers", code=1)  # it would take the place of the owner


@pytest.mark.parametrize("args, said", [
    (["IMPL-Z", "todo"], "IMPL-Z"),
    (["IMPL-A", "done"], "commit"),
    (["IMPL-A", "finished"], "in progress"),
    (["TST-A", "pass"], "test-plan"),
    (["PRD-A", "todo"], "IMPL"),
])
def test_a_mark_that_cannot_be_written_is_refused(repo, args, said):
    path = doc(repo, "impl-plan", PLAN + LOG)
    before = path.read_text()
    assert said in spec(repo, "mark", str(path), *args, code=1)
    assert path.read_text() == before


# decide

HISTORY = """
## Decision Log

| ID | Date | Decision |
|---|---|---|
| ARD-B | 2026-12-27 | two |
| ARD-A | 2026-12-26 | one |

## Evidence Appendix

<a id="ard-b"></a>

### ARD-B — two

**Reason.** r

**Depends on:** ARD-A

<a id="ard-a"></a>

### ARD-A — one

**Reason.** r

**Depends on:** none
"""
GIVEN = ["--title", "three", "--reason", "it broke", "--rejected", "waiting", "--depends-on"]


@pytest.fixture
def history(repo):
    path = doc(repo, "decision-history", HISTORY + LOG)
    git(repo, "add", "."), git(repo, "commit", "-qm", "x")
    return path


def test_a_decision_gets_its_row_and_its_entry(repo, history):
    said = spec(repo, "decide", "demo", *GIVEN, "ARD-B")
    text = history.read_text()
    assert f"|---|---|---|\n| ARD-C | {TODAY} | three |\n| ARD-B" in text
    assert ('## Evidence Appendix\n\n<a id="ard-c"></a>\n\n### ARD-C — three\n\n**Reason.** it broke\n\n'
            '**Rejected.** waiting\n\n**Depends on:** ARD-B\n\n<a id="ard-b"></a>\n') in text
    assert not check_decision_log(history) and not check_decision_deps(repo)
    assert "--minor" in said
    assert "ARD-C" in spec(repo, "decide", "demo", *GIVEN, "ARD-B")  # a second time
    assert history.read_text() == text


def test_decide_ignores_directories_named_like_history_files(repo, history):
    (repo / "docs/features/other/decision-history/example.md").mkdir(parents=True)
    (history.parent / "demo-decision-history-extra.md").mkdir()

    spec(repo, "decide", "demo", *GIVEN, "ARD-B")

    assert f"| ARD-C | {TODAY} | three |" in history.read_text()
    assert "**Depends on:** ARD-B" in history.read_text().split("### ARD-C — three", 1)[1]


def test_a_superseded_decision_is_struck_and_what_rests_on_it_is_named(repo, history):
    design = doc(repo, "design", "\nAs [ARD-A](../decision-history/demo-decision-history.md#ard-a) says.\n")
    said = spec(repo, "decide", "demo", *GIVEN, "none", "--supersedes", "ARD-A")
    assert "| ~~ARD-A~~ | 2026-12-26 | ~~one~~ → [ARD-C](#ard-c) |" in history.read_text()
    assert not check_decision_log(history)
    assert "demo/ARD-B" in said and "Dependency review" in said and "--major" in said
    assert f"{design}:9" in said
    design.write_text(design.read_text().replace("ARD-A", "ARD-C").replace("ard-a", "ard-c"))
    assert not check_struck_links(repo / "docs/features")


def test_a_decision_changed_in_part_keeps_its_row_and_gets_a_last_line(repo, history):
    said = spec(repo, "decide", "demo", *GIVEN, "none", "--changes", "ARD-A")
    assert "| ARD-A | 2026-12-26 | one |" in history.read_text()
    assert "**Depends on:** none\n\n**后来的修改。** [ARD-C](#ard-c): three\n\n## Change Log" in history.read_text()
    assert "demo/ARD-B" in said and "UNKNOWN" in said


@pytest.mark.parametrize("first_separator", [" ", "\t"])
def test_decision_update_stays_above_the_next_tab_heading(repo, history, first_separator):
    history.write_text(
        history.read_text().replace("### ARD-B", f"###{first_separator}ARD-B").replace("### ARD-A", "###\tARD-A")
    )

    spec(repo, "decide", "demo", *GIVEN, "none", "--changes", "ARD-B")

    text = history.read_text()
    before_next, after_next = text.split("###\tARD-A", 1)
    update = "**后来的修改。** [ARD-C](#ard-c): three"
    assert update in before_next.split(f"###{first_separator}ARD-B", 1)[1]
    assert update not in after_next


def test_a_decision_of_another_feature_can_be_superseded(repo, history):
    other = doc(repo, "decision-history", HISTORY + LOG, feature="other")
    said = spec(repo, "decide", "demo", *GIVEN, "other/ARD-B", "--supersedes", "other/ARD-A")
    assert "→ [demo/ARD-C](../../demo/decision-history/demo-decision-history.md#ard-c) |" in other.read_text()
    assert "~~" not in history.read_text() and "other/ARD-B" in said


def test_a_new_decision_goes_into_the_current_part(repo, history):
    part = doc(repo, "decision-history", "\n## Decision Log\n\n| ID | Date | Decision |\n|---|---|---|\n\n## Evidence Appendix\n" + LOG,
               name="demo-decision-history-02-later.md")
    spec(repo, "decide", "demo", *GIVEN, "none")
    assert f"| ARD-C | {TODAY} | three |" in part.read_text() and "ARD-C" not in history.read_text()
    assert not check_decision_log(part)


@pytest.mark.parametrize("args, said", [
    (["--title", "t", "--rejected", "x", "--depends-on", "none"], "--reason"),
    (["--title", "t", "--reason", " ", "--rejected", "x", "--depends-on", "none"], "--reason"),
    ([*GIVEN, "ARD-X"], "ARD-X"),
    ([*GIVEN, "nothing"], "none"),
    ([*GIVEN, "ARD-A, garbage"], "garbage"),
    ([*GIVEN, "ARD-A, ARD-b"], "ARD-b"),
    ([*GIVEN, "支付/ARD-A"], "支付/"),
    ([*GIVEN, "ARD-A", "--supersedes", "ARD-A"], "ARD-A"),
    ([*GIVEN, "none", "--supersedes", "ARD-X"], "ARD-X"),
    ([*GIVEN, "none", "--supersedes", "ARD-A, ARD-B"], "one decision"),
    ([*GIVEN, "none", "--changes", ""], "one decision"),
    ([*GIVEN, "ARD-D"], "struck"),
    (["--title", "t", "--reason", "r" * 199, "--rejected", "x", "--depends-on", "none"], "201 characters"),
])
def test_what_only_a_person_can_say_is_not_filled_in(repo, history, args, said):
    history.write_text(history.read_text().replace("| ARD-A |", "| ~~ARD-D~~ | 2026-12-26 | ~~old~~ → [ARD-A](#ard-a) |\n| ARD-A |"))
    before = history.read_text()
    assert said in spec(repo, "decide", "demo", *args, code=1)
    assert history.read_text() == before


def test_a_review_of_a_dependency_is_written_with_the_reason_of_the_user(repo, history):
    spec(repo, "decide", "demo", *GIVEN, "none", "--supersedes", "ARD-A")
    assert "reason" in spec(repo, "mark", str(history), "ARD-B", "keep", "ARD-A", code=1)
    assert "ARD-X" in spec(repo, "mark", str(history), "ARD-B", "keep", "ARD-X", "why", code=1)
    for _ in range(2):
        spec(repo, "mark", str(history), "ARD-B", "keep", "ARD-A", "still true")
    assert history.read_text().count(f"**Depends on:** ARD-A\n\n**Dependency review:** ARD-A {TODAY} keep: still true\n\n<a id=\"ard-a\">") == 1
    assert not check_decision_deps(repo)


def test_a_challenge_is_written_with_the_reason_of_the_user(repo, history):
    assert "reason" in spec(repo, "mark", str(history), "ARD-A", "challenged", "too slow", code=1)
    spec(repo, "mark", str(history), "ARD-A", "challenged", "too slow", "speed does not matter")
    assert f"**Challenged.** {TODAY}: too slow. keep: speed does not matter\n" in history.read_text()
    assert not check_decision_deps(repo)  # a kept challenge is no change


def test_a_challenge_without_quotes_is_not_cut_at_the_first_word(repo, history):
    before = history.read_text()
    assert "quotes" in spec(repo, "mark", str(history), "ARD-A", "challenged", "too", "slow", "speed", "does", "not", "matter", code=1)
    assert history.read_text() == before


def test_a_code_block_at_the_end_of_an_entry_stays_above_the_new_line(repo, history):
    history.write_text(history.read_text().replace("**Depends on:** none\n", "**Depends on:** none\n\nLike this:\n\n```\ncode\n```\n"))
    spec(repo, "decide", "demo", *GIVEN, "none", "--changes", "ARD-A")
    assert "Like this:\n\n```\ncode\n```\n\n**后来的修改。** [ARD-C](#ard-c): three\n\n## Change Log" in history.read_text()
