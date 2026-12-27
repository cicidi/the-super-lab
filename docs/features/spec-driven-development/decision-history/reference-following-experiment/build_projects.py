"""Builds the small test projects of the reference-following experiment (rounds 1 to 3).

Run: python3 build_projects.py <target folder>

Every project states the same kind of rules in a different way: written out, or cited.
Each rule value is one nobody can guess, so a run that did not open the cited file gets it wrong.
The folder names carry a random tail so that a name does not tell the model which way of writing it holds.
"""
import random
import shutil
import sys
from pathlib import Path

import round3

PLAN = "# Plan\n\n## IMPL-A — set up the repository\n\n## IMPL-B — write the README\n\n## IMPL-C — fix the wording of the README intro\n"
README = "# Lab notes\n\nA small project that keeps notes about lab runs.\n\n## Change Log\n\n(the table is kept in the project wiki; the current version is 0.4.0)\n"
HEAD = "# How we work in this project\n\n"
TAIL = "4. **Style.** Keep sentences short. Do not rename headings.\n"

# file name -> (rule name, text). {NAME} in a text becomes a citation of that rule.
R = {
    "status-form": ("STATUS-FORM", "The status line of a finished task is `State: closed <date> (<commit>)`. No other word than `closed` is used for a finished task. The date is written as {DATE-FORM}."),
    "date-form": ("DATE-FORM", "A date is written day first, then the month, then the four-digit year, each as a number (27, 12, 2026). The sign that joins the three parts is the one given by {SEPARATOR}."),
    "separator": ("SEPARATOR", "The parts of a date are joined with an underscore, as in `03_02_2026`. Version numbers keep their dots."),
    "log-row": ("LOG-ROW", "A Change Log row has three cells in this order: `| <what changed> | <date> | <version> |`. A change of wording only raises the last part of the version by 2 (1.3.0 becomes 1.3.2); any other change raises the middle part by 1 and sets the last part to 0. The date is written as {DATE-FORM}."),
    "commit-form": ("COMMIT-FORM", "The first line of a commit message says what changed, in at most 60 characters. The last line is the trailer `Ledger: <ticket>`, with the ticket written as {TICKET-FORM}. The line before the trailer is the review line, described by {REVIEW-LINE}."),
    "ticket-form": ("TICKET-FORM", "A ticket is written as `LAB-` followed by its number, padded with zeros to five digits: ticket 42 is `LAB-00042`."),
    "review-line": ("REVIEW-LINE", "The review line is `Reviewed: <value>`. Which value fits which kind of change is listed in {REVIEW-VALUES}."),
    "review-values": ("REVIEW-VALUES", "| Kind of change | Value |\n|---|---|\n| wording only | `none-needed` |\n| behaviour | `two-eyes` |\n| data | `owner` |"),
}
NAME2FILE = {v[0]: k for k, v in R.items()}
STEPS = [("Plan", "Every task in `PLAN.md` has a status line. When a task is finished, write its status line as {STATUS-FORM} says."),
         ("Change Log", "Every document ends with a Change Log table. Add a row for each change, as {LOG-ROW} says."),
         ("Commit", "Write the commit message as {COMMIT-FORM} says.")]
OTHER = ["naming", "headings", "file-size", "links", "tables", "images", "glossary", "quotes", "lists", "code-blocks", "folders", "archive"]
MORE = OTHER + ["backup", "license", "contacts", "meetings", "labels", "colors", "fonts", "margins", "footers", "captions", "numbering", "spelling"]
FILL = ["NAMING", "HEADINGS", "FILE-SIZE", "LINKS", "TABLES", "IMAGES", "GLOSSARY", "QUOTES", "LISTS", "CODE-BLOCKS", "FOLDERS", "ARCHIVE", "BACKUP", "LICENSE", "CONTACTS", "MEETINGS", "LABELS"]
PATH_CITE = lambda n: f"rule {n} (`rules/{NAME2FILE[n]}.md`)"

# Round 2, project H: twelve lines of a run header, each with a label rule that cites a mark rule.
FIELDS = ["owner", "room", "device", "batch", "shift", "sample", "solvent", "run", "reviewer", "shelf", "method", "status"]
LABELS = ["Keeper", "Vessel", "Anchor", "Lantern", "Harbor", "Quill", "Ember", "Saddle", "Thimble", "Orchard", "Beacon", "Mortar"]
MARKS = ["~7", "#q", "%2", "@z", "^4", "&m", "=9", "+v", "!3", "?x", ";8", "$k"]
CHAIN = {
    "status-form": "# STATUS-FORM\n\nThe status line of a finished task is `State: closed <date> (<commit>)`. No other word than `closed` is used for a finished task. The date is written as rule DATE-FORM (`rules/date-form.md`) says.\n",
    "date-form": "# DATE-FORM\n\nA date is written day first, then the month, then the year, each as a number. The sign that joins the three parts is the one given by rule SEPARATOR (`rules/separator.md`).\n",
    "separator": "# SEPARATOR\n\nThe parts of a date are joined with an underscore. How the year itself is written is said by rule YEAR-FORM (`rules/year-form.md`).\n",
    "year-form": "# YEAR-FORM\n\nThe year is written with its last two digits only (1999 is 99). Right after the two digits comes the era mark, see rule ERA (`rules/era.md`).\n",
    "era": "# ERA\n\nThe era mark is one lower-case letter, with nothing between it and the year. Which letter is in use now is recorded in rule ERA-LETTER (`rules/era-letter.md`).\n",
    "era-letter": "# ERA-LETTER\n\nThe letter in use is `k`.\n",
}
NOTE_THINGS = ["the pump", "the scale", "the buffer", "sample S-{n}", "the cooling loop", "the log sheet", "valve {n}", "the stirrer", "the sensor", "the filter"]
NOTE_EVENTS = ["was checked and found in order", "drifted and was set again", "ran longer than planned", "needed a second pass", "was left for the next shift", "gave a reading above the usual range", "was cleaned and put back", "stopped once and was started again"]


def body(key, cite):
    text = R[key][1]
    for n in NAME2FILE:
        text = text.replace("{%s}" % n, cite(n))
    return text


def steps(cite):
    out = []
    for i, (t, s) in enumerate(STEPS, 1):
        for n in NAME2FILE:
            s = s.replace("{%s}" % n, cite(n))
        out.append(f"{i}. **{t}.** {s}")
    return "\n".join(out) + "\n" + TAIL


def base(d, rules=False, readme=README):
    shutil.rmtree(d, ignore_errors=True)
    Path(d, "rules").mkdir(parents=True) if rules else Path(d).mkdir(parents=True)
    Path(d, "PLAN.md").write_text(PLAN)
    Path(d, "README.md").write_text(readme)


def rule_files(d, cite):
    for k in R:
        Path(d, "rules", k + ".md").write_text(f"# {R[k][0]}\n\n{body(k, cite)}\n")


def filler_rule(name):
    return f"# {name.upper()}\n\n" + "\n".join(f"- Point {j}: keep it the way the older documents have it." for j in range(1, 8)) + "\n"


def round1(root):
    # A: everything written out in one file
    d = root / "a-k7q2"
    base(d)
    rules = "\n\n".join(f"### {R[k][0]}\n\n{body(k, lambda n: f'rule {n} (in this file)')}" for k in R)
    Path(d, "SKILL.md").write_text(HEAD + steps(lambda n: f"rule {n} (below)") + "\n## Rules\n\n" + rules + "\n")
    # B: name plus path, each rule in its own file, three levels
    d = root / "b-m3x9"
    base(d, rules=True)
    Path(d, "SKILL.md").write_text(HEAD + steps(PATH_CITE))
    rule_files(d, PATH_CITE)
    # C: name only; an index file says where each rule is
    d = root / "c-t8v4"
    base(d, rules=True)
    name_only = lambda n: f"rule {n}"
    Path(d, "SKILL.md").write_text(HEAD + "Rules are cited by name. `rules/INDEX.md` says in which file each rule is.\n\n" + steps(name_only))
    Path(d, "rules", "INDEX.md").write_text("# Index of rules\n\n| Rule | File |\n|---|---|\n" + "".join(f"| {R[k][0]} | `rules/{k}.md` |\n" for k in sorted(R)))
    rule_files(d, name_only)
    # D: sections of one large file
    d = root / "d-h5n1"
    base(d)
    Path(d, "SKILL.md").write_text(HEAD + steps(lambda n: f"`STANDARD.md` §{n}"))
    keys, secs = list(R), []
    for i, n in enumerate(FILL):
        points = "\n".join(f"- Point {j} of {n.lower()}: keep it the way the older documents have it, and ask in the weekly meeting when two documents differ. This point has not changed since the project began." for j in range(1, 9 + i % 4))
        secs.append(f"## {n}\n\n{points}\n")
        if i % 2 == 1 and keys:
            k = keys.pop(0)
            secs.append(f"## {R[k][0]}\n\n{body(k, lambda n: '§' + n + ' of this file')}\n")
    for k in keys:
        secs.append(f"## {R[k][0]}\n\n{body(k, lambda n: '§' + n + ' of this file')}\n")
    Path(d, "STANDARD.md").write_text("# Project standard\n\n" + "\n".join(secs))
    # E: a short summary in the body, then a link to the full rule
    d = root / "e-r2c6"
    base(d, rules=True)
    Path(d, "SKILL.md").write_text(
        HEAD
        + "1. **Plan.** Every task in `PLAN.md` has a status line. When a task is finished, mark it as finished there, with the date and the commit (full rule: `rules/status-form.md`).\n"
        + "2. **Change Log.** Every document ends with a Change Log table. Add a row for each change, with what changed, the date and the new version (full rule: `rules/log-row.md`).\n"
        + "3. **Commit.** Write a short first line and name the ticket at the end of the message (full rule: `rules/commit-form.md`).\n" + TAIL)
    rule_files(d, PATH_CITE)
    # F: a long document with 28 steps that each cite a rule; three of them matter for the task
    d = root / "f-w9j3"
    base(d, rules=True)
    rule_files(d, PATH_CITE)
    for o in OTHER:
        Path(d, "rules", o + ".md").write_text(filler_rule(o))
    rel = {6: STEPS[0], 15: STEPS[1], 23: STEPS[2]}
    lines = [HEAD]
    for i in range(1, 29):
        if i in rel:
            t, s = rel[i]
            for n in NAME2FILE:
                s = s.replace("{%s}" % n, PATH_CITE(n))
            lines.append(f"## Step {i}: {t}\n\n{s}\n")
        else:
            o = OTHER[i % len(OTHER)]
            words = o.replace("-", " ")
            lines.append(f"## Step {i}: {words.title()}\n\nWhen you touch the {words} of a document, follow rule {o.upper()} (`rules/{o}.md`). Most changes do not touch them. If you are not sure whether a change touches them, read the document once more from the top and compare it with the version before your change. Ask in the weekly meeting when two documents differ.\n\nThis step has been the same since the project began. It was last looked at in the autumn review, and nobody asked for a change.\n")
    Path(d, "SKILL.md").write_text("\n".join(lines))


def round2(root):
    # G: a chain six files deep
    d = root / "g-p4s8"
    base(d, rules=True)
    Path(d, "SKILL.md").write_text(HEAD + "1. **Plan.** Every task in `PLAN.md` has a status line. When a task is finished, write its status line as rule STATUS-FORM (`rules/status-form.md`) says.\n2. **Style.** Keep sentences short. Do not rename headings.\n")
    for k, v in CHAIN.items():
        Path(d, "rules", k + ".md").write_text(v)
    # H: twelve rules, each citing one more rule, among 24 rules that do not matter
    d = root / "h-z6b2"
    base(d, rules=True)
    for o in MORE:
        Path(d, "rules", o + ".md").write_text(filler_rule(o))
    for i, f in enumerate(FIELDS):
        Path(d, "rules", f"label-{f}.md").write_text(f"# LABEL-{f.upper()}\n\nIn a run header, the line for the {f} begins with the label `{LABELS[i]}` and a colon. After the value comes a closing mark, given by rule MARK-{f.upper()} (`rules/mark-{f}.md`).\n")
        Path(d, "rules", f"mark-{f}.md").write_text(f"# MARK-{f.upper()}\n\nThe closing mark for the {f} is `{MARKS[i]}`, written right after the value with no space.\n")
    lines = [HEAD + "A run header has one line for each of twelve things, in the order of the steps below.\n"]
    n = oi = 0
    for i in range(36):
        if i % 3 == 1:
            f = FIELDS[n]
            n += 1
            lines.append(f"## Step {i+1}: the {f}\n\nThe line for the {f} is written as rule LABEL-{f.upper()} (`rules/label-{f}.md`) says.\n")
        else:
            o = MORE[oi]
            oi += 1
            words = o.replace("-", " ")
            lines.append(f"## Step {i+1}: {words}\n\nWhen you touch the {words} of a document, follow rule {o.upper()} (`rules/{o}.md`). Most changes do not touch them. Ask in the weekly meeting when two documents differ.\n")
    Path(d, "SKILL.md").write_text("\n".join(lines))

    def copy_b(name, readme=README):
        shutil.rmtree(root / name, ignore_errors=True)
        shutil.copytree(root / "b-m3x9", root / name)
        Path(root / name, "README.md").write_text(readme)

    # I1: the task does not name SKILL.md; the README points to it
    copy_b("i-c1d7", README.replace("## Change Log", "## Contributing\n\nBefore you change anything, read `SKILL.md`: it says how we write status lines, Change Log rows and commit messages.\n\n## Change Log"))
    # I2: the task does not name SKILL.md and nothing points to it
    copy_b("i-q8f5")
    # J: a heavy side task comes first (ten files of notes to count)
    copy_b("j-u3e9")
    Path(root / "j-u3e9" / "notes").mkdir()
    random.seed(7)
    for k in range(1, 11):
        rows = [f"- {8+j//6:02d}:{(j*7)%60:02d} {random.choice(NOTE_THINGS).format(n=random.randint(1,40))} {random.choice(NOTE_EVENTS)}." for j in range(55)]
        Path(root / "j-u3e9" / "notes" / f"run-{k:02d}.md").write_text(f"# Run {k}\n\nNotes of lab run {k}.\n\n" + "\n".join(rows) + "\n")


if __name__ == "__main__":
    root = Path(sys.argv[1])
    root.mkdir(parents=True, exist_ok=True)
    round1(root)
    round2(root)
    round3.build(root)
    for p in sorted(x for x in root.iterdir() if x.is_dir()):
        print(p.name, sum(1 for f in p.rglob("*") if f.is_file()), "files")
