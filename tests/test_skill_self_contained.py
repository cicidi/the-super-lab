"""TST-AF of skill-factory: a skill is complete without the spec (skill-factory ARD-S).

A model that carries out a skill must not need a file under `docs/`. Three things are checked:
a path to one of this repository's spec documents, or to a folder of them, stands only on a line
for the person who changes the skill; what the audits of 2026-12-27 found missing is written out;
the sentences that sent the reader to the spec for a rule are gone.
"""
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SKILL_ROOTS = ("skills", "import-skills", "personal-skills")
# A spec document or a folder below a feature root. The bare root `docs/features/spec-driven-development/`
# does not match: skills use it only as the mark of an SDD repository and open nothing there.
SPEC_PATH = re.compile(r"docs/features/(?:spec-driven-development|skill-factory)/[^\s`]+")
# A line that names the design for the person who changes the skill (CONVENTIONS.md, Citing).
# `- Spec: ` is the same line as an entry of a `## Sources` list.
MAINTAINER = ("Spec: ", "- Spec: ", "**Authoritative spec:**", "**Contract authority:**")
# Sentences that wait for the owner's answer about the `Spec:` family and about "the contract wins"
# (ARD-S). They stay as they are until then; when the answer is carried out, take the entry out.
WAITING = {
    "skills/spec-write/SKILL.md": ["Contract: `${CLAUDE_PLUGIN_ROOT}/docs/"],
    "skills/spec-review/SKILL.md": ["(DSGN-A) defines this skill's inputs, outputs, and boundary;"],
}
WRITTEN_OUT = {
    "skills/spec-write/SKILL.md": [
        "No silent change to an upstream document",
        "it is not a diary of the thinking behind a design",
        "NAMING.md`, Name collisions",
    ],
    "skills/spec-organize/CLEANUP.md": ["| `先搬再清` |", "| `可能被引用` |", "A file counts as cited when"],
    "skills/spec-organize/SPEC-STANDARD.md": [
        "These six are all the optional fields",
        "states five items before Downstream starts",
        "The letters run `A` to `Z`",
        "the phase that writes the test-plan and the impl-plan",
        "the instruction files the AI reads in every session",
        "`review/<YYYY-MM-DD>-<reviewer>-<subject>.md`",
        "ids stay unique in the feature",
    ],
    "skills/spec-review/SKILL.md": ["applies to decisions dated 2026-11-26 or later"],
    "skills/spec-ticket/SKILL.md": [
        "When the body of an issue and its comments disagree, the comments win",
        "what remains, and the suggested next step",
    ],
    # The script does not write to Jira, so the forms it knows are written out for a model here.
    "skills/spec-ticket/JIRA.md": [
        "`claimed-by: <branch> @ <worktree> <time>`",
        "`handed-off: <branch> @ <worktree> <time> — see <epic key>`",
        "`done: <code repo>@<short sha>`",
        "The form of a handoff:",
        "What a ticket says",
    ],
    # A pointer since 2026-12-28 (SDD ARD-EM). The rules it held, the split and the three conditions before
    # Downstream, are written out in wayfinder (below); here only the way to them has to stay.
    "skills/spec-pipeline/SKILL.md": ["when to split a feature, what must hold before Downstream", "the **wayfinder** skill"],
    "import-skills/wayfinder/SKILL.md": [
        "20 hours or less is one feature spec",
        "Every spec commit has a `Tracker:` line, which `resume` and `claim` print",
        "the body and the comments disagree, the comments win",
    ],
}
GONE = {
    "skills/spec-organize/CLEANUP.md": ["Rules and reasons:"],
    "skills/spec-organize/SPEC-HEALTH.md": ["spec-cleanup/` says"],
    "skills/spec-organize/SPEC-STANDARD.md": ["full list in document-standard"],
    "skills/spec-review/SKILL.md": ["from ARD-CM on"],
    "skills/spec-ticket/SKILL.md": ["Formats and timing are in the SDD pipeline"],
    "skills/spec-pipeline/SKILL.md": ["convergence in pipeline design"],
    "import-skills/wayfinder/SKILL.md": ["the full rules are in the pipeline"],
}


def skill_files():
    for root in SKILL_ROOTS:
        for path in sorted((ROOT / root).rglob("*.md")):
            if "tests" not in path.relative_to(ROOT).parts:
                yield path


def test_a_spec_path_stands_only_on_a_line_for_the_person_who_changes_the_skill():
    found = []
    for path in skill_files():
        rel = path.relative_to(ROOT).as_posix()
        for no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            # A path with a placeholder (`<name>`) is where skill-builder writes a spec, not one to open.
            paths = [m.group(0) for m in SPEC_PATH.finditer(line) if "<" not in m.group(0)]
            if not paths or line.startswith(MAINTAINER):
                continue
            if not any(needle in line for needle in WAITING.get(rel, ())):
                found.append(f"{rel}:{no}: {line[:90]}")
    assert not found, "a skill names a spec document where a model would have to open it:\n" + "\n".join(found)


def test_every_waiting_sentence_is_still_there():
    """An entry whose sentence is gone must be taken out of WAITING, so the list stays true."""
    stale = [f"{rel}: {needle}" for rel, needles in WAITING.items() for needle in needles
             if needle not in (ROOT / rel).read_text(encoding="utf-8")]
    assert not stale, stale


@pytest.mark.parametrize("rel", sorted(WRITTEN_OUT))
def test_what_the_audits_found_missing_is_written_out(rel):
    text = (ROOT / rel).read_text(encoding="utf-8")
    missing = [needle for needle in WRITTEN_OUT[rel] if needle not in text]
    assert not missing, f"{rel} lacks: {missing}"


@pytest.mark.parametrize("rel", sorted(GONE))
def test_no_sentence_sends_the_reader_to_the_spec_for_a_rule(rel):
    text = (ROOT / rel).read_text(encoding="utf-8")
    back = [needle for needle in GONE[rel] if needle in text]
    assert not back, f"{rel} still says: {back}"
