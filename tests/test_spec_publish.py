#!/usr/bin/env python3
"""Unit tests for skills/spec-publish/spec_publish.py."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "spec-publish"))

from spec_publish import MARKER, discover, render, write_home  # noqa: E402


def make_site(repo: Path, git: str) -> None:
    site = repo / "docs/book/html"
    site.mkdir(parents=True)
    (site / "index.html").write_text("<html></html>")
    (repo / "docs/features/a").mkdir(parents=True)
    if git == "dir":
        (repo / ".git").mkdir()
    elif git == "file":
        (repo / ".git").write_text("gitdir: elsewhere")


class TestDiscover(unittest.TestCase):
    def test_main_checkouts_only(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            make_site(root / "lab-worktrees/lab", "dir")
            make_site(root / "lab-worktrees/lab-feature", "file")
            make_site(root / "stock", "dir")
            make_site(root / "notes", "none")
            got = {p["name"]: p["href"] for p in discover(root)}
        self.assertEqual(got, {
            "lab": "lab-worktrees/lab/docs/book/html/index.html",
            "notes": "notes/docs/book/html/index.html",
            "stock": "stock/docs/book/html/index.html",
        })

    def test_render_links_each_project(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            make_site(root / "stock", "dir")
            page = render(discover(root))
        self.assertIn(MARKER, page)
        self.assertIn('href="stock/docs/book/html/index.html"', page)
        self.assertIn("1 features", page)


class TestWriteHome(unittest.TestCase):
    def test_refuses_foreign_index(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "index.html").write_text("<html>mine</html>")
            with self.assertRaises(SystemExit):
                write_home(root, render([]))
            self.assertEqual((root / "index.html").read_text(), "<html>mine</html>")

    def test_rewrites_own_index(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            write_home(root, render([]))
            write_home(root, render([]))
            self.assertIn(MARKER, (root / "index.html").read_text())


if __name__ == "__main__":
    unittest.main()
