"""TST-BM: how much code detail a design holds is written once on each side (ARD-EG).

The spec home is document-standard DSGN-H; the skill home is Chapter 2 of
SPEC-STANDARD.md. Both name the six kinds a design may hold and what stays out,
and both say that a name the design states changes the design when it changes.
The skill files that used to carry a list of their own cite Chapter 2, and the
old test ("the implementation can change while outside behavior stays") is gone.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DSGN = ROOT / "docs/features/spec-driven-development/features/document-standard/design/document-standard-design.md"
ORGANIZE = ROOT / "skills/spec-organize"
STANDARD = ORGANIZE / "SPEC-STANDARD.md"
CHAPTER_2 = "SPEC-STANDARD.md#chapter-2--what-to-write-what-to-skip-how-to-say-it"

KINDS_ZH = ["接口", "数据模型", "schema", "方法名", "错误码", "API 约定", "关键字"]
KINDS_EN = ["interface", "data model", "schema", "method", "error code", "API contract", "keyword"]
OUT_ZH = ["私有方法", "类的层级", "算法的正文", "整段的代码", "框架内部"]
OUT_EN = ["private method", "class hierarch", "algorithm", "code listing", "framework internals"]
OLD_TEST = re.compile(r"implementation can change while|外部看到的行为不变")


def _section(path: Path, heading: str, level: str) -> str:
    """The text from the heading that starts with `heading` to the next heading of that level."""
    text = path.read_text(encoding="utf-8")
    start = text.index(f"\n{level} {heading}")
    end = text.find(f"\n{level} ", start + 1)
    return text[start : end if end != -1 else len(text)]


def _dsgn_h() -> str:
    return _section(DSGN, "DSGN-H ", "###")


def _chapter_2() -> str:
    return _section(STANDARD, "Chapter 2 ", "##")


def test_spec_home_names_the_six_kinds_and_what_stays_out():
    clause = _dsgn_h()
    assert [w for w in KINDS_ZH + OUT_ZH if w not in clause] == []
    assert "不读代码也能看懂" in clause
    assert "PRD-AH" in clause and "#ard-eg" in clause


def test_skill_home_names_the_six_kinds_and_what_stays_out():
    chapter = _chapter_2()
    assert [w for w in KINDS_EN + OUT_EN if w not in chapter] == []
    assert "without opening the code" in chapter


def test_both_homes_say_a_stated_name_changes_the_design():
    assert "写了的名字" in _dsgn_h()
    assert "name the design states" in _chapter_2()


def test_both_homes_keep_the_scope_and_the_definition_file_rule():
    clause, chapter = _dsgn_h(), _chapter_2()
    assert "impl-plan" in clause and "test-plan" in clause and "不整份抄" in clause
    assert "impl-plan" in chapter and "test-plan" in chapter and "copy it whole" in chapter


def test_old_test_is_gone_from_the_standard_and_the_skill_files():
    texts = {"DSGN-H": _dsgn_h()}
    for name in ("SPEC-STANDARD.md", "SPEC-SCOPE.md", "CONTENT-PRIORITY.md", "AUTHORITY-BY-CONCERN.md", "SKILL.md"):
        texts[name] = (ORGANIZE / name).read_text(encoding="utf-8")
    assert [name for name, text in texts.items() if OLD_TEST.search(text)] == []


def test_other_skill_files_cite_chapter_2_instead_of_a_list_of_their_own():
    scope = (ORGANIZE / "SPEC-SCOPE.md").read_text(encoding="utf-8")
    assert CHAPTER_2 in scope and "Do not describe:" not in scope
    assert CHAPTER_2 in (ORGANIZE / "CONTENT-PRIORITY.md").read_text(encoding="utf-8")
    assert CHAPTER_2 in (ORGANIZE / "AUTHORITY-BY-CONCERN.md").read_text(encoding="utf-8")
    for skill in ("spec-write", "spec-review"):
        text = (ROOT / "skills" / skill / "SKILL.md").read_text(encoding="utf-8")
        assert "SPEC-STANDARD.md` Chapter 2" in text, skill
