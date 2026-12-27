#!/usr/bin/env python3
"""Run spec-review on the semantic cases and judge whether it found the planted problem (IMPL-Y).

  python3 skills/spec-review/tests/run_semantic_cases.py [--case NAME] [--runs N] [--keep DIR]
  python3 skills/spec-review/tests/run_semantic_cases.py --clean --keep DIR

A person starts this; CI does not, because each run asks a Claude model twice through the
`claude` CLI: once as the reviewer, with this checkout's spec-review, and once as the judge.
The reviewer works in a throwaway git repository and never sees `expected.yaml`. A case passes
when the report names the planted problem at the severity `expected.yaml` asks for or higher (TST-H); the
last line also counts the fixes that match `expected_fix` (TST-I). Exit 1 when a case is missed.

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
    "Run the check script as one plain command, without a pipe, a redirect or echo: any other form is refused."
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
"severity": <the level 1-5 the report gives that finding, 0 when not found>,
"fix_ok": true|false (the fix it proposes would remove the problem, as the correct fix does),
"reason": "<=160 chars"}}

THE REPORT:
{report}"""

SAMPLE_DAY = " Take 2026-11-01 as today's date."  # the sample was written that day
NOTHING_MAX = 40  # a findings section without a table: "None." is shorter, a finding in prose is longer


def make_plugin(base: Path) -> Path:
    """This checkout as a plugin, without what gives the answers away: the review cases, the approved
    sample with earlier eval runs, and local review reports (raw/)."""
    plugin = base / "plugin"
    answers = {ROOT / "skills/spec-review": ["tests"], ROOT / "skills/spec-organize/tests": ["gold", "runs"]}
    for part in ("skills", "tools", "docs/features"):
        shutil.copytree(ROOT / part, plugin / part,
                        ignore=lambda folder, _: [*answers.get(Path(folder), []), "raw"])
    (plugin / ".claude-plugin").mkdir()
    (plugin / ".claude-plugin/plugin.json").write_text('{"name": "the-super-lab"}', encoding="utf-8")
    return plugin


def make_clean_input(dest: Path) -> None:
    """The approved sample, plus the two files it cites, at the path it cites them by."""
    shutil.copytree(GOLD / "exemplar/iphone-purchase", dest / "docs/features/iphone-purchase")
    cited = dest / GOLD.relative_to(ROOT)
    cited.mkdir(parents=True)
    for name in ("context.md", "requirement.md"):
        shutil.copy(GOLD / name, cited)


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
        f"Bash(python3 {plugin}/tools/run_spec_checks.py *)",
        f'Bash(python3 "{plugin}/tools/run_spec_checks.py" *)',  # as SKILL.md writes it
        f"Bash(python3 -I {plugin}/tools/run_spec_checks.py *)",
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


def serious_findings(report: str) -> list[tuple[int, str]]:
    """The findings of severity 3 and up as (severity, table row), from the report forms of spec-review's
    SKILL.md. Any other form raises ValueError: a report nobody could read is not a clean one."""
    found, sections = [], 0
    for title, body in re.findall(r"^## (.+)\n((?:(?!## ).*\n?)*)", report, re.M):
        level = re.search(r"\(([345])\)|^Level ([345])\b", title)
        if not level and title.strip() != "Accepted Findings":
            continue
        sections += 1
        table = [line for line in body.splitlines() if line.startswith("|")]
        if not table and len(body.strip()) > NOTHING_MAX:
            raise ValueError(f"no table under {title!r}: read the report")
        header = [c.strip() for c in table[0].split("|")] if table else []
        for row in table[2:]:
            if level:
                severity = int(level[1] or level[2])
            else:
                cell = row.split("|")[header.index("Level")] if "Level" in header else ""
                digit = re.search(r"[1-5]", cell)
                if not digit:
                    raise ValueError(f"no level in {row[:60]!r}: read the report")
                severity = int(digit[0])
            if severity >= 3:
                found.append((severity, row))
    if not sections:
        raise ValueError("no findings section: read the report")
    return found


def run_clean(plugin: Path, runs: int, model: str, timeout: int, keep: Path) -> bool:
    """Review the clean sample `runs` times and list the serious findings; True when every report could be
    read. A person or an agent compares each finding with the sample and context.md: only a false one
    fails TST-H (ARD-DW). Each round gets a folder of its own, so that it cannot read another's report."""
    keep.mkdir(parents=True, exist_ok=True)
    total, readable = 0, True
    for n in range(1, runs + 1):
        try:
            with tempfile.TemporaryDirectory() as tmp:
                make_clean_input(Path(tmp) / "input")
                report = review(Path(tmp) / "input", Path(tmp) / "repo", plugin, model, timeout, SAMPLE_DAY)
            (keep / f"clean-{n}.md").write_text(report, encoding="utf-8")
            found = serious_findings(report)
        except (ValueError, RuntimeError, subprocess.TimeoutExpired) as e:
            readable = False
            print(f"round {n}: error; {str(e)[:300]}", flush=True)
            continue
        total += len(found)
        print(f"round {n}: {len(found)} finding(s)", *(f"  severity {level}: {row}" for level, row in found), sep="\n", flush=True)
    print(f"{total} finding(s) of severity 3 or higher in {runs} round(s); reports in {keep}")
    print("Compare each one with gold/v1/exemplar and context.md: a false one fails TST-H.")
    return readable


def main() -> None:
    cases = semantic_cases()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--case", choices=sorted(cases), action="append")
    ap.add_argument("--clean", action="store_true", help="review the clean sample instead (TST-BI); needs --keep")
    ap.add_argument("--runs", type=int, help="default 1, with --clean 3")
    ap.add_argument("--model", default=claude_cli.MODEL, help="the reviewer's model")
    ap.add_argument("--timeout", type=int, default=600, help="seconds for one review")
    ap.add_argument("--keep", type=Path, help="copy each report here")
    args = ap.parse_args()
    if args.clean and (args.case or not args.keep):
        ap.error("--clean needs --keep DIR and takes no --case")
    if not claude_cli.available():
        sys.exit("the claude CLI is not on PATH")
    runs = args.runs or (3 if args.clean else 1)
    if args.clean:
        with tempfile.TemporaryDirectory() as tmp:
            sys.exit(0 if run_clean(make_plugin(Path(tmp)), runs, args.model, args.timeout, args.keep) else 1)

    done = []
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
                done.append(v)
                print(f"{v['outcome']:6} {want['finding_id']} {case} run {n}: severity {v['severity']}, "
                      f"fix {'right' if v['fix_ok'] else 'not right'}; {v['reason']}", flush=True)
    found = [v for v in done if v["outcome"] == "found"]
    print(f"found {len(found)} of {len(done)}; fix right {sum(v['fix_ok'] for v in found)} of {len(found)}")
    sys.exit(0 if len(found) == len(done) else 1)


if __name__ == "__main__":
    main()
