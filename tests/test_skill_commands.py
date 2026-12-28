"""TST-BU of spec-driven-development: the skills call the scripts and no longer teach those steps by hand (ARD-EM).

Every command a skill names is given to the real parser of its script, so a skill cannot name a command or an option
that is not there. It reads text only: whether a model follows it is for the evaluations.
"""
import itertools
import re
import shlex
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import sdd_tracker  # noqa: E402
import spec  # noqa: E402

PAGES = {p.relative_to(ROOT).as_posix(): p.read_text(encoding="utf-8")
         for root in ("skills", "import-skills") for p in sorted((ROOT / root).rglob("*.md")) if "tests" not in p.parts}
CODE = re.compile(r"^ *```[a-z]*\n(.*?)^ *```|`([^`\n]+)`", re.S | re.M)
# "…/tools/x.py" …, tools/x.py … or a bare spec.py …; a script in another folder, `<folder>/x.py`, is not one of these
SCRIPT = re.compile(r'(?:python3 )?(?:"?\$\{CLAUDE_PLUGIN_ROOT\}/tools/|tools/)?(\w+\.py)"?(?: +(.*))?')
TRACKER = re.compile(r"(claim|done|add|next|open|handoff|resume)(?: +(?=[<\"-])(.*))?")
# Only these skills say a command of the tracker script by its name alone.
SAY_TRACKER = ("skills/spec-ticket/SKILL.md", "skills/spec-write/SKILL.md", "import-skills/wayfinder/SKILL.md", "import-skills/implement/SKILL.md")
FILLED = {"<feature>": "demo", "<type>": "prd", "<state>": "done", "<n>": "1", "<PREFIX>": "ARD"}


def ways(text: str) -> list[list[str]]:
    """The argument lists that a written form stands for: `<n>` and `…` become values, `[x]` may be left out, `a|b` is a choice."""
    text = text.replace(r"\|", "|").replace("…", "x")
    text = re.sub(r"<[^<>]+>", lambda m: FILLED.get(m[0], "x"), text)
    text = re.sub(r" *\[[^\]]*\]", "", text)
    return [list(way) for way in itertools.product(*(word.split("|") for word in shlex.split(text)))]


def commands() -> list[tuple[str, str, str]]:
    """(page, script, what follows its name) for every command in code marks."""
    found = []
    for page, text in PAGES.items():
        for block, span in CODE.findall(text):
            for line in block.splitlines() if block else [span]:
                line = line.strip()
                if (hit := SCRIPT.fullmatch(line)) and (ROOT / "tools" / hit[1]).is_file():
                    found.append((page, hit[1], hit[2] or ""))
                elif page in SAY_TRACKER and (hit := TRACKER.fullmatch(line)):
                    found.append((page, "sdd_tracker.py", line))
    return found


COMMANDS = commands()


def accepted(script: str, given: list[str], monkeypatch) -> bool:
    try:
        if script == "sdd_tracker.py":
            sdd_tracker.arguments(given)
        else:
            for name in ("new", "index", "show_id", "cite", "log", "mark", "decide"):
                monkeypatch.setattr(spec, name, lambda args: None)
            monkeypatch.setattr(sys, "argv", ["spec.py", *given])
            spec.main()
    except SystemExit as stop:
        return not stop.code
    return True


def test_every_script_a_skill_names_below_tools_exists():
    named = {(page, name) for page, text in PAGES.items() for name in re.findall(r"(?<![\w/>])(?:\$\{CLAUDE_PLUGIN_ROOT\}/)?tools/(\w+\.(?:py|sh))", text)}
    assert len(named) > 10
    assert not sorted((page, name) for page, name in named if not (ROOT / "tools" / name).is_file())


@pytest.mark.parametrize("page,script,rest", sorted(set(c for c in COMMANDS if c[1] in ("spec.py", "sdd_tracker.py") and c[2])))
def test_the_script_takes_the_command_a_skill_names(page, script, rest, monkeypatch, capsys):
    subcommands = {"spec.py": "new index id cite log mark decide", "sdd_tracker.py": "claim done add next open handoff resume"}[script].split()
    for given in ways(rest):
        if len(given) == 1 and rest.split()[0] in subcommands:
            continue  # the name alone, as in "write it with `spec.py log`"; its form stands elsewhere
        if rest == "<command>":
            continue
        assert accepted(script, given, monkeypatch), f"{page}: {script} {rest}\n{given}\n{capsys.readouterr().err}"


def test_the_options_of_the_other_scripts_are_in_their_help():
    wrong, helps = [], {}
    for page, script, rest in COMMANDS:
        for option in re.findall(r"(?<![\w-])--[a-z][a-z-]+", rest):
            if script not in helps:
                helps[script] = subprocess.run([sys.executable, str(ROOT / "tools" / script), "--help"], capture_output=True, text=True, cwd=ROOT).stdout
            if not re.search(rf"{option}(?![\w-])", helps[script]):
                wrong.append(f"{page}: {script} {option}")
    assert {"run_spec_checks.py", "build_sdd_site.py", "compare_review_report.py", "spec.py", "sdd_tracker.py"} <= set(helps)
    assert not wrong


def test_the_marks_a_skill_names_are_marks_the_script_writes():
    """`mark` takes any word when it reads its arguments and refuses a wrong one later."""
    seen = 0
    for page, script, rest in COMMANDS:
        if script == "spec.py" and rest.startswith("mark "):
            for _, _, name, state, *_ in ways(rest):
                kind = name.split("-")[0]
                if kind in spec.STATES:
                    seen += 1
                    assert state in spec.STATES[kind], f"{page}: {rest}"
    assert seen


# A step the script does | the command | the skills that name it | how the skills taught it before 2026-12-28
WRITE, ORGANIZE, REVIEW, INGEST, PUBLISH, TICKET, WAYFINDER, IMPLEMENT = (
    "skills/spec-write", "skills/spec-organize", "skills/spec-review", "skills/spec-ingest", "skills/spec-publish",
    "skills/spec-ticket", "import-skills/wayfinder", "import-skills/implement")
STEPS = {
    "take a ticket": (r"`claim <n>`", (TICKET, WAYFINDER, IMPLEMENT), r"claimed-by: <|gh issue view"),
    "finish a ticket": (r"`done <n>[` ]", (TICKET, WAYFINDER, IMPLEMENT), r"gh issue close|gh issue comment|done: <code repo>@"),
    "open tickets": (r"`(?:open <feature>|add \")", (TICKET, WAYFINDER), r"gh issue create"),
    "find the next one": (r"`next[` ]", (TICKET, WAYFINDER, IMPLEMENT), r"gh api|gh issue list"),
    "hand over": (r"`handoff[` ]", (TICKET, WAYFINDER, IMPLEMENT), r"## Handoff — <|handed-off: <"),
    "take over": (r"\bresume(?:`| --goal)", (TICKET, WAYFINDER, IMPLEMENT, WRITE), r"branch: <branch>|gh \.\.\. --jq"),
    "find the tracker": (r"sdd_tracker\.py|\*\*spec-ticket\*\*|/spec-ticket", (TICKET, WAYFINDER, IMPLEMENT, WRITE), r"ww tracker resolve|wayfinder interfaces"),
    "make a document": (r"spec\.py\"? new <feature>", (WRITE, ORGANIZE, REVIEW, INGEST), r"^ *state: draft|# (?:Review|Gap) Report"),
    "keep the index": (r"`spec\.py index`", (WRITE, ORGANIZE), r"[Rr]egenerate .{0,20}INDEX"),
    "write the Change Log": (r"`spec\.py log[` ]", (WRITE, ORGANIZE), r"\| ?Version ?\| ?Date"),
    "record a decision": (r"`spec\.py decide[` ]", (WRITE, ORGANIZE), r"\| ?ID ?\| ?Date ?\| ?Decision"),
    "mark a task or a test": (r"`spec\.py mark ", (WRITE, IMPLEMENT), None),
    "take an id or a link": (r"`spec\.py (?:id|cite) ", (WRITE,), None),
    "check a document": (r"run_spec_checks\.py\"? docs/features|run_spec_checks\.py\" \[", (WRITE, ORGANIZE, REVIEW), None),
    "ready for the plans": (r"--ready docs/features/<f>/", (WRITE, WAYFINDER), None),
    "find stale pages": (r"build_sdd_site\.py\" --check", (WRITE, PUBLISH), r"newer than"),
    "finish a review report": (r"compare_review_report\.py\" --finish <report>", (REVIEW,), r"^- Verdict: "),
}
SDD = (WRITE, ORGANIZE, REVIEW, INGEST, PUBLISH, TICKET, WAYFINDER, IMPLEMENT, "skills/spec-pipeline", "skills/spec-html-standard")
# The standard defines the forms, and Jira has no script: both write them out.
BY_HAND = ("skills/spec-organize/SPEC-STANDARD.md", "skills/spec-ticket/JIRA.md")


@pytest.mark.parametrize("step", STEPS)
def test_a_fixed_step_is_a_command_and_not_taught_by_hand(step):
    command, skills, by_hand = STEPS[step]
    assert not [s for s in skills if not re.search(command, PAGES[f"{s}/SKILL.md"])], "these do not name the command"
    if by_hand:
        assert not [p for p, text in PAGES.items() if p.startswith(tuple(f"{s}/" for s in SDD)) and p not in BY_HAND
                    and re.search(by_hand, text, re.M)], "these teach the step"


# What a script cannot decide. test_tst_bo_spec_write_entry, test_tst_aa_wayfinder and test_tst_af_tracker look after
# spec-write, wayfinder, spec-ticket and implement.
STILL_ASKED = {
    "skills/spec-review/SKILL.md": [
        "Never change a severity to make the counts fit", "Ask row 1 only", "Do not edit the spec", "Never commit the file",
        "Make no web call before you have the answer", "a question to the human, keep or change",
    ],
    "skills/spec-organize/SKILL.md": [
        "Wait for the answer", "ask the user whether to merge or to rename", "never pick a side silently", "no decision is dropped",
        "Never change the text between `<!-- PROTECTED -->`", "Do not guess what replaces a name that is gone",
    ],
    "skills/spec-ingest/SKILL.md": [
        "are the sorting and the feature name right?", "Without a confirmation, stop", "Do not ask for new facts", "never commit the file",
    ],
    "skills/spec-publish/SKILL.md": [
        "ask the user whether to rebuild", "Never deploy a spec site to GitHub Pages", "Never move, copy or edit a project's spec files",
        "do not say that the site is published",
    ],
    "skills/spec-write/SKILL.md": ["is changed only after the user agreed to that change"],
    "import-skills/wayfinder/SKILL.md": ["never replaces the interview"],
}


@pytest.mark.parametrize("page", STILL_ASKED)
def test_what_a_person_or_the_model_decides_is_still_written(page):
    assert not [said for said in STILL_ASKED[page] if said not in PAGES[page]]
