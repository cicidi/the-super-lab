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
compatibility: claude-code,opencode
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
  spec_bundle_version: "1.0.79"
  spec_built_at: "2026-12-28"
  spec_git_sha: "cafbcc9b"
---
<!-- SPEC-BUNDLE-START -->
> **SDD spec bundle** `1.0.79` · built 2026-12-28 · git `cafbcc9b`
<!-- SPEC-BUNDLE-END -->

# spec-write

`${CLAUDE_PLUGIN_ROOT}` is the root of the-super-lab, the plugin this skill comes from; Claude Code fills it in. Where it is left as written (the skill was copied instead of installed as a plugin), it means the the-super-lab checkout the skill was copied from.

`tools/run_spec_checks.py` and `tools/build_sdd_site.py` ship with the plugin and work on the repository of the current folder: run them from the repository you work on, as `python3 "${CLAUDE_PLUGIN_ROOT}/tools/<name>"` (ARD-DU). In a the-super-lab checkout, run its own `tools/`.

Writes and edits **committed** feature spec prose. Standards: `${CLAUDE_PLUGIN_ROOT}/skills/spec-organize/SPEC-STANDARD.md`, `${CLAUDE_PLUGIN_ROOT}/skills/spec-html-standard/SPEC-PRESENTATION.md`, and `${CLAUDE_PLUGIN_ROOT}/skills/spec-html-standard/SPEC-HTML-STANDARD.md` (one site, ARD-BG). Contract: `${CLAUDE_PLUGIN_ROOT}/docs/features/skill-factory/features/spec-write/design/spec-write-design.md` (DSGN-A) — if this body and the contract disagree, the contract wins. How the SDD skills divide the work: `${CLAUDE_PLUGIN_ROOT}/docs/features/spec-driven-development/design/spec-driven-development-design-skill-contracts.md`.

Spec: `${CLAUDE_PLUGIN_ROOT}/docs/features/skill-factory/features/spec-write/design/spec-write-design.md` (flow diagrams: its `Flow` section). To change this skill, change the spec first, then this file.

## When to Use

- Starting spec work of any kind, also when you do not know which SDD skill comes first: start here (step 0)
- Creating or updating prd/design/impl-plan/test-plan/decision-history content
- Appending Decision Log / Change Log entries

## When NOT to Use

- A review of a spec on its own, with no edit in hand — call **spec-review** directly; the review before a commit is step 14 of this skill
- Mechanical checks — `python3 "${CLAUDE_PLUGIN_ROOT}/tools/run_spec_checks.py"`

SDD skill map: `${CLAUDE_PLUGIN_ROOT}/skills/SDD-DELIVERABLES.md`.

## Example Domains

Illustrations, not gold. Each edit stays within 10 lines and 200 characters.

- **盖 shed**: one edit adds `PRD-A` for the permit limit. The design ownership row is `许可 | 人决定 | ARD-A`. If the setback distance was not looked up, write `UNKNOWN`.
- **北京旅游**: add the budget requirement. Evidence is a URL. Do not invent a hotel price. The budget later drops: add a new ARD at the top of the Log, strike the old row and link the new one; in the PRD body, just rewrite the number and link the new ARD.
- **数学题**: cite the definition's source. A lemma with no source is `UNKNOWN`. Explain "lemma" at first use, or link the glossary.
- **股票**: a research topic, so it uses the research types. Each judgment is a `KJ-*` whose basis is an `EV-*` row with the filing URL and retrieval date. No URL means `UNKNOWN`, not a guessed number. An open question "which fiscal year to use" is `QUES-A` in the one tracker, with owner and blocking yes/no.

## Process

0. **Start here (ARD-EI).** Spec work of any kind starts with this skill; the user need not know the other SDD skills. Before step 1, find where the work stands from three places: the checkout's `CLAUDE.local.md` (does it name a feature), the documents under `docs/features/<f>/`, and what the user brought (conclusions in this chat, local files, a draft). Tell the user in at most three lines: where the work stands, what this run does, and what comes after it. Then go on without waiting for an answer; ask only for what those three places do not say. Go by the first case that fits. **No feature yet** (`CLAUDE.local.md` names none, or the feature has no directory): settle with the user which feature the work belongs to; where the walter-worker hooks are installed, the first edit is refused and the refusal gives a command that sets the feature: run it (PIPE-H-J); then step 1. Make no feature directory before the human has confirmed its name and split (step 3). **Material at hand but no document** (conclusions already in this chat, or in local md, pdf or txt files, that spec-ingest has not sorted yet): call the Skill tool with `spec-ingest`; it hands its sort table back to this skill; then step 1, and do not call it again for that table. **A draft to finish:** go on from step 1. **A committed document to change:** go on from step 1. **Written and waiting for review:** go on from step 14. What comes after is usually the review of step 14 and then the commit; after an impl-plan is reviewed and committed, `spec-ticket` opens the tickets: name it, do not run it unasked.
1. Find where this work is tracked before anything else (ARD-CT): run spec-ticket `resume` for the feature. Open decisions → **wayfinder** creates or reads the feature's map issue in the tracker; clear small work → spec-ticket opens one ticket. In a repo with the SDD git hooks, a commit that changes spec docs needs a `Tracker:` line naming that map issue or ticket (ARD-CQ, ARD-CT); bypass with `--no-verify` only when the user says so. To get that check in another repo, the user runs `bash "${CLAUDE_PLUGIN_ROOT}/tools/enable_commit_hook.sh"` there; name the command, never run it yourself (ARD-DU).
2. Read `SPEC-STANDARD.md`, `SPEC-PRESENTATION.md`, and `SPEC-HTML-STANDARD.md` (the **Site** section, ARD-BG).
3. Decide whether the topic is research (it delivers knowledge and judgment, not a built system; the human confirms this with the feature name). A research feature uses the research types in `SPEC-STANDARD.md` §Research topics; every other feature uses the software types. Then decide: create a new document from the path rules, or edit existing documents. A new feature directory is created only after the human confirms its name and split in Map; before that, keep the working name, rough PRD and progress in the wayfinder map issue, labelled with the working name (ARD-CH, ARD-CT). On resume, read the map issue the CLAUDE layer names and its latest `## Handoff` comment.
4. If editing, list every document that states the same fact. Edit the authority document. Replace the other copies with citations, as `SPEC-STANDARD.md` §Citing instead of repeating says. Never cite between a spec and a skill: there the text is written out on both sides. **A new document cites too:** a rule that another document already holds is never written out again, however short it is. When that passage has no id, give it a `REF-` id at its home first (the anchor line, and a Change Log row, where the id is a link to that anchor), then cite `[REF-XXX](<relative path>#ref-xxx)`, the label being the id alone; a link to the whole file does not say which passage is meant. When two inputs disagree on the same thing (two budgets, two people who want different things), never use one and drop the other without a word (SPEC-STANDARD §Conflicts): write down who said what and when. The later one wins, in an ARD that names the value it replaces. With no clear order, or people who still disagree, add a blocking `QUES-*` for the user that keeps every side's choice open. "X confirmed it" is then X's wish, not the user's decision, also when X holds the budget and the other side has no veto. Settle it nowhere else: no ARD, requirement, reason or rejected alternative takes a side. Before you finish, search the documents for each side's option; every hit says who wants it, never that it is chosen or excluded.
5. Classify each edit as prose, format, style, table, or icon, then apply SPEC-PRESENTATION.
6. Edit an existing file under `docs/` with **≤10 lines and ≤200 characters per edit** (both limits; Mermaid flowchart code is outside them, one flowchart is one edit); a new file may be written in one go, but content moved out of an existing file counts as an edit (ARD-CE); split a larger change into several edits, each within both limits; when you judge that it is better made in one go, for example because splitting would make it harder to follow, ask for an exception (say what changes, about how many lines, and why not split), make the change in one go only after the user agrees, and say in that document's Change Log row that it was an exception (ARD-ED; `restructure` in a user's request means the same); when the user does not agree, split.
7. Use letter-prefix IDs only (**PRD-A**, **DSGN-B**, **ARD-C**, **IMPL-A**, **TST-A**, **QUES-A**; in a research feature **RQ-A**, **SYN-A**, **KJ-A**, **MON-A**, **VER-A**, **EV-A**). An Open Questions entry is `QUES-A`, not `OQ-1` or `QUES-1`, and carries question, answer so far, owner, and blocking yes/no. Table headers, labels and fixed values that a script or skill reads: write English by default; the Chinese forms are as good, so leave them in a document that uses them. Only the header `Blocking` must be English (`SPEC-STANDARD.md` §Keywords, ARD-EA).
8. After create/move: regenerate INDEX when the tree changes.
9. Cross-check before finishing: every `PRD-*` id appears in the design; every `TST-*` case names the requirement it covers; an ID from another feature names that feature ("parent test-plan 的 TST-V"). Append the Change Log row (columns Version, Date, Change; add the Version column when it is missing, with `—` in the old rows), and give it a three-part number higher than the row before, raising the part that `SPEC-STANDARD.md` names for this kind of change (ARD-DN).
10. On a design with sub-problems, write `子问题归属`: `| 子问题 | 归属 | 依据 |`. Owner is `AI 查`, `人决定`, or `AI 查完人决定`. 依据 is a `raw/` path, a URL, or an `ARD-*` id. If the fact was not found, write `UNKNOWN`. Do not guess. Add rows for blind spots and risks the human did not ask about.
11. A pure standard or orchestration design may say the ownership table does not apply. If every tracker row has Owner and Evidence, link to the tracker instead of copying the table.
12. A `file:line` citation names the commit. A renamed heading keeps the old anchor above the new title.
13. **Readability pass.** Reread each changed section as an undergraduate programmer who has only this document and the glossary (parent design appendix). Rewrite any keyword list or arrow chain as sentences. Explain or link every term at first use; add missing terms to the glossary (a feature with no parent: explain them in place, or in a glossary of its own design). Then go through each document you wrote or changed, one at a time, and list two kinds of words in what you wrote or changed: names you coined (a short name for a rule, a group of things, a source, a step or a test), and words copied from the input that only the user or people of that trade know. At its first use **in that document**, write what each means, as `night list (the numbers that may be called after 10 pm)`. When the first use is in a table, a list or a diagram, put a line of prose before it that explains them. A word in the parent design's glossary needs no second explanation; that any other document explains it does not count, because the reader has only this one (ARD-DZ). Then the **concise pass** over what you wrote (`SPEC-STANDARD.md` §Concise, ARD-DY): cut repeats to citations and cut sentences that change nothing for a maintainer, never what that section protects; ask its three questions; a skill's `## Flow` stays complete (ARD-EE). Last, the **wording pass** (this skill's design, DSGN-F): on the body sentences you wrote or changed in this work, never on the rest of the document, call the Skill tool with `humanizer-zh` for Chinese sentences and with `humanizer` for English ones. Leave headings, IDs, links, table headers, fixed values, code, Mermaid, quotations and an author's own words as they are. Add no fact, number or example, also where `humanizer` allows it, and drop no reason, source, `UNKNOWN`, condition or explained term. Where its advice and the standard files disagree, the standard files win. Then compare each changed sentence with the one before and undo every change of meaning. A skill that is not installed: skip it and tell the user. Tell the user which optional sections you left out.
14. Before creating a feature or file, check its name against existing ones: `SPEC-STANDARD.md` §Name collisions lists what counts as a clash, and `${CLAUDE_PLUGIN_ROOT}/skills/spec-organize/NAMING.md`, Name collisions, how to resolve one; a rename is recorded in decision-history, never done silently (document-standard DSGN-K). Before commit, ask whether to run spec-review (PIPE-A-D). When the user says yes, run it yourself: call the Skill tool with `spec-review` on the changed documents, in this session, and come back here when its report is written (ARD-EI). When the user asks for a review at any other moment, do not ask again: call it the same way, then go on where you were. spec-review can still be called on its own. Put the answer in the commit message as a `Spec-Review:` line: the review report path, or `skipped by user` when the user declines. Never write `skipped by user` unless the user said so. A commit that changes nothing but task status and test results needs neither the question nor the `Spec-Review:` line; it still needs the `Tracker:` line (ARD-DE). Every spec commit carries a `Tracker:` line (step 1). In a repo with the SDD git hooks, a spec commit that lacks a line it needs is stopped (ARD-CQ, ARD-CT): add the missing line and commit again; a missing `Spec-Review:` line means asking the user first.
15. After a markdown edit, tell the user which HTML pages are now out of date and ask whether to rebuild now with `python3 "${CLAUDE_PLUGIN_ROOT}/tools/build_sdd_site.py"` (it rebuilds the site, and in the-super-lab the reader). Before any commit, rebuild so the committed HTML matches the markdown (ARD-CF). Each page is one directory line. A feature page keeps that feature's directory on the left and the page on the right. A hand-maintained HTML file keeps `spec-source-sha256`.
16. When the **diagram-design** skill is installed (it does not ship with SDD): if a section matches a shape in `SPEC-PRESENTATION.md` §Diagram and has no figure yet, add one and cite the SVG. Without it, keep existing figures and add none; do not redraw existing figures unless the user asks. A design's `## Flow` section is drawn as Mermaid flowcharts and needs no diagram-design (ARD-DI).

### By type (quick)

| Type | Focus |
|---|---|
| **prd** | Problem, goals, requirements with **PRD-*** IDs; deferrals → **ARD-** in decision-history; before Downstream, `## Resources Needed` states the five items — limits, preferences, time, resources, tools — and writes `not apply` for one that does not apply, never blank (PIPE-E-B). A budget, deadline or other limit the input does not give is written as not given **and** gets a `QUES-*` row whose owner is the person who knows it |
| **design** | Behavior, contracts, boundaries; interfaces, data model and schema, method names on an interface, error codes and API contracts, and no code detail deeper than that (`SPEC-STANDARD.md` Chapter 2); ownership table or a link to the question tracker, evidence or `UNKNOWN`. One Open Questions tracker per feature |
| **decision-history** | New **ARD-*** row at **top** of Log, plus an Evidence Appendix entry with the reason and rejected options, and a line `**Depends on:**` with the decisions it rests on, or `none` (ARD-DO); supersede = ~~strike~~ the old row + link; a new ARD that changes only a sentence or two of an old one does not strike it — it names the sentence, and the old appendix entry gets a `**后来的修改。**` line (ARD-CR). After striking or changing a decision, run `python3 "${CLAUDE_PLUGIN_ROOT}/tools/run_spec_checks.py" docs/features` and read its `decision_deps` lines: ask the human whether each named decision is kept, changed or dropped, and write the answer in that decision's entry as `**Dependency review:** ARD-X <date> keep: <reason>` (`change`, `drop`). Never choose for the human; a name left open is a warning, not a stop. A decision that spec-review challenged (ARD-EC): take keep or change and the reason from the review report or the conversation, ask only for what is missing, and never write a reason the human did not give. Kept: add `**Challenged.** <date>: <what was said to be wrong>. keep: <the human's reason>` to its entry, after writing the ARD when the point has none. Changed: a new ARD whose reason names the challenge. The only place strikethrough is used, besides a research feature's judgment-log and evidence files |
| **impl-plan** | Each **IMPL-*** has a `**Depends on:**` and a `**Blocks:**` line (`none` when there is none) and a done line (`Verify:`); if A blocks B, B depends on A. Read side before write side. Mock an interface owned by another team or service when it is not live yet. Each task starts with a line `Status: todo`; a task already built gets `Status: done <date> (<commit or PR>)` (ARD-CY) |
| **test-plan** | **TST-*** cases, each naming the automated test that runs it (or "by hand" and the steps) and with a `Result` that starts as `not run` (ARD-CY); part of the delivery: changes in the same PR as the code (ARD-CZ); execution order; pass threshold; a Traceability table listing every `PRD-*` |
| **any** | Changing an existing sentence: write the current rule and link the ARD that changed it. No strikethrough outside decision-history (ARD-BM); a research feature's judgment-log and evidence files may use it (ARD-CO). A typo may be edited in place. A finished item (a done task, a case with its result, an answered question, a superseded decision) stays where it is and carries the mark of its kind, an answered question by starting its answer with `decided` or `已定`; never delete it or move it away because it is finished (`SPEC-STANDARD.md` §Finished items stay, ARD-EH) |

### Research features

Rules: `SPEC-STANDARD.md` §Research topics; authority is research-standard design.

| Type | Focus |
|---|---|
| **proposal** | What is studied and why, **RQ-*** questions, how far to go, constraints, what is not studied; the five items of PIPE-E-B as in a prd |
| **synthesis** | Summary first; this study's Method; step-by-step Analysis linking each **KJ-***; Conclusions that answer every **RQ-***; Limitations |
| **judgment-log** | One **KJ-*** per judgment or prediction at the top of the Log; appendix entry with basis (**EV-*** or `UNKNOWN`), counter-evidence, limits, confidence, what would overturn it, and `- 确认：`. A judgment the AI proposed, or whose confidence the AI assigned, is written with `待确认` until the human confirms it; then write who and the date. Never mark the judgment-log or the synthesis `state: final` while one is `待确认`. A prediction adds `- 到期日：YYYY-MM-DD` and `- 什么结果算错：` (an outcome anyone can check on that date) and gets a **MON-*** that names it |
| **evidence file** | `judgment-log/evidence-<topic>.md`: one **EV-*** row per item with `来源级别` (`原文`, `转述` or `百科`), URL or `raw/` path, retrieval date, and a summary in your own words. Never paste a full article. A wrong row is struck and names the **EV-*** that replaces it; do not rewrite its summary. The `支持的判断` column is optional |
| **monitoring-plan** | One **MON-*** per dated or event-triggered item, linked to its **KJ-*** |
| **verification** | When an item is due, a **VER-*** with the result; then supersede the `KJ-*`, rewrite the synthesis passage, and note it in Follow-up |

Before continuing a research feature, read the monitoring-plan Schedule and verify every item that is due.

Review reports (devil's advocate, content review) stay in `raw/review/`. Write what the human accepted into the judgment's counter-evidence and limits without a date prefix; the Change Log carries the date. Proposals still waiting get one Open Questions row in the synthesis. A rejected proposal is not written into the judgment; it stays in the report, and its Open Questions row, if it had one, is closed as rejected.

Gathering sources and challenging conclusions is not this skill's job. Which tool does it depends on the topic (ARD-CV):

- **Personal topic**, and the `academic-research-skills` plugin is installed: use its `deep-research` skill to collect and grade sources and its devil's advocate to challenge the conclusions. The plugin is not installed: do as for a work topic.
- **Work topic**: never use that plugin. Collect sources with the `research` skill (official documents for stable facts, a public search for exploratory questions) and challenge the conclusions by other means.

A topic is a work topic unless the user says it is personal, or the project's `CLAUDE.local.md` states in so many words that the project is a personal one (`${CLAUDE_PLUGIN_ROOT}/skills/research/SOURCES.md`). Do not ask which it is. In every case write the results into the documents above and say in the synthesis Method what was used.

### Section headings (MUST)

Use the standard's exact English heading text, unnumbered: `## Overview`,
`## Goals and Success Metrics`, `## Test Cases`, … Never translate, rename, or
prefix a heading with a number — `## 1. 概述` is a violation. Sections may be
added; a required one is never dropped or renamed, an optional one with
nothing to say is left out (ARD-DY).

## Quality Gates

### MUST

- [ ] Decision-history records only directions already in effect; it is not a diary of the thinking behind a design (parent design DSGN-B). Record: a decision someone else took (a review, a stakeholder's word) that the team needs to see; a major turn of your own that has changed, or must change, existing code (an interface, a path, a rename, which document has authority, an incompatible change of behavior); a rename, a name clash or a superseded decision. Do not record: a try that is in no design and no code yet, each step of changing your mind, what one rewritten sentence in the design already says, a reason that is not settled. Do not add an ARD by default — ask the human when unsure
- [ ] No silent change to an upstream document (PRD, decision-history, design; impl-plan and test-plan are downstream): when what you are writing disagrees with one, say where and ask the human which side holds
- [ ] No L1 deletion to meet size cap

### NICE

- [ ] NICE format rules in SPEC-STANDARD (ARD-BN)

## Anti-Patterns

- Large single edits without an approved exception (ARD-ED)
- Writing code detail deeper than `SPEC-STANDARD.md` Chapter 2 allows into a design: class hierarchies, private methods, the body of an algorithm, code listings
- Telegraphic notes: keyword strings, `A → B` arrow chains, cells packed with abbreviations
- Satisfying a format rule by compressing prose until no one can read it
