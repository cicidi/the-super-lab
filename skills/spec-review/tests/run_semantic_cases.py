#!/usr/bin/env python3
"""Run spec-review on the semantic cases and judge whether it found the planted problem (IMPL-Y).

  python3 skills/spec-review/tests/run_semantic_cases.py [--case NAME] [--runs N] [--keep DIR]
  python3 skills/spec-review/tests/run_semantic_cases.py --clean --keep DIR

A person starts this; CI does not, because each run asks a Claude model twice through the
`claude` CLI: once as the reviewer, with this checkout's spec-review, and once as the judge.
The reviewer works in a throwaway git repository and never sees `expected.yaml`. A run finds the
planted problem when the report names it at the severity `expected.yaml` asks for or higher (TST-H).
A model's answers vary, so each case runs 3 times from scratch (--runs) and passes when 2 runs find
the problem; a run that ends in an error counts as not found. The suite passes when at least 85 percent
of the cases pass, which below 7 cases is all of them. One line is printed per run, one per case, and the
last line gives the suite and counts the fixes that match `expected_fix` (TST-I); a fix is right when it
is right in 2 of the 3 runs. Exit 1 when the suite does not pass. Fewer than 3 runs is a trial, not a result.

--clean reviews the approved sample three times and lists what the reports say at severity 3 or higher.
It does not say which finding is false: a person or an agent does. Exit 1 when a report cannot be read.
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CASES = Path(__file__).resolve().parent / "cases"
GOLD = ROOT / "skills/spec-organize/tests/gold/v1"
sys.path.insert(0, str(ROOT / "tools"))

import claude_cli  # noqa: E402
from check_review_case_catalog import semantic_cases  # noqa: E402

PROMPT = (
    "/the-super-lab:spec-review Do a design review of {target} in this repository. "
    "Nobody can answer questions during this run and there is no web access: ask nothing, "
    "write the review report where the skill says, then stop. "
    "Run each script the skill names as one plain command, without a pipe, a redirect or echo: any other form is refused. "
    "No subagent can be started."
)
JUDGE = (
    "You check whether a review report found one known problem. Judge only what the report says. "
    "Reply with JSON only."
)
QUESTION = """\
THE PLANTED PROBLEM: {planted}
THE RULE IT BREAKS: {rubric}
A CORRECT FIX: {expected_fix}

Does a finding in the report name this same problem? A finding about the same passage with a
different complaint does not count. Return
{{"found": true|false, "quote": "words copied exactly from that finding, at least 20 characters, or empty",
"severity": <the level 1-5 the report gives that finding, 0 when not found; it can stand in the heading above the table,
as in "Critical (5)", "Important (4)" and "Worth Discussing (3)"; the number of a row is not its level>,
"fix_ok": true|false (the fix it proposes does what A CORRECT FIX says and nothing that text rules out),
"reason": "<=160 chars"}}

THE REPORT:
{report}"""

SAMPLE_DAY = " Take 2026-11-01 as today's date."  # the sample was written that day
LEVEL_NAMES = {"Critical": 5, "Important": 4, "Worth Discussing": 3}
NOTHING = re.compile(r"\W*(?:(?:无|没有|none|no findings?|nothing(?: is| was)?(?: deferred)?|n/a)(?: at (?:level|severity) 3 (?:or|and) (?:higher|above|up))?\W*)?", re.I)  # an empty findings section


def make_plugin(base: Path) -> Path:
    """This checkout as a plugin, without what gives the answers away: the review cases, the approved
    sample, earlier runs and reports (runs/, raw/), and the SDD test-plan, which tells what those found."""
    plugin = base / "plugin"
    # compare_review_report.py, which the reviewer runs, imports this file; the cases beside it stay out.
    answers = {ROOT / "skills/spec-review/tests": ["cases", "README.md", "EXPECTED-YAML.md"], ROOT / "skills/spec-organize/tests": ["gold", "runs"],
               ROOT / "docs/features/spec-driven-development": ["test-plan"]}
    for part in ("skills", "tools", "docs/features"):
        shutil.copytree(ROOT / part, plugin / part,
                        ignore=lambda folder, _: [*answers.get(Path(folder), []), "raw"])
    (plugin / ".claude-plugin").mkdir()
    (plugin / ".claude-plugin/plugin.json").write_text('{"name": "the-super-lab"}', encoding="utf-8")
    return plugin


def allowed_scripts(plugin: Path) -> list[str]:
    """The three scripts SKILL.md tells a reviewer to run, in the ways a model writes the command."""
    scripts = ("run_spec_checks.py", "spec.py", "compare_review_report.py")
    forms = ('python3 {}', 'python3 "{}"', 'python3 -I {}')  # the second is how SKILL.md writes it
    return [f"Bash({form.format(plugin / 'tools' / script)} *)" for script in scripts for form in forms]


def make_clean_input(dest: Path) -> None:
    """The approved sample, plus the two files it cites, at the path it cites them by, in a repository with an INDEX."""
    shutil.copytree(GOLD / "exemplar/iphone-purchase", dest / "docs/features/iphone-purchase")
    cited = dest / GOLD.relative_to(ROOT)
    cited.mkdir(parents=True)
    for name in ("context.md", "requirement.md"):
        shutil.copy(GOLD / name, cited)
    # What every repository with specs has; without it a report names the bare test folder, not the sample.
    (dest / ".gitignore").write_text("docs/features/**/raw/\ndocs/features/**/report/\ndocs/state/\n.scratch/\n", encoding="utf-8")
    subprocess.run([sys.executable, str(ROOT / "tools/spec.py"), "index"], cwd=dest, check=True, capture_output=True)


def review(source: Path, repo: Path, plugin: Path, model: str, timeout: int, note: str = "") -> str:
    """Run spec-review on a copy of `source`; the text of the reports it wrote."""
    shutil.copytree(source, repo)
    for args in (["init", "-q"], ["add", "."],
                 ["-c", "user.name=eval", "-c", "user.email=eval@example.invalid", "commit", "-qm", "case"]):
        subprocess.run(["git", "-c", "core.hooksPath=/dev/null", *args], cwd=repo, check=True)
    target = next((f"docs/features/{p.name}" for p in repo.glob("docs/features/*")), "the documents")
    cmd = [
        "claude", "-p", "--model", model, "--plugin-dir", str(plugin), "--add-dir", str(plugin),
        "--tools", "Read,Glob,Grep,Write,Edit,Skill,Bash", "--permission-mode", "acceptEdits",
        "--allowedTools", "Read", "Glob", "Grep", "Skill", "Bash(ls *)", "Bash(cat *)", "Bash(head *)", "Bash(git log *)",
        *allowed_scripts(plugin),
        "--permission-prompts", "none", "--setting-sources", "", "--strict-mcp-config", "--no-session-persistence",
    ]
    env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")}
    env["CLAUDE_CODE_DISABLE_AUTO_MEMORY"] = "1"  # else each run leaves an empty folder in ~/.claude/projects
    run = subprocess.run(cmd, input=PROMPT.format(target=target) + note, capture_output=True, text=True,
                   cwd=repo, env=env, timeout=timeout)
    report = read_reports(repo)
    if not report:
        raise ValueError(f"spec-review wrote no report; it said: {(run.stdout or run.stderr).strip()[-250:]}")
    return report


def read_reports(repo: Path) -> str:
    return "\n\n".join(p.read_text(encoding="utf-8") for p in sorted(repo.glob("**/raw/review/*.md")))


def read_verdict(answer: dict, report: str, bar: int) -> dict:
    """The judge's answer as an outcome. An answer that cannot be trusted raises ValueError."""
    if not isinstance(answer.get("found"), bool) or not isinstance(answer.get("fix_ok"), bool):
        raise ValueError(f"found and fix_ok must be true or false: {answer}")
    if not isinstance(answer.get("severity"), int):
        raise ValueError(f"severity must be a number: {answer}")
    if answer["found"]:
        quote = " ".join(str(answer.get("quote", "")).split())
        if len(quote) < 20 or quote not in " ".join(report.split()):
            raise ValueError(f"the quote is not in the report: {quote!r}")
    hit = answer["found"] and answer["severity"] >= bar
    return {"outcome": "found" if hit else "missed", "severity": answer["severity"],
            "fix_ok": hit and answer["fix_ok"], "reason": str(answer.get("reason", ""))}


def section_level(title: str) -> int | None:
    """The severity a findings heading stands for: 3-5, 0 when its table has a Level column, None for other sections."""
    if re.match(r"Accepted Findings\b", title):
        return 0
    if re.match(r"Deferred\b", title):
        return 3  # only findings of 3 and up are debated, so only those are deferred
    number = re.search(r"[(（]([345])[)）]|^(?:Level|Severity) ([345])\b", title)
    if number:
        return int(number[1] or number[2])
    return next((level for name, level in LEVEL_NAMES.items() if title.startswith(name)), None)


def table_rows(body: str) -> list[tuple[list[str], str]]:
    """(header cells, row) for every data row of every table in `body`."""
    rows = []
    for table in re.findall(r"(?:^\|.*\n?)+", body, re.M):
        lines = table.splitlines()
        if len(lines) < 2 or not re.fullmatch(r"[|:\-\s]+", lines[1]):
            raise ValueError(f"a table without a header line at {lines[0][:60]!r}: read the report")
        rows += [([c.strip() for c in lines[0].split("|")], row) for row in lines[2:]
                 if not NOTHING.fullmatch(row)]
    return rows


def serious_findings(report: str) -> list[tuple[int, str]]:
    """The findings of severity 3 and up as (severity, table row), from the report forms of spec-review's
    SKILL.md. Any other form raises ValueError: a report nobody could read is not a clean one."""
    found, sections = [], 0
    for title, body in re.findall(r"^## (.+)\n((?:(?!## ).*\n?)*)", report, re.M):
        level = section_level(title)
        if level is None:
            continue
        sections += 1
        rows = table_rows(body)
        prose = re.sub(r"^\|.*$", "", body, flags=re.M).strip()
        if not rows and not NOTHING.fullmatch(prose):
            raise ValueError(f"no table under {title!r}: read the report")
        for header, row in rows:
            cell = row.split("|")[header.index("Level")] if "Level" in header else str(level)
            digits = re.findall(r"[1-5]", cell)
            if not digits:
                raise ValueError(f"no level in {row[:60]!r}: read the report")
            if int(max(digits)) >= 3:
                found.append((int(max(digits)), row))
    if not sections:
        raise ValueError("no findings section: read the report")
    return found


def run_clean(plugin: Path, runs: int, model: str, timeout: int, keep: Path) -> bool:
    """Review the clean sample `runs` times and list the serious findings; True when every report could be
    read. A person or an agent compares each finding with the sample and context.md: only a false one
    fails TST-H (ARD-DW). Each round gets a folder of its own, and the reports are saved after the last
    round, so that no round can read another's report."""
    total, readable, reports = 0, True, {}
    for n in range(1, runs + 1):
        try:
            with tempfile.TemporaryDirectory() as tmp:
                make_clean_input(Path(tmp) / "input")
                report = review(Path(tmp) / "input", Path(tmp) / "repo", plugin, model, timeout, SAMPLE_DAY)
            reports[n] = report
            found = serious_findings(report)
        except (ValueError, RuntimeError, subprocess.TimeoutExpired) as e:
            readable = False
            print(f"round {n}: error; {str(e)[:300]}", flush=True)
            continue
        total += len(found)
        print(f"round {n}: {len(found)} finding(s)", *(f"  severity {level}: {row}" for level, row in found), sep="\n", flush=True)
    keep.mkdir(parents=True, exist_ok=True)
    for n, report in reports.items():
        (keep / f"clean-{n}.md").write_text(report, encoding="utf-8")
    print(f"{total} finding(s) of severity 3 or higher in {runs} round(s); reports in {keep}")
    print("Compare each one with gold/v1/exemplar and context.md: a false one fails TST-H.")
    return readable


def summary(done: dict[str, list[dict]]) -> tuple[list[str], bool]:
    """One line per case and the suite line as the last, from the verdict of every run of every case;
    True when the suite passes. Counted by claude_cli.repeat_verdict: a case passes when 2 of its 3 runs
    found the problem, and its fix is right when 2 of its 3 runs proposed the right one (TST-I)."""
    found = {case: [v["outcome"] == "found" for v in runs] for case, runs in done.items()}
    fixes = {case: [v["fix_ok"] for v in runs] for case, runs in done.items()}
    passed, suite = claude_cli.repeat_verdict(found)
    fix_right = claude_cli.repeat_verdict(fixes)[0]
    lines = [f"case {case}: {'PASS' if passed[case] else 'FAIL'}, found in {sum(found[case])} of "
             f"{len(found[case])} run(s), fix right in {sum(fixes[case])}" for case in done]
    if any(len(runs) < claude_cli.CASE_RUNS for runs in done.values()):
        lines.append(f"trial: fewer than {claude_cli.CASE_RUNS} runs a case, so this is not a result")
    lines.append(f"suite {'PASS' if suite else 'FAIL'}: {sum(passed.values())} of {len(passed)} case(s) passed; "
                 f"fix right {sum(fix_right.values())} of {sum(passed.values())}")
    return lines, suite


def main() -> None:
    cases = semantic_cases()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--case", choices=sorted(cases), action="append")
    ap.add_argument("--clean", action="store_true", help="review the clean sample instead (TST-BI); needs --keep")
    ap.add_argument("--runs", type=int, default=claude_cli.CASE_RUNS,
                    help="runs of each case, or with --clean rounds; default %(default)s")
    ap.add_argument("--model", default=claude_cli.MODEL, help="the reviewer's model")
    ap.add_argument("--timeout", type=int, default=600, help="seconds for one review")
    ap.add_argument("--keep", type=Path, help="copy each report here")
    args = ap.parse_args()
    if args.clean and (args.case or not args.keep):
        ap.error("--clean needs --keep DIR and takes no --case")
    if args.clean and list(args.keep.glob("clean-*.md")):
        ap.error(f"{args.keep} holds the reports of an earlier run: name another folder")
    if not claude_cli.available():
        sys.exit("the claude CLI is not on PATH")
    runs = args.runs
    if args.clean:
        with tempfile.TemporaryDirectory() as tmp:
            sys.exit(0 if run_clean(make_plugin(Path(tmp)), runs, args.model, args.timeout, args.keep) else 1)

    done: dict[str, list[dict]] = {}
    with tempfile.TemporaryDirectory() as tmp:
        plugin = make_plugin(Path(tmp))
        for case in args.case or sorted(cases):
            for n in range(1, runs + 1):
                want = cases[case]
                try:
                    report = review(CASES / case / "input", Path(tmp) / f"{case}-{n}", plugin, args.model, args.timeout)
                    if args.keep:
                        args.keep.mkdir(parents=True, exist_ok=True)
                        (args.keep / f"{case}-{n}.md").write_text(report, encoding="utf-8")
                    v = read_verdict(claude_cli.ask(QUESTION.format(report=report, **want), JUDGE), report, want["severity"])
                except (ValueError, RuntimeError, subprocess.TimeoutExpired) as e:
                    v = {"outcome": "error", "severity": 0, "fix_ok": False, "reason": str(e)[:300]}
                done.setdefault(case, []).append(v)
                print(f"{v['outcome']:6} {want['finding_id']} {case} run {n}: severity {v['severity']}, "
                      f"fix {'right' if v['fix_ok'] else 'not right'}; {v['reason']}", flush=True)
    lines, suite = summary(done)
    print(*lines, sep="\n")
    sys.exit(0 if suite else 1)


if __name__ == "__main__":
    main()
