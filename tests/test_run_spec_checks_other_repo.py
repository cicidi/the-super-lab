"""run_spec_checks.py on another repository checks that repository, not the one the script lives in."""
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "tools/run_spec_checks.py"
DOC = "---\nfeature: demo\ntype: prd\nstate: draft\n---\n\n# Demo\n"


def checks(repo: Path) -> str:
    return subprocess.run([sys.executable, str(SCRIPT), "docs/features/demo"], cwd=repo, capture_output=True, text=True).stdout


def make(tmp_path: Path) -> Path:
    doc = tmp_path / "docs/features/demo/prd/demo-prd.md"
    doc.parent.mkdir(parents=True)
    doc.write_text(DOC, encoding="utf-8")
    return tmp_path


def test_its_index_is_the_one_that_is_read(tmp_path):
    repo = make(tmp_path)
    (repo / "docs/INDEX.md").write_text("# INDEX\n", encoding="utf-8")
    assert "index_book\tfeatures/demo/prd/demo-prd.md\tcommitted entry not linked" in checks(repo)


def test_without_an_index_there_is_no_index_finding(tmp_path):
    assert "index_book" not in checks(make(tmp_path))
