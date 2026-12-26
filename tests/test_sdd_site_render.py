#!/usr/bin/env python3
"""Unit tests for SDD site markdown → HTML rendering helpers."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from build_sdd_reader import inline_figures, md_to_html  # noqa: E402
import build_sdd_site  # noqa: E402
from build_sdd_site import _badge_levels, _callout_label  # noqa: E402


class TestClauseAnchors(unittest.TestCase):
    """An id links to its definition, in the case the Markdown link uses."""

    def setUp(self) -> None:
        self._lookup = build_sdd_site._lookup_id
        build_sdd_site._lookup_id = lambda page, token: page

    def tearDown(self) -> None:
        build_sdd_site._lookup_id = self._lookup

    def test_clause_head_with_title_gets_an_anchor(self) -> None:
        html = build_sdd_site._stamp_ids("<p><strong>DSGN-A 起点。</strong> 正文</p><p><strong>DSGN-A 再提</strong></p>", "x.html")
        self.assertEqual(html.count('id="DSGN-A"'), 1)
        self.assertEqual(html.count('id="dsgn-a"'), 1)

    def test_heading_gets_the_lowercase_alias_once(self) -> None:
        html = build_sdd_site._stamp_ids('<h3 id="ARD-A">ARD-A</h3><h3 id="ARD-B">ARD-B</h3><a id="ard-b"></a>', "x.html")
        self.assertEqual(html.count('id="ard-a"'), 1)
        self.assertEqual(html.count('id="ard-b"'), 1)


class TestMdFigures(unittest.TestCase):
    def test_image_line_becomes_figure_placeholder(self) -> None:
        html = md_to_html("![整体结构](a-fig-x.svg)\n")
        self.assertIn('<figure class="fig">', html)
        self.assertIn('data-svg="a-fig-x.svg"', html)
        self.assertIn("<figcaption>整体结构</figcaption>", html)

    def test_anchor_line_passthrough(self) -> None:
        html = md_to_html('<a id="4-ai-文档"></a><a id="dsgn-a"></a>\n')
        self.assertIn('id="dsgn-a"', html)
        self.assertIn('id="4-ai-文档"', html)
        self.assertNotIn("&lt;a", html)
        unsafe = md_to_html('<a id="x" onclick="y"></a>\n')
        self.assertIn("&lt;a", unsafe)
        self.assertNotIn("onclick=\"y\">", unsafe)

    def test_inline_figures_inlines_and_scopes_ids(self) -> None:
        svg = """<?xml version="1.0"?>
<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="t">
  <defs><marker id="arrow"/></defs>
  <title id="t">Loop</title>
  <line marker-end="url(#arrow)"/>
</svg>"""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a-fig-x.svg").write_text(svg, encoding="utf-8")
            page = (
                '<figure class="fig">'
                '<div class="fig-svg" data-svg="a-fig-x.svg"></div>'
                "<figcaption>x</figcaption></figure>"
            )
            out = inline_figures(page, root / "a.md")
            self.assertIn('id="a-fig-x-arrow"', out)
            self.assertIn("url(#a-fig-x-arrow)", out)
            self.assertIn('aria-labelledby="a-fig-x-t"', out)
            self.assertNotIn("<?xml", out)
            self.assertNotIn("data-svg", out)

    def test_missing_svg_exits(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            page = '<div class="fig-svg" data-svg="missing.svg"></div>'
            with self.assertRaises(SystemExit) as ctx:
                inline_figures(page, root / "a.md")
            self.assertIn("missing", str(ctx.exception))

    def test_svg_with_script_exits(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "bad.svg").write_text("<svg><script>alert(1)</script></svg>", encoding="utf-8")
            page = '<div class="fig-svg" data-svg="bad.svg"></div>'
            with self.assertRaises(SystemExit):
                inline_figures(page, root / "a.md")


class TestBuiltSite(unittest.TestCase):
    def test_built_site_figures(self) -> None:
        html_root = ROOT / "docs/book/html"
        features = ROOT / "docs/features"
        pages = [p for p in html_root.rglob("*.html") if not p.name.startswith("._")]
        for page in pages:
            text = page.read_text(encoding="utf-8")
            self.assertNotIn('data-svg="', text, page)
            self.assertNotIn("&lt;a id=", text, page)
        for svg in features.rglob("*-fig-*.svg"):
            if svg.name.startswith("._") or "raw" in svg.parts:
                continue
            doc = svg.parent / (svg.stem.split("-fig-")[0] + ".md")
            page = html_root / doc.relative_to(features).with_suffix(".html")
            if not page.is_file():
                page = html_root / "spec-driven-development/spec-driven-development-reader.html"
            count = page.read_text(encoding="utf-8").count(f'aria-labelledby="{svg.stem}-')
            self.assertEqual(count, 1, f"{svg.name} in {page}")


class TestMarkdown(unittest.TestCase):
    def test_a_pipe_that_is_escaped_stays_in_its_cell(self) -> None:
        html = md_to_html("| a | b |\n|---|---|\n| `x \\| y` | |\n")
        self.assertIn("<td><code>x | y</code></td>", html)
        self.assertEqual(html.count("<td>"), 2)

    def test_code_is_shown_as_it_is_written(self) -> None:
        html = md_to_html("Write `**bold**` and `[a](b.md)`, not **a `b` c** or [`d`](e.md).\n")
        self.assertIn("<code>**bold**</code> and <code>[a](b.md)</code>", html)
        self.assertIn("<strong>a <code>b</code> c</strong>", html)
        self.assertIn('<a href="e.md"><code>d</code></a>', html)

    def test_a_link_to_a_file_with_brackets_in_its_name(self) -> None:
        self.assertIn('(<a href="a-(96%).md">x</a>)', md_to_html("([x](a-(96%).md))\n"))

    def test_a_numbered_list_goes_on_after_a_break(self) -> None:
        html = md_to_html("1. one\n\n```\nx\n```\n\n2. two\n3. three\n")
        self.assertIn("<ol><li>one</li>", html.replace("\n", ""))
        self.assertIn('<ol start="2"><li>two</li><li>three</li></ol>', html.replace("\n", ""))


class TestDocTransforms(unittest.TestCase):
    def test_level_badges(self) -> None:
        body = "<p>这条是 MUST，<code>MUST</code> 不变；NICE；MUST NOT</p>"
        out = _badge_levels(body)
        self.assertEqual(out.count("lvl--must"), 2)
        self.assertEqual(out.count("lvl--nice"), 1)
        self.assertIn("<code>MUST</code>", out)

    def test_callout_labels(self) -> None:
        self.assertEqual(_callout_label("<p><strong>警告：</strong>x</p>"), "WARN")
        self.assertEqual(_callout_label("<p><strong>例子：</strong>x</p>"), "EXAMPLE")
        self.assertEqual(_callout_label("<p>UNKNOWN</p>"), "UNVERIFIED")
        self.assertEqual(_callout_label("<p>普通说明</p>"), "NOTE")
        self.assertEqual(_callout_label("<p><strong>保真：</strong>例如有风险</p>"), "NOTE")


class TestBuildAnotherProject(unittest.TestCase):
    """--root builds another project's specs; --out puts the pages outside it."""

    def test_root_and_out_build_a_project_without_writing_into_it(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "raw/project"  # "raw" above the project must not hide its specs
            doc = project / "docs/features/demo/prd/demo-prd.md"
            doc.parent.mkdir(parents=True)
            doc.write_text("# Demo PRD\n\n## Overview\n\nSee `notes.py` and [the secret](../../../../secret.md).\n", encoding="utf-8")
            (project / "notes.py").write_text("# a file beside the specs\n", encoding="utf-8")
            (project / "secret.md").write_text("not in git\n", encoding="utf-8")
            before = sorted(p.relative_to(project).as_posix() for p in project.rglob("*"))
            out = Path(tmp) / "site"
            done = subprocess.run(
                [sys.executable, str(ROOT / "tools/build_sdd_site.py"), "--root", str(project), "--out", str(out)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertTrue((out / "index.html").is_file())
            page = (out / "demo/prd/demo-prd.html").read_text(encoding="utf-8")
            self.assertIn("Demo PRD", page)
            # The pages are outside the project, so they must not link back into it.
            self.assertNotIn("notes.py\"", page)
            self.assertNotIn("secret.md", page)
            self.assertIn("the secret", page)
            self.assertEqual((out / "build-version.txt").read_text(encoding="utf-8").strip(), "1")
            after = sorted(p.relative_to(project).as_posix() for p in project.rglob("*"))
            self.assertEqual(before, after)

    def test_the_directory_starts_closed(self) -> None:
        """ARD-DM."""
        source = (ROOT / "tools" / "build_sdd_site.py").read_text(encoding="utf-8")
        assert "<details><summary>" in source and "<details open" not in source

    def test_an_empty_folder_is_an_error(self) -> None:
        """An unset shell variable must not fall back to building into a repo."""
        for option in ("--root", "--out"):
            done = subprocess.run(
                [sys.executable, str(ROOT / "tools/build_sdd_site.py"), option, ""], capture_output=True, text=True
            )
            self.assertEqual(done.returncode, 2, option)

    def test_a_feature_named_pipeline_gets_its_page_and_other_files_stay(self) -> None:
        """Only SDD's own pipeline has no page; nothing else in the output folder is removed."""
        with tempfile.TemporaryDirectory() as tmp:
            doc = Path(tmp) / "project/docs/features/pipeline/prd/pipeline-prd.md"
            doc.parent.mkdir(parents=True)
            doc.write_text("# Pipe PRD\n\n## Overview\n\nText.\n", encoding="utf-8")
            out = Path(tmp) / "site"
            other = out / "notes/pipeline/keep.html"
            other.parent.mkdir(parents=True)
            other.write_text("not ours", encoding="utf-8")
            done = subprocess.run(
                [sys.executable, str(ROOT / "tools/build_sdd_site.py"), "--root", str(Path(tmp) / "project"), "--out", str(out)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertTrue((out / "pipeline/prd/pipeline-prd.html").is_file())
            self.assertTrue(other.is_file())

    def _build(self, project: Path) -> Path:
        done = subprocess.run(
            [sys.executable, str(ROOT / "tools/build_sdd_site.py"), "--root", str(project)], capture_output=True, text=True
        )
        self.assertEqual(done.returncode, 0, done.stderr)
        return project / "docs/book/html"

    def test_a_document_git_ignores_is_not_published(self) -> None:
        """The pages are committed, so a private note would go out with them."""
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            subprocess.run(["git", "init", "-q", str(project)], check=True)
            (project / ".gitignore").write_text("docs/features/*/discussion/\n", encoding="utf-8")
            for name in ("prd/demo-prd.md", "discussion/talk.md"):
                doc = project / "docs/features/demo" / name
                doc.parent.mkdir(parents=True)
                doc.write_text(f"# Title of {name}\n", encoding="utf-8")
            out = self._build(project)
            self.assertTrue((out / "demo/prd/demo-prd.html").is_file())
            self.assertFalse((out / "demo/discussion").exists())
            self.assertNotIn("talk", (out / "index.html").read_text(encoding="utf-8"))

    def test_the_page_of_a_removed_document_goes_and_other_pages_stay(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            folder = project / "docs/features/demo/design"
            folder.mkdir(parents=True)
            for name in ("demo-design", "demo-design-old"):
                (folder / f"{name}.md").write_text(f"# {name}\n", encoding="utf-8")
            out = self._build(project)
            hand = out / "demo/design/by-hand.html"
            hand.write_text("<p>not made by the builder</p>", encoding="utf-8")
            (folder / "demo-design-old.md").unlink()
            self._build(project)
            left = sorted(p.name for p in (out / "demo/design").iterdir())
            self.assertEqual(left, ["by-hand.html", "demo-design.html"])

    def test_an_id_that_only_stands_in_a_table_cell_is_no_definition(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            doc = project / "docs/features/demo/prd/demo-prd.md"
            doc.parent.mkdir(parents=True)
            doc.write_text("# Demo\n\n| Moved | To |\n|---|---|\n| PRD-Q; IMPL-O | x |\n| PRD-R | y |\n\nPRD-Q and PRD-R.\n", encoding="utf-8")
            page = (self._build(project) / "demo/prd/demo-prd.html").read_text(encoding="utf-8")
            self.assertNotIn('href="#PRD-Q"', page)
            self.assertIn('href="#PRD-R"', page)


if __name__ == "__main__":
    unittest.main()