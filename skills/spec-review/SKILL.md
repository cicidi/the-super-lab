---
name: spec-review
description: |
  Use when the user wants a design/spec review (adversarial stress-test before
  implementation) or a work completion review (verify finished work against
  acceptance criteria). Use when the user asks for a spec review, sign-off, or
  acceptance verification.
license: MIT
compatibility: claude-code,opencode,codex
metadata:
  triggers:
    - review
    - design review
    - spec review
    - adversarial review
    - work review
    - acceptance review
    - sign off
    - verify work
    - check work
    - accept work
  spec_bundle_version: "1.0.102"
  spec_built_at: "2026-12-28"
  spec_git_sha: "cd50187a"
---
<!-- SPEC-BUNDLE-START -->
> **SDD spec bundle** `1.0.102` · built 2026-12-28 · git `cd50187a`
<!-- SPEC-BUNDLE-END -->

# spec-review

`${CLAUDE_PLUGIN_ROOT}` is the package root supplied by Claude Code. In Codex, resolve this installed SKILL.md through symlinks and use the parent of its `skills` directory in every command. For a loose copy use the matching source checkout. Read `${CLAUDE_PLUGIN_ROOT}/CONVENTIONS.md`, Client workflow and Offline, before starting. Run the scripts below from the repository you work on; in a the-super-lab checkout, run its own `tools/`.

This skill reports and never edits the spec or the code. The design review stress-tests a spec, design or proposal before implementation; the work completion review checks finished work against its acceptance criteria. Only findings of severity 3 and higher are discussed, so that small preferences do not lead to over-engineering.

Spec: `${CLAUDE_PLUGIN_ROOT}/docs/features/skill-factory/features/spec-review/design/spec-review-design.md` (flow diagrams: its `Flow` section). To change this skill, change the spec first, then this file.

**Contract authority:** `${CLAUDE_PLUGIN_ROOT}/docs/features/skill-factory/features/spec-review/design/spec-review-design.md`
(DSGN-A) defines this skill's inputs, outputs, and boundary; `${CLAUDE_PLUGIN_ROOT}/docs/features/spec-driven-development/design/spec-driven-development-design-skill-contracts.md`
says how the SDD skills divide the work. If this body and the contract disagree, the contract wins; change the contract first.

## When to Use

- A spec, design doc or proposal needs adversarial scrutiny before implementation
- Finished work needs a formal acceptance check against its PRD or design
- The user asks for a review or a sign-off

## When NOT to Use

- Code-level PR review, line by line; a trivial change; brainstorming without a formal output
- The user asks for a devil's advocate or 杠精, or wants a conclusion argued against: use `devil-advocate`
- There is no concrete document or acceptance criterion to review against

## Work completion review

To check finished work, follow [ACCEPTANCE.md](ACCEPTANCE.md). The rest of this file is the design review.

## Before the review

1. Read `${CLAUDE_PLUGIN_ROOT}/skills/spec-organize/SPEC-STANDARD.md` and `${CLAUDE_PLUGIN_ROOT}/skills/spec-html-standard/SPEC-PRESENTATION.md`. When HTML pages are reviewed, read `${CLAUDE_PLUGIN_ROOT}/skills/spec-html-standard/SPEC-HTML-STANDARD.md` too. Three more files help to judge (ARD-CI), all in `${CLAUDE_PLUGIN_ROOT}/skills/spec-organize/`: `CONTENT-PRIORITY.md` (what may never be cut), `AUTHORITY-BY-CONCERN.md` (which document is right about what) and `SPEC-SCOPE.md`.
2. Decide whether the work is a new document or an edit. For an edit, name every document that states the same fact.
3. When the user did not name the documents, ask first which tree to review.

## Design review

1. **Start the report.** Run `python3 "${CLAUDE_PLUGIN_ROOT}/tools/spec.py" new <feature> review --topic <name>`, where `<name>` says in a word or two what is reviewed. Add `--full` when the user asked for an adversarial review or a sign-off. The script makes the report file, prints its path, and says which mode to use: Quick Scan or Full Adversarial Review. Follow that mode without asking. Never commit the file.
2. **Run the checks.** Run `python3 "${CLAUDE_PLUGIN_ROOT}/tools/run_spec_checks.py" docs/features/<f>/`, also when the repository has no `tools/` of its own; for a sub-feature, take the folder from the path that step 1 printed. What to do with its output: [What the script finds](#what-the-script-finds).
3. **Check the offline setting** before the first web search: is there a line `offline:` in `AGENTS.local.md`, `CLAUDE.local.md` or `~/.claude/CLAUDE.md`? The rule is in `${CLAUDE_PLUGIN_ROOT}/CONVENTIONS.md`, Offline. Make no web call before you have the answer, not even in the same step. When the setting is on, look for evidence in the repository and its history instead, and say in the Summary that the web was not searched.
4. **Review** as [Quick Scan](#quick-scan) or [Full Adversarial Review](#full-adversarial-review) says, and fill in the report.
5. **Finish the report,** also when the document passes. Run `python3 "${CLAUDE_PLUGIN_ROOT}/tools/compare_review_report.py" --finish <report>`, repair what it names, and run it again until it prints the `Spec-Review:` line; that line goes into the commit message. Never change a severity to make the counts fit.
6. When no finding is at level 3 or higher, say that the document passes, and stop. Otherwise go through the findings as [Asking the user](#asking-the-user) says.

When a script refuses, repair what it names, for example a wrong feature name. When it cannot run at all, go on without it and say so in the Summary. A document that belongs to no feature gets no feature made for it: go on as if `spec.py` and `compare_review_report.py` could not run.

- **`spec.py`:** use Full Adversarial Review for a parent spec, a skill contract, or when `--full` applies, and Quick Scan otherwise. Write the report by hand in `docs/features/<f>/raw/review/`, or, when the document belongs to no feature, in a file that is not committed, and tell the user its path. It has a `## Summary` with the counts and the verdict, and one table `# | Finding | Section | Evidence | Fix` for each of the levels 5, 4 and 3.
- **`run_spec_checks.py`:** look for broken MUST rules yourself.
- **`compare_review_report.py`:** count the rows and set the verdict yourself.

### Quick Scan

1. Read the target document. Where it leans on a rule, value or schedule of another document, linked or only named ("the schedule that billing uses"), open that document and compare every value and condition. A difference, or a rule you cannot find there, is a finding.
2. Challenge every claim. Is the assumption valid? Is the edge case covered? Does the document ignore an alternative that the industry uses? Does the spec obey its own rules? Can an undergraduate follow each section?
3. Search the web for conflicting evidence or better patterns, at least once for each major claim.
4. Rate every finding from 1 to 5 ([Severity](#severity)) and write it into the report. The verdict is `PASS` without a finding of level 3 or higher, else `NEEDS WORK`.

### Full Adversarial Review

**Phase 1: two independent reviewers.** Start both at the same time, each without the other's output. Give each the target document and this file: they judge by [What counts as a finding](#what-counts-as-a-finding) and [Severity](#severity). Each returns its findings with `section`, `concern`, `evidence`, `severity` (1-5) and `proposed_fix`.

- **Reviewer A, scrutiny and web search:** challenges in each section the assumptions, the feasibility, the risks and the edge cases, and searches the web for each major claim or decision: industry patterns, conflicting evidence, better alternatives. Its evidence cites URLs.
- **Reviewer B, cross-check:** looks for factual errors, missing content, ambiguous wording and internal conflicts, and checks whether every claimed constraint is real or only assumed. For a constraint that comes from another document it opens that document and compares every value and condition. Its evidence cites document lines or code.

When you cannot start subagents, make both passes yourself, one after the other, and say so in the Summary instead of "2 independent reviewers".

**Phase 2: resolution.** You coordinate:

1. Drop the findings of level 1 and 2 of both reviewers. They are not debated.
2. Accept a finding that both reviewers made on their own. When only one made it, accept it if it has concrete evidence, else skip it.
3. When the reviewers disagree on the severity or the fix, hold a focused debate of at most three rounds: each side states its case in at most 3 sentences; each side answers with evidence (citations or code); each side gives its final position in at most 2 sentences, without new evidence.
4. Then rule: accept, reject or compromise. The ruling is final. A tie is `Deferred` in the report and is not debated again.

**Phase 3: report.** Write the accepted and the deferred findings into the report. The verdict is `APPROVED` without an accepted finding; otherwise it is `BLOCKED` when the work cannot go on before the user answers a question or something missing arrives, and else `NEEDS REVISION`.

### Asking the user

Put the findings of severity 3 and higher into this table. Do not edit the spec.

| # | 问题 | 严重度 | 选项 A | 选项 B | 建议 | 附加题 |
|---|---|---|---|---|---|---|

Ask row 1 only. After the answer, ask its 附加题 (an optional follow-up question) when that cell is not empty, then go to the next row. This is the only way to ask: do not add a second menu that puts all findings into one question.

## What counts as a finding

### What the script finds

The script checks the form: names, headings, ids, links, sizes, marks, the tables of decisions and questions, the documents a parent feature needs. Do not look for these again by hand. It reports, for example, an open question that is not `QUES-A` or has no owner or blocking flag, a task without its dependency or its done line, and body text outside decision-history that carries strikethrough.

- Each line is a finding of severity 3 or higher. Write its check id in backticks and the full file name in the same table row, copied from the output (`` `ids` docs/features/<f>/prd/<f>-prd.md ``). Put a word in such backticks only when you mean the check.
- A line about a document of another feature is not a finding of this review.
- A line that starts with `nice` is severity 2. Five kinds are severity 3 all the same: an answered question without its mark (`answer_mark`), a decision without a recorded outcome (`decision_deps`), a prediction past its due date that nobody checked (`research`), an id that is defined nowhere (`ids`), and Open Questions without a table (`open_questions`).
- It does not see four things, so look for them: the headings of a how-to; an id in another style, such as `FR-3`, `D1` or `0001`; a task without a status or a case without a result; two names that differ only by an abbreviation.

### What you judge

Each of these is severity 3 or higher, unless it says otherwise.

- **A broken MUST rule of `SPEC-STANDARD.md` that the script cannot see.** For example: the body drops an old claim without linking the ARD that changed it (ARD-BM), or a figure states a fact that is not in the prose or contradicts it (name the SVG file). A flowchart in a design's `## Flow` section is a finding only when it contradicts prose (`SPEC-STANDARD.md` §Figures). A page of reader HTML must have the button that shows and hides struck text, and different sizes for section, subsection and clause. A broken NICE rule is severity 2.
- **Two documents state the same fact differently,** or a clause already settles, or contradicts, a question that the table still calls open.
- **A requirement that is named but not carried out.** For every `PRD-*`, open the clause that names it and judge whether it does what the requirement asks. The script only sees that the id is named.
- **Wrong level or no support.** L1 content is missing; the code detail is deeper than `SPEC-STANDARD.md` Chapter 2 allows (what that chapter lists as in, such as an interface, a schema or an error code, is not a finding); or the code does not support a claim about the current implementation. Open the code to check such a claim.
- **Readability** (`SPEC-STANDARD.md` §Readability). Read each document as an undergraduate programmer who has only that document and the glossary (of the parent design, or of the feature's own design when it has one; where there is none, a term can only be explained in the text). A term or abbreviation that is neither explained nor in the glossary, or a section of keyword strings or arrow chains that such a reader cannot follow, is severity 3. Quote the sentence and propose the plain rewrite of the whole passage, with its terms explained in it; ask the user only for a meaning that neither the documents nor common knowledge gives.
- **Self-consistency.** Treat the spec's own rules as the standard and check the spec against them:
  - it breaks a rule that it states itself;
  - a Change Log version raises a lower part than the change calls for, such as a removed requirement as PATCH (ARD-DN);
  - the body still contradicts a decision after the old one was superseded;
  - most of a decision-log row was overturned, but the row is not struck;
  - a later ARD amends an old one, and the old one's appendix has no `**后来的修改。**` line (ARD-CR; applies to decisions dated 2026-11-26 or later);
  - an id from another feature is cited without naming that feature;
  - a later step forbids or makes impossible what an earlier step does, or the other way round.
- **An unsettled dependency** (ARD-DO). `decision_deps` names a decision that rests on one that was struck or changed, and no outcome is recorded: severity 3. The fix is a question to the human: keep, change or drop. A missing `**Depends on:**` line alone is NICE.

### Concise

These rules hold for text of any age (ARD-DY, ARD-EB). `SPEC-STANDARD.md` §Concise says what must stay, and §Citing instead of repeating says which repeats are fine (a rule that a spec and a skill both write out is one) and what may stand beside a citation. Read both before you report a repeat.

- A fact stated twice, or an optional section that only says that it does not apply, is severity 3. Name the copy to cut. The fix is a citation of the home, never a second copy, and never a vague word in place of a value.
- For a value that stands beside a citation, open the home and compare. The same single value (one number with its unit, one date, one name or one threshold) is not a finding; a second value, an exception or a list beside the citation is a repeat; a different value means that two documents state the same fact differently.
- A PRD requirement and the design clause that carries it out may both stand, but the PRD then says in one sentence what is wanted. The same list of values or conditions in both is a repeat, also when every value agrees.
- A document that relies on a rule it neither states nor cites is severity 3, also when a README or another document cites it. This means a rule of this feature or this document, never a rule of the standard itself.
- Content that §Concise protects and that was left out to save words is severity 4.
- A finished item that carries its mark is no repeat, so never propose to delete it or move it away. An answered question whose answer does not start with `decided` or `已定` is severity 3, and the fix is the mark; an existing answer that starts with `resolved` or `已解决` counts as decided (`SPEC-STANDARD.md` §Finished items stay, ARD-EH).
- Repeats of one fact, or of one kind within one document, go in one table row that lists the places.
- Do not check a `## Flow` section for repeats, and do not ask for an optional section that has nothing to say.

### Research features

A feature with the types `proposal`, `synthesis`, `judgment-log`, `monitoring-plan` and `verification` follows `SPEC-STANDARD.md` §Research topics. Review its format, its consistency and whether each conclusion has evidence. Do not judge whether a conclusion is right: challenging conclusions belongs to the `research` skill. The script checks the form. Severity 3 or higher, and yours to see:

- an `EV-*` row that holds a pasted full article, or whose summary states a judgment instead of a fact;
- synthesis and judgment-log state a judgment differently;
- a prediction with neither a `- 到期日：` nor a `- 什么结果算错：` line, which the script takes for an ordinary judgment;
- a prediction past its due date that no `VER-*` checks, or a failed prediction whose `KJ-*` is not superseded;
- a failure condition that nobody could check objectively on the due date (「偏软」, 「明显加大」), or one dated after the due date;
- body text with dated review notes (「2026-11-26 核对：」) instead of the current position.

## Severity

| Level | Meaning | Action |
|-------|---------|--------|
| 5 — Critical | Would break the system or require major rework | Must fix |
| 4 — Important | Significant design flaw or missing requirement | Should fix |
| 3 — Worth discussing | Real concern but not blocking | Discuss, decide |
| 2 — Minor | Nice-to-have, stylistic preference | Skip |
| 1 — Nitpick | Typo, formatting, wording preference | Skip |

**The bar for level 3.** At least one of these holds, and the finding says which one: it breaks a MUST rule; two places disagree; someone who follows the document would do the wrong thing or get stuck. A wish for more reasons or detail is level 2.

**Look for the answer first.** Before you write a finding of level 3 or higher, look through all the documents under review for the sentence that comes closest to answering it. If that sentence answers it, drop the finding. Before you write that a file, a section or an id is missing, open the exact path the document gives, from the root of the repository under review.

**Not a finding:**

- a point the documents already decide with a reason, or already list as an open question (the exception is a challenge, below);
- what a document says about itself, such as an example, a draft, or built on simulated data: read it that way and do not ask which it is;
- the language of a keyword, English or Chinese (ARD-EA).

**A challenge** (ARD-EC). When you have evidence that a point decided with a reason is wrong, report it as a challenge at level 3. Evidence means that its reason no longer holds, that a later decision or the owner's own words contradict it, or a measured cost. Wanting it done another way is not evidence, and the decision's own reason is not the sentence that answers the finding. Say what is wrong and give the evidence. The fix is a question to the human, keep or change, never a rewrite of your own. First read that decision's appendix entry: a `**Challenged.**` (`**复议。**`) line that answers the same argument closes it, and only new evidence reopens it. In the table for the user, the 附加题 of this row asks why the decision is kept; write the answer and the reason in the report, where spec-write reads them.

**The size of a fix.** Propose each fix at the size the problem needs. When it is larger than the limit for one edit, say so; spec-write then splits it or asks for an exception (ARD-ED).

## Examples

Illustrations, not gold.

- **盖 shed**: a design that skips the permit limit is severity 4. The report goes under `docs/features/garden-shed/raw/review/`.
- **北京旅游**: "the hotel is cheap" with no source is severity 3. Ask for a URL, or require `UNKNOWN`.
- **数学题**: a heading `## 1. 概述` is a finding of the script. Suggest the English unnumbered heading; do not rename it yourself. A proof step that uses "紧集" without explaining it is a readability finding at severity 3.
- **股票**: a research feature. A `KJ-*` price judgment whose appendix cites no `EV-*` and does not say `UNKNOWN` is severity 4. Do not judge whether the price is right.
