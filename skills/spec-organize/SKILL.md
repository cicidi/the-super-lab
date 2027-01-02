---
name: spec-organize
description: |
  Not an entry skill (ARD-AJ). Standards live in SPEC-STANDARD.md and
  SPEC-PRESENTATION.md. Use spec-write to create or edit a spec. Use
  spec-review to review one. This file keeps organize modes as reference.
license: MIT
compatibility: claude-code,opencode,codex
metadata:
  spec_bundle_version: "1.0.102"
  spec_built_at: "2026-12-28"
  spec_git_sha: "cd50187a"
---
<!-- SPEC-BUNDLE-START -->
> **SDD spec bundle** `1.0.102` · built 2026-12-28 · git `cd50187a`
<!-- SPEC-BUNDLE-END -->

# spec-organize

This skill holds the documentation standard, [SPEC-STANDARD.md](SPEC-STANDARD.md), and four modes that keep a docs tree in line with it. It is **not an entry skill (ARD-AJ)**: to write or edit a spec, start with **spec-write**; to judge whether a design is sound, use **spec-review**.

Spec: `${CLAUDE_PLUGIN_ROOT}/docs/features/spec-driven-development/design/spec-driven-development-design-skill-contracts.md` (flow diagrams: its `Flow` section, under `spec-organize`). To change this skill, change the spec first, then this file. `${CLAUDE_PLUGIN_ROOT}` is the package root supplied by Claude Code. In Codex, resolve this installed SKILL.md through symlinks and use the parent of its `skills` directory in every command. For a loose copy use the matching source checkout. Read `${CLAUDE_PLUGIN_ROOT}/CONVENTIONS.md`, Client workflow and Offline, before starting.

## When to Use

- You do not know where a document belongs or what to call it
- A docs tree has files that do not match the standard, or too many files of one type
- Documents disagree with each other, or a spec looks out of date against the code

## When NOT to Use

- Writing the content of a document: spec-write
- A git merge conflict in code: git
- Deciding which of two conflicting decisions is right: this skill reports the conflict, and a human rules on it

## Reference files

Types, paths, headings, ids, sizes and the forms of a decision and a Change Log are in `SPEC-STANDARD.md`. How a text is expressed is in `${CLAUDE_PLUGIN_ROOT}/skills/spec-html-standard/SPEC-PRESENTATION.md`. When a file below disagrees with `SPEC-STANDARD.md`, that file is right.

| File | Read when |
|---|---|
| `AUTHORITY-BY-CONCERN.md` | You decide which document or file owns a fact, or a spec and the code disagree |
| `SPEC-SCOPE.md` | You decide whether something belongs in a spec, or where to split one |
| `SPEC-HEALTH.md` | You check whether specs are stale or have drifted from the code |
| `CONTENT-PRIORITY.md` | You trim a spec, or sort content by how much it matters |
| `CLEANUP.md` | You clean up old files under `raw/` and `research/` |
| `NAMING.md` | You split a document, or a name is too close to another |

## Rules for every mode

- The scripts are `python3 "${CLAUDE_PLUGIN_ROOT}/tools/run_spec_checks.py" [docs/features/<f>/]`, which only reports, and `python3 "${CLAUDE_PLUGIN_ROOT}/tools/spec.py" <command>`, which writes files, links, Change Log rows and `docs/INDEX.md` (`--help` shows the forms). Run them from the repository whose docs you work on; in a checkout of the-super-lab, run its own `tools/` (ARD-DU).
- When a script refuses, do what its message says. When it is missing, do the step by hand as `SPEC-STANDARD.md` says, and tell the user.
- Never change the text between `<!-- PROTECTED -->` and `<!-- END PROTECTED -->`, nor between the older marks `<!-- PROTECTED START -->` and `<!-- PROTECTED END -->`.
- An edit inside an existing file stays within 10 lines and 200 characters (ARD-CE, ARD-BV).
- A `final` document is maintained, not rewritten.
- No content is lost: every unique passage of a merged or moved file has a new home, and no decision is dropped, a superseded or wrong one included.
- After a move, a rename or a deletion run `spec.py index`, and add a Change Log row to every changed document with `spec.py log`.

## Which mode

Infer the mode from the request. Ask one question only when it is really unclear.

| The user says | Mode |
|---|---|
| "where should this go", or has a new document | A — Organize |
| "check the docs", "is this valid", "review the file and fix the format" | B — Lint |
| "too many files", "merge these", "consolidate" | C — Consolidate |
| "docs disagree", "spec is stale", "out of sync" | D — Sync |
| "review the file", and means whether the content is good | none: use spec-review |

## Mode A: Organize

1. Find the feature and the type. Ask when the feature is not clear. When the content spans types, split it: what is wanted and why goes to `prd`, how it works goes to `design`.
2. When the type already has its file, put the content into the right section there. Make a part only when the file is over its size limit, and cut on a real boundary ([NAMING.md](NAMING.md#splitting-a-spec-or-a-plan)).
3. Otherwise run `spec.py new <feature> <type>`; add `--part <name>` for a part, and `--dry-run` to see only the path. It refuses a name that is too close to another one. Look for abbreviations (`auth`, `authentication`) yourself, and ask the user whether to merge or to rename ([NAMING.md](NAMING.md#name-collisions)).

## Mode B: Lint

1. Run the check script on the tree or on one feature. A line that starts with `nice` is a reminder.
2. Look for what the script cannot see:
   - documents outside `docs/features/`, for example in `docs/<feature>/`;
   - code detail deeper than [Chapter 2](SPEC-STANDARD.md#chapter-2--what-to-write-what-to-skip-how-to-say-it) allows;
   - a spec that names an API, a component or a file that no longer exists;
   - the same fact written out in two documents, where the second should be a link;
   - two names that differ only by an abbreviation;
   - a heading level that is skipped.
3. Repair only the format yourself: a wrong file name or folder, missing frontmatter, a Change Log that is not the last section. Never rename a valid part or supporting file, and never move or rename the folder of a research type. Never change `last_verified` only to move the date.
4. Report the rest with what a human has to decide. An old `docs/adr/` is only reported too: its decisions move into the decision-history of their features through Mode C, after the approval. A dead link is only reported, and spec-write repairs it. Do not guess what replaces a name that is gone.

## Mode C: Consolidate

This mode merges and deletes, so it proposes first and never applies anything without approval.

1. List the files of each feature by type.
2. Find what to merge:
   - Several files of one type become one, unless they are parts or supporting files that the entry file links to.
   - Several decision records become one `decision-history`: every original stays in the Evidence Appendix.
   - `research/`, `discussion/` and `devil-advocate/` at the top of a feature move into `raw/`; never move `raw/` into `.scratch/`. Before a note is deleted, cite what it supported.
   - `reference/` is no document type: a file there moves next to the document that cites it, or into `raw/` when it must stay uncommitted.
3. Show the plan: every move, merge and deletion with its target. Wait for the answer.
4. After the approval, apply it.
5. When a merge would overwrite a decision, add a new one that supersedes it (`spec.py decide`) instead of editing the old one.

## Mode D: Sync

This mode changes no file. It finds where documents disagree with each other or with the code, and reports it.

1. Read the documents of each feature.
2. Look for: one concept with two names, or a term of `CONTEXT.md` that is not used; two documents with different decisions; a document that describes behavior the code no longer has; a name that no longer exists; a fact kept by hand in two places.
3. Say which side has to change. Between two documents, the later change wins (their Change Logs show it). Between a spec and the code, it depends on the concern: see [AUTHORITY-BY-CONCERN.md](AUTHORITY-BY-CONCERN.md).
4. Change nothing: format is repaired by Lint, wording and content by spec-write, code by a normal code change.
5. Report each case with both positions and the evidence for each. When it is not clear which decision or behavior is right, ask; never pick a side silently.

**When something changed.** A spec changes when the intended behavior changed, or a name that the design states, and not because the code was refactored. Work in this order: find the spec, review it, update it, then the code, then the tests, then verify.
