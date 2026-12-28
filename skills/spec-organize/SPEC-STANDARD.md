# Spec Standard

**Authoritative spec:** this text itself. It is written in `${CLAUDE_PLUGIN_ROOT}/docs/features/spec-driven-development/features/document-standard/design/SPEC-STANDARD.md`; the file in `skills/spec-organize/` is a copy that `tools/build_spec_skills.py` makes. Edit only the first one, in a checkout of the-super-lab, then run the build; a change of a rule gets a row in the Change Log of `document-standard-design.md`. The reasons and the rejected options are in `document-standard-design.md` beside it (**DSGN-A–O**).

Some parts repeat a rule whose home is another design, so change that design first: **Research topics** (research-standard design); **Sub-problem ownership**, the five items of `Resources Needed` and what stops Downstream (pipeline design); the edit size under **Edits to existing prose**, when to add a decision, and what a plan that implements SDD includes (parent design DSGN-A, DSGN-B, DSGN-C).

Rules are **MUST** (a violation is a failure) or **NICE** (a reminder, never a failure). The split is ARD-BN. MUST in a heading covers the whole section, except what is marked NICE. A line of text that carries the mark MUST in brackets is one item of `must_registry.yaml`; only MUST rules go into it. A new rule needs that mark on its line, or the registry misses it.

In this file, an `ARD-`, `PRD-` or `TST-` id without a feature name belongs to the feature spec-driven-development, and a `DSGN-` id to document-standard. An old document that breaks a rule is reported and brought into line when it is next worked on; there is no migration of all old documents at once (ARD-CK).

## Committed types

`prd` | `design` | `impl-plan` | `test-plan` | `decision-history` | `how-to` — under `docs/features/<f>/`. Local only: `raw/**`, `.scratch/`, `docs/state/` (drafts before a feature is named). Wayfinder maps, tickets and handoff live in the private tracker, not in the repo (ARD-CT).

What each type holds: `prd` what to build and why; `design` how it works; `impl-plan` the tasks and their order; `test-plan` how the result is verified; `decision-history` every decision; `how-to` how to use and operate the result.

`report` — one incident (a production problem, a bug that needed an investigation): its cause, course and result, in one file. It stays local unless the user asks for that one to be committed (ARD-CU, document-standard DSGN-O).

A report is complete in one file; the feature needs no PRD and no design. Quote only the log lines that are used; the full log stays in `raw/evidence/`. On call, each problem is a sub-feature under the feature `on-call`, with a report of its own; the owner of the repository decides whether that folder is committed at all.

Research topics use five other types: `proposal` | `synthesis` | `judgment-log` | `monitoring-plan` | `verification` — see **Research topics** below (ARD-CM).

## Path & filename (MUST)

- Root: `docs/features/<f>/` (sub: `docs/features/<parent>/features/<sub>/`, frontmatter `feature` = **sub** slug). `<f>` is the feature name in lower case with hyphens, the same as in the filename. So the entry design of a sub-feature is `docs/features/<parent>/features/<sub>/design/<sub>-design.md`, a part of it is `<sub>-design-<noun>.md` beside it, and a note is `raw/research/<topic>.md` under the same root.
- **File names (MUST).** A committed document is in the folder of its type, and its name starts with `<f>-<type>`. The two exceptions are a file under `raw/` and a supporting file (below). Entry: `<f>-<type>.md` in `<type>/` directory. Parts: `<f>-prd-<noun>.md`, `<f>-design-<noun>.md`, `<f>-test-plan-<noun>.md`, `<f>-how-to-<noun>.md` (aspect noun); `<f>-impl-plan-<NN>-<phase>.md`, `<f>-decision-history-<NN>-<period>.md` (zero-padded sequence, ARD-G).
- `report`: `docs/features/<f>/report/<f>-report-<YYYY-MM-DD>-<name>.md`. No entry file and no parts; a feature may hold only reports. `docs/features/**/report/` is git-ignored; commit one with `git add -f`. The site and INDEX leave out the local ones; `python3 "${CLAUDE_PLUGIN_ROOT}/tools/build_sdd_site.py" --report <file>` makes a page beside one. That page is `<file>.page.html`, and it works for a report in another repository too.
- **Entry file (MUST, ARD-BQ).** All six types may split into parts. When a type has parts, the entry file `<f>-<type>.md` must exist and link to each part.
- Local drafts under `docs/features/<f>/raw/` need no frontmatter and no Change Log and are not in INDEX. Their names: `research/<topic>.md`, `review/<YYYY-MM-DD>-<reviewer>-<subject>.md`, `design/<YYYY-MM-DD>-<subject>.md`, `evidence/<YYYY-MM-DD>-<name>.md`, `discussion/<topic>.md` (optional), `state/state-<YYYY-MM-DD>.md` (at most 400 lines; SDD progress is in the tracker, not here) (document-standard DSGN-B).
- What each folder of `raw/` is for: `research/` raw research output, `review/` notes of an AI review, `design/` drafts that are not in the design yet, `evidence/` evidence and tool output, `discussion/` discussion notes, `state/` a snapshot to recover the context after a long conversation was compacted. When a conclusion from a draft goes into a committed document, write the conclusion there and link the draft; the sentence in the committed document has authority, not the draft.
- **Ignored paths (MUST).** `.gitignore`, or something equal to it, excludes `docs/features/**/raw/` (at every level, sub-features included), `docs/features/**/report/`, `docs/state/` and `.scratch/`. None of these files is in INDEX, except a `report` that was committed. A draft in `docs/state/` or `.scratch/` needs no frontmatter and no Change Log either; a local `report` has its frontmatter.
- **Never committed (MUST).** Committing a file from an ignored path is a failure, except a `report` that the user asked to commit.
- **Translation copies (MUST, ARD-AU).** A translation copy `<name>.<lang>.md` is local only, never committed. Its first lines say that `<name>.md` has authority. Its headings may be translated.
- In an old project, move `state/`, `research/` and `discussion/` from the feature root into `raw/`. Local tickets live outside the repository, in `~/.ww/tracker/<feature>/`.
- No committed `reference/` type. A supporting file is an .md in any `<type>/` folder of the feature, without a committed `type:` frontmatter, linked from a committed document of that feature (document-standard DSGN-B). When its content comes from one source, it is named after it (`<source>.md`). It has the line cap of the type whose folder it is in. Material from outside goes into a supporting file or into `raw/`. Figure SVG: `<doc-stem>-fig-<slug>.svg` next to the citing `.md` (ARD-CA).

## Frontmatter (MUST)

**Fields (MUST).** Every committed document starts with frontmatter: `feature`, `type` (one of the types above), `state` (`draft`|`final`), `final_date` (`YYYY-MM-DD`) when `final`.

Use **`health`**, not `status`. Optional: `spec_id`, `version`, `health` (`active`, `stale` or `deprecated`), `owner`, `last_verified`, and `audience` (`internal` or `external`, ARD-AL). These six are all the optional fields (document-standard DSGN-E).

`docs/INDEX.md`, `docs/book/**`, `CONTEXT.md` (the glossary of the domain) and `README.md` are not feature documents: they have no frontmatter and no Change Log, and only their links are checked. A supporting file (**Path & filename**) has no such frontmatter either and needs no Change Log.

## Required sections (MUST)

**Headings (MUST).** Every document has the headings of its type in the table below, except those marked optional: exact English heading text, unnumbered, `##` level. Never translate or rename a heading (`## 1. 概述` is a violation); sections may be added.

An optional section with nothing of its own to say is left out, heading included, in a document of any age (ARD-DY, ARD-EB); `Testing Decisions` stays when there is code to test and no test-plan. A required one that does not apply keeps its heading and one sentence that says why, or a link, except `Open Questions`: it keeps its table header even with no row, because `ww lead` reads it.

| Type | Required headings |
|---|---|
| `prd` | Overview, Goals and Success Metrics, Functional Requirements, Out of Scope, Resources Needed. Optional: User Stories |
| `design` | Problem Statement, Solution, Design, Out of Scope, Open Questions. Optional: User Stories, Implementation Decisions, Testing Decisions, Further Notes, Alternatives Considered, Drawbacks, Risks and Mitigations, Reversibility |
| `impl-plan` | Global Constraints, Acceptance Criteria, plus one `## IMPL-*` section per task |
| `test-plan` | Test Cases, Test Execution Order, Expected Pass Threshold |
| `decision-history` | Decision Log, Evidence Appendix |
| `report` | Summary, Timeline, Hypotheses, Root Cause, Fix, Prevention, Unknowns, Evidence Appendix (a Change Log is optional) |

`how-to`: Overview, Prerequisites, Steps, Verification (not mechanically checked).

`Resources Needed` of a `prd` states five items before Downstream starts: limits, preferences, time, resources and tools. An item that does not apply says `not apply`; none is left blank (pipeline PIPE-E-B).

A split design carries its sections in the entry file only; each part links back to the entry at its start and holds only its own piece (ARD-AV).

`Alternatives Considered` lists rejected options and why. `Drawbacks` and
`Risks and Mitigations` are separate: the first is what is bad about the chosen
design, the second is what can go wrong in use. `Open Questions` carries
the feature's questions, each with an owner; an answered one stays, marked (**Finished items stay**). `Reversibility` covers undo/return/rollback.
`Acceptance Criteria` is the done bar (KEP's Graduation Criteria, generalized).

In a `report`: Summary gives the problem, how long it lasted, the effect, the conclusion and how sure it is. Timeline has a sequence diagram in a Mermaid block, which the local page and an artifact made from it must be able to draw: a solid line was found, a dashed line is inferred, and the number on an arrow is that of the evidence row. Hypotheses is a table with ids `HYP-A` and, per row, confirmed, ruled out or not verified. Evidence rows have ids `EV-A`, written as in **Research topics**. Unknowns lists what could not be established and which sources were already checked (document-standard DSGN-O).

## impl-plan tasks (MUST)

**Dependencies and order (MUST).** Each `IMPL-*` has a `**Depends on:**` line and a `**Blocks:**` line, writing `none` when there is none, and a done line (`Verify:`; the Chinese forms: **Keywords** below). The two sides agree: if A blocks B, B depends on A. `Execution order` puts blocked work later (change the DB before the API that uses it).

High-priority unblocked work goes first; unblocked work can proceed in parallel. Read side before write side; when a partner port is not live, state the mock (ARD-AT).

**Status of a task (MUST, ARD-CY).** The first line under the heading of a new or touched `IMPL-*` is its status: `Status: todo` / `in progress` / `done <date> (<commit or PR>)`. Partly done is `in progress: <what is left>`; a task given up is `dropped <date> (<ARD>)`. Replace an old `现状：` sentence that says the same.

## test-plan results (MUST)

**Result of a case (MUST, ARD-CY).** A new or touched `TST-*` case has a result. In a table it is the last column, headed exactly `Result` or `结果` (an expected outcome gets another heading); a case that is a section of its own has a line `Result:`. The value is `not run`, `pass <date>`, `fail <date>: <reason>`, or `n/a: <reason>`. Write pass or fail only after the case was run, and pass only when every test of the case passed; judge by the pass condition of the case itself.

When the case or the behavior it covers changes, set it back to `not run`. When a case fails later, write `fail` and set its task back to `in progress`. Scores of an evaluation are not written here. The walter-worker dashboard counts these marks. `MON-*` and `VER-*` have none.

Each case names the automated test that runs it, or says it is done by hand and how. A change of behavior, a decision, a task or a test updates design, impl-plan and test-plan in the same PR (ARD-CZ). Every new behavior has at least one case. A change that only refactors or optimizes and leaves the behavior as it is needs no spec edit. A rename or a change of a name the design states updates the design in the same PR (**Chapter 2**, ARD-EG).

## Finished items stay (MUST, ARD-EH)

**What stays (MUST).** An item that is done, decided or given up stays where it is, and the mark after it says that it is finished, so a reader can skip it. It is never deleted or moved away because it is finished. An item is one thing that had to be done or decided; there are four kinds, and each uses the mark it already has:

| Item | Mark when finished | Where |
|---|---|---|
| `IMPL-*` task | `Status: done <date> (<commit or PR>)`; given up: `dropped <date> (<ARD>)` | first line under its heading (**impl-plan tasks**) |
| `TST-*` case | `pass <date>`; does not apply: `n/a: <reason>` | its result (**test-plan results**) |
| `QUES-*` question | the answer starts with `decided` (`已定`), then, if wanted, who decided and the date in brackets, then the answer: `decided (user 2026-12-25): no tiers` | the `Answer so far` cell |
| `ARD-*` decision | superseded: struck and linked to the new one; changed in part: a `**后来的修改。**` line | **Decision history** |

- An existing answer that starts with `resolved` (`已解决`) counts as decided and is left as it is.
- A step, a note or a run record inside a task or a case is not an item and gets no mark of its own.
- A document over its cap is split (**Size**); it is never shortened by cutting finished items.

## IDs (MUST)

**What has an id (MUST).** Each of these has a prefix-letter id: a requirement (`PRD-`), a design clause (`DSGN-`, in the pipeline design `PIPE-`), a decision (`ARD-`), a task (`IMPL-`), a test case (`TST-`), an open or postponed question (`QUES-`), and in a report a hypothesis (`HYP-`) and an evidence row (`EV-`). No bare numeric permanent IDs: `IMPL-1`, `TST-3`, `PRD-2`, `FR-3`, `D1` and `0001` are violations; use letters (`IMPL-A`, `TST-C`, `QUES-A`). `ids` reports only a known prefix with a number, such as `PRD-2`, not `FR-3`, `D1` or `0001`.

Open questions use `QUES-A`, not `OQ-1` or `QUES-1`. A cited passage that has no id of its own gets `REF-` plus three capital letters picked at random (`REF-KQT`; see **Citing instead of repeating**). The letters run `A` to `Z`, then `AA` to `AZ`, then `BA` and so on; a new id may be put between two existing ones (document-standard DSGN-F). A sub-clause may add one more letter (`DSGN-N-A`, `PIPE-E-A`), never a digit (`PIPE-E1` is a violation; ARD-BR). The architecture chapters of an overall design need no id; only the clauses that can be cited do (ARD-AC).

**An id never changes (MUST).** Once an id is written anywhere, it is immutable and never reused: no other letter, no other prefix, no corrected spelling, no renumbering, no merging of one item into another. The id of a dropped item is not given to another one. When a decision changes, the new one gets a new id, and the old one is treated as in **Decision history**; a requirement, clause, task or case that is rewritten in place keeps its id (**Edits to existing prose**).

**Old-to-new table (MUST, ARD-AP).** Ids move only when it cannot be avoided, for example to repair ids that break this rule, and an ARD records it. When ids move, keep an old-to-new table, and keep the old anchor above a renamed heading.

**Scope of an id (MUST).** IDs are unique within one feature and one doc type; cite another feature's id as `<feature>/<id>` or name the feature in the sentence. An id without a feature name means the feature of the document it stands in. A `REF-` id is the exception: it is unique in all of `docs/features/` and is cited without a feature name.

Every `PRD-*` id must be anchored in at least one design clause (TST-O).

## Keywords (MUST, ARD-EA)

**Either language (MUST).** A keyword that a script or a skill reads (a label at the start of a line, a table header, one of its fixed values) may be English or Chinese, in old and new documents alike. New text uses English by default, and that is a preference: the language of a keyword is never a finding, except for the header `Blocking` (English only) and the Chinese-only labels, both explained below the table. The pairs:

| Where | English | Chinese |
|---|---|---|
| Labels of tasks and cases | `Status`, `Depends on`, `Blocks`, `Verify`, `Result` | 状态、依赖、挡住、完成标准、结果 |
| Status of a task | `todo`, `in progress`, `done`, `dropped` | 未开始、进行中、已完成、不做 |
| Result of a case | `not run`, `pass`, `fail`, `n/a` | 未跑、通过、失败、不适用 |
| Dependencies of a decision | `Depends on`, `Dependency review`, `keep`, `change`, `drop` | 依赖、依赖复核、保留、改、作废 |
| Challenge of a decision | `Challenged`, `keep` | 复议、保留 |
| Other values | `none`, `yes`, `no` | 无、是、否 |
| Header of the open-questions table | `Question` | 问题 |

The colon stands inside the bold marks (`**依赖：**`, `**Depends on:**`), and `Verify` takes a half-width colon. A done line may also read `Done when:`. `**Challenged.**` (`**复议。**`) ends with a full stop.

Two things have one form only. The header `Blocking` of the open-questions table is English everywhere, because `ww lead` (the walter-worker command that reads that table before work starts) reads no other word. The labels of **Research topics**, the `子问题归属` table and the handoff template are Chinese, because the scripts and skills that read them are.

## Edits to existing prose (MUST)

**Current rule only (MUST, ARD-BM, ARD-AS).** Body text states the current rule only. When a sentence no longer holds, rewrite it and link the ARD that changed it. Strikethrough appears **only** in decision-history (a superseded row, struck and linked to the new ARD), and in a research feature's judgment-log and the evidence files in its folder (ARD-CM, ARD-CO). Older body wording lives in git history. A typo is fixed in place.

Text between a line `<!-- PROTECTED -->` and a line `<!-- END PROTECTED -->` is never changed, by any tool in any mode.

Edit size (a MUST, but Unverified — PRD-I: spec-write enforces it, it is not in must_registry) for AI edits under `docs/`: at most 10 lines **and** at most 200 characters per edit to an existing file, both limits at once; Mermaid flowchart code is outside this limit, and changing one flowchart is one edit; creating a new file is exempt (content moved out of an existing file counts as an edit) but still meets **Size** (ARD-CE); a larger change is split into several edits; when you judge that it is better made in one go, for example because splitting would make it harder to follow, ask for an exception: say what changes, about how many lines, and why not split; make the change only after the human agrees, and say in that document's Change Log row that it was an exception (parent design DSGN-A, ARD-ED). Content edits go through spec-write; spec-organize Lint may fix format-class MUST violations directly, under the same cap (ARD-BV). Lint only reports a dead link; spec-write repairs it (PRD-V).

## Concise (MUST, ARD-DY, ARD-EB, ARD-EE)

**Say it once, and only what matters (MUST).** These points hold for text of any age: old text has no exemption (ARD-EB).

- State a fact once, in the document that has authority over it, and cite it from the others (**Citing instead of repeating**, below). A design states a skill's behavior and limits; commands, prompt text and operating detail stay in `SKILL.md`. A repeat that another rule asks for is fine; the list is under **Citing instead of repeating**.
- Leave out a sentence that would not change what a maintainer does.
- A flowchart is not redundant: a skill's `## Flow` shows every step and every branch, and is never left out or cut down to save words (ARD-EE).
- Ask what happens on empty input, when everything fails and when a run is stopped; what no rule answers is an Open Question.
- Never leave out, to save words: L1 content (**Levels of content**), a reason or a rejected option, a source or `UNKNOWN`, the explanation of a term, a `not apply` that another rule asks for, or a finished item and its mark (**Finished items stay**).

## Citing instead of repeating (MUST)

**Write once, cite elsewhere (MUST, ARD-EF).** A statement is written once, at its home. Everywhere else it is cited. The points below say how.

- **An item with an id** (a requirement, a design clause, a decision, a task, a test case, an open question): write its id and a relative link beside it, for example `[ARD-EB](../decision-history/<f>-decision-history.md#ard-eb)`. Link to the anchor when the home has one, otherwise to the file. The link is required where the id stands in place of the rule ("see X", "as X says"). An id in brackets after a rule that is written out in full, an id in a `Depends on`, `Blocks` or `Verify` line, and an id in a Change Log row may stay bare; the site adds the link. To cite a whole file, for example a piece of evidence, link to the file; it needs no id.
- **A passage without an id:** give it a `REF-` id. Above the passage write the anchor on a line of its own, with an empty line above and below it: `<a id="ref-kqt"></a>`. Cite it as `[REF-KQT](<relative path>#ref-kqt)`. The home shows no id. The passage runs to the next empty line. A table row, a list item or a flowchart node cannot carry the anchor: cite the numbered item around it, or first move the sentence into a paragraph of its own. Pick the three letters at random and check that `grep -rn 'id="ref-kqt"' docs/features` finds nothing. Rewording the home without changing its meaning keeps the id.
- **One short sentence may stay** beside the citation and say what the rule is about, for the human reader. Per citation it may carry one value of the home: one number with its unit, one date, one name, or one threshold (a number with a comparison, "more than three months"). Write the value exactly as the home writes it, never as a vague word ("after the period"). A plain-word condition that makes the sentence true may stand with it ("more than three months old and not cited"). A second value, an exception or a list stands only at the home; when the sentence would mislead without them, leave the sentence out and cite only. The reason for this item and for this whole section: accuracy comes before saving words. Whether the reader, a person or an agent, gets the rule right matters more than a shorter text.
- **Cite in the document that relies on the rule.** A citation that stands only in a README, an index or another document is not enough: a reader who opens only this document never sees it. This means a rule that is specific to this feature or this document and that a person who edits the document must follow; the rules of this standard are not cited in every document.
- **Cite only between files that will stay together**, by relative path. Documents inside `docs/features/` cite each other. A spec never links into a skill's files (a markdown link; a path in backticks that says where something lives is fine), and a skill never cites the spec in place of a rule it needs: the two will not stay in one place, and when the cited file is gone the whole rule is gone. What both sides need is written out on both sides, and that is not a repeat. Where both sides need a whole file, it is written once in the spec, and a script copies it into the skill: the copy is complete by itself, nobody edits it, and a check fails when the two differ (ARD-EL). This file is such a file. A line that names a skill file's design for the person who changes it (`Spec:`, `Authoritative spec:`, `Contract authority:`), and a spec id in brackets after a rule that is written out in full, are not citations in this sense. Before you write a citation, ask whether the two files will stay together; if they will not, write the text out.
- **Inside one skill's folder** the same holds: a rule is written once and cited. How a skill cites, in its own folder and outside it, is written in `${CLAUDE_PLUGIN_ROOT}/CONVENTIONS.md`, Citing.
- Still fine as repeats: a Decision Log row and its appendix entry, the body and its ARD, a PRD requirement and the design clause that carries it out (the PRD says in one sentence what is wanted; values and conditions stand in the design), a name explained once in each document (**Readability**), text inside a figure or a flowchart, a copy that a script makes, and the parts of this file that repeat another design (named at its start). A repeat that another rule asks for is fine too.

The `refs` check reports a `REF-` id with two homes, an anchor that does not stand on a line of its own with an empty line above and below it, a `REF-` id written without a link, a link whose anchor does not match its id or does not lead to the home, a cited id that has no home, and a link from a spec into a skill's files.

## Readability (MUST)

**The reader (MUST, PRD-M).** An undergraduate programmer who reads only this one document and the glossary must understand it (ARD-BO; tested by TST-V).

- Write complete sentences. A keyword list, a chain of arrows (`A → B → fails`), or a cell full of abbreviations is not a sentence.
- Explain every term or abbreviation at first use, or link it to the glossary. The glossary lives in one place: the parent design's appendix (`#glossary`). Add new terms there. A feature with no parent needs no glossary; it may keep one in its own design, and a link to that one counts (ARD-DZ).
- A name the author coined (a short name for a rule, a group or a source) and a trade word copied from the input are explained in **every** document that uses them, at the first use there; when that is in a table, a list or a diagram, in a line before it. The parent design's glossary counts; an explanation in any other document does not, and saying it again is not a repeat (ARD-DZ; text of any age, ARD-EB).
- Body text may mix Chinese and English when it reads smoothly; an author's own words (such as a Problem Statement) keep their voice. Required headings and IDs stay English (ARD-BS).
- **The word spec (MUST, ARD-DN).** These documents are called "spec", never by the Chinese word for it (its first character is 「规」, its second 「格」; checked by `wording`, in the-super-lab only: the markdown under `docs/features/` and in the skill folders).
- NICE (ARD-BN): prefer the plain word over the coined one. If a sentence needs an ID to make sense, say in words what the ID means the first time.

## Open questions (MUST)

**One tracker (MUST).** One tracker per feature: the table under `## Open Questions` in the entry design `<f>-design.md` (a research feature: its entry synthesis). Other docs link to it, never copy it (ARD-AO). Each entry: `QUES-` plus a letter, the question, the answer so far, the owner, and **blocking** yes/no (ARD-AG), under the header `ID | Question | Answer so far | Owner | Blocking` (ARD-EA).

A blocking open question stops Downstream, the phase that writes the test-plan and the impl-plan from the design (pipeline PIPE-E-A). A citation's open/closed status matches the tracker (ARD-BC).

The tracker table is never in a design part, a supporting file or another document type: spec-ticket refuses to open tickets while a `QUES-*` row is blocking, and it reads only the entry file (ARD-DJ).

## Sub-problem ownership (MUST, PRD-L / PIPE-L)

A design for a feature with sub-problems carries a `子问题归属` table:
`| 子问题 | 归属 | 依据 |`. Owner is one of `AI 查`, `人决定`, `AI 查完人决定`;
evidence is a `raw/` path, a URL, an `ARD-*` id, or `UNKNOWN` as long as nothing
was found; never a guess. The answer to the same question in Open Questions may say
that the user has not given it: that cell holds the answer, this one the evidence,
so the two do not disagree. A pure standard/orchestration design may state not apply.
The AI must add rows for blind spots and risks the human did not ask about (PIPE-L).
If every tracker row has Owner and Evidence, the design may link the tracker instead (ARD-AY).
spec-review reports a conclusion without evidence, and a guess written as a fact where `UNKNOWN` belongs.

## Decision history (MUST)

A decision-history is the index and the text of all decisions. It is not a summary of the PRD or the design. Add an entry only for a direction that already holds or that has changed, or must change, existing work, for a decision made by others that the team needs to see, and for a rename, a clash of names or a superseded decision. The AI adds no entry by default; when unsure, it asks the human (parent design DSGN-B).

**The Log (MUST, ARD-AX).** Log: `ID | Date | Decision` (optional 4th column `Ready`; no Status, no Supersedes column), newest first.

**An entry for each decision (MUST).** Each ARD has an Evidence Appendix entry under a heading with the same id as the row (`### ARD-A`, or `### ARD-A — <title>`). It gives the reason and, when other ways were considered, which ones were rejected and why.

Supersede: ~~strike~~ the old row + link to the new **ARD**; old rows stay. The new decision is written out in full under a new id, at the top of the Log. When most or all of an old decision no longer holds, strike the whole row and restate the parts that still hold in the new ARD. When a new ARD changes only a sentence or two of an old one, or adds one exception to it, do not strike: the new ARD says which sentence it changes, and the old ARD's appendix entry gets a last line `**后来的修改。**` pointing to the new one (document-standard DSGN-J, ARD-CR). When a decision-history is split into parts, ids stay unique in the feature, a new decision goes on top of the Log of the current part, and the older parts stay, linked to each other (document-standard DSGN-J).

Dependencies (NICE, document-standard DSGN-J, ARD-DO): the appendix entry of a decision dated 2026-12-27 or later has a line `**Depends on:** ARD-X, other-feature/ARD-Y`, or `none`; an older entry may have one. Every id on that line counts as a dependency, so write no other id there. When a decision is struck, or its text differs from git HEAD, `decision_deps` names every decision that rests on it, directly or through others, until that decision's own entry records what the human chose: `**Dependency review:** ARD-X <date> keep: <reason>` (or `change`, `drop`). `drop` also means striking the row. A recorded review ends the reminder; when that decision changes again, a new review is needed. After `keep` the script does not look at what rests on this decision; after `change` or `drop` it names those too. Adding only a `Depends on` or a `Dependency review` line does not count as a change, and decisions written in the same change are not named. A research feature's judgment-log takes neither line. It shows as NICE in `run_spec_checks.py` and, when the commit contains a decision-history, as a warning from the `commit-msg` hook, which never stops the commit.

Challenge (MUST, document-standard DSGN-J, ARD-EC): when the AI has evidence that a point decided with a reason is wrong, it asks the human once more, keep or change; wanting another way is not evidence. Kept: the decision's appendix entry gets a line `**Challenged.** <date>: <what the AI said is wrong>. keep: <the human's reason>` (`**复议。**`, `保留：`); a point that has no ARD yet gets one first.

The same argument is not raised again; only new evidence reopens it. Changed: a new ARD, written as above, whose reason names the challenge. A `Challenged` line alone does not count as a change to the decision. A research feature's judgment-log takes no such line: an objection to a judgment goes into its counter-evidence and limits (§Research topics).

## Size (MUST)

**Caps (MUST, PRD-D).** The most lines a document may have: `prd` 800, `design` 1,000, `impl-plan` 1,000, `test-plan` 800, `how-to` 600, `report` 800. `decision-history` and files under `raw/` have no cap. Frontmatter and Change Log count. A document over its cap is a failure.

NICE, a usual length in lines: `prd` 150–400, `design` 200–500 (an overall architecture 500–900), `impl-plan` 100–500, `test-plan` 200–600, `how-to` 100–350, `report` 100–400, a file under `raw/` at most 2,000.

What does not count: a Mermaid flowchart block, fences included (ARD-DH). It opens with exactly ```` ```mermaid ````, closes with ```` ``` ````, and its first line that is neither blank nor starts with `%%` begins with `flowchart` or `graph`. Other Mermaid diagrams, a flowchart quoted inside another code block and a block that never closes all count. The table lines under the first `## Open Questions` heading are not counted either (ARD-DJ).

**Over the cap (MUST).** First compress struck content (below), then trim as **Levels of content** says; never delete **L1** to fit. If the document is still over, split it along a boundary (business area, domain, owner, life cycle or period), never by line count, with an entry file that links each part (**Path & filename**). Entries of a `decision-history` are not deleted; it is only split.

Struck decision-log rows and their appendix entries are kept. When a document must shrink, they are compressed first, for example to one line with a link to the new decision (ARD-CL).

## Levels of content (MUST, ARD-H)

**L1 is never deleted (MUST).** L1 is what decides: requirements, business rules, behavior, interface contracts, the data model, invariants, constraints, state transitions, interaction with the outside, error handling, security, authorization and permission rules, performance guarantees that were explicitly specified, architecture boundaries, what is out of scope, assumptions, compatibility and migration constraints, open questions.

L2 is the reasons. L3 is the rejected options. L4 is excerpts, raw output and examples; a fact that already stands elsewhere is L4 too, and only a link to it stays. A document that is too long loses L4 first, then L3, and then L2 is compressed. A finished item and its mark are not trimmed (**Finished items stay**), and neither is a rejected option that is recorded nowhere else.

## INDEX / book (MUST)

The committed documents are the only source; INDEX and the site are derived from them and hold no decision of their own.

- `docs/INDEX.md` is brought up to date after a committed document was created, moved, renamed or deleted; it is a generated file, not one that is kept by hand line by line over time. It lists committed documents only, sub-features included, never `raw/` or `.scratch/`, grouped by feature and in the order prd, design, impl-plan, test-plan, decision-history, with links relative to `docs/`.
- **INDEX is complete (MUST).** No orphan and no dead link: a document that INDEX does not list is an orphan, and an entry whose file is gone is a dead link.
- **Links open (MUST, ARD-AP).** No document has a dead link or a dead anchor. A link into `raw/` is not a dead link, even though `raw/` is never committed (ARD-BW).
- **Rebuild before the commit (MUST, ARD-CF).** Before a commit that changes markdown under `docs/features/`, regenerate INDEX and the pages, for a draft as for a final document, so that committed HTML matches the markdown.
- **INDEX, pages and navigation agree (MUST).** The pages are in `docs/book/html/`, with the same folders as `docs/features/` (ARD-BF). How the site orders its navigation is implementation, but it must not contradict the feature tree or INDEX (**DSGN-D**).

## Name collisions, merging, Change Log, plans (MUST)

**Compare names first (MUST).** Before creating a feature or file, compare its name with existing ones. Names clash when they are equal after upper and lower case and signs are unified (`Payment`, `payment`), when all the words of one name, split at the hyphens, are in the other (`auth`, `auth-service`), when they differ only in number (`doc`, `docs`) or by a common abbreviation (`auth`, `authentication`), or when at most two characters differ (`payment-api`, `payments-api`).

Same business area: merge into one feature and split its design by aspect. Different areas that are easy to confuse: rename both and record it in the decision-history. Two files of one feature: give the part a more exact noun, or rename the feature. A rename is a decision: log it, never do it silently, and update every link to the old name (document-standard DSGN-K).

**Merging (MUST).** Merging documents keeps every decision.

**Change Log (MUST).** The Change Log is the last section and is append-only: old rows are not changed.

**Version of a document (MUST, ARD-DN).** The Change Log has a Version column, and a new row is `MAJOR.MINOR.PATCH` and higher than the row before it; the document's version is the last row's. Which part to raise:

| Part | When | Example |
|---|---|---|
| MAJOR | a requirement changed or was removed, so that what was built to the old version no longer conforms, or a decision was superseded | a requirement is deleted |
| MINOR | only added, the old still holds | a new requirement, design rule or test case |
| PATCH | same meaning | a typo, a link, a clearer sentence, a test result |

- The parts after the raised one go back to 0; a change of several kinds takes the highest.
- While `0.y.z` (not final) a changed requirement raises MINOR; the edit that sets `state: final` is `1.0.0`.
- Old two-part rows stay and count as `X.Y.0`; the row after one has three parts.
- A log whose rows are all older than 2026-12-27 needs no column yet; its next edit adds it. Rows from before this rule have `—`; the row that adds the column is `0.1.0` (`1.0.0` in a final document).
- The frontmatter `version` of the parent PRD is the skill bundle's build number, not this one.
- `change_log` checks the form and the order of rows from 2026-12-27 on and of every three-part row, and reports such a row in a log without the column. It cannot tell which part should have been raised: the writer judges that, and spec-review checks it.

A plan that implements SDD or the document standard includes both the skill edits and the entries in the CLAUDE layer, the instruction files the AI reads in every session (`~/.claude/CLAUDE.md`, and the project's `CLAUDE.md` and `CLAUDE.local.md`); both carry the same rules (parent DSGN-C).

## Conflicts (MUST)

**Report, never pick a side (MUST).** When two documents, or a spec and the code, disagree: detect, then report, then ask; never silently change one of them, and never silently pick the spec side or the code side (**DSGN-G**).

Authority goes by concern, not to one source:

| Concern | Authority |
|---|---|
| intended behavior | the feature's design |
| interface contract | its machine-readable file (OpenAPI, protobuf, GraphQL, JSON Schema) |
| database structure | the migration or schema file |
| current implementation | the code |
| executable verification | the tests |

A passing test is no requirement. A document whose `state` is `final` is only maintained, not rewritten as a whole, unless a human agreed to an exception (ARD-ED).

Multi-person decisions: the later decision-history entry wins; if the order is unclear, ask the user (PRD-F).

## Figures (MUST, ARD-CA)

**Nothing only in a figure (MUST).** A figure states no fact that prose does not state, and never contradicts prose; L1 text never lives only in a figure. spec-review reports a break at severity 3 and names the SVG file.

The SVG is static (no script); its file name and place are in Path & filename. A `report` draws its sequence diagram in a Mermaid block instead (ARD-CU). In a design's `## Flow` section the Mermaid flowchart is the text: the section may hold figures only, and they may state steps and branches that prose does not repeat; the limits of 9 nodes and 12 edges do not apply there, and a flowchart that contradicts prose elsewhere is still an error (ARD-DI).

## Research topics (MUST, ARD-CM, ARD-CO)

**Authoritative spec:** `${CLAUDE_PLUGIN_ROOT}/docs/features/spec-driven-development/features/research-standard/design/research-standard-design.md` (**DSGN-A–I**). A topic is research when it delivers knowledge and judgment about a question, not a built system; the human decides this when confirming the feature name. Topics that end in doing something (build a shed, book a trip, buy a phone) keep the software types. A feature uses one set of type names, never both.

| Research type | Follows the rules of | ID prefix | Required headings |
|---|---|---|---|
| `proposal` | `prd` | `RQ-` | Overview, Research Questions, Goals and Success Metrics, Constraints, Out of Scope, Resources Needed (the five items, as in a prd: **Required sections**) |
| `synthesis` | `design` | `SYN-` | Summary, Background, Method, Analysis, Conclusions, Limitations, Open Questions |
| `judgment-log` | `decision-history` | `KJ-` | Judgment Log, Evidence Appendix |
| `monitoring-plan` | `impl-plan` | `MON-` | Schedule, plus one `## MON-*` section per item |
| `verification` | `test-plan` | `VER-` | Verification Schedule, Verification Log, Follow-up |

- **Paths.** `docs/features/<f>/<type>/<f>-<type>.md`. Parts: `<f>-proposal-<noun>.md`, `<f>-synthesis-<noun>.md`; `judgment-log`, `monitoring-plan` and `verification` parts use `<NN>-<period>`. Caps: proposal 800, synthesis 1000, monitoring-plan 1000, verification 800; judgment-log has none.
- **Evidence.** Committed evidence is a supporting file `judgment-log/evidence-<topic>.md`: one `EV-*` row per item with source, a `来源级别` column, URL or `raw/` path, retrieval date, and a summary in your own words. A row records facts only; a judgment goes to judgment-log. `来源级别` is exactly `原文` (you opened the page published by the party that said it), `转述` (someone else's retelling, including aggregators and search snippets) or `百科` (a many-editor compilation such as Wikipedia). No full copies of articles. `EV-*` ids are unique in the feature. `raw/` stays local. A `支持的判断` column is optional and not authoritative: which judgment uses which evidence is stated only in each `KJ-*` basis.
- **Correcting evidence.** When a row disagrees with its source, do not rewrite the summary: strike it, write 「已被 `EV-*` 取代」 in the same cell, and add a new row. Typos and dead URLs may be fixed in place. Strikethrough is allowed in the evidence file as in judgment-log. A struck row is no longer cited as basis.
- **Judgments.** The Judgment Log table is `ID | Date | Judgment`, newest first. Each `KJ-*` appendix entry gives basis (`EV-*`, or `UNKNOWN`), counter-evidence, limits, confidence, what would overturn it, and a `- 确认：` line (each item on its own line starting with its label, e.g. `- 依据：`): who confirmed it and the date (`用户 2026-11-27`), or `待确认` when the AI wrote it and no human has confirmed it yet (an AI-assigned confidence the human has not seen is also `待确认`). While any judgment is `待确认`, neither the judgment-log nor the synthesis may be `state: final`. Supersede as in decision-history: strike the row and link the new `KJ-*`.
- **Synthesis.** Answers by research question are authoritative in synthesis; single judgments and predictions are authoritative in judgment-log. Every `RQ-*` appears in Conclusions. Method states this study's sources and standards and carries the ownership table.
- **Predictions.** A prediction is written once, as a `KJ-*`. Its appendix entry adds two lines: `- 到期日：` with a full date (`2026-12-31`) and `- 什么结果算错：` with an outcome that can be checked objectively on that date (an event, a number; not 「偏软」 or 「明显加大」; no date later than the due date). Every prediction has a `MON-*` whose `**关联：**` names it; a sub-study's prediction may be watched by the parent study's monitoring-plan, written as 「<sub-study> 的 KJ-X」. A `MON-*` item has `**触发：**`, `**关联：**` (the `KJ-*`, or 无) and `**完成标准：**`; it has no 依赖/挡住 lines. At the due date a `VER-*` records the date checked, the `KJ-*` checked, and holds, fails, or cannot tell yet; the human confirms the result, and cannot-tell-yet gets a new `MON-*` with the next date. A failed prediction gets a new `KJ-*`, a rewritten synthesis passage, and a Follow-up entry.
- **Review results.** Devil's-advocate and content-review reports go to `raw/review/` and are not committed. What the human accepts is written straight into the judgment's counter-evidence and limits, and new facts become evidence rows. Body text states the current position only: no dated notes such as 「2026-11-26 核对：」; what changed when goes to the Change Log. Proposals still waiting for a human stay in the report, with one Open Questions row in the synthesis.
- **Completeness.** A research feature needs proposal, synthesis and judgment-log. monitoring-plan is needed only when there are predictions or dated follow-up work, verification only when there are predictions, and the evidence file as soon as a judgment cites evidence. A research feature below another one is checked only for the documents it has.
- **Details.** A tool written for a study is a feature of its own. L1 of a study is the research questions, the constraints, the conclusions, the `KJ-*` rows and the `EV-*` rows they cite. Evidence without a URL and without a `raw/` path is no evidence; a short quote is allowed; split a long evidence file by topic. A basis may give a range (`EV-C` to `EV-F`, both ids in full), and every row in it counts as cited. An `RQ-*` without an answer says so in Conclusions, and a conclusion is cited by its `RQ-*`. Analysis links each step to its `KJ-*` and has `SYN-*` sections. When a prediction is written, its `MON-*` and its row in Verification Schedule are written too; the due date in the `KJ-*` has authority, the dates elsewhere are an index. Whoever continues the study first looks for due items in Schedule. When synthesis and judgment-log disagree, report it and ask.

Where this section contradicts a rule for software types, this section wins for a research topic. Rules this section does not state come from the software type in the second column.

## Chapter 1 — Path, permission, scope

**spec-write** may create or edit committed spec markdown. **spec-review** reports only. Paths and filenames follow **Path & filename** above. One fact has one home; other docs cite it (**Citing instead of repeating**). Before editing, list every doc that states the same fact and change those to citations.

## Chapter 2 — What to write, what to skip, how to say it

Write behavior, contracts, invariants, constraints, error semantics, state transitions, interaction with the outside, and architecture boundaries, diagrams included. Levels L1–L4 are in **Levels of content**: never delete L1.

**How much code detail a design holds (document-standard DSGN-H, ARD-EG).** Write a design or a PRD down to the level at which a reader understands the design without opening the code, and no deeper.

In, six kinds:

- an interface between parts or to the outside: its name, what goes in, what comes out;
- the data model and its schema: entities, fields and their types, relations, constraints;
- the names of the methods on an interface (the ones another part calls), with parameters and result;
- error codes: which exist, when each occurs, what the caller does;
- an API contract: path or command, request and response fields, status or exit codes;
- keywords that a script or a skill reads: config keys, labels, fixed values.

Out: class hierarchies, private methods and internal helper functions, local variables, the body of an algorithm (the steps inside a method), pseudocode, code listings, framework internals.

The test: take the sentence out. If a reader still understands how the parts divide the work, how they call each other, what the data looks like and what happens on an error, leave it out. A name that only one part uses and no other part sees is out.

Other types: an impl-plan may name the files and functions to change, and a test-plan names the test function that runs each case (ARD-CZ); neither holds code listings.

Where a machine-readable contract or schema file exists (an OpenAPI file, a migration), it has authority over the field-by-field definition (**Conflicts**): still write the design to this level, link the file, and do not copy it whole.

A name the design states (an interface, a method on it, a field, an error code) is part of the design: when it is renamed or changes meaning, the design changes in the same PR. Renaming anything else needs no spec edit.

Required headings stay English and unnumbered. Numbered headings are only for an ordered procedure; the one exception is the author's own numbered subheadings under Problem Statement (ARD-BS, which restates ARD-AW). Expression form is `${CLAUDE_PLUGIN_ROOT}/skills/spec-html-standard/SPEC-PRESENTATION.md`.

## Chapter 3 — Evidence, citation, reference, commit

**Evidence (MUST).** A conclusion is stated in the committed document and cites a `raw/` path, a URL, an `ARD-*` id, or a commit. A `raw/` path alone is valid evidence, even though other readers cannot open it (ARD-BW). If the fact was not found, write `UNKNOWN`. Do not guess (pipeline PIPE-L).

**Lines of code (MUST, ARD-AQ).** A `file:line` citation names the commit.

An external gold is a manifest only, never a copy of someone else's spec (ARD-BD).

## NICE rules (reminders, not failures — ARD-BN)

- Each section may say which artifact is authoritative for its facts (ARD-AL, second half).
- Step numbers are positions, not permanent ids; a task names the step range it implements (ARD-AM).
- Readiness may be written in the decision row; rows may be revised in place; group open items by owner (ARD-AN).
- An invariant is a table, not a slogan (ARD-AR).
- A §N link lands on N or its parent or child; step ranges do not overlap (ARD-AZ).
- A hand-maintained HTML changelog has a row for every markdown Change Log date (ARD-BA).
- Tracker counts, the total and the count per status, match the rows (ARD-BB).
- ≤9 nodes and ≤12 edges per figure; diagram-design default fonts and skin; the number of steps in a figure matches the section it stands in (ARD-CA).
- The boundaries of a document make sense: when a narrow question needs the whole design, cut it differently.
- The script only gives a reminder when an entry design has no open-questions table; the table is still required (**Required sections**).
- Heading levels do not skip; terms match `CONTEXT.md`; `last_verified` is recent.
- A new decision names the decisions it rests on, and a named dependent records its outcome — see **Decision history** (ARD-DO).
