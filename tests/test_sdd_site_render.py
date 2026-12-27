#!/usr/bin/env python3
"""Unit tests for SDD site markdown → HTML rendering helpers."""

from __future__ import annotations

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "skills/spec-organize/tests"))

from build_sdd_reader import inline_figures, md_to_html  # noqa: E402
import build_sdd_site  # noqa: E402
from build_sdd_site import _badge_levels, _callout_label  # noqa: E402
from checks.refs import check_refs  # noqa: E402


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
            # An anchor shown as text means the builder lost it; one quoted in code is an example.
            prose = re.sub(r"<(code|pre)\b.*?</\1>", "", text, flags=re.S)
            self.assertNotIn("&lt;a id=", prose, page)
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


    def test_an_id_links_to_the_feature_named_before_it(self) -> None:
        """document-standard DSGN-N-K: a named feature wins over the page's own id of that name."""
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / "docs/features/demo"
            for folder, name in ((base, "demo"), (base / "features/sub-a", "sub-a"), (base / "features/sub-b", "sub-b")):
                (folder / "design").mkdir(parents=True)
                body = f"# {name}\n\n## Design\n\n### DSGN-A — x\n\n### DSGN-B — y\n"
                if name == "sub-a":
                    body += ("\nOwn DSGN-A. 见 design 的 DSGN-B。 parent design 的 DSGN-A。 sub-b 的 DSGN-A、DSGN-B。 "
                             "sub-b/DSGN-A. other-repo 的 DSGN-A。 QUES-E 的 DSGN-A。\n")
                (folder / f"design/{name}-design.md").write_text(body, encoding="utf-8")
            page = (self._build(Path(tmp)) / "demo/features/sub-a/design/sub-a-design.html").read_text(encoding="utf-8")
            line = next(x for x in page.splitlines() if "Own " in x)
            self.assertEqual(re.findall(r'href="([^"]+)"', line), [
                "#DSGN-A", "#DSGN-B", "../../../design/demo-design.html#DSGN-A",
                "../../sub-b/design/sub-b-design.html#DSGN-A", "../../sub-b/design/sub-b-design.html#DSGN-B",
                "../../sub-b/design/sub-b-design.html#DSGN-A", "#DSGN-A"])

    def test_the_evidence_page_lists_the_judgments_that_cite_each_row(self) -> None:
        """research-standard DSGN-F: made from the 依据 of every KJ-*, in every part of the log."""
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "docs/features/demo/judgment-log"
            log.mkdir(parents=True)
            (log / "evidence-filings.md").write_text(
                "# Evidence\n\n| ID | 来源级别 | 摘要 |\n|---|---|---|\n"
                "| EV-A | 原文 | ~~Sales rose.~~ 已被 EV-B 取代 |\n"
                + "".join(f"| EV-{x} | 原文 | Fact {x}. |\n" for x in ("B", "Y", "Z", "AA", "AB", "NV-A"))
                + "\n| Topic | Note |\n|---|---|\n| Sales | EV-B |\n",
                encoding="utf-8",
            )
            (log / "demo-judgment-log.md").write_text(
                "# Log\n\n## Judgment Log\n\n| ID | Date | Judgment |\n|---|---|---|\n"
                "| KJ-C | 2026-11-28 | Now |\n| KJ-A | 2026-11-26 | ~~Then~~ 已被 KJ-C 取代 |\n\n## Evidence Appendix\n\n"
                "### KJ-C — Now\n\n- 依据：EV-B（the filing）和 [EV-NV-A](evidence-filings.md)\n  - 另见 EV-Y\n- 反面证据：EV-Z\n\n"
                "### KJ-A — Then\n\n**依据：** 见下\n\n- 确认：是\n- 依据：\n\n  EV-A\n",
                encoding="utf-8",
            )
            (log / "demo-judgment-log-01-2025.md").write_text(
                "# Part\n\n### KJ-B — Before\n\n- 依据：EV-Z 到 EV-AA\n", encoding="utf-8"
            )
            page = (self._build(Path(tmp)) / "demo/judgment-log/evidence-filings.html").read_text(encoding="utf-8")
            cells = {}
            for row in re.findall(r"<tr>(.*?)</tr>", page, re.S):
                tds = re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)
                if tds:
                    cells[re.sub(r"<[^>]+>", "", tds[0])] = tds[-1]
            self.assertIn("<th>引用它的判断</th>", page)
            self.assertEqual(page.count("引用它的判断"), 1)
            link = '<a class="id-ref" href="demo-judgment-log.html#KJ-%s">KJ-%s</a>'
            self.assertEqual(cells["EV-A"], link % ("A", "A") + "（已被取代）")  # a struck row still says who cites it
            self.assertEqual(cells["EV-B"], link % ("C", "C"))
            self.assertEqual(cells["EV-NV-A"], link % ("C", "C"))
            self.assertEqual(cells["EV-Y"], link % ("C", "C"))
            part = link.replace("demo-judgment-log", "demo-judgment-log-01-2025") % ("B", "B")
            self.assertEqual([cells["EV-Z"], cells["EV-AA"]], [part, part])  # a range; counter-evidence is no basis
            self.assertEqual(cells["EV-AB"], "—")
            self.assertEqual(cells["Sales"], '<a class="id-ref" href="#EV-B">EV-B</a>')  # another table stays as it is
            target = (Path(tmp) / "docs/book/html/demo/judgment-log/demo-judgment-log.html").read_text(encoding="utf-8")
            self.assertIn('id="KJ-A"', target)
            self.assertNotIn("引用它的判断", target)


class TestRefIds(unittest.TestCase):
    """A REF id needs no place in the builders' lists of id prefixes (ARD-EF): its home is an anchor line and
    its citation a link, and both are kept as written. In those lists a bare REF id would become a second home."""

    def test_home_and_citation_are_kept_as_written(self) -> None:
        body = md_to_html('<a id="ref-kqt"></a>\n\nA limit.\n\nSee [REF-KQT](#ref-kqt) and [REF-KQT](x.md#ref-kqt).\n')
        self.assertIn('<a id="ref-kqt"></a>\n<p>A limit.</p>', body)
        self.assertIn('<a href="#ref-kqt">REF-KQT</a> and <a href="x.md#ref-kqt">REF-KQT</a>', body)
        page = "demo/design/demo-design.html"
        stamped = build_sdd_site._stamp_ids(body, page)
        self.assertEqual(build_sdd_site._linkify(stamped, build_sdd_site.FEATURES / "demo/design/demo-design.md", page), body)

    # markdown, the page holds the anchor, the check `refs` passes it
    PLACEMENTS = [
        ('<a id="ref-kqt"></a>\n\nA limit.\n', True, True),
        ('Before.\n\n<a id="ref-kqt"></a>\n\nA limit.\n', True, True),
        ('<a id="glossary"></a><a id="ref-kqt"></a>\n\nA limit.\n', True, True),
        ('Before.\n\n<a id="ref-kqt"></a>', True, True),
        ('Before.\n\n<a id="ref-kqt"></a>\nA limit.\n', True, False),  # the check asks for more than the builder needs
        ('## Limits\n<a id="ref-kqt"></a>\n\nA limit.\n', True, False),
        ('- an item\n<a id="ref-kqt"></a>\n\nA limit.\n', True, False),
        ('Text right above.\n<a id="ref-kqt"></a>\n\nA limit.\n', False, False),
        ('<!-- a note -->\n<a id="ref-kqt"></a>\n\nA limit.\n', False, False),
        ('<a id="ref-kqt"></a> A limit.\n', False, False),
        ('A limit. <a id="ref-kqt"></a>\n\nNext.\n', False, False),
        ('<a id="ref-kqt"></a> <!-- a note -->\n\nA limit.\n', False, False),
        ("<a id='ref-kqt'></a>\n\nA limit.\n", False, False),
        ('<a name="ref-kqt"></a>\n\nA limit.\n', False, False),
    ]

    def test_refs_passes_no_anchor_that_the_page_shows_as_text(self) -> None:
        """The check and the builder read the same placements of an anchor line. The check may ask for more than
        the builder needs; an anchor that the builder prints as text is always a finding."""
        for md, on_page, passes in self.PLACEMENTS:
            with self.subTest(md=md), tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / "docs/features/demo/design/demo-design.md"
                path.parent.mkdir(parents=True)
                path.write_text(md, encoding="utf-8")
                found = [f.message for f in check_refs(Path(tmp) / "docs/features")]
                kept = '<a id="ref-kqt"></a>' in md_to_html(md)
                self.assertEqual((kept, not found), (on_page, passes), found)
                self.assertTrue(kept or found, "the check passes an anchor that the page shows as text")

    def test_a_bare_ref_id_gets_no_anchor_of_its_own(self) -> None:
        body = md_to_html("## REF-KQT a limit\n\n**REF-KQT** again.\n\n| REF-KQT | x |\n|---|---|\n| REF-KQT | y |\n")
        self.assertNotIn('id="REF-KQT"', body)
        lookup, build_sdd_site._lookup_id = build_sdd_site._lookup_id, lambda page, token: page
        try:
            self.assertEqual(build_sdd_site._stamp_ids(body, "demo/design/demo-design.html"), body)
        finally:
            build_sdd_site._lookup_id = lookup


if __name__ == "__main__":
    unittest.main()