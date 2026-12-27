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


def test_a_ref_id_is_unique_in_the_whole_tree_also_when_one_feature_is_checked(tmp_path):
    repo = make(tmp_path)
    home = '\n<a id="ref-kqt"></a>\n\nA limit.\n'
    (repo / "docs/features/demo/prd/demo-prd.md").write_text(DOC + home, encoding="utf-8")
    other = repo / "docs/features/other/prd/other-prd.md"
    other.parent.mkdir(parents=True)
    other.write_text(DOC.replace("demo", "other") + home, encoding="utf-8")
    assert "other-prd.md:9\tREF-KQT has a second home; the first is demo/prd/demo-prd.md:9" in checks(repo)
