#!/usr/bin/env python3
"""TST-G: compare a spec-review report with the output of the spec checker, or finish a report.

  python3 tools/run_spec_checks.py docs/features/<f>/ > lint.txt
  python3 tools/compare_review_report.py <report.md> lint.txt
  python3 tools/compare_review_report.py --finish docs/features/<f>/raw/review/<report>.md

spec-review cites a mechanical finding as check id plus path. A finding is the pair (check id, file
name): `missed` is in the checker output and not in the report, `invented` is the other way round.
Reminders (NICE) are left out on both sides. Exit 1 when the two differ.

--finish runs the checker itself, and check_l1_delta.py for content that the uncommitted change removed, and names
what to repair in the report: a finding that is left out or made up, a row without a level or evidence, counts or
a verdict that do not follow from the rows, and a path or id that is called missing and is there. It is for the
Gap Report and the Review Report of a design review, not for an acceptance report, and needs PyYAML. It changes
nothing. It counts table rows, so a row that groups several findings is one. When all is right it prints the
`Spec-Review:` line for the commit message and exits 0; otherwise it exits 1.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHECKS = ROOT / "skills/spec-organize/tests/checks"
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "skills/spec-organize/tests"), str(ROOT / "skills/spec-review/tests")]

from build_version import current_repo  # noqa: E402
from checks.ids import ID, definitions  # noqa: E402

Pair = tuple[str, str]


def _name(path: str) -> str:
    """The file name; some checks print `file.md:12`."""
    return re.sub(r":\d+$", "", Path(path).name)


def compare(report: str, lint: str, known: set[str]) -> tuple[list[Pair], list[Pair]]:
    """(missed, invented). A report line cites a finding when it holds a check id in backticks and a file name."""
    rows = [line.split("\t") for line in lint.splitlines()]
    must = {(r[0], _name(r[1])) for r in rows if len(r) == 3}
    nice = {(r[1], _name(r[2])) for r in rows if len(r) == 4 and r[0] == "nice"}
    cited, invented = set(), set()
    for line in report.splitlines():
        checks = set(re.findall(r"`([a-z0-9_]+)`", line)) & known
        names = set(re.findall(r"[\w.-]+\.(?:md|html|yaml|svg)\b", line))
        # A finding about a directory has no file to name, so its check id is enough.
        right = {(c, n) for c, n in must if c in checks and (n in names or "." not in n)}
        cited |= right
        explained = {n for c, n in right | nice if c in checks}
        invented |= {(c, n) for c in checks - {c for c, _ in right} for n in names - explained}
    return sorted(must - cited), sorted(invented)


def _known(lint: str) -> set[str]:
    return ({p.stem for p in CHECKS.glob("*.py")} | {line.split("\t")[0] for line in lint.splitlines() if "\t" in line}) - {"nice"}


def _lint(repo: Path, feature: str) -> str:
    """What the checker says about this feature, and which content the uncommitted change removed. A finding in the
    documents of another feature is left out."""
    def run(tool: str, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(ROOT / "tools" / tool), *args], cwd=repo, capture_output=True, text=True)

    checked = run("run_spec_checks.py", feature)
    if "# findings:" not in checked.stdout:
        sys.exit(f"run_spec_checks.py did not finish, so the report cannot be compared with it:\n{checked.stderr}")
    # Without a commit there is no older version, and check_l1_delta.py prints nothing.
    lines = checked.stdout + run("check_l1_delta.py", "--repo", str(repo), "--base", "HEAD", feature).stdout
    # Some checks print a path from docs/ on; a feature of the same name below another one is not this feature.
    here = re.compile(rf"(?:^|docs/){re.escape(feature.removeprefix('docs/'))}(?![\w-])")
    kept = []
    for line in lines.splitlines():
        path = line.split("\t")[-2:][0]
        if "features/" not in path or here.search(path):
            kept.append(line)
    return "\n".join(kept)


def count_rows(report: str) -> tuple[list[int], list[str]]:
    """The level of every finding of level 3 to 5, and the rows without evidence. Deferred issues are not counted."""
    from run_semantic_cases import section_level, serious_findings, table_rows  # needs PyYAML, which the comparison does not

    settled = re.sub(r"(?ms)^## Deferred\b.*?(?=^## |\Z)", "", report)
    bare = []
    for title, body in re.findall(r"(?ms)^## (.+?)\n(.*?)(?=^## |\Z)", settled):
        for header, line in table_rows(body) if section_level(title) is not None else []:
            cells = [c.strip() for c in re.split(r"(?<!\\)\|", line)]
            if len(cells) < len(header):
                raise ValueError(f"the row {line!r} has fewer cells than its header; write every cell")
            if "Evidence" in header and not cells[header.index("Evidence")]:
                bare.append(f"row {cells[1]} of `## {title}` has no evidence; name the document line, code or URL that shows it")
    return [level for level, _ in serious_findings(settled)], bare


def check_summary(report: str, levels: list[int]) -> list[str]:
    """The counts and the verdict as the rows give them, for the short form (Gap Report) and the full one."""
    gap = report.startswith("# Gap Report")
    c, i, d = (levels.count(n) for n in (5, 4, 3))
    line = f"{len(levels)} findings: {c} critical, {i} important, {d} worth discussing" if gap else f"Findings (3+): {len(levels)} — {c}C, {i}I, {d}D"
    verdicts = (["NEEDS WORK"] if gap else ["NEEDS REVISION", "BLOCKED"]) if levels else (["PASS"] if gap else ["APPROVED"])
    wrong = []
    if not re.search(rf"(?m)^- {re.escape(line)}\b", report):
        wrong.append(f"the counts do not follow the table rows; write in the Summary: `- {line}`")
    if not re.search(rf"(?m)^- Verdict: (?:{'|'.join(verdicts)})\b(?! /)", report):
        wrong.append(f"the verdict does not follow the table rows; write in the Summary: `- Verdict: {' or '.join(verdicts)}`")
    return wrong


_GONE = r"(?:is missing|does not exist|is not (?:there|defined)|(?:was |is )?not found|不存在|没有定义|找不到)(?=\s*(?:[.,;|)。，；）]|$))"
_CLAIM = re.compile(rf"`([^`\s]+)`\s*{_GONE}|(?:missing|no such) (?:file|path|id|document) `([^`\s]+)`", re.M)


def present_after_all(report: str, repo: Path, feature: Path) -> list[str]:
    """Paths and ids of this feature that the report calls missing and that are there."""
    claimed = [a or b for a, b in _CLAIM.findall(report)]
    ids = definitions(feature)
    there = [c for c in claimed if (c in ids if ID.fullmatch(c) else re.search(r"[/.]", c) and (repo / c).exists())]
    return [f"the report says that `{c}` is missing, but it is there; open it and correct the finding" for c in there]


def finish(path: Path) -> None:
    repo = current_repo().resolve()
    path = path.resolve()
    if path.parent.parts[-2:] != ("raw", "review") or not path.is_relative_to(repo / "docs/features") or not path.is_file():
        sys.exit(f"{path} is not a report of this repository. Give a file under docs/features/<f>/raw/review/.")
    report, feature = path.read_text(encoding="utf-8"), path.parents[2]
    if not re.match(r"# (?:Gap|Review) Report\b", report):
        sys.exit("The report is in neither form of a design review; an acceptance report needs no finishing. Start it with `# Gap Report — <document>` or `# Review Report — <document>`, and use the sections of that form.")
    try:
        levels, wrong = count_rows(report)
    except ValueError as error:
        sys.exit(f"The findings cannot be counted: {error}. Use the sections and tables of the form: `## Critical (5)`, `## Important (4)`, `## Worth Discussing (3)`, or `## Accepted Findings` with a Level column.")
    lint = _lint(repo, feature.relative_to(repo).as_posix())
    missed, invented = compare(report, lint, _known(lint))
    wrong += check_summary(report, levels) + present_after_all(report, repo, feature)
    said = {(r[0], _name(r[1])): r[2] for line in lint.splitlines() if len(r := line.split("\t")) == 3}
    wrong += [f"the finding `{pair[0]}` {pair[1]} of the checker is not in the report ({said[pair]}); add a row that names both" for pair in missed]
    wrong += [f"the report cites `{check}` for {name}, and the checker does not report that; take it out, or write the word without backticks when it is no check id" for check, name in invented]
    for line in wrong:
        print(line)
    print(f"{len(levels)} table rows of level 3 to 5 (a row that groups several findings counts as one), {len(wrong)} to repair")
    if wrong:
        sys.exit(1)
    print(f"Spec-Review: {path.relative_to(repo).as_posix()}")


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit("usage: compare_review_report.py <report.md> <run_spec_checks output> | --finish <report.md>")
    if sys.argv[1] == "--finish":
        return finish(Path(sys.argv[2]))
    report, lint = (Path(a).read_text(encoding="utf-8") for a in sys.argv[1:])
    missed, invented = compare(report, lint, _known(lint))
    for label, pairs in (("missed", missed), ("invented", invented)):
        for check, name in pairs:
            print(f"{label}\t{check}\t{name}")
    print(f"{len(missed)} missed, {len(invented)} invented")
    sys.exit(1 if missed or invented else 0)


if __name__ == "__main__":
    import cli_help

    cli_help.show(__doc__)
    main()
