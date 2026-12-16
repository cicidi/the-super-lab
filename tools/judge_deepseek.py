#!/usr/bin/env python3
"""Real judge: deepseek-flash, 5 independent runs, writes cross-model verdicts.

  python3 tools/judge_deepseek.py --target must   # llm-method MUST items in the registry
  python3 tools/judge_deepseek.py --target gold   # 10 gold annotations

Corpus: committed SDD markdown + the five SKILL.md + SPEC-STANDARD.md, sent whole
(~33k tokens/run). Verdicts need 4 of 5 runs to agree (ARD-CJ): >=4 pass is pass,
>=4 fail is fail, else "disputed" (counts as fail). Every item that is not a pass
gets `claude_audit: null`; Claude fills it with agree/disagree and a reason and
reports any disagreement to the user. See test-plan TST-D/E/L.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.request
from collections import Counter
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify_sdd_tools_manifest import sdd_tool_names  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TESTS = ROOT / "skills/spec-organize/tests"
SDD = ROOT / "docs/features/spec-driven-development"
REGISTRY = TESTS / "must_registry.yaml"
ANNOTATIONS = TESTS / "annotations.yaml"
OUT_MUST = TESTS / "judgments" / "v1-deepseek-flash.yaml"
OUT_GOLD = TESTS / "judgments" / "annotations-v1-deepseek-flash.yaml"
API = "https://api.deepseek.com/chat/completions"
MODEL = "deepseek-flash"
RUNS = 5

SYSTEM = (
    "You are a strict repository auditor. You check whether a repository actually "
    "enforces each normative rule or exhibits each behavior. Never guess: if the "
    "provided corpus does not support a rule, answer fail. Reply with JSON only."
)


_FIG_CITE = re.compile(r"!\[[^\]]*\]\(([^)\s]+\.svg)\)")
_SVG_TEXT = re.compile(r"<(text|title|desc)\b[^>]*>(.*?)</\1>", re.S)


def figure_text(md: Path, text: str) -> str:
    """Visible words of each SVG the md cites, so the judge can compare figure and prose (ARD-CA)."""
    out = []
    for src in _FIG_CITE.findall(text):
        svg = md.parent / src
        if svg.is_file():
            words = [m.group(2).strip() for m in _SVG_TEXT.finditer(svg.read_text(encoding="utf-8"))]
            out.append(f"\n===== FIGURE: {svg.relative_to(ROOT)} =====\n" + "\n".join(w for w in words if w))
    return "".join(out)


INDEX = ROOT / "docs/INDEX.md"
_SDD_LINE = re.compile(r"spec-driven[- ]development", re.IGNORECASE)


def index_sdd_lines(text: str) -> str:
    """Only the INDEX lines about SDD (plus the title), so another feature's row
    does not make SDD judgments stale."""
    keep = [ln for ln in text.splitlines() if ln.startswith("# ") or _SDD_LINE.search(ln)]
    return "\n".join(keep) + "\n"


def corpus() -> str:
    parts = []
    for p in corpus_files():
        text = p.read_text(encoding="utf-8")
        if p == INDEX:
            text = index_sdd_lines(text)
        parts.append(f"\n===== FILE: {p.relative_to(ROOT)} =====\n{text}")
        if p.suffix == ".md":
            parts.append(figure_text(p, text))
    return "".join(parts)


def corpus_sha(text: str) -> str:
    import hashlib

    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def corpus_files() -> list[Path]:
    """Evidence set fed to the judge; excludes the judge itself to avoid self-staleness."""
    docs = [
        p
        for p in sorted(SDD.rglob("*.md"))
        if not p.name.startswith("._") and "raw" not in p.parts and "site" not in p.parts
    ]
    # tests/annotations.yaml BAD-A (check: index_complete) judges INDEX entries, not
    # gold/v1/annotations.yaml BAD-A (numeric ids); corpus() keeps only SDD lines.
    docs += [INDEX]
    docs += [ROOT / "skills/spec-organize/SPEC-STANDARD.md"]
    docs += [ROOT / "skills/spec-html-standard/SPEC-HTML-STANDARD.md"]
    docs += [
        ROOT / f"skills/{n}/SKILL.md"
        for n in ("spec-pipeline", "spec-organize", "spec-review", "spec-ticket", "spec-write")
    ]
    docs += [ROOT / "import-skills/wayfinder/SKILL.md"]
    # Enforcement evidence: checkers, tools, registry, eval config.
    # Plumbing that is not evidence for any MUST: builders, the harness itself.
    skip = {
        "build_sdd_reader.py",
        "build_sdd_site.py",
        "judge_deepseek.py",
        "score_eval.py",
        "render_eval_report.py",
        "verify_gates.py",
        "run_gold_eval.py",
        "score_run.py",
    }
    # Only the SDD tool set (README-SDD manifest), so an unrelated new tool in
    # tools/ does not make the judgments stale.
    sdd_tools = sdd_tool_names()
    code = [p for p in sorted((ROOT / "tools").glob("*.py")) if p.name in sdd_tools and p.name not in skip]
    code += sorted((TESTS / "checks").glob("*.py"))
    harness_tests = {"test_judge_freshness.py", "test_tst_e_gold.py"}
    code += [p for p in sorted(TESTS.glob("test_*.py")) if p.name not in harness_tests]
    code += [
        TESTS / "must_registry.yaml",
        TESTS / "eval.yaml",
        TESTS / "annotations.yaml",
    ]
    files = []
    for p in docs + code:
        if p.is_file() and not p.name.startswith("._"):
            try:
                p.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            files.append(p)
    return files


def load_registry() -> list[dict[str, str]]:
    """The llm-method items with id, text and source (where the rule is stated)."""
    items = yaml.safe_load(REGISTRY.read_text(encoding="utf-8"))["items"]
    return [i for i in items if i.get("method") == "llm"]


def flag_on(name: str, default: bool = True) -> bool:
    """A switch on the coworker dashboard's Flags page (~/.coworker/flags.json); `default` when unset."""
    try:
        return json.loads((Path.home() / ".coworker" / "flags.json").read_text(encoding="utf-8")).get(name, default) is True
    except (OSError, ValueError, AttributeError):
        return default


LENIENT = (
    "For each MUST rule decide pass only if the corpus shows the repository enforces it. "
    "These are semantic (llm-method) rules: pass when the rule is stated in the standard "
    "and reflected in the relevant skill body or design; a mechanical checker is NOT required "
    "for an llm-method rule. Fail only when the rule is absent or contradicted. "
)


def build_prompt(corpus_text: str, target: str) -> str:
    if target == "must":
        items = [{"id": i["id"], "rule": i.get("text", ""), "source": i.get("source", "")} for i in load_registry()]
        task = (LENIENT if not flag_on("judge-strict", default=False) else (
            "For each MUST rule decide pass only if the corpus shows the rule is applied, not merely "
            "written down. Pass needs both: (a) a step in a skill body, or a checker or test, that makes "
            "an agent apply the rule where it applies (a sentence that only restates the rule is not "
            "enough); and (b) no committed document of the target feature breaks it. `source` is where "
            "the rule is stated: never cite it as evidence for (a). A mechanical checker is NOT required "
            "for an llm-method rule. Fail when (a) is missing or a document breaks the rule; the "
            "evidence then names what is missing or the file that breaks it. "
        )) + 'Return {"items":[{"id":"MUST-A","verdict":"pass|fail","evidence":"<=160 chars, cite a file","confidence":0.0}]}'
    else:
        ann = yaml.safe_load(ANNOTATIONS.read_text(encoding="utf-8"))["annotations"]
        items = [
            {
                "id": a["id"],
                "kind": a["kind"],
                "behavior": a["text"],
                "operational_definition": a.get("detail", ""),
                "rule": "pass means this good behavior holds" if a["kind"] == "good" else "pass means this bad behavior is absent",
            }
            for a in ann
        ]
        task = (
            "For each annotation decide pass if the stated behavior holds in the corpus. "
            'Return {"items":[{"id":"GOOD-A","verdict":"pass|fail","evidence":"<=160 chars, cite a file","confidence":0.0}]}'
        )
    scope = (
        "SCOPE: judge the target feature docs/features/spec-driven-development only. "
        "Other features in the corpus are context; legacy violations in them are out of "
        "scope (ARD-AF: no legacy migration).\n\n"
    )
    return f"{scope}{task}\n\nITEMS:\n{json.dumps(items, ensure_ascii=False, indent=1)}\n\nCORPUS:{corpus_text}"


def call(prompt: str) -> dict:
    body = json.dumps(
        {
            "model": MODEL,
            "temperature": 0.2,
            "messages": [
                {"role": "system", "content": SYSTEM},
                {"role": "user", "content": prompt},
            ],
        }
    ).encode()
    req = urllib.request.Request(
        API,
        data=body,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {os.environ['DEEPSEEK_API_KEY']}",
        },
    )
    with urllib.request.urlopen(req, timeout=600) as resp:
        data = json.load(resp)
    text = data["choices"][0]["message"]["content"]
    text = re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.M).strip()
    start = text.find("{")
    # Text after the object (a note, a second fence) must not throw the answer away.
    return json.JSONDecoder().raw_decode(text[start:])[0]


def needed(runs: int) -> int:
    """Votes needed for a settled verdict: 4 of 5, all of 3 or fewer (ARD-CJ)."""
    return runs - 1 if runs >= 5 else runs


def aggregate(runs: list[dict]) -> list[dict]:
    need = needed(len(runs))
    by_id: dict[str, list[dict]] = {}
    for run in runs:
        for item in run.get("items", []):
            by_id.setdefault(item["id"], []).append(item)
    out = []
    for ident, votes in by_id.items():
        verdicts = [v.get("verdict", "fail") for v in votes]
        verdicts += ["fail"] * (len(runs) - len(verdicts))  # a missing vote counts as fail
        if verdicts.count("pass") >= need:
            final = "pass"
        elif verdicts.count("fail") >= need:
            final = "fail"
        else:
            final = "disputed"
        row = {
            "id": ident,
            "verdict": final,
            "votes": verdicts,
            "evidence": votes[0].get("evidence", ""),
            "confidence": votes[0].get("confidence"),
        }
        if final != "pass":
            row["claude_audit"] = None
        out.append(row)
    return out


def keep_audits(old_items: list[dict], new_items: list[dict], old_sha: str | None, new_sha: str) -> list[dict]:
    """Carry each non-pass item's claude_audit over only when the corpus is unchanged and its
    verdict and vote counts (order-insensitive) are unchanged; else null."""
    old = {i["id"]: i for i in old_items} if old_sha == new_sha else {}
    for item in new_items:
        if "claude_audit" not in item:
            continue
        prev = old.get(item["id"])
        same = (
            prev
            and prev.get("verdict") == item["verdict"]
            and Counter(prev.get("votes") or []) == Counter(item["votes"])
        )
        item["claude_audit"] = prev.get("claude_audit") if same else None
    return new_items


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", choices=["must", "gold"], default="must")
    ap.add_argument("--runs", type=int, default=RUNS)
    args = ap.parse_args()
    if "DEEPSEEK_API_KEY" not in os.environ:
        sys.exit("DEEPSEEK_API_KEY not set")

    corpus_text = corpus()
    prompt = build_prompt(corpus_text, args.target)
    runs = []
    for i in range(args.runs):
        answer = call(prompt)
        if not isinstance(answer.get("items"), list) or not answer["items"]:
            # An empty or renamed list would read as "nothing failed".
            sys.exit(f"run {i + 1}: the answer has no items list (keys: {sorted(answer)})")
        runs.append(answer)
        print(f"run {i + 1}/{args.runs} done", file=sys.stderr)
    items = aggregate(runs)
    out = OUT_MUST if args.target == "must" else OUT_GOLD
    if out.is_file():
        prev = yaml.safe_load(out.read_text(encoding="utf-8")) or {}
        items = keep_audits(prev.get("items", []), items, prev.get("corpus_sha"), corpus_sha(corpus_text))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        yaml.safe_dump(
            {
                "model": MODEL,
                "runs": args.runs,
                "target": args.target,
                "corpus_sha": corpus_sha(corpus_text),
                "items": items,
            },
            allow_unicode=True,
            sort_keys=False,
        ),
        encoding="utf-8",
    )
    bad = [i for i in items if i["verdict"] != "pass"]
    for i in items:
        print(f"{i['verdict'].upper():9} {i['id']:8} votes={','.join(i['votes'])} {i['evidence'][:90]}")
    print(f"\nwrote {out.relative_to(ROOT)}  ({len(items) - len(bad)} pass / {len(bad)} not pass)")
    sys.exit(0 if not bad else 1)


if __name__ == "__main__":
    main()
