#!/usr/bin/env python3
"""TST-V readability (IMPL-Q): can an undergraduate programmer answer questions from one doc alone?

Usage:
  python3 tools/run_readability.py DOC.md [DOC.md ...] [--runs 3] [--max-q 20] [--out FILE.json] [--dry-run]

Per run: one question per numbered item (headings, bold `**PRD-A**：` paragraphs, table rows; ids
may carry sub-clauses like DSGN-N-F; max 20, sampled evenly across the doc); a doc with no numbered
item uses its `##` sections as items; a doc with neither fails; drop questions the model
answers without the doc; answer the rest with only the doc and the glossary; grade; list unexplained terms.
A listed word does not count when it is an id, a file or a command, when its quoted sentence is not in the
doc, or when the doc or the glossary explains it in a simple form (TST-V).
An answer of the model without the list it was asked for, or without a question for each item, fails the run.
A run passes at >= 80% correct and 0 unexplained terms. A doc passes when 2 of 3 runs pass.
--dry-run swaps the model for a deterministic fake one (no network).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections.abc import Callable
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import claude_cli  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
EVAL = ROOT / "skills/spec-organize/tests/eval.yaml"
GLOSSARY_DOC = ROOT / "docs/features/spec-driven-development/design/spec-driven-development-design.md"
_ID = r"((?:PRD|DSGN|PIPE|IMPL|TST|ARD)-[A-Z]+(?:-[A-Z]+)*)(?![A-Z])"  # PRD-A, DSGN-N-F, PIPE-A-D
ID_HEAD = re.compile(rf"^(#{{2,4}})\s+{_ID}.*$", re.M)
ID_BOLD = re.compile(rf"^\*\*{_ID}\*\*", re.M)  # PRDs: **PRD-A**：…
ID_ROW = re.compile(rf"^\|\s*(?:\*\*)?{_ID}(?:\*\*)?\s*\|.*$", re.M)  # | PRD-A | … | or | **PRD-A** | … |
H2 = re.compile(r"^##\s+(.+)$", re.M)
TERM_ID = re.compile(r"(?:PRD|DSGN|PIPE|IMPL|TST|ARD|QUES|RQ|SYN|KJ|MON|VER|EV|REF)(?:-[A-Z]+)+")
FILE_OR_COMMAND = re.compile(r"[/_$]|^-|\(\)|\.(?:md|py|sh|ya?ml|json|html|svg|css|js|txt|toml|log)$")
TERM_TABLE = re.compile(r"^\|\s*(?:术语|前缀|Term)\s*\|.*\n\|[-| :]+\|\n((?:\|.*(?:\n|$))+)", re.M)
PASS_ACCURACY = 0.8
MAX_ITEM_CHARS = 1500

Ask = Callable[[str], dict]

PERSONA = (
    "You are an undergraduate programmer. You know general programming, but nothing about "
    "this project except what you are given."
)


def glossary_text() -> str:
    text = GLOSSARY_DOC.read_text(encoding="utf-8")
    start = text.find('<a id="glossary">')
    if start < 0:
        return ""
    end = text.find("\n## ", text.index("\n## ", start) + 1)  # the section's own heading follows the anchor
    return text[start : end if end > 0 else len(text)]


def _sample(items: list, k: int) -> list:
    """k items spread evenly from first to last (deterministic), not the first k."""
    n = len(items)
    return items if n <= k else [items[i * n // k] for i in range(k)]


def extract_items(text: str, max_q: int) -> list[dict[str, str]]:
    # (rank, position, id, text): a heading section beats a bold paragraph beats a table row.
    found = []
    for m in ID_HEAD.finditer(text):
        level = len(m.group(1))
        stop = len(text)
        for later in re.finditer(r"^(#{1,6})\s", text[m.end() :], re.M):
            # A deeper id heading (DSGN-N-F under DSGN-N) is its own, more specific item.
            if len(later.group(1)) <= level or ID_HEAD.match(text, m.end() + later.start()):
                stop = m.end() + later.start()
                break
        found.append((0, m.start(), m.group(2), text[m.start() : stop]))
    for m in ID_BOLD.finditer(text):
        end = re.search(r"\n\s*\n|\n#", text[m.start() :])
        found.append((1, m.start(), m.group(1), text[m.start() : m.start() + end.start() if end else len(text)]))
    for m in ID_ROW.finditer(text):
        found.append((2, m.start(), m.group(1), m.group(0)))
    best: dict[str, tuple] = {}
    for f in found:
        if f[2] not in best or f[:2] < best[f[2]][:2]:
            best[f[2]] = f
    ordered = sorted(best.values(), key=lambda f: f[1])
    if not ordered:
        ordered = _section_items(text)
    items = [{"id": f[2], "text": f[3].strip()[:MAX_ITEM_CHARS]} for f in ordered]
    return _sample(items, max_q)


def _section_items(text: str) -> list[tuple]:
    """Fallback for a doc without ids: each `##` section is one item, keyed by its title."""
    heads = list(H2.finditer(text))
    return [
        (0, m.start(), m.group(1).strip(), text[m.start() : heads[i + 1].start() if i + 1 < len(heads) else len(text)])
        for i, m in enumerate(heads)
    ]


def _prompt(task: str, instructions: str, payload: dict) -> str:
    return f"TASK: {task}\n{instructions}\nReply with JSON only.\nPAYLOAD:\n{json.dumps(payload, ensure_ascii=False)}"


def _listed(out: dict, key: str) -> list:
    """The list under `key`. Without it the answer cannot be read, and an empty list would read as "nothing wrong"."""
    if not isinstance(out.get(key), list):
        raise ValueError(f"the answer has no {key} list (keys: {sorted(out)})")
    return out[key]


def make_questions(items: list[dict[str, str]], ask: Ask) -> list[dict[str, str]]:
    out = ask(
        _prompt(
            "QUESTIONS",
            "For each item write one question a reader can answer only by understanding that item, "
            'and its short reference answer. Return {"questions":[{"id","question","answer"}]}.',
            {"items": items},
        )
    )
    questions = [q for q in _listed(out, "questions") if q.get("id") and q.get("question") and q.get("answer")]
    if len(questions) < len(items):
        raise ValueError(f"questions for {len(questions)} of {len(items)} items")
    return questions


def answer(questions: list[dict[str, str]], ask: Ask, doc: str | None, glossary: str) -> dict[str, str]:
    qs = [{"id": q["id"], "question": q["question"]} for q in questions]
    if doc is None:
        task, payload = "CONTROL", {"questions": qs}
        how = PERSONA + " Answer from general knowledge only; say 'unknown' if you cannot."
    else:
        task, payload = "ANSWER", {"questions": qs, "document": doc, "glossary": glossary}
        how = PERSONA + " Answer using only the document and the glossary."
    out = ask(_prompt(task, how + ' Return {"answers":[{"id","answer"}]}.', payload))
    return {a["id"]: a.get("answer", "") for a in _listed(out, "answers") if a.get("id")}


def grade(questions: list[dict[str, str]], answers: dict[str, str], ask: Ask) -> dict[str, bool]:
    pairs = [
        {"id": q["id"], "question": q["question"], "reference": q["answer"], "answer": answers.get(q["id"], "")}
        for q in questions
    ]
    out = ask(
        _prompt(
            "GRADE",
            "Mark an answer correct when it states the same fact as the reference. "
            'Return {"grades":[{"id","correct"}]}.',
            {"pairs": pairs},
        )
    )
    return {g["id"]: g.get("correct") is True for g in _listed(out, "grades") if g.get("id")}


def _plain(text: str) -> str:
    """Text without link targets, markdown marks and white space, so that a quote can be found."""
    return re.sub(r"[\s`*_]|\[|\]\([^)]*\)|\]", "", text)


def explained(term: str, text: str) -> bool:
    """The simple forms only: a glossary row, `term（…）`, `term 是指 …`, `…，叫 term`, `…（term）`."""
    names = {
        name.strip(" `*").casefold()
        for table in TERM_TABLE.findall(text)
        for row in table.splitlines()
        for name in re.split(r"[、，/（）()]", row.split("|")[1])
    }
    if term.casefold() in names:
        return True
    word = rf"(?<![A-Za-z]){re.escape(term)}(?![A-Za-z])[`*」”]*\s*"
    after = r"(?:[（(](?!见|see\b|每|\[|[A-Z]+-[A-Z]|\d)[^（）()]{4,}|是一|是指|指的是|指(?!出|定|向|标)|，也就是|，即|is an? |means )"
    before = r"(?<!不)(?:叫作|叫做|叫|称为|简称)\s*[「“`*]*"
    return bool(re.search(rf"{word}{after}|{before}{word}|(?<=\w)[（(]{word}[）)]", text, re.I))


def drop_reason(term: str, sentence: str, doc: str, glossary: str) -> str:
    """Why a listed word does not count (TST-V); empty when it does count."""
    if TERM_ID.fullmatch(term):
        return "id"
    if FILE_OR_COMMAND.search(term):
        return "file or command"
    if not sentence.strip() or _plain(term) not in _plain(sentence) or _plain(sentence) not in _plain(doc):
        return "not quoted from the document"
    if explained(term, doc) or explained(term, glossary):
        return "explained"
    return ""


def unexplained_terms(doc: str, glossary: str, ask: Ask) -> tuple[list[str], dict[str, str]]:
    """The terms that count, and the listed words that were dropped with the reason."""
    out = ask(
        _prompt(
            "TERMS",
            PERSONA + " List the words this reader needs in order to follow the document but cannot learn from the "
            "document (anywhere in it), the glossary or general knowledge. Do not list: ids such as ARD-A; names of "
            "files, commands, options, fields or skills; well-known products, companies and brands; general "
            "programming words an undergraduate knows; ordinary words of the language; anything the document says "
            "the meaning of, even in passing. Most documents have none or a few: leave out every word you are unsure "
            "about. For each word copy, character for character, the sentence it stands in. "
            'Return {"terms":[{"term","sentence"}]}; an empty list when there are none.',
            {"document": doc, "glossary": glossary},
        )
    )
    kept, dropped = [], {}
    for t in _listed(out, "terms"):
        t = t if isinstance(t, dict) else {"term": t}  # a bare word has no quote, so it is dropped
        term = str(t.get("term") or "").strip()
        if not term:
            continue
        reason = drop_reason(term, str(t.get("sentence") or ""), doc, glossary)
        if reason:
            dropped[term] = reason
        elif term not in kept:
            kept.append(term)
    return kept, dropped


def run_once(doc: str, glossary: str, ask: Ask, max_q: int) -> dict:
    items = extract_items(doc, max_q)
    if not items:
        # Nothing to ask about is a failure to flag, not a perfect score.
        return _failed("no numbered items or ## sections")
    try:
        return _ask_all(doc, glossary, ask, items)
    except ValueError as e:
        return _failed(str(e))


def _failed(why: str) -> dict:
    return {
        "questions": 0, "dropped_by_control": 0, "kept": 0, "correct": 0, "accuracy": 0.0,
        "unexplained_terms": [], "passed": False, "flag": why,
    }


def _ask_all(doc: str, glossary: str, ask: Ask, items: list[dict[str, str]]) -> dict:
    questions = make_questions(items, ask)
    control = grade(questions, answer(questions, ask, None, glossary), ask)
    kept = [q for q in questions if not control.get(q["id"], False)]
    grades = grade(kept, answer(kept, ask, doc, glossary), ask) if kept else {}
    correct = sum(1 for q in kept if grades.get(q["id"], False))
    accuracy = correct / len(kept) if kept else 1.0
    terms, dropped = unexplained_terms(doc, glossary, ask)
    return {
        "questions": len(questions),
        "dropped_by_control": len(questions) - len(kept),
        "kept": len(kept),
        "correct": correct,
        "accuracy": round(accuracy, 3),
        "unexplained_terms": terms,
        "dropped_terms": dropped,
        "passed": accuracy >= PASS_ACCURACY and not terms,
    }


def verdict(passes: list[bool]) -> bool:
    """2 of 3 runs must pass (TST-V), by the rule every repeated case uses."""
    return claude_cli.case_passes(passes)


def evaluate(doc_path: Path, ask: Ask, runs: int, max_q: int) -> dict:
    doc = doc_path.read_text(encoding="utf-8")
    glossary = glossary_text()
    results = [run_once(doc, glossary, ask, max_q) for _ in range(runs)]
    return {
        "doc": str(doc_path.relative_to(ROOT)) if doc_path.is_relative_to(ROOT) else str(doc_path),
        "runs": results,
        "passed": verdict([r["passed"] for r in results]),
    }


class FakeModel:
    """Deterministic stand-in: answers with the reference, knows nothing without the doc."""

    def __init__(self, known_without_doc: set[str] | None = None, terms: list[dict[str, str]] | None = None):
        self.known = known_without_doc or set()
        self.terms = terms or []
        self.refs: dict[str, str] = {}

    def __call__(self, prompt: str) -> dict:
        task = prompt.split("\n", 1)[0].removeprefix("TASK: ").strip()
        payload = json.loads(prompt.split("PAYLOAD:\n", 1)[1])
        if task == "QUESTIONS":
            qs = [{"id": it["id"], "question": f"What does {it['id']} require?", "answer": f"ref-{it['id']}"} for it in payload["items"]]
            self.refs.update({q["id"]: q["answer"] for q in qs})
            return {"questions": qs}
        if task == "CONTROL":
            return {"answers": [{"id": q["id"], "answer": self.refs[q["id"]] if q["id"] in self.known else "unknown"} for q in payload["questions"]]}
        if task == "ANSWER":
            return {"answers": [{"id": q["id"], "answer": self.refs.get(q["id"], "")} for q in payload["questions"]]}
        if task == "GRADE":
            return {"grades": [{"id": p["id"], "correct": p["answer"] == p["reference"]} for p in payload["pairs"]]}
        if task == "TERMS":
            return {"terms": list(self.terms)}
        raise ValueError(f"unknown task {task}")


def api_model() -> Ask:
    sys.path.insert(0, str(ROOT / "tools"))
    import judge_claude

    cfg = yaml.safe_load(EVAL.read_text(encoding="utf-8"))
    judge_claude.MODEL = cfg["judge"]["model"]
    return judge_claude.call


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("docs", nargs="+")
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--max-q", type=int, default=20)
    ap.add_argument("--out", default="")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    if args.dry_run:
        ask: Ask = FakeModel()
    else:
        if not claude_cli.available():
            sys.exit("the claude CLI is not on PATH (use --dry-run to test without a model)")
        ask = api_model()
    reports = []
    for d in args.docs:
        path = Path(d) if Path(d).is_absolute() else ROOT / d
        rep = evaluate(path, ask, args.runs, args.max_q)
        reports.append(rep)
        accs = ", ".join(f"{r['accuracy']:.0%}" for r in rep["runs"])
        terms = sorted({t for r in rep["runs"] for t in r["unexplained_terms"]})
        flags = sorted({r["flag"] for r in rep["runs"] if r.get("flag")})
        note = f"\tflag {', '.join(flags)}" if flags else ""
        print(f"{'PASS' if rep['passed'] else 'FAIL'}\t{rep['doc']}\taccuracy {accs}\tterms {terms or '-'}{note}")
    if args.out:
        Path(args.out).write_text(json.dumps({"readability": reports}, ensure_ascii=False, indent=2), encoding="utf-8")
    sys.exit(0 if all(r["passed"] for r in reports) else 1)


if __name__ == "__main__":
    main()
