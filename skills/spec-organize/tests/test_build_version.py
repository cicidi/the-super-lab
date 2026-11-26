"""ARD-CN: each HTML build adds 1 to the repo's build number and every page shows it."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))

import build_sdd_reader  # noqa: E402
import build_sdd_site  # noqa: E402
import build_version  # noqa: E402
from checks.build_version import check_build_version  # noqa: E402


def test_bump_adds_one(tmp_path, monkeypatch):
    monkeypatch.setattr(build_version, "FILE", tmp_path / "html/build-version.txt")
    assert build_version.current() == 0
    assert build_version.bump() == 1
    assert build_version.bump() == 2
    assert build_version.current() == 2
    assert build_version.label() == "build 2"


def test_pages_show_the_current_number(tmp_path, monkeypatch):
    monkeypatch.setattr(build_version, "FILE", tmp_path / "build-version.txt")
    build_version.FILE.write_text("41\n", encoding="utf-8")
    assert "build 41<" in build_sdd_site.index_page()
    assert "build 41<" in build_sdd_site.doc_page(build_sdd_site.DOCS[0])
    reader = build_sdd_reader.render()
    assert "build 41" in reader.split("\n", 1)[0]
    assert "build 41<" in reader


def test_rendering_does_not_bump(tmp_path, monkeypatch):
    monkeypatch.setattr(build_version, "FILE", tmp_path / "build-version.txt")
    build_version.FILE.write_text("7\n", encoding="utf-8")
    build_sdd_site.index_page()
    build_sdd_reader.render()
    assert build_version.current() == 7


def test_committed_site_passes_the_check():
    assert not check_build_version(ROOT)


def test_neg_page_with_old_number(tmp_path):
    out = tmp_path / "docs/book/html"
    out.mkdir(parents=True)
    (out / "build-version.txt").write_text("3\n", encoding="utf-8")
    (out / "index.html").write_text("<footer>build 2</footer>", encoding="utf-8")
    assert any(f.check == "build_version" for f in check_build_version(tmp_path))


def test_neg_missing_version_file(tmp_path):
    (tmp_path / "docs/book/html").mkdir(parents=True)
    assert any("missing" in f.message for f in check_build_version(tmp_path))
