---
name: spec-organize
description: |
  Not an entry skill (ARD-AJ). Standards live in SPEC-STANDARD.md and
  SPEC-PRESENTATION.md. Use spec-write to create or edit a spec. Use
  spec-review to review one. This file keeps organize modes as reference.
license: MIT
compatibility: claude-code,opencode
metadata:
  spec_bundle_version: "1.0.77"
  spec_built_at: "2026-12-28"
  spec_git_sha: "96cb7427"
---
<!-- SPEC-BUNDLE-START -->
> **SDD spec bundle** `1.0.77` · built 2026-12-28 · git `96cb7427`
<!-- SPEC-BUNDLE-END -->

# spec-organize

`${CLAUDE_PLUGIN_ROOT}` is the root of the-super-lab, the plugin this skill comes from; Claude Code fills it in. Where it is left as written (the skill was copied instead of installed as a plugin), it means the the-super-lab checkout the skill was copied from.

`tools/run_spec_checks.py` and `tools/build_sdd_site.py` ship with the plugin and work on the repository of the current folder: run them from the repository you work on, as `python3 "${CLAUDE_PLUGIN_ROOT}/tools/<name>"` (ARD-DU). In a the-super-lab checkout, run its own `tools/`.

**Not an entry skill (ARD-AJ).** Path, permission, scope, what to write, and evidence are in [SPEC-STANDARD.md](SPEC-STANDARD.md). Presentation is in `${CLAUDE_PLUGIN_ROOT}/skills/spec-html-standard/SPEC-PRESENTATION.md`. To create or edit a spec, use **spec-write**. To review, use **spec-review**. The modes below are reference for those standards.

Lint wired in `tools/run_spec_checks.py`: Stale paired HTML, audience, Dead anchors, Unanchored code citations, Open-question tracker, Step drift, Diagram/step drift, impl-plan task lines, translation banner, resolved refs, counts. Do not number a required heading. A part file only needs a link back to the design entry.

Defines the project's documentation standard, then enforces it in four modes:
place a document, lint the tree against the standard, consolidate sprawl into one
file per type, and sync documents with each other and with the code.

Spec: `${CLAUDE_PLUGIN_ROOT}/docs/features/spec-driven-development/design/spec-driven-development-design-skill-contracts.md` (flow diagrams: its `Flow` section, under `spec-organize`). To change this skill, change the spec first, then this file.

## When to Use

- Creating a document and unsure where it belongs or what to call it
- A docs tree has grown files that do not match the standard
- Too many files were committed while writing a spec
- Documents disagree with each other on tone or on a decision
- A spec looks stale relative to the code it describes
- Regenerating or repairing INDEX.md

## When NOT to Use

- Writing document content — write it, then use Organize mode for placement
- Reviewing whether a design is sound — use spec-review
- Resolving git merge conflicts in code — use git, not this skill
- Deciding which of two conflicting decisions is correct — this skill reports
  the conflict, a human rules on it

## Change-Driven Sync

Sync on change of behavior, not on change of code:

```
Behavior changed -> identify the relevant spec -> review it ->
update it if intended behavior or a name the design states changed -> update code -> update tests -> verify
```

Refactoring, renaming, internal optimization, class restructuring, framework
migration, and swapping an implementation detail do not change the spec. Update
the spec because intended behavior changed, not merely because code changed.
One exception: when the thing renamed or changed is a name the design states (an
interface, a method on it, a field, an error code), the design changes in the same
PR ([SPEC-STANDARD.md](SPEC-STANDARD.md#chapter-2--what-to-write-what-to-skip-how-to-say-it)).

## Reference Files

Sibling files in this skill's directory, loaded on demand:

| File | Read when |
|---|---|
| `AUTHORITY-BY-CONCERN.md` | Deciding which artifact owns a fact, or resolving a spec/code conflict |
| `SPEC-SCOPE.md` | Writing a spec, or deciding whether something belongs in one |
| `SPEC-HEALTH.md` | Auditing spec health, staleness, or drift |
| `CONTENT-PRIORITY.md` | Trimming or splitting a spec, or classifying a piece of content |
| `CLEANUP.md` | Cleaning up old files under `raw/` and `research/` |
| `NAMING.md` | Placing, naming, or splitting a document, or resolving a name collision |

## The Standard

### Document types

Six committed types, `report`, and one local type. Every document belongs to exactly one.

| Type | Holds | Committed |
|---|---|---|
| `prd` | What to build and why — product-level requirements | yes |
| `design` | How it is built — technical detail, interfaces, design decisions | yes |
| `impl-plan` | Tasks with dependencies and an execution order: what blocks what, what to do first | yes |
| `test-plan` | How the implementation is verified | yes |
| `decision-history` | Every decision ever made for the feature, in order | yes |
| `how-to` | Operational instructions for using the result | yes |
| `report` | One incident: its cause, course and result (ARD-CU) | only when the user asks for that one |
| `state` | Working progress, for compaction recovery | no — gitignored |

A research topic uses five other committed types: `proposal`, `synthesis`,
`judgment-log`, `monitoring-plan`, `verification` ([SPEC-STANDARD.md](SPEC-STANDARD.md#research-topics-must-ard-cm-ard-co),
ARD-CM). Where this file and `SPEC-STANDARD.md` differ on types, paths or
names, `SPEC-STANDARD.md` is right.

Architecture and design content belongs in a `## Design` section of `design`, not
in a type of its own. External material that a document cites belongs
beside that document, not in a separate `reference` type.

### Exempt from the standard

The standard governs documents under `docs/features/`. These are not typed
documents and carry no frontmatter, type, or Change Log:

| Path | Why exempt |
|---|---|
| `docs/INDEX.md` | Generated index, rewritten wholesale each time |
| `docs/book/**` | Assembled output, built from the committed documents, draft and final alike (ARD-CF) |
| `CONTEXT.md` | Domain glossary, owned by domain-modeling |
| `README.md` | Repository orientation, not a feature document |

Lint reports these only if their links break or they list a file that no longer
exists. Do not add frontmatter to them.

### Path and naming

```
docs/features/<feature>/<type>/<feature>-<type>.md
```

The rules of this path: see [NAMING.md](NAMING.md#the-path) (one file per type
by default, the form of `<feature>`, the one `decision-history` entry file) and
[SPEC-STANDARD.md](SPEC-STANDARD.md#path--filename-must) (entry file, parts,
supporting files, `report`). Open both before placing or naming a document.

### Splitting and collisions

How a part is named and when a document is split: see
[NAMING.md](NAMING.md#splitting-a-spec-or-a-plan); the kinds of boundary to split on:
[SPEC-SCOPE.md](SPEC-SCOPE.md#size-guidelines). Check every new feature and file name against
what already exists before creating it, and log a rename rather than performing
it silently: the collision signals are in
[SPEC-STANDARD.md](SPEC-STANDARD.md#name-collisions-merging-change-log-plans-must),
and how to resolve each case is in [NAMING.md](NAMING.md#name-collisions).

### Frontmatter

Every document carries these four fields (a research topic takes its `type` from the five research types above):

```yaml
---
feature: <feature-name>
type: prd | design | impl-plan | test-plan | decision-history | how-to | report
state: draft | final
final_date: YYYY-MM-DD
---
```

`final_date` is required when `state` is `final`. A document becomes `final` when
its content is settled; after that it is maintained rather than rewritten, and
authority follows [AUTHORITY-BY-CONCERN.md](AUTHORITY-BY-CONCERN.md) rather than defaulting to the code.

An important spec may additionally carry optional fields: the list is in
[SPEC-STANDARD.md](SPEC-STANDARD.md#frontmatter-must); what each field means, and
why the field is `health` and not `status`, is in
[SPEC-HEALTH.md](SPEC-HEALTH.md#metadata).

### Required sections

The headings each type must carry, and when a section is added or left out: see
[SPEC-STANDARD.md](SPEC-STANDARD.md#required-sections-must). A heading is never
renamed.

`prd` carries product intent. `design` carries technical intent.
`Implementation Decisions` records architecture-level choices and their
rationale — not class structure, private methods, or internal algorithms. See
Chapter 2 of [SPEC-STANDARD.md](SPEC-STANDARD.md#chapter-2--what-to-write-what-to-skip-how-to-say-it).

On `design`, what `Alternatives Considered`, `Drawbacks`, `Risks and
Mitigations`, `Open Questions` and `Reversibility` each hold: see the last
paragraph of that section in [SPEC-STANDARD.md](SPEC-STANDARD.md#required-sections-must).
An open question is `QUES-A`, not `QUES-1`. An `IMPL-*` names
what it depends on and what it blocks.

### Decision history

The `decision-history` file is a tracking history, not a curated summary. It
keeps every decision ever made for the feature, including ones later superseded
and ones that turned out wrong. Nothing is deleted.

The Decision Log is a table, newest first:

```markdown
| ID | Date | Decision |
|----|------|----------|
| ARD-B | 2026-07-22 | Store state per feature, not per project |
| ARD-A | 2026-07-14 | Adopt kebab-case for feature directories |
```

A superseded decision stays in the log and keeps its evidence entry. How its
row is marked and which columns the log has: see
[SPEC-STANDARD.md](SPEC-STANDARD.md#decision-history-must). What an id looks
like, and that it is never reused: see
[SPEC-STANDARD.md](SPEC-STANDARD.md#ids-must).

The Evidence Appendix holds one entry per decision, preserving the
original rationale and supporting content:

```markdown
### ARD-A — Adopt kebab-case for feature directories

Rationale as originally recorded, including any alternatives that were
considered and why they were rejected. Support content belongs here: benchmark
output, links to the discussion that produced the decision, quoted constraints.
```

### Change Log

Every document ends with a Change Log. Where it stands, how rows are added and
how each row is versioned: see
[SPEC-STANDARD.md](SPEC-STANDARD.md#name-collisions-merging-change-log-plans-must).

```markdown
## Change Log

| Version | Date | Change |
|---------|------|--------|
| 0.1.0 | 2027-01-02 | Initial creation |
| 0.1.1 | 2027-01-14 | Moved from docs/initiatives/ to docs/features/ |
```

### Scratch — not committed

Research, discussion, and adversarial-review artifacts are working material, not
documents. They live under the feature but are gitignored and never committed:

```
docs/features/<feature>/raw/research/<topic>.md
docs/features/<feature>/raw/discussion/<topic>.md
```

`raw/**` is local only. Do not commit it. Local tickets and issues live in the
local tracker `~/.ww/tracker/<feature-slug>/`, outside the repo, not in spec
prose; an old `.scratch/` is local only too. Do not move `raw/` into `.scratch/`.
Lint does not report either tree.

### INDEX.md

Regenerate after every create, move, rename, or delete. Walk the docs tree and
read each file's frontmatter, first heading, and first paragraph. A file that is
not listed is an orphan; a listed file that does not exist is a dead link.

### PROTECTED blocks

Content between `<!-- PROTECTED -->` and `<!-- END PROTECTED -->` is never
modified by any mode. The `<!-- PROTECTED START -->` / `<!-- PROTECTED END -->`
spelling is also recognised, but prefer the shorter form, which is what the rest
of the tooling uses.

## Process

### Step 0: Determine the mode

Infer from what the user asked. Ask one question only when genuinely ambiguous.

| Signal | Mode |
|---|---|
| "where should this go", a new document | A — Organize |
| "check the docs", "is this valid", reviewing a file | B — Lint |
| "too many files", "merge these", "consolidate" | C — Consolidate |
| "docs disagree", "spec is stale", "out of sync" | D — Sync |

If the user asks to "review the file and fix the format", that is B — Lint.
If they ask to "review the file" meaning whether its content is any good, that
is spec-review, not this skill.

---

### Mode A: Organize

1. Identify the feature. If it is not obvious from context, ask.
2. Identify the type from the seven document types (a research topic: the five
   research types). If the content spans types —
   product intent and technical detail together — split it: intent goes to `prd`,
   technical detail to `design`.
3. Check the feature name and the intended filename against what already exists
   ([SPEC-STANDARD.md](SPEC-STANDARD.md#name-collisions-merging-change-log-plans-must) lists the collision signals). Merge, rename, or confirm with the
   user before going further.
4. Compute the path: `docs/features/<feature>/<type>/<feature>-<type>.md`.
5. If that file already exists, do not create a second one — unless the existing
   file is at its type's DSGN-B hard cap; any type may then get parts. Prefer
   merging into the existing file in the right section and appending a Change Log
   entry. Split only when the cap forces it, and name the parts by the rules
   above.
6. Write the frontmatter and required sections for the type.
7. Append the Change Log entry.
8. Regenerate INDEX.md.

### Mode B: Lint

Audit the docs tree against the standard. Applies mechanical fixes; reports the
rest.

**SDD harness (this repo):** `./tools/run_sdd_mechanical.sh` — lint, neg/pos fixtures, registry anchors, gold/reader smoke, spec-review cases, pytest (`skills/spec-organize/tests/README.md`). Skill map: `skills/SDD-DELIVERABLES.md`.

1. Walk `docs/features/` and collect every markdown file.
2. Check each file against the standard:
   - **Wrong root** — a doc tree under `docs/initiatives/` or `docs/<feature>/`,
     outside `docs/features/`
   - **Wrong type directory** — a committed directory other than the seven types
     `prd/`, `design/`, `impl-plan/`, `test-plan/`, `decision-history/`,
     `how-to/`, `report/`, or the five research types `proposal/`, `synthesis/`,
     `judgment-log/`, `monitoring-plan/`, `verification/` (never move or rename
     these). Wrong examples: `plan/`, `reference/`, `mockups/`,
     `work-review/`, `issues-found/`, `devil-advocate/`. `raw/` and `.scratch/`
     are local-only; they are not wrong directories.
   - **Wrong filename** — not the entry `<feature>-<type>.md`, not a part
     (`<feature>-<type>-<noun>.md` for prd/design/test-plan/how-to;
     `<feature>-<type>-NN-<name>.md` for impl-plan/decision-history; research
     parts as in [SPEC-STANDARD.md](SPEC-STANDARD.md#research-topics-must-ard-cm-ard-co), Paths), and not a
     supporting file. A supporting file is an .md in any `<type>/` folder of
     the feature, without a committed `type:` frontmatter, linked from a
     committed document of that feature (document-standard DSGN-B).
   - **Missing or invalid frontmatter** — any of the four fields absent, or
     `state` outside `draft|final`, or `final` without `final_date`
   - **Missing required sections** for the type
   - **Change Log** missing, misplaced (not last), or containing a non-table
     section after it
   - **Heading skips** — an `##` under no `#`, an `####` under an `##`
   - **Dead links** — a relative link whose target does not exist
   - **Orphan or dangling INDEX.md entries**
   - **`docs/adr/`** — legacy layout; fold into the feature's `decision-history`
   - **Stale verification** — `last_verified` older than roughly 90 days; report
     only, never edit a file to move a timestamp
   - **Excessive implementation detail** — a spec holding code detail deeper than
     Chapter 2 of [SPEC-STANDARD.md](SPEC-STANDARD.md#chapter-2--what-to-write-what-to-skip-how-to-say-it)
     allows (class structure, private methods, the body of an algorithm, code
     listings); an interface, a data model, a method name on an interface, an error
     code or an API contract is not a finding
   - **Reference drift** — a spec citing an API, component, or file that no
     longer exists; report it, do not guess the replacement
   - **Oversized document** — a document over its DSGN-B hard cap
     ([SPEC-STANDARD.md](SPEC-STANDARD.md#size-must)); report it for splitting. `decision-history` is exempt
   - **Name collision** — two features or two files whose names trip a collision
     signal from [SPEC-STANDARD.md](SPEC-STANDARD.md#name-collisions-merging-change-log-plans-must)
   - **Restated fact** — the same fact written out in two documents; the second
     occurrence should be a link
3. Apply the mechanical fixes directly: rename an invalid name to the standard
   filename (never rename a valid part or supporting file), move to
   the standard directory, add missing frontmatter, move Change Log to the end.
   An edit inside a file stays within the edit cap of [SPEC-STANDARD.md](SPEC-STANDARD.md#edits-to-existing-prose-must)
   (10 lines and 200 characters per edit, ARD-CE, ARD-BV).
4. Report what was applied and what needs a human decision — content that must be
   split across types, or a section that has no counterpart in the standard.
5. Regenerate INDEX.md.
6. Append a Change Log entry to every file touched.

### Mode C: Consolidate

Reduce many files to one entry file (plus its parts) per type per feature. This mode deletes and merges, so
it proposes and waits — it never applies without approval.

1. For each feature, list the files by type.
2. Identify what consolidates:
   - Multiple `prd`, `design`, `impl-plan`, `test-plan`, or `how-to` files for the
     same feature become one file per type — only files that are not parts or
     supporting files reachable from the entry file.
   - Multiple decision records become one `decision-history`, with the Decision
     Log in chronological order and every original preserved in the Evidence
     Appendix. Nothing is dropped, including superseded and incorrect decisions.
   - Top-level `research/`, `discussion/`, and `devil-advocate/` move under
     `raw/`. Do not move `raw/` into `.scratch/`. Cite what a deleted note
     supported before removing it.
   - A `reference/` file is not a committed type. Move it next to the document
     that cites it, or under `raw/` if it must stay uncommitted.
3. Present the plan: every move, merge, and deletion, with the target of each.
4. On approval, apply it, regenerate INDEX.md, and append Change Log entries.
5. If a decision is being overwritten by consolidation, add a superseding entry
   rather than editing the original.

### Mode D: Sync

Reconcile documents with each other and with the code.

1. Read each feature's documents.
2. Check for drift within and across documents:
   - **Tone and terminology** — the same concept named differently in two places,
     or a glossary term from CONTEXT.md not used
   - **Decision conflict** — two documents asserting different decisions
   - **Spec drift** — a document and the code disagreeing about the same concern,
     or a document describing behavior the code no longer has
   - **Reference drift** — a document citing an API, component, or file that no
     longer exists
   - **Duplicated facts** — the same fact maintained by hand in two places
3. Classify each drift by the concern it touches, then say by authority which
   side has to change (a finding for the report; step 4 edits nothing):
   - **Change Log first.** If one document records a later change than another,
     the later one wins — a document-to-document question.
   - **Intended behavior** — the spec is authoritative. If the code contradicts
     the intended behavior, the code is what changes.
   - **Current implementation** — the code is authoritative. If the spec
     describes an implementation difference, the spec is what changes.
   - **Contract or schema** — the machine-readable artifact is authoritative.
     Never hand-edit a spec to mirror it.
   - **Report what cannot be resolved.** Which decision or which behavior is
     correct is a human decision. Detect, explain, show the evidence from both
     sides, and ask. Never silently pick one, and never rewrite the spec to match
     the code by default. See [AUTHORITY-BY-CONCERN.md](AUTHORITY-BY-CONCERN.md).
4. Fix nothing in this mode. Formatting is Lint's to fix; a dead link is reported and spec-write corrects it
   (Mode B; ARD-BV allows only Lint to fix format-class items directly). Tone
   and terminology are content: report each difference with both wordings;
   spec-write makes the change.
5. Report every semantic conflict with the two positions and the evidence from
   each side. Do not rewrite a decision. No file changes in this mode, so there
   is no Change Log entry to append.

## Quality Gates

MUST:

- [ ] Every document is under `docs/features/` with a type from the seven, or from
      the five research types
- [ ] Filename is the entry `<feature>-<type>.md`, a part, or a supporting file
      (Mode B, Wrong filename), and matches its directory
- [ ] Frontmatter carries all four fields; `final` has `final_date`
- [ ] Required sections for the type are present and correctly named
- [ ] Change Log present, last in the file, appended to only
- [ ] PROTECTED blocks intact
- [ ] INDEX.md regenerated after any create, move, rename, or delete
- [ ] Consolidation preserved every decision, including superseded ones
- [ ] Scratch content is gitignored and not committed
- [ ] No content lost — every unique section from a merged file has a home
- [ ] Spec changes trace to a change in intended behavior, not to a code change
- [ ] Authority for each affected concern identified before resolving a conflict
- [ ] No spec/code conflict resolved silently
- [ ] No fact maintained by hand in two places
- [ ] Every document at or under its DSGN-B hard cap ([SPEC-STANDARD.md](SPEC-STANDARD.md#size-must)), or split on a bounded context
- [ ] Feature and file names checked for collisions before creation
- [ ] No L1 content dropped to meet the size cap

NICE:

- [ ] Heading hierarchy has no skipped levels
- [ ] All relative links resolve
- [ ] Terminology matches CONTEXT.md
- [ ] `last_verified` present and current on important specs
- [ ] Spec stays within a useful context boundary

## Anti-Patterns

- **Creating a second file for a type that already exists.** A type has one
  entry file until it crosses its DSGN-B hard cap. Add to the existing file rather
  than creating `design-v2.md`, and split only on a real boundary.
- **Splitting a spec to dodge the cap without a boundary.** A split part is a
  bounded context, not a page break.
- **Numbering spec parts.** A number says nothing about the contents. Plans and
  decision histories are numbered because they are ordered; specs are named by their aspect.
- **Deleting L1 content to fit the cap.** L1 is never deleted. Trim L4, then L3,
  and split if it is still too long.
- **Restating a fact that already has a home.** The second occurrence is a link,
  and a link is L4.
- **Letting two features carry confusable names.** Merge them, or rename both so
  each is distinguishable.
- **Deleting a superseded decision.** Superseded and wrong decisions stay in the
  log. That history is the point.
- **Committing scratch.** Research and discussion are working material. If it
  matters enough to commit, it belongs in the document it supports.
- **Silently resolving a decision conflict.** Report it and let a human rule.
- **Rewriting a `final` document.** After `final`, maintain it; authority follows
  the concern, not the code by default.
- **Consolidating without approval.** Mode C deletes files. Always propose first.
- **Treating a content review as a lint.** Judging whether a design is sound is
  spec-review, not this skill.
- **Treating code as the source of truth for everything.** Code answers what the
  system currently does. It does not answer what the system should do.
- **Treating the spec as the source of truth for everything.** A spec is not a
  description of the current implementation, and code that diverges from it is
  not automatically wrong.
- **Editing a spec to prove it is in sync.** Update the spec because intended
  behavior changed, not because code changed.
- **Maintaining the same fact in two places by hand.** Pick the authoritative
  artifact and generate or delete the copy.

## Sources

- Existing doc-organize skill: two-branch structure (organize, merge) and
  PROTECTED block handling, carried forward
- to-spec (mattpocock): the names of the `design` required sections
- domain-modeling (mattpocock): ADR status vocabulary and evidence format
- write-doc (walter-worker): Change Log format and append-only rule
- Observed in skill-factory and wayfinder-import documents: the `prd`, `design`,
  `impl-plan`, and `test-plan` section sets
- User requirement: one file per type per feature, feature vocabulary, scratch
  gitignored, decision history kept whole, Lint applies while Consolidate
  proposes
- User requirement (2026-09-25): authority by concern in place of a single global
  source of truth, behavior described over implementation, change-driven sync,
  spec size and agent-context guidance, spec health metadata, and drift
  detection. Detail carried in `AUTHORITY-BY-CONCERN.md`, `SPEC-SCOPE.md`, and
  `SPEC-HEALTH.md` so SKILL.md stays loadable in one pass.
- User requirement (2026-09-25, second pass): four content priority levels with
  L1 undeletable, trim order L4 then L3, a hard 1,000-line cap exempting
  `decision-history`, a feature folder allowed more than one `design` or
  `impl-plan`, aspect names for spec parts and numbered phase names for plan
  parts, and a name-collision check on every placement. Detail in
  `CONTENT-PRIORITY.md`.
