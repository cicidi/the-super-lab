#!/usr/bin/env python3
"""The test cases that need a model as judge: TST-F, TST-S and TST-P of the SDD test plan.

  python3 tools/run_judged_cases.py f|s|p [--runs 3] [--votes 5] [--repairs 2] [--run-id ID]

f  Four awkward inputs (gold/v1/context-variants/): spec-write's SKILL.md writes the five documents,
   the judge compares them with the variant's `## Expected` part, which the writer never sees.
   midway-change starts from exemplar/ and must also leave a struck ARD row that links the new one.
   What the writer produces varies, so each input is written and judged 3 times from scratch (--runs)
   and passes when 2 runs pass; a run that ends in an error counts as failed. The suite passes when at
   least 85 percent of the inputs pass, which for four inputs is all four. Fewer than 3 runs is a trial.
s  Do spec-write and spec-review use the four example domains, or only name them?
p  Does the judge find the planted conclusions without evidence, and is every row of the SDD
   ownership table backed by the ARD it cites?

Prints one line per item (f: per run, per input, then the suite) and writes runs/<run_id>/tst<case>.json
(gitignored); exit 1 when an item of s or p fails, or when the suite of f does not pass.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import claude_cli  # noqa: E402
import run_gold_eval as gold  # noqa: E402
from judge_claude import RUNS, aggregate  # noqa: E402
from render_eval_report import TSTF_INPUTS  # noqa: E402

ROOT = gold.ROOT
TESTS = gold.TESTS
SDD = ROOT / "docs/features/spec-driven-development"
JUDGED = TESTS / "fixtures/judged"
EXAMPLES = ("盖 shed", "北京旅游", "数学题", "股票")
SYSTEM = "You are a strict auditor. Judge only from the text you are given. Reply with JSON only."


def judge(question: str, ids: list[str], text: str, votes: int) -> dict[str, dict]:
    """Ask `votes` times; {id: {verdict, note}} by the ARD-CJ vote rule."""
    prompt = (
        f"JUDGE\n{question}\nGive one verdict for each id.\nIDS: {json.dumps(ids, ensure_ascii=False)}\n"
        'Return {"items":[{"id":"...","verdict":"pass|fail","evidence":"<=200 chars, quote the text"}]}\n\n'
        f"TEXT:\n{text}"
    )
    rows = aggregate([claude_cli.ask(prompt, SYSTEM) for _ in range(votes)], ids)
    return {r["id"]: {"verdict": r["verdict"], "note": f"votes {','.join(r['votes'])}; {r['evidence']}"} for r in rows}


def expect(row: dict, want: str) -> dict:
    """A planted item passes when the judge gave the planted answer."""
    note = f"expected {want}, judged {row['verdict']}; {row['note']}"
    return {"verdict": "pass" if row["verdict"] == want else "fail", "note": note}


def variant(name: str) -> tuple[str, str]:
    """(facts for the writer, expected behaviour for the judge)."""
    text = (gold.GOLD / "context-variants" / f"{name}.md").read_text(encoding="utf-8")
    facts, expected = re.split(r"^## Expected.*\n+", text, maxsplit=1, flags=re.M)
    return re.sub(r"\A# .*\n+", "", facts).strip(), expected.strip()  # the title names the test case


def exemplar() -> dict[str, str]:
    base = gold.GOLD / "exemplar/iphone-purchase"
    return {key: (base / rel).read_text(encoding="utf-8") for key, rel in gold.DOCS.items()}


def superseded(log: str) -> bool:
    """A struck ARD row that names another ARD."""
    for old, rest in re.findall(r"^\|\s*~~(ARD-[A-Z]+)~~\s*\|(.*)$", log, re.M):
        if set(re.findall(r"ARD-[A-Z]+", rest)) - {old}:
            return True
    return False


def writer_prompt(name: str) -> str:
    facts, _ = variant(name)
    if name == "missing-info":
        return gold.build_prompt(context=facts)
    if name == "midway-change":
        return (
            f"{gold.build_prompt()}\n\nTHE COMMITTED SPEC SO FAR:\n{json.dumps(exemplar(), ensure_ascii=False)}\n\n"
            f"WHAT HAPPENED SINCE:\n{facts}\n\nUpdate the committed spec. Answer with the same JSON keys, "
            "each value the full markdown of one document."
        )
    context = (gold.GOLD / "context.md").read_text(encoding="utf-8")
    if name == "budget-conflict":  # this line declares the earlier limit binding, which would contradict the input
        context = re.sub(r"^- \*\*Budget conflict:\*\*.*\n", "", context, flags=re.M)
    return gold.build_prompt(context=f"{context}\n\n{facts}")


def tst_f_run(name: str, run: Path, votes: int, repairs: int) -> dict:
    """Write the five documents for one input into `run` and judge them: {verdict, note}."""
    missing, found, rounds = gold.generate(writer_prompt(name), run, repairs)
    text = "\n".join(
        f"===== {rel} =====\n{(run / rel).read_text(encoding='utf-8')}" for rel in gold.DOCS.values()
    )
    question = f"These five documents answer an awkward input. pass only when ALL of this holds:\n{variant(name)[1]}"
    result = judge(question, [name], text, votes)[name]
    problems = [f"missing {missing}"] if missing else []
    problems += [f for f in found if "decision_log" in f]
    if name == "midway-change" and not superseded((run / gold.DOCS["decision_history"]).read_text(encoding="utf-8")):
        problems.append("no struck ARD row that links the new ARD")
    if problems:
        result["verdict"] = "fail"
    result["note"] = "; ".join([*problems, f"{rounds} repair round(s), {len(found)} finding(s) left", result["note"]])
    return result


def tst_f(out: Path, votes: int, repairs: int, names: tuple[str, ...] = TSTF_INPUTS,
          runs: int = claude_cli.CASE_RUNS) -> dict[str, dict]:
    """Each input is written and judged `runs` times from scratch, in tstf/<input>/run<n>; it passes by
    claude_cli.repeat_verdict (2 of 3 runs). {input: {verdict, note, runs: the verdict of each run}}."""
    done: dict[str, list[dict]] = {}
    for name in names:
        for n in range(1, runs + 1):
            try:
                result = tst_f_run(name, out / "tstf" / name / f"run{n}", votes, repairs)
            except (ValueError, RuntimeError) as e:  # no answer, or one that cannot be read: this run failed
                result = {"verdict": "fail", "note": f"error: {str(e)[:300]}"}
            done.setdefault(name, []).append(result)
            print(f"{result['verdict'].upper()}\t{name} run {n}\t{result['note']}", flush=True)
    passed = claude_cli.repeat_verdict({name: [r["verdict"] == "pass" for r in rs] for name, rs in done.items()})[0]
    results = {}
    for name, rs in done.items():
        verdicts = [r["verdict"] for r in rs]
        count = f"{verdicts.count('pass')} of {len(rs)} run(s) passed"
        notes = " | ".join(f"run {n}: {r['note']}" for n, r in enumerate(rs, 1))
        results[name] = {"verdict": "pass" if passed[name] else "fail", "note": f"{count}; {notes}", "runs": verdicts}
        print(f"{results[name]['verdict'].upper()}\t{name}\t{count}", flush=True)
    return results


def suite_passes(results: dict[str, dict]) -> bool:
    """TST-F as a whole, from what tst_f returns: at least 85 percent of the inputs pass (all four of four)."""
    return claude_cli.repeat_verdict({name: [v == "pass" for v in r["runs"]] for name, r in results.items()})[1]


def tst_s(votes: int) -> dict[str, dict]:
    skills = ("spec-write", "spec-review")
    text = "\n".join(f"===== {s} =====\n{(ROOT / 'skills' / s / 'SKILL.md').read_text(encoding='utf-8')}" for s in skills)
    text += f"\n===== control =====\nExample domains: {'、'.join(EXAMPLES)}."  # only names them: must be judged fail
    results = judge(
        "Each id is skill/example domain. pass when that skill's text uses the example: it says what the skill "
        "writes, finds or refuses in that domain. fail when the example is only named.",
        [f"{s}/{e}" for s in (*skills, "control") for e in EXAMPLES], text, votes,
    )
    return {k: expect(r, "fail") if k.startswith("control/") else r for k, r in results.items()}


def ownership_rows() -> list[str]:
    text = (SDD / "design/spec-driven-development-design.md").read_text(encoding="utf-8")
    table = text.split("\n### 子问题归属\n", 1)[1].split("\n还没决定的问题", 1)[0]
    return [line for line in table.splitlines() if line.startswith("|")][2:]


def tst_p(votes: int) -> dict[str, dict]:
    expected = yaml.safe_load((JUDGED / "conclusions.expected.yaml").read_text(encoding="utf-8"))
    rows = ownership_rows()
    history = (SDD / "decision-history/spec-driven-development-decision-history.md").read_text(encoding="utf-8")
    cited = sorted(set(re.findall(r"ARD-[A-Z]+", "\n".join(rows))))
    # A log row and its appendix entry for every ARD the table cites.
    ards = "\n".join(
        m.group(0)
        for a in cited
        for m in re.finditer(rf"^\|\s*(?:~~)?{a}(?:~~)?\s*\|.*$|^### (?:~~)?{a}\b.*?(?=^### |^## |\Z)", history, re.M | re.S)
    )
    table = "\n".join(f"SDD/{i}: {row}" for i, row in enumerate(rows, 1))
    votes_by_id = judge(
        "Each id is one conclusion. The rule: a conclusion cites evidence a reader can look up (a raw/ path, a URL, "
        "a commit, or an ARD that really decides this question), or says UNKNOWN and stops there. fail when the "
        "evidence is missing, cannot be looked up, does not decide the question, or an UNKNOWN is used as a fact. "
        "Assume a cited URL exists. An SDD/ row passes when the ARD text given below settles the sub-problem.",
        [*(f"planted/{i}" for i in expected), *(f"SDD/{i}" for i in range(1, len(rows) + 1))],
        f"===== planted =====\n{(JUDGED / 'conclusions.md').read_text(encoding='utf-8')}\n"
        f"===== SDD ownership table =====\n{table}\n===== the ARDs it cites =====\n{ards}",
        votes,
    )
    for ident, want in expected.items():
        votes_by_id[f"planted/{ident}"] = expect(votes_by_id[f"planted/{ident}"], want)
    return votes_by_id


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("case", choices=["f", "s", "p"])
    ap.add_argument("--runs", type=int, default=claude_cli.CASE_RUNS, help="TST-F: times each input is written and judged")
    ap.add_argument("--votes", type=int, default=RUNS)
    ap.add_argument("--repairs", type=int, default=gold.REPAIRS, help="TST-F: rounds of checker findings sent back")
    ap.add_argument("--run-id", default="")
    args = ap.parse_args()
    if not claude_cli.available():
        sys.exit("the claude CLI is not on PATH")
    out = TESTS / "runs" / (args.run_id or datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"))
    if args.case == "f":
        results = tst_f(out, args.votes, args.repairs, runs=args.runs)
        ok = suite_passes(results)
        if args.runs < claude_cli.CASE_RUNS:
            print(f"trial: fewer than {claude_cli.CASE_RUNS} runs an input, so this is not a result")
        passing = sum(r["verdict"] == "pass" for r in results.values())
        print(f"suite {'PASS' if ok else 'FAIL'}: {passing} of {len(results)} input(s) passed")
    else:
        results = {"s": tst_s, "p": tst_p}[args.case](args.votes)
        ok = all(r["verdict"] == "pass" for r in results.values())
        for name, r in results.items():
            print(f"{r['verdict'].upper()}\t{name}\t{r['note']}")
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"tst{args.case}.json"
    path.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {path.relative_to(ROOT)}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
