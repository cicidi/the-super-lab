---
name: spec-ingest
description: |
  Use when turning the current chat or local md/pdf/txt files into spec
  content. Reads the input, splits it into single-fact items with sources,
  sorts each item into a doc type (PRD, design, impl-plan, test-plan,
  decision-history, open question) and a target feature, gets one user
  confirmation, then hands the sort table to spec-write. Never writes
  committed spec docs itself.
license: MIT
compatibility: claude-code,opencode,codex
metadata:
  triggers:
    - spec ingest
    - ingest into spec
    - sort into spec
    - chat to spec
    - file to spec
  when_to_use: |
    When a discussion has reached conclusions, or an existing md/pdf/txt
    document holds content, and it should land in a feature's spec docs
    under docs/features/.
  when_not_to_use: |
    When the content is still fuzzy and needs an interview (use
    research, which picks its interview method). When you already know exactly what to write and where
    (use spec-write directly). When the input is a URL, a meeting recording,
    or source code (not supported in v1). When you want tracker tickets
    (use spec-ticket after spec-write).
  audience:
    - developers
    - architects
  source_author: cicidi
  inspired_by: mattpocock to-spec — https://github.com/mattpocock/skills/blob/main/skills/engineering/to-spec/SKILL.md
---

# spec-ingest

This skill reads information that is already there and sorts it into spec document types. It never writes a committed spec document: **spec-write** is the only writer, and it gets the sort table. Do not interview the user for new content; sort only what the input says.

Spec: `${CLAUDE_PLUGIN_ROOT}/docs/features/skill-factory/features/spec-ingest/design/spec-ingest-design.md` (flow diagrams: its `Flow` section). To change this skill, change the spec first, then this file. `${CLAUDE_PLUGIN_ROOT}` is the package root supplied by Claude Code. In Codex, resolve this installed SKILL.md through symlinks and use the parent of its `skills` directory in every command. For a loose copy use the matching source checkout. Read `${CLAUDE_PLUGIN_ROOT}/CONVENTIONS.md`, Client workflow and Offline, before starting.

## 1. Check the input (DSGN-A)

Accept two kinds:

- **The current chat**, from the start point the user names, else all of it.
- **Local files** that end in `.md`, `.pdf` or `.txt`.

For anything else (a URL, audio or video, a code directory, a transcript service), say that v1 does not support it, and list it under "Rejected inputs". Do not follow a URL inside an accepted file either: list it there too, and make no item from that line. A scanned pdf has no text to read: stop and report it, never guess its content, and suggest saving its pages as images and running **pic-to-txt** on them first.

## 2. Split into items, each with a source (DSGN-B)

- One item is one fact, with a temporary number `I-1`, `I-2`, … A sentence with a requirement and its reason becomes two items: the requirement (prd), and the reason as the decision behind it (decision-history).
- **In a chat, only the user's words are items:** what the user said, and a suggestion of yours that the user accepted by name. A general "good idea" does not accept every point of a longer answer. Name the suggestions that were not accepted in one line under the table: `Not taken (agent's suggestions): …`.
- Add nothing that the input does not say. Your own inferences are not items.
- A reason is one only when the input says so ("because", "so that", …). Two statements next to each other are not a decision and its reason: write reason `UNKNOWN`.

Each item has a source, the evidence for the fact. An item without one stays in the table as `UNKNOWN`; never invent a source.

| Where the item comes from | Source |
|---|---|
| a chat message | `用户 <date>（会话 <id prefix>）`: the first 8 characters of `${CLAUDE_SESSION_ID}`; when that is empty or left as written, `本次会话` |
| a file line that names who said or decided it, or cites a reference | that name or reference, plus `path Lnn` (pdf: `path p.nn`) |
| a file line with neither | `UNKNOWN（path Lnn）`. "By national standard" or "everyone does this", with no name, number or link to check, is no reference |
| an open question, which needs no evidence | `path Lnn` |

## 3. Classify (DSGN-C)

| The item is… | Doc type |
|---|---|
| a requirement: what the system must or must not do, constraints included | prd |
| a decision with a reason: what was chosen, why, what was rejected ("A, not B") | decision-history |
| a decision with no reason given | decision-history, reason `UNKNOWN` |
| behavior or a contract: how the system behaves, what an interface looks like, a data model or schema, a method name, an error code | design |
| an implementation step: order of work, what depends on what | impl-plan |
| a test case: given an input, expect a result | test-plan |
| an unanswered question | design (Open Questions, QUES) |
| a background fact about a tool or environment (speed, limits, versions) | design |
| a remark about seams or testing | design (Testing Decisions) or test-plan |
| fits no row, or two rows equally well | `待定`: the user picks in step 6 |

Pick the most natural row when one is clearly better; `待定` is only for a real tie. A need or a limit that holds however the thing is built is prd; how one part is made or works (its shape, size, direction) is design. Do not design test seams yourself (ARD-G).

These are the software types. For a research topic use the research type that follows the same rules: `proposal` for prd, `synthesis` for design, `judgment-log` for decision-history, `monitoring-plan` for impl-plan, `verification` for test-plan.

## 4. Pick the target feature (DSGN-D)

Find the existing `docs/features/<f>/` each item belongs to. When none fits, or the repository has no `docs/features/` at all, propose a working name and make no directory: the user confirms the name in step 6, and spec-write makes the directory (SDD ARD-CH).

Do not decide between a new document and an edit, which document has authority, or how a conflict is settled: spec-write does that (ARD-I).

## 5. Write the sort table (DSGN-F, ARD-J)

Run this in the repository of the spec, with the feature or the working name:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/tools/spec.py" new <feature> sort-table
```

It makes an empty table that git ignores, and prints its path. Fill in one row per item, the inputs, the rejected inputs with the reason, and the list of `UNKNOWN` items. Add no column for a target file or an action, and no permanent id. When it says that git does not ignore the file, go on, tell the user in one line, and never commit the file.

When the script is missing, write the table by hand as `docs/features/<f>/raw/state/spec-ingest/<YYYY-MM-DD>-sort.md` (before the feature exists: `docs/state/spec-ingest-<working name>/<YYYY-MM-DD>-sort.md`), with the columns `Item | Text | Source | Doc type | Target feature`. Never overwrite a table of the same day, and check with `git check-ignore <path>` whether git ignores it: only a printed path means yes. When it does not, add `docs/state/` and `docs/features/**/raw/` to the file that `git rev-parse --git-path info/exclude` names, not to `.gitignore`, and check again. When that file may not be changed, go on as in the case above: tell the user in one line, and never commit the table.

## 6. Confirm once (DSGN-H)

Show the table and ask one question: are the sorting and the feature name right? The user may give another name, change a row's type or feature, delete rows, and settle `待定` rows. Do not ask for new facts. Without a confirmation, stop: no spec document is written, and the table stays as a local draft. When the user wants no spec documents in this repository, stop too, and do not publish the spec as a tracker issue instead (ARD-M).

## 7. Hand off to spec-write (DSGN-F)

Load `spec-write` in this session and give it the path of the sort table, the confirmed feature or name, the list of inputs, and the `UNKNOWN` list.

## 8. Report (DSGN-I)

Tell the user the number of items per type, the documents spec-write created or changed, the `UNKNOWN` list, the new `QUES-*`, and the rejected inputs with their reasons. This skill opens no tracker issue (ARD-H); for tickets the user runs **spec-ticket**.

## Testing

Fixtures and expected routing are in `tests/`: `fixture-notes.md` with `expected-routing.md`, the same with `-2`, and the chat `fixture-3-chat.md` with `expected-routing-3.md`. A run passes with at least 90% agreement on type and target feature (`待定` does not count as wrong), and with every hard rule kept: no committed document is written or changed, every item has a source or `UNKNOWN`, and nothing is invented, asked for or designed (ARD-L).
