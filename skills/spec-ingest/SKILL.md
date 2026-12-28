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
compatibility: claude-code,opencode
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

`${CLAUDE_PLUGIN_ROOT}` is the root of the-super-lab, the plugin this skill comes from; Claude Code fills it in. Where it is left as written (the skill was copied instead of installed as a plugin), it means the the-super-lab checkout the skill was copied from.

Read existing information and sort it into spec doc types. **spec-ingest only reads and sorts.**
The **spec-write** skill is the only writer of committed spec docs; spec-ingest hands its sort
table to spec-write and never edits a file under `docs/features/` outside `raw/`.
Do not interview the user for new content — sort only what the input already says.

Spec: `${CLAUDE_PLUGIN_ROOT}/docs/features/skill-factory/features/spec-ingest/design/spec-ingest-design.md` (flow diagrams: its `Flow` section). To change this skill, change the spec first, then this file.

## 1. Check the input (DSGN-A)

Accept only:
- **Current chat** — from the start point the user names, else the whole conversation.
- **Local files** — paths ending in `.md`, `.pdf`, `.txt` (several allowed).

Anything else (URL, audio/video, code directory, transcript service) → stop that input, say v1
does not support it, and list it under "Rejected inputs". Future directions: URL, meeting
transcripts, reverse-spec from code. A pdf with no text layer (scanned) → stop and report; do
not guess its content; suggest saving its pages as images and running **pic-to-txt** on them first. A URL written inside an accepted file is not followed: list it under
"Rejected inputs" and do not make an item from that line.

## 2. Split into items, each with a source (DSGN-B)

- One item = one fact. A sentence holding a requirement and its reason becomes two items:
  the requirement (prd) and the reason as the decision behind it (decision-history).
- Give each item a temporary number `I-1`, `I-2`, … (not a permanent ID).
- **Source** = the evidence for the fact:
  - chat message → `用户 <date>（会话 <id prefix>）`; this session's id is `${CLAUDE_SESSION_ID}`, take its
    first 8 characters (left as written, or empty: write `本次会话`)
  - file line that names who said/decided it, or cites a reference → that attribution or
    reference, plus `path Lnn` (pdf: `path p.nn`)
  - file line that states a fact with no attribution and no reference → `UNKNOWN（path Lnn）`.
    A phrase that only points at a kind of source ("by national standard", "everyone in the industry
    does this"), with no document name, number or link to check, is not a reference: `UNKNOWN` too
  - an open question needs no evidence → `path Lnn`
- Keep unsourced items in the table; their source is `UNKNOWN`. Never invent a source.
- Do not add anything the input does not say. Your own inferences are not items.
- **In a chat, only the user's words are items:** what the user said, and a suggestion of yours that the user
  accepted by name. A general "good idea" does not accept every point of a longer answer. Suggestions not accepted
  stay out of the table; name them in one line under it: `Not taken (agent's suggestions): …`.
- A reason is one only when the input says so ("because", "so that", …). Two statements next to each other are
  not a decision and its reason: write reason `UNKNOWN`.

## 3. Classify (DSGN-C)

Types and ID prefixes follow `${CLAUDE_PLUGIN_ROOT}/skills/spec-organize/SPEC-STANDARD.md`.
The table below names the software types. For a research topic use the research type that follows the same rules (its §Research topics, ARD-CM): `proposal` for prd, `synthesis` for design, `judgment-log` for decision-history, `monitoring-plan` for impl-plan, `verification` for test-plan.

| The item is… | Doc type |
|---|---|
| a requirement: what the system must or must not do (incl. constraints) | prd |
| a decision with a reason: what was chosen, why, what was rejected ("A, not B") | decision-history |
| a decision with no reason given | decision-history, reason `UNKNOWN` |
| behavior or a contract: how the system behaves, what an interface looks like, a data model or schema, a method name, an error code | design |
| an implementation step: order of work, what depends on what | impl-plan |
| a test case: given an input, expect a result | test-plan |
| an unanswered question | design (Open Questions, QUES) |
| a background fact about a tool or environment (speed, limits, versions) | design |
| fits no row, or two rows equally well | `待定` — the user picks at step 6 |

Pick the most natural row when one is clearly better; use `待定` only for a real tie.
Requirement or behavior: a need or a limit that holds however the thing is built is prd; how one part
is made or works (its shape, size, direction) is design.

Seams or testing remarks already in the input go to design (Testing Decisions) or test-plan.
Do not design test seams yourself (ARD-G).

## 4. Pick the target feature (DSGN-D)

Find the existing `docs/features/<f>/` each item belongs to. If none fits, do not create a
directory: propose a working name, write it in the sort table, and have it confirmed in step 6 (SDD ARD-CH).
A repo with no `docs/features/` at all takes the same path: after step 6 confirms the name,
spec-write creates the first feature directory. If the human then says they do not want spec docs in this
repo, stop. Do not publish the spec as a tracker issue instead (ARD-M).

Do **not** decide new doc vs edit, which doc is the authority, or how to resolve a conflict —
spec-write does that in its own steps (DSGN-E, ARD-I).

## 5. Write the sort table (DSGN-F, ARD-J)

Path: `docs/features/<f>/raw/state/spec-ingest/<YYYY-MM-DD>-sort.md` (gitignored). `<f>` is the
feature's path below `docs/features/`, e.g. `skill-factory/features/pic-to-txt`; the date is today's. A table of
today is there already: add `-2`, `-3`, … to the new name; never overwrite one. Before the
feature is confirmed: `docs/state/spec-ingest-<working-name>/<YYYY-MM-DD>-sort.md` (the wayfinder map is
an issue in the tracker now, SDD ARD-CT).

The table must never be committed, and not every repo ignores these folders. In a git repo run
`git check-ignore <path>`. When it prints nothing, add the lines `docs/state/` and `docs/features/**/raw/` to the
file that `git rev-parse --git-path info/exclude` prints, and check again. Leave the repo's `.gitignore` alone.
Say "ignored by git" only when the check printed the path. When you may not change that file, write the table all
the same, go on, and tell the user in one line that git does not ignore it yet.

```markdown
# spec-ingest sort — <date>

Target feature: <f> | <working-name> (proposed, not confirmed)
Inputs: <chat range / file paths>
Rejected inputs: <input — reason> | none

| Item | Text | Source | Doc type | Target feature |
|---|---|---|---|---|
| I-1 | … | 用户 2026-11-20（会话 abcd1234） | prd | <f> |

UNKNOWN: I-n, …   ← items whose source is UNKNOWN
```

No target-file or action column. Permanent IDs (PRD-A …) are assigned by spec-write.

## 6. Confirm once (DSGN-H)

Show the table and ask one question: are the sorting and the feature name right? The user may give another
name, change a row's type or feature, delete rows, and settle `待定` rows. Do not ask for new facts. No confirmation →
stop; no spec doc is written (the sort table stays as a local draft).

## 7. Hand off to spec-write (DSGN-F)

Invoke the **spec-write** skill with: the sort table path, the target feature (or confirmed
name), the input list, and the UNKNOWN list. spec-write decides files, new vs edit, authority,
IDs, and keeps its ≤10 lines / ≤200 characters per edit rule.

## 8. Report (DSGN-I)

Items per doc type; docs spec-write created or changed; the UNKNOWN list; new QUES; rejected
inputs with reasons. spec-ingest opens no tracker issue (ARD-H) — for tickets run
**spec-ticket**.

## Hard rules

- Never write or edit a committed spec doc; only the sort table under `raw/` or `docs/state/`.
- Every item has a source or `UNKNOWN`.
- No interview, no invented content, no test-seam design.

## Testing

Fixtures and expected routing: `tests/fixture-notes.md` with `tests/expected-routing.md`, the same with `-2`, and
the chat `tests/fixture-3-chat.md` with `tests/expected-routing-3.md`.
Pass = ≥90% agreement on doc type and target feature (`待定` not counted wrong) plus the hard
rules exactly (ARD-L).
