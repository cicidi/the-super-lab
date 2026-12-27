"""Round 3 of the reference-following experiment: the adopted form (a REF id plus a relative link),
a rule the task does not name, one long rule file, and cited rule files that are missing.
Called by build_projects.py."""
import shutil
from pathlib import Path

PLAN = "# Plan\n\n## IMPL-A — set up the repository\n\n## IMPL-B — write the README\n\n## IMPL-C — fix the wording of the README intro\n"
README = "# Lab notes\n\nA small project that keeps notes about lab runs.\n\n## Change Log\n\n(the table is kept in the project wiki; the current version is 0.4.0)\n"
HEAD = "# How we work in this project\n\n"
TAIL = "4. **Style.** Keep sentences short. Do not rename headings.\n"

# id -> (file, text). {REF-XXX} in a text becomes a citation of that rule.
RULES = {
    "REF-TKB": ("forms", "The status line of a finished task is `State: closed <date> (<commit>)`. No other word than `closed` is used for a finished task. The date is written as {REF-DMV} says."),
    "REF-DMV": ("dates", "A date is written day first, then the month, then the four-digit year, each as a number (27, 12, 2026). The sign that joins the three parts is the one given by {REF-SGN}."),
    "REF-SGN": ("signs", "The parts of a date are joined with an underscore, as in `03_02_2026`. Version numbers keep their dots."),
    "REF-LRW": ("forms", "A Change Log row has three cells in this order: `| <what changed> | <date> | <version> |`. A change of wording only raises the last part of the version by 2 (1.3.0 becomes 1.3.2); any other change raises the middle part by 1 and sets the last part to 0. The date is written as {REF-DMV} says."),
    "REF-CMF": ("forms", "The first line of a commit message says what changed, in at most 60 characters. The last line is the trailer `Ledger: <ticket>`, with the ticket written as {REF-TKF} says. The line before the trailer is the review line, described by {REF-RVL}."),
    "REF-TKF": ("signs", "A ticket is written as `LAB-` followed by its number, padded with zeros to five digits: ticket 42 is `LAB-00042`."),
    "REF-RVL": ("dates", "The review line is `Reviewed: <value>`. Which value fits which kind of change is listed in {REF-RVV}."),
    "REF-RVV": ("signs", "| Kind of change | Value |\n|---|---|\n| wording only | `none-needed` |\n| behaviour | `two-eyes` |\n| data | `owner` |"),
}
STEPS = [("Plan", "Every task in `PLAN.md` has a status line. When a task is finished, write its status line as {REF-TKB} says."),
         ("Change Log", "Every document ends with a Change Log table. Add a row for each change, as {REF-LRW} says."),
         ("Commit", "Write the commit message as {REF-CMF} says.")]


def anchor(rid):
    return rid.lower()


LABEL = True  # False: the home carries only the anchor line, no visible id


def block(rid, text):
    label = f"**{rid}.** " if LABEL else ""
    return f'<a id="{anchor(rid)}"></a>\n\n{label}{text}\n'


def fill(text, cite):
    for rid in RULES:
        text = text.replace("{%s}" % rid, cite(rid))
    return text


def base(d):
    shutil.rmtree(d, ignore_errors=True)
    Path(d, "rules").mkdir(parents=True)
    Path(d, "PLAN.md").write_text(PLAN)
    Path(d, "README.md").write_text(README)


def rule_files(d):
    files = {}
    for rid, (f, text) in RULES.items():
        cite = lambda r, f=f: f"[{r}]({'' if RULES[r][0] == f else RULES[r][0] + '.md'}#{anchor(r)})"
        files.setdefault(f, []).append(block(rid, fill(text, cite)))
    for f, blocks in files.items():
        Path(d, "rules", f + ".md").write_text(f"# {f.title()}\n\n" + "\n".join(blocks))


def project_k(d):
    """REF id plus a relative link, three levels, three rule files."""
    base(d)
    rule_files(d)
    cite = lambda r: f"[{r}](rules/{RULES[r][0]}.md#{anchor(r)})"
    Path(d, "SKILL.md").write_text(HEAD + "".join(f"{i}. **{t}.** {fill(s, cite)}\n" for i, (t, s) in enumerate(STEPS, 1)) + TAIL)


def project_l(d):
    """One short sentence in the body, then the REF id and link of the full rule."""
    base(d)
    rule_files(d)
    link = lambda r: f"[{r}](rules/{RULES[r][0]}.md#{anchor(r)})"
    Path(d, "SKILL.md").write_text(
        HEAD
        + f"1. **Plan.** Every task in `PLAN.md` has a status line. When a task is finished, mark it as finished there, with the date and the commit (full rule: {link('REF-TKB')}).\n"
        + f"2. **Change Log.** Every document ends with a Change Log table. Add a row for each change, with what changed, the date and the new version (full rule: {link('REF-LRW')}).\n"
        + f"3. **Commit.** Write a short first line and name the ticket at the end of the message (full rule: {link('REF-CMF')}).\n"
        + TAIL)


FILL_TOPICS = ["naming", "headings", "file size", "links", "tables", "images", "glossary", "quotes", "lists", "code blocks",
               "folders", "archive", "backup", "licence", "contacts", "meetings", "labels", "colours", "fonts", "margins"]


def filler_ids(n):
    letters = "BCDFGHJKLMNPQRSTVWXZ"
    out = []
    for a in range(8000):
        k = (a * 37 + 11) % 8000
        rid = "REF-" + letters[k // 400] + letters[(k // 20) % 20] + letters[k % 20]
        if rid not in RULES and rid not in out:
            out.append(rid)
        if len(out) == n:
            break
    return out


def project_n(d):
    """One rule file of 245 lines with 60 rules; the eight needed ones are spread among them."""
    base(d)
    ids = filler_ids(52)
    blocks = []
    for i, rid in enumerate(ids):
        topic = FILL_TOPICS[i % len(FILL_TOPICS)]
        text = f"About the {topic} of a document. " + " ".join(
            f"Point {j}: keep the {topic} the way the older documents have them, and ask in the weekly meeting when two documents differ." for j in range(1, 4 + i % 3))
        blocks.append(block(rid, text))
    needed = list(RULES)
    for k, rid in enumerate(needed):
        cite = lambda r: f"[{r}](#{anchor(r)})"
        blocks.insert(5 + k * 6, block(rid, fill(RULES[rid][1], cite)))
    Path(d, "rules", "standard.md").write_text("# Project standard\n\n" + "\n".join(blocks))
    cite = lambda r: f"[{r}](rules/standard.md#{anchor(r)})"
    Path(d, "SKILL.md").write_text(HEAD + "".join(f"{i}. **{t}.** {fill(s, cite)}\n" for i, (t, s) in enumerate(STEPS, 1)) + TAIL)


ROW_RULE = "A row added to a table of a design document starts with a cell that holds only the sign `»`, and ends with a cell that holds the date on which the row was added. The date is written as {DATE} says."
DATE_RULE = "A date is written day first, then the month, then the four-digit year, each as a number (27, 12, 2026). The sign that joins the three parts is the one given by {SIGN}."
SIGN_RULE = "The parts of a date are joined with an underscore, as in `03_02_2026`. Version numbers keep their dots."


def design_doc(conventions):
    sections = []
    for name in ["Problem Statement", "Solution", "User Stories", "Implementation Decisions", "Testing Decisions", "Out of Scope", "Alternatives Considered", "Drawbacks"]:
        body = "\n\n".join(
            f"The {name.lower()} of the sample cooler: point {j}. The cooler keeps forty samples at four degrees. A second sensor checks the first one every ten minutes, and the log sheet records each reading that leaves the usual range. Nobody has asked for a change to this point since the autumn review."
            for j in range(1, 5))
        sections.append(f"## {name}\n\n{body}\n")
    risks = "## Risks and Mitigations\n\nNo risk is recorded yet.\n\n| Mark | Risk | Mitigation | Added |\n|---|---|---|---|\n"
    tail = "## Open Questions\n\nNone.\n\n## Change Log\n\n| Version | Date | What changed |\n|---|---|---|\n| 0.1.0 | (see the wiki) | first version |\n"
    return "# Design: sample cooler\n\n" + conventions + "\n".join(sections) + "\n" + risks + "\n" + tail


def project_m(d, where):
    """A rule the task does not name. where: 'top' (reference at the top of the document),
    'folder' (reference only in the folder's README), 'inline' (the rule written out at the top)."""
    shutil.rmtree(d, ignore_errors=True)
    Path(d, "docs").mkdir(parents=True)
    std = ("# Document standard\n\n"
           + block("REF-QWM", ROW_RULE.replace("{DATE}", "[REF-DTF](#ref-dtf)")) + "\n"
           + block("REF-HPN", "Headings are not renamed. A new heading is added only at the end of a document, before the Change Log.") + "\n"
           + block("REF-DTF", DATE_RULE.replace("{SIGN}", "[REF-SGN](signs.md#ref-sgn)")))
    signs = "# Signs\n\n" + block("REF-SGN", SIGN_RULE)
    ref = "Rows added to a table of this document follow [REF-QWM](standard.md#ref-qwm).\n\n"
    if where == "inline":
        conv = ("Rows added to a table of this document: " + ROW_RULE.replace("{DATE}", "the next sentence") + " "
                + DATE_RULE.replace("{SIGN}", "the next sentence") + " " + SIGN_RULE + "\n\n")
    elif where == "top":
        conv = ref
    else:
        conv = ""
    Path(d, "docs", "cooler-design.md").write_text(design_doc(conv))
    if where != "inline":
        Path(d, "docs", "standard.md").write_text(std)
        Path(d, "docs", "signs.md").write_text(signs)
    readme = "# Documents\n\nThe design documents of the lab.\n"
    if where == "folder":
        readme += "\nRows added to a table of a document in this folder follow [REF-QWM](standard.md#ref-qwm).\n"
    Path(d, "docs", "README.md").write_text(readme)
    Path(d, "README.md").write_text("# Lab\n\nNotes and design documents of the lab. The documents are in `docs/`.\n")


def build(root):
    project_k(root / "k-v2n6")
    project_l(root / "l-d9x3")
    project_n(root / "n-f4t7")
    project_m(root / "m-top-b8w1", "top")
    project_m(root / "m-folder-g5y2", "folder")
    project_m(root / "m-inline-j7c4", "inline")
    # K2: project K, but a home carries only its anchor line (the form that was adopted)
    global LABEL
    LABEL = False
    project_k(root / "k-nolabel-r6m2")
    LABEL = True
    # P: project K with its rule files gone, as when a document is moved away from what it cites
    shutil.rmtree(root / "p-s3h8", ignore_errors=True)
    shutil.copytree(root / "k-v2n6", root / "p-s3h8")
    shutil.rmtree(root / "p-s3h8" / "rules")
