"""TST-BN: a finished item stays in the body and carries the mark of its kind (ARD-EH).

The spec home is the part 「做完的留在正文」 of document-standard DSGN-E; the skill home is
the section "Finished items stay" of SPEC-STANDARD.md. Both list the four kinds of item
and the mark each already has, and neither says any more that Open Questions holds only
unresolved questions. The concise rule and the trim order point to the rule, and
spec-write and spec-review each state it in one sentence.

The last test reads every Open Questions table under docs/features. A script cannot tell
an answered question from an open one, so it checks what it can: each row either starts
its answer with a word that closes it, or says that it is open. The rows in STILL_OPEN
are known to be open without saying so in those words.
"""

from pathlib import Path

from checks.open_questions import table_rows
from checks.resolved_refs import _CLOSED_ANSWER, _OPEN_ANSWER

ROOT = Path(__file__).resolve().parents[3]
FEATURES = ROOT / "docs/features"
DSGN = FEATURES / "spec-driven-development/features/document-standard/design/document-standard-design.md"
ORGANIZE = ROOT / "skills/spec-organize"
STANDARD = ORGANIZE / "SPEC-STANDARD.md"
SKILL_HOME = "SPEC-STANDARD.md#finished-items-stay-must-ard-eh"

# (feature, id): why the row is open although its answer does not start with an open word.
STILL_OPEN = {
    ("spec-ingest", "QUES-B"): "the agent's proposal waits for review",
    ("document-standard", "QUES-E"): "the direction is set, the conversion of old figures is not",
}


def _between(path: Path, start: str, end: str) -> str:
    text = path.read_text(encoding="utf-8")
    begin = text.index(start)
    return text[begin : text.index(end, begin + len(start))]


def _spec_home() -> str:
    return _between(DSGN, "\n**做完的留在正文（MUST", "\n**可读性（MUST")


def _skill_home() -> str:
    return _between(STANDARD, "\n## Finished items stay (MUST, ARD-EH)", "\n## IDs (MUST)")


def test_spec_home_names_the_four_kinds_and_their_marks():
    part = _spec_home()
    wanted = ["`IMPL-*`", "`TST-*`", "`QUES-*`", "`ARD-*`", "Status: done", "pass 2026", "已定", "`decided`", "后来的修改"]
    assert [w for w in wanted if w not in part] == []
    assert "留在原处" in part and "不因为做完了就被删掉或搬走" in part
    assert "PRD-AI" in part and "#ard-eh" in part


def test_skill_home_names_the_four_kinds_and_their_marks():
    section = _skill_home()
    wanted = ["`IMPL-*`", "`TST-*`", "`QUES-*`", "`ARD-*`", "Status: done", "`pass <date>`", "`decided`", "已定", "后来的修改"]
    assert [w for w in wanted if w not in section] == []
    assert "stays where it is" in section and "never deleted or moved away because it is finished" in section


def test_open_questions_is_no_longer_said_to_hold_only_unresolved_questions():
    clause = _between(DSGN, "\n#### DSGN-E ", "\n#### DSGN-F ")
    assert "还没解决的问题" not in clause
    assert "定了的也留在表里" in clause
    standard = STANDARD.read_text(encoding="utf-8")
    assert "unresolved items" not in standard
    assert "an answered one stays" in standard


def test_concise_rule_trim_order_and_the_two_skills_point_to_the_rule():
    assert "做完的条目和它的标记" in _between(DSGN, "\n**精简（MUST", "\n**引用（MUST")
    assert "做完的条目和它的标记不在删减之列" in _between(DSGN, "\n### DSGN-I ", "\n### DSGN-J ")
    assert "a finished item and its mark (**Finished items stay**)" in _between(STANDARD, "\n## Concise (MUST", "\n## Citing instead of repeating")
    step_6 = next(line for line in (ORGANIZE / "CONTENT-PRIORITY.md").read_text(encoding="utf-8").splitlines() if line.startswith("6. "))
    assert "finished item" in step_6 and SKILL_HOME in step_6
    for skill in ("spec-write", "spec-review"):
        text = (ROOT / "skills" / skill / "SKILL.md").read_text(encoding="utf-8")
        assert "`SPEC-STANDARD.md` §Finished items stay" in text, skill
        assert "`decided` or `已定`" in text, skill


def test_no_answered_question_lacks_the_mark():
    unmarked, tables = [], 0
    for path in sorted(FEATURES.rglob("*.md")):
        if "raw" in path.relative_to(FEATURES).parts:
            continue
        rows = table_rows(path.read_text(encoding="utf-8"))
        if not rows:
            continue
        tables += 1
        feature = path.parent.parent.name
        for cells in rows[1:]:
            answer = cells[2] if len(cells) > 2 else ""
            if cells[0].startswith("~~") or _CLOSED_ANSWER.match(answer) or _OPEN_ANSWER.match(answer):
                continue
            if (feature, cells[0]) not in STILL_OPEN:
                unmarked.append(f"{path.relative_to(ROOT)} {cells[0]}: {answer[:60]}")
    assert tables > 0
    assert unmarked == [], "start the answer with 已定 (decided), or say that the question is open (未定, 留着：)"
