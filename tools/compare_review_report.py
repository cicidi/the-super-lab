#!/usr/bin/env python3
"""TST-G: compare a spec-review report with the output of the spec checker.

  python3 tools/run_spec_checks.py docs/features/<f>/ > lint.txt
  python3 tools/compare_review_report.py <report.md> lint.txt

spec-review cites a mechanical finding as check id plus path. A finding is the pair (check id, file
name): `missed` is in the checker output and not in the report, `invented` is the other way round.
Reminders (NICE) are left out on both sides. Exit 1 when the two differ.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHECKS = ROOT / "skills/spec-organize/tests/checks"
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
        checks = set(re.findall(r"`([a-z_]+)`", line)) & known
        names = set(re.findall(r"[\w.-]+\.(?:md|html|yaml|svg)\b", line))
        # A finding about a directory has no file to name, so its check id is enough.
        right = {(c, n) for c, n in must if c in checks and (n in names or "." not in n)}
        cited |= right
        explained = {n for c, n in right | nice if c in checks}
        invented |= {(c, n) for c in checks - {c for c, _ in right} for n in names - explained}
    return sorted(must - cited), sorted(invented)


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit("usage: compare_review_report.py <report.md> <run_spec_checks output>")
    report, lint = (Path(a).read_text(encoding="utf-8") for a in sys.argv[1:])
    known = {p.stem for p in CHECKS.glob("*.py")} | {line.split("\t")[0] for line in lint.splitlines() if "\t" in line}
    missed, invented = compare(report, lint, known - {"nice"})
    for label, pairs in (("missed", missed), ("invented", invented)):
        for check, name in pairs:
            print(f"{label}\t{check}\t{name}")
    print(f"{len(missed)} missed, {len(invented)} invented")
    sys.exit(1 if missed or invented else 0)


if __name__ == "__main__":
    import cli_help

    cli_help.show(__doc__)
    main()
