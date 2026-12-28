"""TST-D: the gold exemplar passes every TST-B checker, scores 1 in full, and the annotations are complete."""

import sys
from pathlib import Path

import yaml

TESTS = Path(__file__).resolve().parent
ROOT = TESTS.parents[2]
sys.path.insert(0, str(TESTS))
sys.path.insert(0, str(ROOT / "tools"))

from checks.runners import RUNNERS  # noqa: E402
from score_run import score_run  # noqa: E402

GOLD = TESTS / "gold" / "v1"
EXEMPLAR = GOLD / "exemplar" / "iphone-purchase"
TYPES = ["prd", "design", "decision-history", "impl-plan", "test-plan"]


def test_exemplar_has_the_five_documents():
    for kind in TYPES:
        assert (EXEMPLAR / kind / f"iphone-purchase-{kind}.md").is_file(), kind


def test_exemplar_passes_every_checker():
    findings = [f"{f.check}: {f.message}" for doc in sorted(EXEMPLAR.rglob("*.md")) for run in RUNNERS for f in run(doc)]
    assert not findings, findings


def test_exemplar_scores_1_in_full():
    passed, total, _, findings, _ = score_run(EXEMPLAR)
    assert passed == total, findings


def test_a_run_without_all_five_documents_does_not_pass(tmp_path):
    (tmp_path / "prd").mkdir()
    (tmp_path / "prd/x-prd.md").write_text((EXEMPLAR / "prd/iphone-purchase-prd.md").read_text(encoding="utf-8"), encoding="utf-8")
    passed, total, _, findings, _ = score_run(tmp_path)
    assert passed == total - 1 and findings["documents"] == 4


def test_annotations_are_complete():
    for note in yaml.safe_load((GOLD / "annotations.yaml").read_text(encoding="utf-8"))["annotations"]:
        assert note.get("where") and note.get("text"), note["id"]
        if note["kind"] == "bad":
            assert note.get("expected_fix"), note["id"]
