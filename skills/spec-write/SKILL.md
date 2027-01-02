---
name: spec-write
description: |
  Use when the user wants to do spec work of any kind: start a new spec, write
  up material that is at hand, finish a draft, or edit committed feature spec
  markdown — PRD, design, impl-plan, test-plan, decision-history — under
  docs/features/ - "write a spec for X", "where do I start with the spec",
  "add this to the design", 写个 spec, 改一下设计文档, spec 从哪里开始写. Spec
  work starts here: load it first, before you open a file or run a command,
  also when you do not know which SDD skill comes first. Read
  SPEC-STANDARD.md, SPEC-PRESENTATION.md, and SPEC-HTML-STANDARD.md first.
  Decide new document or which existing documents to edit. Write so an
  undergraduate can read it. Before a commit it asks whether to review and,
  on yes, runs spec-review itself. HTML is one site: a directory of features,
  and inside a feature the left column is that feature's directory.
license: MIT
compatibility: claude-code,opencode,codex
metadata:
  triggers:
    - write spec
    - edit spec
    - draft prd
    - draft design
    - append decision
    - spec write
    - start spec
    - new spec
    - where do I start with a spec
  spec_bundle_version: "1.0.102"
  spec_built_at: "2026-12-28"
  spec_git_sha: "cd50187a"
---
<!-- SPEC-BUNDLE-START -->
> **SDD spec bundle** `1.0.102` · built 2026-12-28 · git `cd50187a`
<!-- SPEC-BUNDLE-END -->

# spec-write

This skill writes and edits the committed spec documents under `docs/features/`. All spec work starts here.

Spec: `${CLAUDE_PLUGIN_ROOT}/docs/features/skill-factory/features/spec-write/design/spec-write-design.md` (flow diagrams: its `Flow` section). To change this skill, change the spec first, then this file. `${CLAUDE_PLUGIN_ROOT}` is the package root supplied by Claude Code. In Codex, resolve this installed SKILL.md through symlinks and use the parent of its `skills` directory in every command. For a loose copy use the matching source checkout. Read `${CLAUDE_PLUGIN_ROOT}/CONVENTIONS.md`, Client workflow and Offline, before starting.

Contract: `${CLAUDE_PLUGIN_ROOT}/docs/features/skill-factory/features/spec-write/design/spec-write-design.md` (DSGN-A) — if this body and the contract disagree, the contract wins.

## When to Use

- Starting spec work of any kind, also when you do not know which SDD skill comes first
- Creating or changing a PRD, design, impl-plan, test-plan or decision-history

## When NOT to Use

- A review with no edit in hand: call **spec-review** directly. The review before a commit is step 14.

What the other SDD skills do: `${CLAUDE_PLUGIN_ROOT}/skills/SDD-DELIVERABLES.md`.

## The scripts

`python3 "${CLAUDE_PLUGIN_ROOT}/tools/spec.py" <command>` writes everything that has a fixed form: files, ids, links, versions, marks and decisions. The steps below call it `spec.py`; `--help` shows each form. Run every script from the repository whose spec you write; in a checkout of the-super-lab, run its own `tools/` (ARD-DU).

- Names, reasons and answers come from the user. Never make one up because a script asks for it.
- When a script refuses, do what its message says; never write the same thing by hand to get round it.
- When a script is missing or cannot run, read the whole `SPEC-STANDARD.md`, write the form by hand, and tell the user.

## Example Domains

- **盖 shed**: one edit adds `PRD-A`, the permit limit; its ownership row is `许可 | 人决定 | ARD-A`. Nobody looked up the setback distance, so it is `UNKNOWN`.
- **北京旅游**: the budget drops later, so a new ARD supersedes the old one, and the PRD gets the new number with a link to it. A hotel price without a source is never invented.
- **数学题**: a lemma without a source is `UNKNOWN`, and the word "lemma" is explained at its first use.
- **股票**: a research topic. A judgment rests on an evidence row with the URL of the filing and the retrieval date; "which fiscal year?" is `QUES-A`, with an owner.

## Process

0. **Start here (ARD-EI).** Find where the work stands from three places: the checkout's `AGENTS.local.md` or `CLAUDE.local.md` (does it name a feature; `${CLAUDE_PLUGIN_ROOT}/CONVENTIONS.md`, Project Files), the documents under `docs/features/<f>/`, and what the user brought (conclusions in this chat, local files, a draft). Tell the user in at most three lines: where the work stands, what this run does, and what comes after it. Then go on without waiting for an answer; ask only for what those three places do not say. Go by the first case that fits:
   - **No feature yet** (that file names none, or the feature has no directory): settle with the user which feature the work belongs to. Where walter-worker is installed, set it with `ww feature activate <f> -p <checkout>` (a new name: add `--create`) before a script writes a file. Then step 1. Make no feature directory before the human has confirmed its name and split.
   - **Material at hand but no document** (conclusions in this chat, or in local md, pdf or txt files, that spec-ingest has not sorted yet): load `spec-ingest`. It hands its sort table back to this skill; then step 1, and do not call it again for that table.
   - **A draft to finish:** step 1.
   - **A committed document to change:** step 1.
   - **Written and waiting for review:** step 14.

   What comes after is usually the review and then the commit. After an impl-plan is reviewed and committed, `spec-ticket` opens the tickets: name it, do not run it unasked.
1. Find where this work is tracked (ARD-CT): run `python3 "${CLAUDE_PLUGIN_ROOT}/tools/sdd_tracker.py" resume --goal "<goal>"`. Leave `--goal` out when the user only asks where things stand, because it registers this branch. Go on from the handoff it prints, do not take a ticket that another session holds, and keep the `Tracker:` line for the commit message. A feature without a record has no such line yet: take it from `claim`, or run `resume` again, once the map or the ticket exists.
   - It names Jira, or refuses: load **spec-ticket** and follow its `resume`. With `offline: true` (`${CLAUDE_PLUGIN_ROOT}/CONVENTIONS.md`, Offline) and a tracker on GitHub, skip this step and tell the user.
   - Open decisions, which means questions that need an interview, research or a prototype beyond this chat: load **wayfinder**, which creates or reads the map issue of the feature.
   - Clear small work: **spec-ticket** opens one ticket. Ask the few questions that remain before you write, one at a time, with the interview method of the `research` skill.
2. Read `${CLAUDE_PLUGIN_ROOT}/skills/spec-html-standard/SPEC-PRESENTATION.md`, the Site section of `${CLAUDE_PLUGIN_ROOT}/skills/spec-html-standard/SPEC-HTML-STANDARD.md`, and the sections of `${CLAUDE_PLUGIN_ROOT}/skills/spec-organize/SPEC-STANDARD.md` that [the table below](#what-to-read-in-spec-standardmd) names for this work. When in doubt, read all of it. A `§` below is a section of that file.
3. Decide whether the topic is research: it delivers knowledge and judgment, not a built system, and the human confirms this with the feature name. Then decide between a new document and an edit of existing ones.
   - `spec.py new <feature> <type>` makes a new document, `--part <name>` a part of one. Replace every `UNKNOWN` you have a source for.
   - `new` refuses a feature that has no directory, and says how to make one. Make it only for a name and a split that the human confirmed. Until then, the working name, the rough PRD and the progress stay in the wayfinder map issue (ARD-CH).
   - `new` refuses a name that is too close to another, but it does not see abbreviations (`auth`, `authentication`): look for those yourself. The user chooses between merging and renaming (`${CLAUDE_PLUGIN_ROOT}/skills/spec-organize/NAMING.md`, Name collisions).
4. **One fact, one home.** Search for every document that states the same fact, edit the one that has authority, and replace the other copies with the link that `spec.py cite <from-file> <id>` prints. **A new document cites too:** a rule that another document already holds is never written out again, however short it is. A passage without an id gets one from `spec.py cite <from-file> <file>:<line>`. You judge whether two passages say the same.

   **When two inputs disagree** (two budgets, two people who want different things), never drop one without a word: write down who said what and when. The later one wins, in an ARD that names the value it replaces. With no clear order, or people who still disagree, add a blocking `QUES-*` for the user that keeps every side's choice open. "X confirmed it" is then X's wish, not the user's decision, also when X holds the budget and the other side has no veto. Settle it nowhere else: no ARD, requirement, reason or rejected alternative takes a side. Before you finish, search the documents for each side's option: every hit says who wants it, never that it is chosen or excluded.
5. Apply the sections of `SPEC-PRESENTATION.md` that fit the edit: prose, format, style, table, icon, diagram.
6. Change an existing file under `docs/` in edits of at most **10 lines and 200 characters** each, both limits at once. What does not count, and how to ask the user for an exception, is in §Edits to existing prose; `restructure` in a user's request means such an exception. Filling in a file that `spec.py new` made in this work counts as creating it, which has no limit. Without the user's agreement, split (ARD-ED).
7. Take every new id from `spec.py id <feature> <PREFIX>`. Run `git fetch` first when other branches may have used ids.
8. After a move, a rename or a deletion, or when the repository has no `docs/INDEX.md` yet, run `spec.py index`.
9. Run `python3 "${CLAUDE_PLUGIN_ROOT}/tools/run_spec_checks.py" docs/features/<f>/` and repair every finding in the documents of this work; a line that starts with `nice` is a reminder. Tell the user about a finding in a document of another feature, and leave it, unless your change caused it. While the spec is still being written, a missing folder of a document that comes later is no fault. The script sees only that an id is named: judge yourself whether the clause that names a `PRD-*` carries it out, and whether each `TST-*` names the requirement it covers. After step 13, when the text no longer changes, run `spec.py log <file> --major|--minor|--patch "<what changed>"` once for each changed document; one made in this work already has its first row. When a change is of several kinds, take the highest. Major: a requirement changed or went, or a decision was superseded. Minor: only added. Patch: the meaning is the same. Add `--exception` after an exception of step 6.
10. In a design with sub-problems, fill in the `子问题归属` table (§Sub-problem ownership). A fact that was not found is `UNKNOWN`; do not guess. Add rows for blind spots and risks the human did not ask about.
11. A pure standard or orchestration design may say that this table does not apply. When every row of the question tracker has an owner and evidence, link there instead.
12. A `file:line` citation names the commit. A renamed heading keeps its old anchor above the new title.
13. **Readability pass.** Read each changed section again as an undergraduate programmer who has only this document and the glossary (§Readability). Never compress prose for a format rule until no one can read it.
    - **Words to explain.** Go through each document you wrote or changed, one at a time, and list two kinds of words in what you wrote: names you coined (a short name for a rule, a group of things, a source, a step or a test), and words copied from the input that only the user or people of that trade know. Say what each means at its first use **in that document**, as `night list (the numbers that may be called after 10 pm)`. When the first use is in a table, a list or a diagram, put a line of prose before it that explains them. A word in the parent design's glossary needs no second explanation. That any other document explains it does not count, because the reader has only this one (ARD-DZ).
    - Then rewrite every keyword list and arrow chain as sentences, and explain or link every other term at its first use. Add missing terms to the glossary; a feature with no parent explains them in place, or in a glossary of its own design.
    - **Concise pass.** Apply §Concise to what you wrote, and cut nothing that it protects.
    - **Wording pass.** On the body sentences you wrote or changed in this work, never on the rest of the document, load `humanizer-zh` for Chinese and `humanizer` for English. Leave headings, ids, links, table headers, fixed values, code, Mermaid, quotations and an author's own words as they are. Add no fact, number or example, and drop no reason, source, `UNKNOWN`, condition or explained term. The standard files win over its advice. Compare each sentence with the one before, and undo every change of meaning. When a skill is not installed, skip it and tell the user.

    Tell the user which optional sections you left out.
14. Before commit, ask whether to run spec-review (PIPE-A-D). When the user says yes, run it yourself: load `spec-review` on the changed documents, in this session, and come back here when its report is written (ARD-EI). When the user asks for a review at any other moment, do not ask again: call it the same way, then go on where you were. spec-review can still be called on its own.

    The commit message of a spec change has two lines. `Tracker:` comes from step 1. `Spec-Review:` is the path of the report, or `skipped by user` when the user declines. Never write `skipped by user` unless the user said so. A commit that changes nothing but task status and test results needs neither the question nor the `Spec-Review:` line (ARD-DE). When a git hook stops the commit, add the missing line, or ask the user first when it is `Spec-Review:`; use `--no-verify` only when the user says so. The commit itself comes after steps 15 and 16. To get these hooks in another repository, the user runs `bash "${CLAUDE_PLUGIN_ROOT}/tools/enable_commit_hook.sh"` there: name the command, never run it yourself.
15. After a markdown edit, run `python3 "${CLAUDE_PLUGIN_ROOT}/tools/build_sdd_site.py" --check`. When it names pages, tell the user and ask whether to rebuild now, with the same command without `--check`. Before any commit, rebuild, and commit the pages of the features you changed, not those that others changed (ARD-CF).
16. When the **diagram-design** skill is installed (it does not ship with SDD) and a section matches a shape in `SPEC-PRESENTATION.md` §Diagram but has no figure yet, add one and cite the SVG. Without that skill, add none. Do not redraw an existing figure unless the user asks. A design's `## Flow` section is drawn as Mermaid flowcharts and needs no diagram-design (ARD-DI).

### What to read in SPEC-STANDARD.md

`grep -n '^## '` on the file prints the line of each section. Read every row that fits the work; most work fits more than one.

| The work | Sections |
|---|---|
| Always | the text above the first section; IDs; Edits to existing prose; Concise; Citing instead of repeating; Readability; Levels of content; Conflicts; Chapter 1; Chapter 2; Chapter 3 |
| A `prd` | Required sections |
| A `design` | Required sections; Open questions; Sub-problem ownership; Figures |
| An `impl-plan` or a `test-plan` | Required sections; impl-plan tasks; test-plan results; Finished items stay; Keywords; Name collisions, merging, Change Log, plans |
| A `decision-history` | Required sections; Decision history; Finished items stay; Keywords |
| A `how-to` or a `report` | Committed types; Path & filename; Required sections |
| A research feature | Research topics; Open questions; Sub-problem ownership; and the row of the software type whose rules its type follows |
| A new document or part; a move, a rename, a merge or a split; a change of the frontmatter | Committed types; Path & filename; Frontmatter; Required sections; Size; INDEX / book; Name collisions, merging, Change Log, plans |
| A question added or answered, a task done, a text removed, a document near its size limit | Open questions; Finished items stay; Size |
| The last look before a commit | INDEX / book; NICE rules |

### By type

- **prd:** a budget, deadline or other limit that the input does not give is written as `UNKNOWN` **and** gets a `QUES-*` row whose owner is the person who knows it. A requirement put off for later is recorded as an ARD.
- **design:** behavior, contracts and boundaries, with no code detail deeper than `SPEC-STANDARD.md` Chapter 2 allows.
- **impl-plan and test-plan:** before you write the first of them, run the check script of step 9 with `--ready docs/features/<f>/` and settle every line that starts with `ready`. Ask the user for what is missing and for each item it calls still `UNKNOWN`, unless somebody has asked already; never fill it in yourself. Judge whether the design states the interfaces and boundaries needed to build it. A test-plan has a `## Traceability` table with a row for every `PRD-*` and its cases.
- **Marks:** `spec.py mark <file> <id> <state> [commit or reason]` writes the state of a task, a case or a question. Write `pass` only after every test of the case was run, and set a case back to `not run` when the behavior it covers changed. An answered question stays, its answer starting with `decided` or `已定`, and every place that still calls it open or says `UNKNOWN` is corrected; no item is deleted or moved because it is finished (`SPEC-STANDARD.md` §Finished items stay, ARD-EH).

No silent change to an upstream document (PRD, decision-history, design; impl-plan and test-plan are downstream): when what you are writing disagrees with one, say where, and ask the human which side holds. The documentation standard itself (`SPEC-STANDARD.md` and the document-standard spec) is changed only after the user agreed to that change.

### Decisions

Do not add an ARD by default; ask the human when unsure. §Decision history says what is recorded: a direction already in effect; it is not a diary of the thinking behind a design. Do not record a try that is in no design and no code yet, each step of changing your mind, what one rewritten sentence in the design already says, or a reason that is not settled.

`spec.py decide <feature> --title … --reason … --rejected … --depends-on …` writes the decision. Add `--supersedes ARD-X` when most of the old decision no longer holds, or `--changes ARD-X` when only a sentence or two changes, and then fill in which sentence. Add a longer reason with Edit.

It then names the decisions that rest on the old one. Ask the human whether each is kept, changed or dropped, and write the answer with `spec.py mark <file> ARD-Y keep|change|drop ARD-X "<the user's reason>"`. Never choose for the human. A name that stays open is a warning, not a stop.

**A decision that spec-review challenged (ARD-EC).** Take keep or change and the reason from the report or the conversation, ask only for what is missing, and never write a reason the human did not give. Kept: `spec.py mark <file> ARD-X challenged "<what was said to be wrong>" "<the user's reason>"`, after writing the ARD when the point has none. Changed: a new ARD whose reason names the challenge.

### Research features

§Research topics has the types, the ids and the forms. Never confirm a judgment (`待确认`) yourself. A proposal from a review that the human rejected is not written into the judgment: it stays in the report, and its Open Questions row, if it had one, is closed as rejected.

Gathering sources and challenging conclusions is not this skill's job (ARD-CV). A topic is a work topic unless the user says it is personal, or the project's `AGENTS.local.md` or `CLAUDE.local.md` says so of the project in so many words (`${CLAUDE_PLUGIN_ROOT}/skills/research/SOURCES.md`); do not ask which it is. The synthesis says under `Method` what was used for both.

- **Work topic:** never use the `academic-research-skills` plugin. Collect sources with the `research` skill, and challenge the conclusions by other means.
- **Personal topic:** when that plugin is installed, use its `deep-research` skill to collect and grade sources, and its devil's advocate to challenge the conclusions. When it is not, do as for a work topic.
