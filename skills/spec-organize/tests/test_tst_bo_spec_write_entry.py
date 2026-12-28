"""TST-BO: spec work starts with spec-write, and it runs spec-review itself (ARD-EI).

The spec home is DSGN-G of the spec-write design, with the chart 「起点：第 0 步」; the skill
home is step 0 and step 14 of `skills/spec-write/SKILL.md`. These tests read text only: that
step 0 is there and says what it must, that step 14 asks first and then calls the skill, that
the description says spec work starts here, and that spec-review can still be called alone.
Two more tests hold DSGN-B and DSGN-D: the table of step 2 names every section of
SPEC-STANDARD.md, and every command of `spec.py` that the skill names exists.
Whether a new user's first request really goes this way is skill-factory TST-AG, by hand.
"""

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]
SKILL = ROOT / "skills/spec-write/SKILL.md"
REVIEW = ROOT / "skills/spec-review/SKILL.md"
STANDARD = ROOT / "skills/spec-organize/SPEC-STANDARD.md"
SPEC_TOOL = ROOT / "tools/spec.py"
DESIGN = ROOT / "docs/features/skill-factory/features/spec-write/design/spec-write-design.md"
PIPELINE = ROOT / "docs/features/spec-driven-development/features/pipeline/design/pipeline-design.md"


def _front(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8").split("---")[1])


def _step(number: int) -> str:
    """The whole step: its first line and the indented lines and lists that belong to it."""
    process = SKILL.read_text(encoding="utf-8").split("\n## Process\n")[1].split("\n### ")[0]
    return next(step for step in re.split(r"\n(?=\d+\. )", process) if step.startswith(f"{number}. "))


def _reading_table() -> dict[str, list[str]]:
    """Step 2: the work -> the sections of SPEC-STANDARD.md to read for it."""
    part = SKILL.read_text(encoding="utf-8").split("\n### What to read in SPEC-STANDARD.md\n")[1].split("\n### ")[0]
    rows = [line.strip("| ").split(" | ") for line in part.splitlines() if line.startswith("| ")]
    return {work: [name.strip() for name in names.split(";")] for work, names in rows[1:]}


def _sections() -> list[str]:
    return re.findall(r"(?m)^## (.+)$", STANDARD.read_text(encoding="utf-8"))


def test_step_0_says_where_the_work_stands_and_goes_on():
    step = _step(0)
    for needed in (
        "**Start here (ARD-EI).**",
        "at most three lines",
        "where the work stands, what this run does, and what comes after it",
        "go on without waiting for an answer",
    ):
        assert needed in step, f"spec-write step 0 must say {needed!r}"


def test_step_0_names_the_five_cases_and_the_skills_it_calls_or_names():
    step = _step(0)
    cases = [
        "**No feature yet**",
        "**Material at hand but no document**",
        "**A draft to finish:**",
        "**A committed document to change:**",
        "**Written and waiting for review:**",
    ]
    assert [c for c in cases if c not in step] == []
    assert [step.index(c) for c in cases] == sorted(step.index(c) for c in cases)
    assert "call the Skill tool with `spec-ingest`" in step
    # spec-ingest hands its table back by invoking this skill: step 0 must not send it there again
    assert "that spec-ingest has not sorted yet" in step
    assert "do not call it again for that table" in step
    # a draft or an edit goes through every step from 1 on, the name check of step 14 included
    assert "steps 1 to 13" not in step
    assert "`spec-ticket` opens the tickets: name it, do not run it unasked" in step
    assert "Make no feature directory before the human has confirmed its name and split" in step


def test_step_14_asks_first_and_then_calls_spec_review_itself():
    step = _step(14)
    for needed in (
        "Before commit, ask whether to run spec-review (PIPE-A-D).",
        "When the user says yes, run it yourself: call the Skill tool with `spec-review`",
        "When the user asks for a review at any other moment, do not ask again",
        "spec-review can still be called on its own",
        "Never write `skipped by user` unless the user said so",
        "needs neither the question nor the `Spec-Review:` line",
    ):
        assert needed in step, f"spec-write step 14 must say {needed!r}"
    assert step.index("ask whether to run spec-review") < step.index("call the Skill tool with `spec-review`")


def test_the_numbered_steps_kept_their_numbers():
    lines = SKILL.read_text(encoding="utf-8").splitlines()
    start = lines.index("## Process")
    end = lines.index("### What to read in SPEC-STANDARD.md")
    numbers = [int(line.split(". ", 1)[0]) for line in lines[start:end] if line[:1].isdigit()]
    assert numbers == list(range(17))
    assert _step(1).startswith("1. Find where this work is tracked")
    assert _step(4).startswith("4. **One fact, one home.** Search for every document that states the same fact")
    assert _step(13).startswith("13. **Readability pass.**")


def test_step_2_names_every_section_of_the_standard_and_reads_it_all_in_doubt():
    """DSGN-B: a section that no row names would be a rule that nobody reads."""
    named = [name for names in _reading_table().values() for name in names]
    unnamed = [title for title in _sections() if not any(title.startswith(name) for name in named)]
    assert unnamed == [], "add these sections of SPEC-STANDARD.md to the table of step 2"
    gone = {name for name in named if not any(title.startswith(name) for title in _sections())}
    assert gone == {"the text above the first section", "and the row of the software type whose rules its type follows"}
    assert "When in doubt, read all of it." in _step(2)


def test_step_2_puts_what_an_ordinary_design_needs_into_two_rows():
    """The rules for the text itself are read every time, those of a design with the design."""
    table = _reading_table()
    always = ["IDs", "Edits to existing prose", "Concise", "Citing instead of repeating", "Readability", "Levels of content",
              "Conflicts", "Chapter 1", "Chapter 2", "Chapter 3"]
    assert [name for name in always if name not in table["Always"]] == []
    assert table["A `design`"] == ["Required sections", "Open questions", "Sub-problem ownership", "Figures"]
    new = next(names for work, names in table.items() if work.startswith("A new document"))
    assert [n for n in ("Path & filename", "Frontmatter", "Size", "INDEX / book") if n not in new] == []


def test_the_commands_the_skill_names_exist_and_the_judgment_stays_with_the_user():
    """DSGN-D: the script has the form, the skill has what to decide first."""
    text = SKILL.read_text(encoding="utf-8")
    named = set(re.findall(r"`spec\.py ([a-z]+)", text))
    assert named == {"new", "index", "id", "cite", "log", "mark", "decide"}
    tool = SPEC_TOOL.read_text(encoding="utf-8")
    assert [name for name in named if f'command("{name}"' not in tool] == []
    for needed in ("Never make one up because a script asks for it", "When a script refuses, do what its message says",
                   "When a script is missing or cannot run", "Never choose for the human",
                   "Do not add an ARD by default", "never write a reason the human did not give"):
        assert needed in text, needed


def test_description_says_spec_work_starts_here():
    raw = _front(SKILL)["description"]
    assert len(raw) <= 1024
    description = " ".join(raw.split())  # the YAML block wraps lines
    assert description.startswith("Use when")
    assert "Spec work starts here" in description
    assert "load it first, before you open a file or run a command" in description
    assert "runs spec-review itself" in description


def test_spec_review_can_still_be_called_alone():
    description = _front(REVIEW)["description"]
    assert description.startswith("Use when")
    assert "Not an entry skill" not in description


def test_the_spec_says_the_same():
    design = DESIGN.read_text(encoding="utf-8")
    assert "**DSGN-G 起点。**" in design
    assert "### 起点：第 0 步" in design
    assert design.index("### 起点：第 0 步") < design.index("### Process：第 1 到 5 步")
    for needed in ("最多三行", "不等用户回话", "用 Skill 工具调用 spec-ingest", "带着分拣表回来时不再调用它", "用 Skill 工具调用 spec-review", "spec-review 仍然可以单独叫"):
        assert needed in design, needed
    pipeline = PIPELINE.read_text(encoding="utf-8")
    assert "PIPE-A-D 由 spec-write 执行" in pipeline
    assert "提交前由 wayfinder 询问" not in pipeline.split("## Change Log")[0]
