#!/usr/bin/env python3
"""Assign method:python and check names to must_registry items where obvious.

usage: tag_must_registry_checks.py [--check]     (--check: write nothing, exit 1 when a run would change the file)

A rule that no pattern in RULES knows becomes `llm`. So a check named by hand in the registry needs a pattern here.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REG = ROOT / "skills/spec-organize/tests/must_registry.yaml"

# Ordered: first match on the item's `text:` wins; no match -> llm.
# Match on the rule's own wording, never on its MUST-* id (ids move on rescan).
RULES: list[tuple[re.Pattern[str], str, str]] = [
    # The standard (English): the bold label at the start of the line.
    (re.compile(r"^- \*\*File names \(MUST"), "python", "paths"),
    (re.compile(r"^- \*\*(?:Ignored paths|Never committed) \(MUST"), "python", "no_commit"),
    (re.compile(r"^\*\*Fields \(MUST"), "python", "frontmatter"),
    (re.compile(r"^\*\*Headings \(MUST"), "python", "sections"),
    (re.compile(r"^\*\*(?:Status of a task|Result of a case) \(MUST"), "python", "marks"),
    (re.compile(r"^\*\*What has an id \(MUST"), "python", "ids"),
    (re.compile(r"^- \*\*The word spec \(MUST"), "python", "wording"),
    (re.compile(r"^\*\*One tracker \(MUST"), "python", "open_questions,resolved_refs"),
    (re.compile(r"^\*\*The Log \(MUST"), "python", "decision_log"),
    (re.compile(r"^\*\*Caps \(MUST"), "python", "size"),
    # A `check` may list several modules; score_eval merges their findings.
    (re.compile(r"^- \*\*INDEX is complete \(MUST"), "python", "index_book"),
    (re.compile(r"^- \*\*Links open \(MUST"), "python", "index_book,anchors"),
    (re.compile(r"^- \*\*INDEX, pages and navigation agree \(MUST"), "python", "index_book,book,publish_nav"),
    (re.compile(r"^\*\*Compare names first \(MUST"), "python", "collision"),
    (re.compile(r"^\*\*(?:Change Log|Version of a document) \(MUST"), "python", "change_log"),
    (re.compile(r"^\*\*Lines of code \(MUST"), "python", "code_citation_base"),
    # Research topics.
    (re.compile(r"^\*\*Files of a study \(MUST"), "python", "paths,size"),
    (re.compile(r"^\*\*Which documents a study needs \(MUST"), "python", "parent_complete"),
    (re.compile(r"^\*\*Headings of a study \(MUST"), "python", "sections"),
    (re.compile(r"^\*\*(?:One set of names|Answers to the research questions|Basis of a judgment|What an evidence row may hold|Confirmed by a human or not) \(MUST"), "python", "research"),
    (re.compile(r"^\*\*(?:Kind of source|Correcting evidence|Two more lines for a prediction) \(MUST"), "python", "research"),
    (re.compile(r"^2\. \*\*Plan the check \(MUST"), "python", "research"),
    (re.compile(r"^\*\*Results of a review \(MUST"), "python", "no_commit"),  # only that the reports stay local
    # The other designs (Chinese).
    (re.compile(r"^- \*\*parent\*\*（`docs/features/spec-driven-development/`"), "python", "parent_complete"),
    (re.compile(r"本仓库的 build 号加 1"), "python", "build_version"),
]


def _text(blob: str) -> str:
    for ln in blob.splitlines():
        if ln.strip().startswith("text:"):
            return ln.split(":", 1)[1].strip().strip("'\"")
    return ""


def _tag(item_id: str, text_blob: str) -> tuple[str, str]:
    text = _text(text_blob)
    for pat, method, check in RULES:
        if pat.search(text):
            return method, check
    return "llm", ""


def main() -> None:
    before = REG.read_text(encoding="utf-8")
    lines = before.splitlines()
    out: list[str] = []
    item_lines: list[str] = []

    def flush_item() -> None:
        nonlocal item_lines
        if not item_lines:
            return
        blob = "\n".join(item_lines)
        item_id = ""
        for ln in item_lines:
            if ln.strip().startswith("- id:") or ln.strip().startswith("id:"):
                item_id = ln.split(":", 1)[1].strip()
                break
        if not item_id and item_lines[0].startswith("  - id:"):
            item_id = item_lines[0].split(":", 1)[1].strip()
        method, check = _tag(item_id, blob)
        for ln in item_lines:
            if ln.strip().startswith("method:"):
                out.append(f"    method: {method}")
            elif ln.strip().startswith("check:"):
                out.append(f"    check: {check!r}")
            else:
                out.append(ln)
        item_lines = []

    for line in lines:
        if line.startswith("  - id:"):
            flush_item()
            item_lines = [line]
        elif item_lines:
            item_lines.append(line)
        else:
            out.append(line)
    flush_item()
    after = "\n".join(out) + "\n"
    if "--check" in sys.argv[1:]:
        print("ok: a run changes nothing" if after == before else f"a run would change {REG}")
        sys.exit(after != before)
    REG.write_text(after, encoding="utf-8")
    tagged = sum(1 for ln in out if ln.strip().startswith("method: python"))
    print(f"updated {REG}; python-tagged items: {tagged}")


if __name__ == "__main__":
    import cli_help

    cli_help.show(__doc__)
    main()
