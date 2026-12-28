# Spec Presentation

How a committed spec is expressed. Paths, what to write, and evidence are in `${CLAUDE_PLUGIN_ROOT}/skills/spec-organize/SPEC-STANDARD.md`; the names after § below are sections of that file. If this file differs from SPEC-STANDARD.md, that file is right; if it differs from a design, fix the design first. Rules marked NICE are reminders, not failures (ARD-BN).

Markdown is the full text. HTML is a view of it for the reader and adds no facts.

## Prose

Use prose for a single claim, a reason, or a sequence that is not a procedure. One fact stands in one place; elsewhere, cite it (§Citing instead of repeating).

**Readable by an undergraduate (MUST).** The reader has only this document and the glossary. §Readability holds the rules for sentences, terms and names you coined. In practice:

- Write complete sentences with a subject and a verb. Not keyword strings, not `A → B → fails` arrow chains, not slash lists like `organize/lint/sync`.
- NICE: one idea per sentence; split a sentence that needs two semicolons.
- NICE: use bold only for the label at the start of a list item or a paragraph, not for emphasis inside a sentence.
- NICE: say what an id means in words the first time it matters ("PRD-F, the rule for conflicting decisions").

## Format

Required headings are the English text of §Required sections, unnumbered. Number a heading only when the section is an ordered procedure, or when it is the author's own numbered subheading under Problem Statement (ARD-BS). A step reference names the step id (NICE, ARD-AM). Do not mark ordinary paragraphs with a, b, c or 1, 2, 3.

## Style

The markdown is the authority for wording. The status you give a question or a task in prose matches the row you cite (MUST, ARD-BC). Where strikethrough is allowed is in §Edits to existing prose.

## Table

Use a table for a comparison, an ownership row, a decision log, a test case, or a status list, never for a single sentence. Each cell is a short phrase or one sentence; when a cell needs a paragraph, write the paragraph below the table.

## Icon

No decorative icons. A mark is allowed only where the standard names a status.

## Diagram

Add a diagram when the content is clearer as a picture than as a table or a list (ARD-CA).

| Content shape | diagram-design type |
|---|---|
| Ordered phases | Steps |
| Components and connections | Architecture |
| Branching rules | Flowchart |
| Time-ordered messages | Sequence |
| States and transitions | State machine |
| Stacked levels | Layer stack |
| Task dependencies | Dependency graph |
| Req → design → test links | Requirement traceability |
| Parent / child structure | Tree |

§Figures holds the MUST rules: what a figure may state, and the two places where a Mermaid block takes the place of an SVG (a `report`, and a design's `## Flow` section). A page made from a report, an artifact too, must load Mermaid itself, or the diagram shows as plain text; `build_sdd_site.py --report` does.

NICE: at most 9 nodes and 12 edges per figure; Simplified Chinese in `'Geist','Noto Sans SC','PingFang SC',sans-serif` at 12px or larger; titles in `'Instrument Serif','Noto Serif SC',serif`; keep the default skin of diagram-design unless its onboarding says otherwise.

To draw one, only when the **diagram-design** skill is installed (it does not ship with SDD): draft in `raw/diagrams/`, run its `self_check.py` and `verify_geometry.py`, export `<doc-stem>-fig-<slug>.svg` beside the citing `.md`, and cite it as `![caption](<file>.svg)` on a line of its own with an empty line above and below.
