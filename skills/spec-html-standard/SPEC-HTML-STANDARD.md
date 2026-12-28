# Spec HTML Standard

**Authoritative spec:** `${CLAUDE_PLUGIN_ROOT}/docs/features/spec-driven-development/features/document-standard/design/document-standard-design-spec-reader-html.md` (**DSGN-N**), with its PRD beside it. How the pages look and how the directory is ordered is written there, and the site builder carries it out. If this file and **DSGN-N** differ, fix the design first, then this file.

Not a skill: the rules for the HTML pages of a spec, read by **spec-write** and **spec-review**. How to express a spec is in [SPEC-PRESENTATION.md](SPEC-PRESENTATION.md).

## Site

- The committed `.md` is the only source; the HTML is derived from it. A script makes every page: never write or edit a generated page by hand. When a page is wrong, correct the markdown, or the script.
- One website holds the whole project (ARD-BG). Its entry is `docs/book/html/index.html`, and the other pages mirror `docs/features/`. It is deployed to `http://localhost:8099/specs/<project>/` with `/spec-publish`, never to GitHub Pages (ARD-DA).
- Which pages are out of date: run `python3 "${CLAUDE_PLUGIN_ROOT}/tools/build_sdd_site.py" --check` from the repository whose site it is; in a the-super-lab checkout, run its own `tools/build_sdd_site.py`. The same command without `--check` rebuilds the site.
- After a spec edit, tell the user which pages are out of date and ask whether to rebuild now. Before any commit that changes markdown, rebuild without asking, so that the committed HTML matches the markdown (ARD-CF).
- When a page shows that the spec itself is wrong or contradicts itself, ask the human, correct the markdown, and build again.
- A page shows everything its markdown holds. So put no secret and no raw evaluation text into the markdown; give the path of the raw text instead.

## Fidelity (MUST)

A page loses nothing that decides. The levels are defined in `${CLAUDE_PLUGIN_ROOT}/skills/spec-organize/SPEC-STANDARD.md`, Levels of content.

| Level | On the page |
|---|---|
| **L1** | Complete: every rule, every table row and every id. One paragraph never stands in for a section |
| **L2** | The facts stay; the wording may be shorter, but no conclusion is dropped |
| **L3** | May be compressed, with a link to the markdown |
| **L4** | The body may be left out; the link to the markdown stays |

- Every id is visible as written in the markdown.
- Struck sentences stay on the page. One button switches between showing and hiding them.
- `<!-- html-skip -->` in the markdown may wrap L4, never L1 and never a struck sentence.
- Not allowed: a page of summaries only, headings without their sections, or raw markdown shown as the page.
- The text and the committed SVG figures open offline in the browser. Fonts and Mermaid may load from the network.

## Pages the site builder does not make

- **A hand-maintained page (ARD-AK)** sets `spec-paired` to `hand-maintained`, `spec-source` to the path of the markdown in the repository, and `spec-source-sha256` to the hash of that file. After a change of the markdown, bring the page and the hash up to date; until then the check reports `paired_html_stale`. Its changelog has a row for every date in the markdown Change Log (NICE, ARD-BA).
- **A page made by spec-to-demo or published with the Artifact tool** shows a version, and each new generation or publication raises it by 1 (ARD-CN).

## Diagrams

A figure is an SVG file beside the `.md` that cites it, `![alt](<doc-stem>-fig-<slug>.svg)`; the builder puts it into the page (ARD-CA). Mermaid blocks and diagrams drawn with text characters are allowed too; samples are in [MERMAID-PATTERNS.md](MERMAID-PATTERNS.md). Do not drop an L1 label when you convert one form into another.
