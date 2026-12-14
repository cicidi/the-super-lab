"""TST-A: every rule line the scanner finds in the designs is in must_registry.yaml, and nothing else is."""

import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))

import tst_a_scan_must_registry as scan  # noqa: E402

DESIGNS = ROOT / "docs/features/spec-driven-development/features"


def test_registry_holds_every_scanned_rule():
    found = {
        line.strip()[:500]
        for path in scan.SOURCES
        for _, line in scan.rule_lines(path.read_text(encoding="utf-8"))
    }
    items = yaml.safe_load(scan.REGISTRY.read_text(encoding="utf-8"))["items"]
    listed = {item["text"] for item in items}
    assert not found - listed, "run tools/tst_a_scan_must_registry.py --write"
    assert not listed - found, "the registry keeps a rule that no design states"
    assert {item["method"] for item in items} <= {"python", "llm"}


def test_every_part_of_the_two_designs_is_scanned():
    parts = {p for name in ("document-standard", "pipeline") for p in (DESIGNS / name / "design").glob("*.md")}
    assert parts <= set(scan.SOURCES)
