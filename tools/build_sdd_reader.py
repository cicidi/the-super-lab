#!/usr/bin/env python3
"""Build spec-driven-development-reader.html from committed .md (SPEC-HTML-STANDARD).

usage: build_sdd_reader.py [--check-sources | --no-bump]

  (no option)      a new build: builds the whole site, which adds 1 to the build number, and the reader with it
  --check-sources  only say whether every source file exists; writes nothing
  --no-bump        build only the reader, the build number stays
"""

from __future__ import annotations

import html
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import build_version  # noqa: E402

ROOT = build_version.ROOT
SDD = ROOT / "docs/features/spec-driven-development"
OUT = build_version.OUT / "spec-driven-development/spec-driven-development-reader.html"

PANELS: list[tuple[str, str, list[tuple[str, Path]]]] = [
    (
        "p-prd",
        "PRD",
        [("prd/spec-driven-development-prd.md", SDD / "prd/spec-driven-development-prd.md")],
    ),
    (
        "p-design",
        "Design (HLD)",
        [
            ("design/spec-driven-development-design.md", SDD / "design/spec-driven-development-design.md"),
            (
                "design/spec-driven-development-design-skill-contracts.md",
                SDD / "design/spec-driven-development-design-skill-contracts.md",
            ),
        ],
    ),
    (
        "p-impl",
        "Impl plan",
        [("impl-plan/spec-driven-development-impl-plan.md", SDD / "impl-plan/spec-driven-development-impl-plan.md")],
    ),
    (
        "p-test",
        "Test plan",
        [("test-plan/spec-driven-development-test-plan.md", SDD / "test-plan/spec-driven-development-test-plan.md")],
    ),
    (
        "p-dh",
        "Decision history",
        [
            (
                "decision-history/spec-driven-development-decision-history.md",
                SDD / "decision-history/spec-driven-development-decision-history.md",
            )
        ],
    ),
    (
        "c-pipeline",
        "Pipeline",
        [
            (
                "features/pipeline/design/pipeline-design.md",
                SDD / "features/pipeline/design/pipeline-design.md",
            )
        ],
    ),
    (
        "c-standard",
        "Document standard",
        [
            (
                "features/document-standard/prd/document-standard-prd.md",
                SDD / "features/document-standard/prd/document-standard-prd.md",
            ),
            (
                "features/document-standard/design/document-standard-design.md",
                SDD / "features/document-standard/design/document-standard-design.md",
            ),
            (
                "features/document-standard/design/SPEC-STANDARD.md",
                SDD / "features/document-standard/design/SPEC-STANDARD.md",
            ),
            (
                "features/document-standard/design/document-standard-design-spec-reader-html.md",
                SDD / "features/document-standard/design/document-standard-design-spec-reader-html.md",
            ),
            (
                "features/document-standard/prd/document-standard-prd-spec-reader-html.md",
                SDD / "features/document-standard/prd/document-standard-prd-spec-reader-html.md",
            ),
        ],
    ),
]


def strip_frontmatter(text: str) -> str:
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            return text[end + 4 :].lstrip("\n")
    return text


def inline_md(s: str) -> str:
    codes: list[str] = []

    def keep(match: re.Match) -> str:
        codes.append(match.group(1))
        return f"\0{len(codes) - 1}\0"

    s = re.sub(r"`([^`]+)`", keep, html.escape(s.replace("\0", "")))  # nothing inside code is markup
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\[([^\]]+)\]\(((?:[^()]|\([^()]*\))+)\)", r'<a href="\2">\1</a>', s)
    s = re.sub(r"~~([^~]+)~~", r"<del>\1</del>", s)
    return re.sub("\0(\\d+)\0", lambda m: f"<code>{codes[int(m.group(1))]}</code>", s)


def _cells(row: str) -> list[str]:
    """The cells of a table row; `\\|` is a pipe inside a cell."""
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", row.strip().strip("|"))]


def _prefix_svg_ids(svg: str, prefix: str) -> str:
    ids = set(re.findall(r'\bid="([^"]+)"', svg))
    for oid in sorted(ids, key=len, reverse=True):
        if oid.startswith(f"{prefix}-"):
            continue
        nid = f"{prefix}-{oid}"
        svg = svg.replace(f'id="{oid}"', f'id="{nid}"')
        svg = re.sub(rf"url\(#({re.escape(oid)})\)", f"url(#{nid})", svg)
        svg = re.sub(rf'href="#({re.escape(oid)})"', f'href="#{nid}"', svg)

    def aria_repl(match: re.Match) -> str:
        parts = match.group(1).split()
        return 'aria-labelledby="' + " ".join(
            f"{prefix}-{p}" if p in ids else p for p in parts
        ) + '"'

    return re.sub(r'aria-labelledby="([^"]+)"', aria_repl, svg)


def inline_figures(page_html: str, md_path: Path) -> str:
    parent = md_path.parent

    def repl(match: re.Match) -> str:
        src = match.group(1)
        svg_path = (parent / src).resolve()
        if not svg_path.is_file():
            raise SystemExit(f"missing figure SVG: {svg_path}")
        svg = svg_path.read_text(encoding="utf-8")
        if re.search(r"<script\b", svg, re.I) or re.search(r"on\w+\s*=", svg, re.I):
            raise SystemExit(f"unsafe figure SVG: {svg_path}")
        svg = re.sub(r"<\?xml[^?]*\?>\s*", "", svg, flags=re.I)
        svg = re.sub(r"<!DOCTYPE[^>]*>\s*", "", svg, flags=re.I)
        svg = _prefix_svg_ids(svg, svg_path.stem)
        return f'<div class="fig-scroll">{svg}</div>'

    return re.sub(
        r'<div class="fig-svg" data-svg="([^"]+)"></div>',
        repl,
        page_html,
    )


def _heading_slug(title: str) -> str:
    """GitHub's heading anchor: link text kept, markup and punctuation dropped, spaces to hyphens."""
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", title)
    text = re.sub(r"[^\w\- ]", "", text.lower())
    return text.replace(" ", "-")


def md_to_html(md: str, id_prefix: str = "", seen_ids: set[str] | None = None) -> str:
    """`seen_ids` holds the heading ids already given out. One page built from
    several documents passes the same set for all of them, so two documents
    with an "Open Questions" heading do not end up with the same id."""
    md = strip_frontmatter(md)
    lines = md.splitlines()
    out: list[str] = []
    i = 0
    in_code = False
    code_lang: str = ""
    code_buf: list[str] = []
    list_type: str | None = None
    seen_ids = set() if seen_ids is None else seen_ids

    def close_list():
        nonlocal list_type
        if list_type:
            out.append(f"</{list_type}>")
            list_type = None

    while i < len(lines):
        line = lines[i]

        if in_code:
            if line.strip().startswith("```"):
                body = html.escape("\n".join(code_buf))
                if code_lang.lower() == "mermaid":
                    out.append(f'<pre class="mermaid">{body}</pre>')
                else:
                    out.append(f"<pre><code>{body}</code></pre>")
                code_buf = []
                code_lang = ""
                in_code = False
            else:
                code_buf.append(line)
            i += 1
            continue

        if line.strip().startswith("```"):
            close_list()
            if not in_code:
                in_code = True
                code_lang = line.strip()[3:].strip()
                code_buf = []
            i += 1
            continue

        if re.match(r"^#{1,6}\s", line):
            close_list()
            level = len(line) - len(line.lstrip("#"))
            title = line.lstrip("#").strip()
            tag = f"h{min(level + 1, 6)}" if level > 1 else "h2"
            if level == 1:
                tag = "h2"
            id_match = re.match(
                r"^((?:PRD|DSGN|ARD|IMPL|TST|PIPE|QUES)-[A-Z]+(?:-[A-Z]+)*)\b",
                title,
            )
            head_anchor = ""
            if id_match:
                attr = f' id="{id_prefix}{id_match.group(1)}"'
                slug = id_prefix + _heading_slug(title)  # the anchor GitHub gives the whole heading
                if title != id_match.group(1) and slug not in seen_ids:
                    seen_ids.add(slug)
                    head_anchor = f'<a id="{slug}"></a>'
            else:
                base = hid = id_prefix + _heading_slug(title)
                n = 0
                while hid in seen_ids:  # also steps over a real heading named "notes-1"
                    n += 1
                    hid = f"{base}-{n}"
                seen_ids.add(hid)
                attr = f' id="{hid}"'
            out.append(f"{head_anchor}<{tag}{attr}>{inline_md(title)}</{tag}>")
            i += 1
            continue

        if line.strip() == "---":
            close_list()
            out.append("<hr>")
            i += 1
            continue

        if line.startswith("|") and "|" in line[1:]:
            close_list()
            table_lines = []
            while i < len(lines) and lines[i].startswith("|"):
                table_lines.append(lines[i])
                i += 1
            if len(table_lines) < 2:
                out.append(f"<p>{inline_md(line)}</p>")
                continue
            header = _cells(table_lines[0])
            body_rows = table_lines[2:] if len(table_lines) > 1 and re.match(r"^\|[\s\-:|]+\|$", table_lines[1]) else table_lines[1:]
            out.append("<table><thead><tr>")
            for c in header:
                out.append(f"<th>{inline_md(c)}</th>")
            out.append("</tr></thead><tbody>")
            for row in body_rows:
                out.append("<tr>")
                for c in _cells(row):
                    out.append(f"<td>{inline_md(c)}</td>")
                out.append("</tr>")
            out.append("</tbody></table>")
            continue

        if re.match(r"^>\s?", line):
            close_list()
            bq = []
            while i < len(lines) and re.match(r"^>\s?", lines[i]):
                bq.append(re.sub(r"^>\s?", "", lines[i]))
                i += 1
            out.append(f"<blockquote><p>{inline_md(' '.join(bq))}</p></blockquote>")
            continue

        m_ul = re.match(r"^(\s*)[-*]\s+(.*)$", line)
        m_ol = re.match(r"^(\s*)(\d+)\.\s+(.*)$", line)
        if m_ul:
            if list_type != "ul":
                close_list()
                out.append("<ul>")
                list_type = "ul"
            out.append(f"<li>{inline_md(m_ul.group(2))}</li>")
            i += 1
            continue
        if m_ol:
            if list_type != "ol":
                close_list()
                start = int(m_ol.group(2))  # a list goes on after a code block or an indented line
                out.append("<ol>" if start == 1 else f'<ol start="{start}">')
                list_type = "ol"
            out.append(f"<li>{inline_md(m_ol.group(3))}</li>")
            i += 1
            continue

        if re.match(r'^\s*(?:<a id="[\w-]+"></a>)+\s*$', line):
            close_list()
            ids = re.findall(r'<a id="([\w-]+)"></a>', line)
            out.append("".join(f'<a id="{html.escape(a, quote=True)}"></a>' for a in ids))
            i += 1
            continue

        m_fig = re.match(r"^!\[([^\]]*)\]\(([^)\s]+\.svg)\)\s*$", line)
        if m_fig:
            close_list()
            alt, src = m_fig.group(1), html.escape(m_fig.group(2), quote=True)
            out.append(
                f'<figure class="fig"><div class="fig-svg" data-svg="{src}"></div>'
                f"<figcaption>{inline_md(alt)}</figcaption></figure>"
            )
            i += 1
            continue

        if not line.strip():
            close_list()
            i += 1
            continue

        close_list()
        para_lines = [line]
        i += 1
        while i < len(lines) and lines[i].strip() and not lines[i].startswith("#") and not lines[i].startswith("|") and not lines[i].startswith("```") and not re.match(r"^>\s?", lines[i]) and not re.match(r"^[-*]\s+", lines[i]) and not re.match(r"^\d+\.\s+", lines[i]) and not re.match(r"^!\[[^\]]*\]\([^)]+\.svg\)\s*$", lines[i]):
            para_lines.append(lines[i])
            i += 1
        out.append(f"<p>{inline_md(' '.join(para_lines))}</p>")

    close_list()
    if in_code and code_buf:
        body = html.escape("\n".join(code_buf))
        if code_lang.lower() == "mermaid":
            out.append(f'<pre class="mermaid">{body}</pre>')
        else:
            out.append(f"<pre><code>{body}</code></pre>")
    return "\n".join(out)


def panel_html(panel_id: str, title: str, sources: list[tuple[str, Path]],
               seen_ids: set[str] | None = None) -> str:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from build_sdd_site import _retarget_links  # lazy: build_sdd_site imports this module
    parts = [f'<article id="{panel_id}" class="panel{" active" if panel_id == "p-prd" else ""}">']
    parts.append(f'<p class="panel-label">{html.escape(title)}</p>')
    parts.append('<div class="md-body">')
    for idx, (rel, path) in enumerate(sources):
        text = path.read_text(encoding="utf-8")
        if idx > 0:
            parts.append(f'<hr><p class="src-inline">Source: <code>{html.escape(rel)}</code></p>')
        # Sub-features reuse ids like DSGN-B; prefix them so one page has unique anchors.
        feat = path.relative_to(SDD).parts
        prefix = f"{feat[1]}-" if feat[0] == "features" else ""
        parts.append(inline_figures(_retarget_links(md_to_html(text, prefix, seen_ids), path, OUT), path))
    parts.append("</div>")
    # DSGN-N-C: Canonical names each source by its path from the repository root.
    canon = " · ".join(f"<code>{html.escape(p.relative_to(ROOT).as_posix())}</code>" for _, p in sources)
    parts.append(f'<p class="src">Canonical: {canon}</p>')
    parts.append("</article>")
    return "\n".join(parts)


READER_FONT_LINK = (
    '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
    "family=Instrument+Serif:ital@0;1"
    "&family=Geist:wght@400;500;600"
    "&family=Geist+Mono:wght@400;500"
    "&family=Noto+Sans+SC:wght@400;500;700"
    "&family=Noto+Serif+SC:wght@400;600"
    '&display=swap">'
)

CSS_EXTRA = """
.panel-label{font-family:var(--mono);font-size:10px;text-transform:uppercase;letter-spacing:.1em;color:var(--orange);margin:0 0 8px}
figure.fig{margin:24px 0;border:1px solid var(--line);border-radius:6px;padding:12px;background:var(--bg)}
figure.fig .fig-scroll{overflow-x:auto;max-width:100%}
figure.fig figcaption{font-family:var(--serif);font-style:italic;font-size:14px;color:var(--muted);margin-top:8px}
.md-body h2{font-family:var(--serif);font-size:30px;font-weight:500;line-height:1.2;margin:36px 0 12px;padding-top:18px;border-top:1px solid var(--line)}
.md-body h3{font-family:var(--sans);font-size:20px;font-weight:600;line-height:1.3;margin:26px 0 10px}
.lvl{display:inline-block;font-family:var(--mono);font-size:10px;font-weight:600;letter-spacing:.06em;padding:1px 6px;border-radius:3px;vertical-align:1px}
.lvl--must{background:var(--orange);color:#fff}
.lvl--nice{border:1px solid var(--line);color:var(--muted);background:var(--surface)}
.md-body h4{font-family:var(--sans);font-size:17px;font-weight:600;line-height:1.4;margin:20px 0 8px;padding-left:10px;border-left:3px solid var(--orange)}
.md-body h5{font-family:var(--sans);font-size:15px;font-style:italic;font-weight:500;line-height:1.45;margin:16px 0 6px;color:var(--muted)}
.md-body p{font-size:16.5px;line-height:1.75}
.md-body pre{background:var(--code);border:1px solid var(--line);border-radius:8px;padding:12px 14px;overflow-x:auto;font-size:12px;line-height:1.45;max-width:100%}
.md-body pre.mermaid{background:var(--surface);border:1px solid var(--line);text-align:center}
.md-body blockquote{margin:12px 0;padding:8px 14px;border-left:3px solid var(--line);color:var(--muted);background:var(--surface-2);border-radius:0 8px 8px 0}
.src-inline{font-family:var(--mono);font-size:10.5px;color:var(--subtle);margin:20px 0 8px}
"""

SHELL_HEAD = """<!DOCTYPE html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>Spec-Driven Development — Human Reader</title>
""" + READER_FONT_LINK + """
<style>
:root{
  --bg:#f5f5f5;--surface:#fff;--surface-2:#EEF1F0;--ink:#2d3142;--muted:#4f5d75;--subtle:#7C8A96;
  --line:#DCE2E6;--code:#F1F3F1;--navy:#102D46;--navy-2:#173B5C;
  --yellow:#F2C94C;--green:#5F8D4E;--orange:#bf4520;--red:#B95547;
  --soft-yellow:#FCF5DA;--soft-green:#EDF4E9;--soft-orange:#FBF0E4;--soft-red:#F8EBE9;--soft-blue:#E8F0F6;
  --serif:"Instrument Serif","Noto Serif SC",serif;
  --sans:Geist,"Noto Sans SC","PingFang SC",sans-serif;
  --mono:"Geist Mono",ui-monospace,monospace;
}
[data-theme="dark"]{
  --bg:#0B1824;--surface:#102434;--surface-2:#163044;--ink:#EAF0F4;--muted:#A9B8C4;--subtle:#7F93A3;
  --line:#22394C;--code:#0E2130;--navy:#08131C;--navy-2:#0E2130;
  --soft-yellow:#3A3418;--soft-green:#1B3222;--soft-orange:#3A2A1A;--soft-red:#3A2020;--soft-blue:#122A3D;
  --orange:#f08a59;
}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font-family:var(--sans);font-size:15.5px;line-height:1.65}
a{color:var(--orange);text-decoration:none}a:hover{text-decoration:underline}
code{font-family:var(--mono);font-size:.88em;background:var(--code);border:1px solid var(--line);padding:1.5px 6px;border-radius:4px}
.top{position:sticky;top:0;z-index:50;background:var(--navy);color:#DCE7EF;display:flex;align-items:center;justify-content:space-between;padding:12px 28px;gap:16px}
.crumbs{font-family:var(--mono);font-size:11px;color:#9CB0C0;display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.crumbs a{color:#DCE7EF}.crumbs a:hover{color:var(--yellow)}
.theme-btn{display:inline-flex;align-items:center;gap:6px;padding:5px 10px;border:1px solid rgba(255,255,255,.18);background:transparent;color:#C4D3DE;border-radius:999px;font-family:var(--mono);font-size:10.5px;cursor:pointer}
.top-actions{display:flex;gap:8px;align-items:center}
html[data-strike="off"] del{display:none}
.wrap{max-width:1040px;margin:0 auto;padding:32px 56px 80px}
.hero{padding-bottom:20px;margin-bottom:16px;border-bottom:1px solid var(--line)}
.eyebrow{font-family:var(--mono);font-size:10.5px;letter-spacing:.12em;text-transform:uppercase;color:var(--orange)}
h1{font-family:var(--serif);font-size:clamp(28px,3.2vw,40px);line-height:1.12;margin:8px 0 10px}
.deck{font-size:16px;color:var(--muted);max-width:78ch;margin:0 0 12px}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:12px}
.chip{font-family:var(--mono);font-size:10.5px;color:var(--muted);background:var(--surface);border:1px solid var(--line);padding:3px 9px;border-radius:999px}
.chip b{color:var(--ink)}
.tabgroups{margin:16px 0 24px}
.tabgroup-label{font-family:var(--mono);font-size:10px;text-transform:uppercase;letter-spacing:.1em;color:var(--subtle);margin:12px 0 6px}
.tabs{display:flex;flex-wrap:wrap;gap:8px}
.tabs button{font-family:var(--mono);font-size:11px;padding:7px 14px;border:1px solid var(--line);background:var(--surface);border-radius:999px;color:var(--muted);cursor:pointer}
.tabs button.active{border-color:var(--orange);color:var(--orange);background:var(--soft-orange)}
.panel{display:none}.panel.active{display:block}
table{width:100%;border-collapse:collapse;margin:14px 0 20px;font-size:13.5px;background:var(--surface);border:1px solid var(--line);border-radius:10px;overflow:hidden}
th,td{padding:8px 12px;text-align:left;border-bottom:1px solid var(--line);vertical-align:top}
th{font-family:var(--mono);font-size:10px;letter-spacing:.06em;text-transform:uppercase;color:var(--subtle);background:var(--surface-2)}
tr:last-child td{border-bottom:0}
.callout{background:var(--soft-blue);border:1px solid var(--line);border-left:4px solid var(--navy-2);border-radius:0 10px 10px 0;padding:12px 16px;margin:16px 0;font-size:14px;max-width:82ch}
.src{font-family:var(--mono);font-size:10.5px;color:var(--subtle);margin-top:28px;padding-top:12px;border-top:1px dashed var(--line)}
.foot{margin-top:40px;font-family:var(--mono);font-size:10.5px;color:var(--subtle)}
@media(max-width:700px){.wrap{padding:24px 18px 60px}}
"""

SHELL_MID = """
</style>
</head>
<body>
<div class="top">
  <div class="crumbs"><a href="../index.html">Spec Atlas</a><span>/</span><a href="prd/spec-driven-development-prd.html">SDD</a><span>/</span><span>Reader</span></div>
  <div class="top-actions">
    <button class="theme-btn" type="button" onclick="var r=document.documentElement;var off=r.dataset.strike!=='off';r.dataset.strike=off?'off':'on';this.textContent=off?'显示删除线':'隐藏删除线'">隐藏删除线</button>
    <button class="theme-btn" type="button" onclick="document.documentElement.dataset.theme=document.documentElement.dataset.theme==='dark'?'light':'dark'">theme</button>
  </div>
</div>
<div class="wrap">
  <header class="hero">
    <span class="eyebrow">Human-readable spec · SPEC-HTML-STANDARD</span>
    <h1>Spec-Driven Development</h1>
    <p class="deck">本页由 committed <code>.md</code> <strong>高保真汇编</strong>（L1 表格/ID/MUST 保留，富 HTML 排版）。改规范请先改 Markdown，再运行 <code>tools/build_sdd_reader.py</code> 或按同一标准手更。</p>
    <div class="chips">
      <span class="chip">parent <b>5 文稿</b></span>
      <span class="chip">children <b>pipeline · document-standard (+ DSGN-N aspect)</b></span>
      <span class="chip">norm <b>skills/spec-html-standard/SPEC-HTML-STANDARD.md</b></span>
    </div>
    <div class="callout"><p><strong>保真：</strong> 非 Markdown 预览；非 executive summary。Document standard Tab 含主 design + spec reader HTML 的 aspect PRD/design。</p></div>
  </header>

  <div class="tabgroups">
    <div class="tabgroup-label">Parent · spec-driven-development</div>
    <div class="tabs" data-group="parent">
      <button type="button" class="active" data-panel="p-prd">PRD</button>
      <button type="button" data-panel="p-design">Design (HLD)</button>
      <button type="button" data-panel="p-impl">Impl plan</button>
      <button type="button" data-panel="p-test">Test plan</button>
      <button type="button" data-panel="p-dh">Decision history</button>
    </div>
    <div class="tabgroup-label">Child sub-features</div>
    <div class="tabs" data-group="child">
      <button type="button" data-panel="c-pipeline">Pipeline</button>
      <button type="button" data-panel="c-standard">Document standard</button>
    </div>
  </div>
"""

SHELL_TAIL = """
  <p class="foot">SDD Human Reader · assembled from canonical .md · not source of truth</p>
</div>
<script>
document.querySelectorAll('.tabs button').forEach(btn=>{
  btn.addEventListener('click',()=>{
    document.querySelectorAll('.tabs button').forEach(b=>b.classList.remove('active'));
    document.querySelectorAll('.panel').forEach(p=>p.classList.remove('active'));
    btn.classList.add('active');
    document.getElementById(btn.dataset.panel).classList.add('active');
  });
});
</script>
<script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
<script>mermaid.initialize({startOnLoad:true,theme:'neutral'});</script>
</body>
</html>
"""


def check_sources() -> list[str]:
    missing: list[str] = []
    for _pid, _title, srcs in PANELS:
        for _rel, path in srcs:
            if not path.is_file():
                missing.append(str(path.relative_to(ROOT)))
    return missing


def _build_marker() -> str:
    try:
        rev = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=5,
        )
        if rev.returncode == 0:
            return f"<!-- SDD reader · source .md · git {rev.stdout.strip()} -->\n"
    except (OSError, subprocess.TimeoutExpired):
        pass
    return f"<!-- SDD reader · built by tools/build_sdd_reader.py -->\n"


def render() -> str:
    """Full reader HTML; line 1 is the build marker (git sha), the rest is content."""
    seen_ids: set[str] = set()  # the reader is one page: a heading id is given out once
    panels = "\n\n".join(panel_html(pid, title, [(r, p) for r, p in srcs], seen_ids) for pid, title, srcs in PANELS)
    return _build_marker() + SHELL_HEAD + CSS_EXTRA + SHELL_MID + panels + SHELL_TAIL


def main(bump: bool = True) -> None:
    """Build the reader. A stand-alone run is a new build (ARD-CN): it runs the
    whole site build, which adds 1 to the build number. The site builder calls
    this with bump=False; `--no-bump` rebuilds only the reader, number unchanged."""
    import sys

    missing = check_sources()
    if missing:
        for m in missing:
            print(f"missing source: {m}", file=sys.stderr)
        sys.exit(1)
    if "--check-sources" in sys.argv:
        print(f"ok: {sum(len(s) for _, _, s in PANELS)} reader source file(s)")
        return
    if bump and "--no-bump" not in sys.argv:
        # One number covers the whole site, so the home page is rebuilt too:
        # hand over to the site builder, which bumps and then calls back here.
        import build_sdd_site

        build_sdd_site.main()
        return
    css = render()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(css, encoding="utf-8")
    print(f"Wrote {OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    import cli_help

    cli_help.show(__doc__)
    main()
