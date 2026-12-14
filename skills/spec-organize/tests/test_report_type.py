"""TST-AJ: the `report` document type (document-standard DSGN-O, ARD-CU)."""

import subprocess
import sys
from pathlib import Path

import pytest

from checks.index_book import check_index_book
from checks.parent_complete import check_parent_complete
from checks.research import check_research_feature
from checks.runners import run_file
from checks.sections import REQUIRED

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))

import build_sdd_site as site  # noqa: E402

NAME = "demo-report-2026-12-14-queue-stuck.md"
TEXT = "---\nfeature: demo\ntype: report\nstate: draft\n---\n\n# Queue stuck\n\n" + "\n".join(
    f"## {h}\n\nx\n" for h in REQUIRED["report"])


@pytest.fixture
def repo(tmp_path):
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    (tmp_path / ".gitignore").write_text((ROOT / ".gitignore").read_text(encoding="utf-8"), encoding="utf-8")
    path = tmp_path / "docs/features/demo/report" / NAME
    path.parent.mkdir(parents=True)
    path.write_text(TEXT, encoding="utf-8")
    (tmp_path / "docs/INDEX.md").write_text("# INDEX\n", encoding="utf-8")
    return tmp_path


def _report(repo):
    return repo / "docs/features/demo/report" / NAME


def _messages(path, text):
    return [f.message for f in run_file(path, text)]


def test_a_complete_report_passes_without_a_change_log(repo):
    assert _messages(_report(repo), TEXT) == []
    assert _messages(_report(repo), TEXT + "\n## Change Log\n") == []


def test_a_missing_section_a_misplaced_change_log_and_a_long_file_are_reported(repo):
    path = _report(repo)
    assert _messages(path, TEXT.replace("## Unknowns\n", "")) == ["missing required section: ## Unknowns"]
    assert any("Change Log" in m for m in _messages(path, TEXT.replace("## Fix", "## Change Log\n\n## Fix")))
    assert any("exceeds hard cap 800" in m for m in _messages(path, TEXT + "x\n" * 800))


@pytest.mark.parametrize("name", ["demo-report.md", "demo-report-queue-stuck.md", "demo-report-2026-12-14.md"])
def test_the_file_name_carries_date_and_name(repo, name):
    path = _report(repo).with_name(name)
    path.write_text(TEXT, encoding="utf-8")
    assert any("YYYY-MM-DD" in m for m in _messages(path, TEXT))


def test_a_numeric_hypothesis_id_is_reported(repo):
    assert any("HYP-1" in m for m in _messages(_report(repo), TEXT + "\n| HYP-1 | x |\n"))


def test_a_local_report_stays_out_of_git_index_and_site(repo, monkeypatch):
    status = subprocess.run(["git", "-C", str(repo), "status", "--porcelain", "-uall"], capture_output=True, text=True).stdout
    assert "report" not in status
    assert check_index_book(repo) == []
    monkeypatch.setattr(site, "ROOT", repo)
    monkeypatch.setattr(site, "FEATURES", repo / "docs/features")
    monkeypatch.setattr(site, "_TRACKED_LOADED", False)
    assert site._discover() == []

    subprocess.run(["git", "-C", str(repo), "add", "-f", str(_report(repo))], check=True)
    assert [f.message for f in check_index_book(repo)] == ["committed entry not linked from INDEX.md"]
    monkeypatch.setattr(site, "_TRACKED_LOADED", False)
    assert [d["kind"] for d in site._discover()] == ["report"]


def test_a_feature_that_only_holds_reports_needs_no_other_type(repo):
    demo = repo / "docs/features/demo"
    assert check_parent_complete(demo) == []
    (demo / "prd").mkdir()
    assert check_parent_complete(demo)
    sub = repo / "docs/features/on-call/features/demo/report"
    sub.mkdir(parents=True)
    (sub / NAME).write_text(TEXT, encoding="utf-8")
    assert check_parent_complete(repo / "docs/features/on-call") == []


def test_a_research_feature_may_hold_a_report(repo):
    demo = repo / "docs/features/demo"
    for t in ("proposal", "synthesis", "judgment-log"):
        (demo / t).mkdir()
    assert not [f for f in check_research_feature(demo) if "mixes" in f.message]


def test_the_local_page_draws_the_diagram_and_escapes_log_text(repo, monkeypatch):
    path = _report(repo)
    path.write_text(TEXT + "\n```mermaid\nsequenceDiagram\n  A->>B: 1. <script>x\n```\n", encoding="utf-8")
    page = site.report_page(path)
    assert '<pre class="mermaid">sequenceDiagram' in page and "<script>x" not in page
    assert "startOnLoad:false" in page and 'securityLevel: "strict"' in page and "mermaid.min.js" in page


def test_the_standard_and_the_skill_name_the_type():
    standard = (ROOT / "skills/spec-organize/SPEC-STANDARD.md").read_text(encoding="utf-8")
    assert "| `report` | " + ", ".join(REQUIRED["report"]) in standard
    assert "report" in (ROOT / "skills/spec-html-standard/SPEC-PRESENTATION.md").read_text(encoding="utf-8")
    assert "docs/features/<f>/report/<f>-report-" in (ROOT / "skills/research/DEBUG.md").read_text(encoding="utf-8")
