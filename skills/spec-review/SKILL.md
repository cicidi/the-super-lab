---
name: spec-review
description: |
  Use when the user wants a design/spec review (adversarial stress-test before
  implementation) or a work completion review (verify finished work against
  acceptance criteria). Use when the user asks for a spec review, sign-off, or
  acceptance verification.
license: MIT
compatibility: claude-code,opencode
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
  spec_bundle_version: "1.0.71"
  spec_built_at: "2026-12-27"
  spec_git_sha: "6f04d965"
---
<!-- SPEC-BUNDLE-START -->
> **SDD spec bundle** `1.0.71` · built 2026-12-27 · git `6f04d965`
<!-- SPEC-BUNDLE-END -->

# spec-review

`${CLAUDE_PLUGIN_ROOT}` is the root of the-super-lab, the plugin this skill comes from; Claude Code fills it in. Where it is left as written (the skill was copied instead of installed as a plugin), it means the the-super-lab checkout the skill was copied from.

`tools/run_spec_checks.py` and `tools/build_sdd_site.py` ship with the plugin and work on the repository of the current folder: run them from the repository you work on, as `python3 "${CLAUDE_PLUGIN_ROOT}/tools/<name>"` (ARD-DU). In a the-super-lab checkout, run its own `tools/`.

Two-branch review skill. Design review stress-tests a spec/design/proposal
before implementation. Work completion review verifies finished work against
acceptance criteria. Every finding in design review gets a severity rating;
only level 3+ issues are discussed — nitpicks and minor preferences are skipped
to avoid over-engineering.

Spec: `${CLAUDE_PLUGIN_ROOT}/docs/features/skill-factory/features/spec-review/design/spec-review-design.md` (flow diagrams: its `Flow` section). To change this skill, change the spec first, then this file.

## When to Use

- Spec, design doc, or proposal needs adversarial scrutiny before implementation
- Finished feature needs formal acceptance check against PRD/design
- User asks for review or sign-off

## When NOT to Use

- Code-level PR review (line-by-line diff review)
- Trivial one-line changes with no architectural impact
- The user asks for a devil's advocate or 杠精, or wants a conclusion argued against: use `devil-advocate`
- No concrete document or acceptance criteria to review against
- Purely conversational brainstorming without formal output

## Skill Dependencies

Judge a spec under review against `${CLAUDE_PLUGIN_ROOT}/skills/spec-organize/SPEC-STANDARD.md` chapters 1–3 and
`${CLAUDE_PLUGIN_ROOT}/skills/spec-html-standard/SPEC-PRESENTATION.md`; when HTML pages are in scope, also
`${CLAUDE_PLUGIN_ROOT}/skills/spec-html-standard/SPEC-HTML-STANDARD.md` (three standard files, ARD-CH restating ARD-BX). Also load content levels
(`${CLAUDE_PLUGIN_ROOT}/skills/spec-organize/CONTENT-PRIORITY.md`), the authority model
(`${CLAUDE_PLUGIN_ROOT}/skills/spec-organize/AUTHORITY-BY-CONCERN.md`), and `${CLAUDE_PLUGIN_ROOT}/skills/spec-organize/SPEC-SCOPE.md` — three review references beyond the three standard files (ARD-CI).

Report as findings: L1 content that is missing, code detail deeper than
`SPEC-STANDARD.md` Chapter 2 allows (a class hierarchy, a private method, the body of
an algorithm, a code listing), and any claim about current implementation that the
code does not support. Report them — never rewrite the spec or the code silently.
An interface, a data model or schema, a method name on an interface, an error
code or an API contract is at the right level and is not a finding.

Also load `${CLAUDE_PLUGIN_ROOT}/skills/spec-organize/SPEC-STANDARD.md` for **mechanical MUST** checks
(**ARD-P**: format rules are checked by script, not by judgment): path/filename, frontmatter, letter IDs, decision-log shape, size caps,
INDEX/dead links, and name collisions (two features, files, or IDs with the same name). `reference/` is not a committed type; `raw/` may exist locally and must not be committed — **suggest fixes only**, never apply edits.

Severity **≥3** when a MUST rule in SPEC-STANDARD is broken, for example: an open question is not `QUES-A` or has no owner or blocking flag; an `IMPL-*` is missing its dependency, the task it blocks, or its done line; body text outside decision-history carries strikethrough (a research feature's judgment-log and its evidence files are also allowed to, ARD-CO), or drops an old claim without linking the ARD that changed it (ARD-BM); two documents state the same fact differently; a cited figure states a fact not in prose or contradicts prose (ARD-CA) — name the SVG file; a Mermaid flowchart in a design's `## Flow` section is the text and may state what prose does not (ARD-DI), so report it only when it contradicts prose. Reader HTML fails the same bar when the strike toggle is missing, or when the section, subsection, and clause share one size. A broken **NICE** rule (ARD-BN) is severity 2: list it as skipped, do not discuss it.

**Readability** (PRD-M, ARD-BO): read each document as an undergraduate programmer who has only that document and the glossary in the parent design's appendix (a feature with no parent: the glossary in its own design, if it has one; ARD-DZ). A term or abbreviation used without explanation and absent from the glossary, or a section written as keyword strings or arrow chains that such a reader cannot follow, is severity **3**. Quote the sentence and propose the plain rewrite.

**Concise** (ARD-DY, ARD-EB; `SPEC-STANDARD.md` §Concise says what must stay, §Citing instead of repeating which repeats are fine): in text of any age, a fact stated twice or an optional section that only says it does not apply is severity **3**; name the copy to cut. The fix is a citation of the home (`SPEC-STANDARD.md` §Citing instead of repeating), never a second copy; one short sentence beside the citation is fine, and it may carry one value of the home (one number with its unit, one date, one name or one threshold) and a plain-word condition that makes the sentence true; a second value, an exception or a list beside it is a repeat. Open the home and compare that value: when it is the only one and equals the home, it is not a finding; when it differs, report two documents stating the same fact differently. Never ask for a value to be replaced by a vague word. A document that relies on a rule it neither states nor cites is severity **3**, also when a README or another document cites it; this means a rule that is specific to the feature or the document, never the rules of the standard itself. A rule that a spec and a skill both need, written out on both sides, is not a finding: no citation runs between the two. Repeats of one fact, or of one kind within one document, go in one table row that lists the places. Protected content that was left out to save words is severity **4**. A finished item that carries its mark (a done task, a case with its result, an answered question, a superseded decision) is neither a repeat nor a sentence to cut, so never propose to delete it or move it away; an answered question whose answer does not start with `decided` or `已定` is severity **3**, and the fix is the mark, never deleting the row; an existing answer that starts with `resolved` or `已解决` counts as decided and is not a finding (`SPEC-STANDARD.md` §Finished items stay, ARD-EH). A `## Flow` section is not checked for repeats. Do not ask for an optional section that has nothing to say.

**Self-consistency:** treat the spec's own rules as the standard and check the spec against itself — a rule it states but breaks, a Change Log version that raises a lower part than the change calls for (a removed requirement as PATCH, ARD-DN), a required section it lacks, a decision that the body still contradicts after it was superseded, a decision-log row most of whose text was overturned but is not struck, an old ARD amended by a later one with no `**后来的修改。**` line in its appendix (ARD-CR; applies to decisions dated 2026-11-26 or later), an ID from another feature cited without naming that feature, or a stage order where a later step forbids what an earlier step does. Each is severity ≥3. A decision that `decision_deps` names has no recorded outcome after something it rests on was struck or changed (ARD-DO): severity 3, and the fix is a question to the human — keep, change or drop. A missing `**Depends on:**` line alone is NICE.

**Parent initiative** (`docs/features/<parent>/` root, not `features/<sub>/`):
missing any of prd, design, decision-history, impl-plan, test-plan → severity **≥3**
(parent design **DSGN-E**, **TST-N**).

**Research features** (`proposal`, `synthesis`, `judgment-log`, `monitoring-plan`, `verification`; `SPEC-STANDARD.md` §Research topics): review format, consistency, and whether each conclusion has evidence. Do not judge whether a research conclusion is right; challenging conclusions belongs to the research skill. Severity **≥3**: a `KJ-*` with no `EV-*` and no `UNKNOWN`; an `EV-*` row with no URL or `raw/` path, or a pasted full article; an `EV-*` summary that states a judgment instead of a fact; an `RQ-*` missing from Conclusions; synthesis and judgment-log stating a judgment differently; a prediction past its due date with no `VER-*`; a failed prediction whose `KJ-*` is not superseded; a feature mixing research and software type names; a `KJ-*` with no `- 确认：` line, or a judgment-log or synthesis marked `state: final` while one is `待确认`; a prediction without `- 到期日：` as a full date, without `- 什么结果算错：`, with a failure condition nobody could check objectively on the due date (「偏软」, 「明显加大」) or one dated after the due date, or with no `MON-*` naming it; an evidence table without `来源级别` (`原文`/`转述`/`百科`); a struck `EV-*` that names no replacement or is still cited as basis; body text carrying dated review notes (「2026-11-26 核对：」) instead of the current position; a committed review report (it belongs in `raw/review/`). A research feature root needs proposal, synthesis and judgment-log only.

**Mechanical pass:** run `python3 "${CLAUDE_PLUGIN_ROOT}/tools/run_spec_checks.py" docs/features/<f>/` (or review tree), also when the repository under review has no `tools/` of its own; cite each finding with its `check` id in backticks and the full file name in the same table row or line, copied from the output (`` `ids` docs/features/<f>/prd/<f>-prd.md ``) — **suggest fixes only**. Harness cases of this skill itself, only in the-super-lab: `python3 skills/spec-review/tests/run_case_checks.py` (`cases/README.md`). SDD map: `${CLAUDE_PLUGIN_ROOT}/skills/SDD-DELIVERABLES.md`.

**Contract authority:** `${CLAUDE_PLUGIN_ROOT}/docs/features/skill-factory/features/spec-review/design/spec-review-design.md`
(DSGN-A) defines this skill's inputs, outputs, and boundary; `${CLAUDE_PLUGIN_ROOT}/docs/features/spec-driven-development/design/spec-driven-development-design-skill-contracts.md`
says how the SDD skills divide the work. If this body and the contract
disagree, the contract wins; change the contract first. This applies document-standard
`DSGN-G` (authority by concern: the design owns intended behavior); a conflict between
spec and code is reported, not silently picked.

## Example Domains

Illustrations, not gold. Report only. Do not edit the spec.

- **盖 shed**: a design that skips the permit limit is severity 4. Write the gap under `docs/features/garden-shed/raw/review/`.
- **北京旅游**: "the hotel is cheap" with no source is severity 3. Ask for a URL, or require `UNKNOWN`.
- **数学题**: a heading `## 1. 概述` is a mechanical MUST. Suggest the English unnumbered heading. Do not rename it yourself. A proof step that uses "紧集" without explaining it is a readability finding at severity 3.
- **股票**: a research feature. A `KJ-*` price judgment whose appendix cites no `EV-*` and does not say `UNKNOWN` is severity 4. Do not judge whether the judgment is right. The report goes in `raw/review/`, not a committed `docs/work-review/`.

## Process

### Step 0: One choice at a time

1. Read `SPEC-STANDARD.md` chapters 1–3 and `SPEC-PRESENTATION.md`; add `SPEC-HTML-STANDARD.md` when reviewing HTML.
2. Decide whether the work is a new document or an edit. If an edit, name every document that states the same fact.
3. If the user did not name the documents, the first choice is which tree to review: ask it before writing the table. Then write findings at severity 3+ in this table. Do not edit the spec.

| # | 问题 | 严重度 | 选项 A | 选项 B | 建议 | 附加题 |
|---|---|---|---|---|---|---|

4. Ask row 1 only. After the answer, ask the 附加题 (an optional follow-up question for that row) when that cell is non-empty, then the next row.

---

## Branch A: Design Review

Stress-test a spec, design doc, or proposal. Find hidden assumptions,
missing edge cases, risks, and better alternatives before implementation.

### Severity Gate

Rate every finding on a 5-point scale:

| Level | Meaning | Action |
|-------|---------|--------|
| 5 — Critical | Would break the system or require major rework | Must fix |
| 4 — Important | Significant design flaw or missing requirement | Should fix |
| 3 — Worth discussing | Real concern but not blocking | Discuss, decide |
| 2 — Minor | Nice-to-have, stylistic preference | Skip |
| 1 — Nitpick | Typo, formatting, wording preference | Skip |

A finding is level 3 or higher only when at least one of these holds: it breaks a MUST rule; two places disagree; someone who follows the document would do the wrong thing or get stuck. Say which one in the finding. A wish for more reasons or detail is level 2. A point the documents already decide with a reason, or already list as an open question, is not a finding. One exception (ARD-EC): when you have evidence that such a decision is wrong (its reason no longer holds, a later decision or the owner's own words contradict it, a measured cost), report it as a **challenge** at level 3. Say what is wrong and give the evidence; the fix is a question to the human, keep or change, never a rewrite of your own. First read that decision's appendix entry: a `**Challenged.**` (`**复议。**`) line that answers the same argument closes it, and only new evidence reopens it. Wanting it done another way is not evidence. In the Step 0 table, the 附加题 of a challenge row asks why the decision is kept; write the answer and the reason in the report, where spec-write reads them. Before you write a finding of level 3 or higher, look through all the documents under review for the sentence that comes closest to answering it; if that sentence answers it, drop the finding; for a challenge, the decision's own reason is not that sentence. What a document says about itself (an example, a draft, built on simulated data) is settled: read it that way and do not ask which it is. The Concise and Readability rules hold for text of any age (ARD-EB). Propose each fix at the size the problem needs: do not shrink it to fit the edit limit; when it is larger than the limit, say so, and spec-write then splits it or asks for an exception (ARD-ED). Keywords may be English or Chinese in any document, so their language is never a finding (§Keywords, ARD-EA). Before you write that a file, section or id is missing, open the exact path the document gives, from the root of the repository under review.

### Choose Intensity

Pick the mode without asking: **Full Adversarial Review** when the target is a parent spec or a skill contract, or the user asks for an adversarial review or sign-off; **Quick Scan** otherwise.

Step 0 is the only way to ask. One table row at a time. Do not add a second menu that batches every finding into "quick scan or full review". If every finding is level 2 or below, say the doc passes, still write the report, and stop.

### Web Search

Both modes search the web. Before the first search, check whether the user keeps this machine offline (a line `offline:` in `CLAUDE.local.md` or `~/.claude/CLAUDE.md`): `${CLAUDE_PLUGIN_ROOT}/CONVENTIONS.md`, Offline. Make no web call before you have the answer, not even in the same step. When the setting is on, skip the searches, look for evidence in the repository and its history, and say in the report's Summary that the web was not searched.

### Quick Scan

1. Read the target document. Run the mechanical pass. Where the target leans on a rule, value or schedule of
   another document, linked or only named ("the schedule that billing uses"), open that document and compare every
   value and condition. A difference, or a rule you cannot find there, is a finding.
2. Challenge every claim: is this assumption valid? Is this edge case covered?
   Are there industry alternatives the doc ignores? Does the spec obey its own
   rules? Can an undergraduate follow each section?
3. Search the web for conflicting evidence or better patterns (at least one
   search per major claim).
4. Rate every finding 1-5 using the severity scale.
5. Write `docs/features/<f>/raw/review/YYYY-MM-DD-spec-review-<topic>-gaps.md` (document-standard DSGN-B naming; do not commit `raw/`):

```markdown
# Gap Report — {document}

## Summary
- {N} findings: {critical} critical, {important} important, {discuss} worth discussing
- {skipped} skipped (level 1-2)
- Verdict: PASS / NEEDS WORK

## Critical (5)
| # | Finding | Section | Evidence | Fix |
|---|---------|---------|----------|-----|

## Important (4)
...

## Worth Discussing (3)
...

## Skipped (1-2)
{N} minor items skipped — see appendix.
```

### Full Adversarial Review

For important documents where the cost of being wrong is high.

#### Phase 1: Independent Critique

Launch two reviewers in parallel:

**Reviewer A — Scrutiny + Web Search:**
1. Read the target document.
2. For each section, challenge: assumptions, feasibility, risks, edge cases.
3. Search the web for each major claim or decision. Find industry patterns,
   conflicting evidence, or superior alternatives. Cite URLs.
4. Output structured findings: `section`, `concern`, `evidence` (with URLs),
   `severity` (1-5), `proposed_fix`.

**Reviewer B — Cross-Check:**
1. Read the target document independently (do NOT see Reviewer A's output).
2. Critique for: correctness (factual errors), completeness (missing content),
   clarity (ambiguous wording), consistency (internal conflicts).
3. Check every claimed constraint — is it real or assumed? One that comes from another document: open that document
   and compare every value and condition.
4. Output structured findings: `section`, `concern`, `evidence` (doc line
   numbers or code references), `severity` (1-5), `proposed_fix`.

#### Phase 2: Resolution

The coordinator (the driving agent):

1. **Filter by severity.** Drop all level 1-2 findings from both reviewers.
   Only 3+ proceeds.
2. **Compare findings.** If both reviewers independently flag the same issue →
   accept the finding and note the fix. If only one reviewer flags it → brief
   review: does the finding have concrete evidence? Yes → accept. No → skip.
3. **Conflicts.** If reviewers disagree on severity or fix approach, run a
   focused debate (max 3 rounds):
   - Round 1: Each side states their case in ≤3 sentences.
   - Round 2: Rebuttals with evidence (citations or code references).
   - Round 3: Final positions, ≤2 sentences each. No new evidence.
4. **Judge ruling.** After debate, rule: accept proposal / reject / compromise.
   Ruling is final. Tie → mark as "deferred" in report, do not re-debate.

#### Phase 3: Report

Write `docs/features/<f>/raw/review/YYYY-MM-DD-spec-review-<topic>.md` (do not commit `raw/`):

```markdown
# Review Report — {document}

## Summary
- Reviewed by: 2 independent reviewers
- Findings (3+): {N} — {critical}C, {important}I, {discuss}D
- Skipped (1-2): {N}
- Debated: {N} issues, {resolved} resolved, {deferred} deferred
- Verdict: APPROVED / NEEDS REVISION / BLOCKED

## Accepted Findings
| # | Level | Section | Finding | Fix |
|---|-------|---------|---------|-----|

## Deferred
| # | Issue | Why deferred |
|---|-------|-------------|

## Skipped (1-2)
{N} minor items — see appendix for full list.
```

---

## Branch B: Work Completion Review

Verify finished implementation against scope, design, and PRD. Produce a
signed acceptance report or a rejection with specific action items.

### Phase 1: Collector

Gather all work context:

1. Read the PRD, design doc, spec, and implementation plan provided by the user.
2. Search related GitHub issues (keyword-filtered by topic).
3. Read git log (commits since base branch).
4. Scan the test directory and existing test files.

Synthesize `docs/features/<f>/raw/review/YYYY-MM-DD-spec-review-<topic>-acceptance.md` (do not commit `raw/`) with three sections:

**Acceptance Criteria** — derived from the source documents. Each criterion has
a source (doc + line), priority (MUST/SHOULD/NICE), and what "done" means.

**Test Plan** — concrete scenarios. Each has Type (E2E/unit/integration/manual),
Steps, and Expected Behavior. Describe WHAT to test, not HOW to implement.

**Regression Guard** — existing features that must not break. Each with the
test command that verifies it.

### Phase 2: Reviewer

Execute the test plan:

1. Run the existing test suite. Record pass/fail counts.
2. For E2E scenarios: write Playwright scripts from the test plan Steps,
   start the dev server, run tests, screenshot failures.
3. For API scenarios: use curl/httpie to hit endpoints, verify responses.
4. For manual scenarios: walk the code paths, verify logic.
5. Check git diff coverage against acceptance criteria — every changed file
   should trace to a criterion.
6. Scan for debug code, hardcoded secrets, stray console.log.

### Phase 3: Sign-Off

Produce `docs/features/<f>/raw/review/YYYY-MM-DD-spec-review-<topic>-report.md` (do not commit `raw/`):

**REJECTED** (any MUST criterion is FAIL or MISSING):
- Failed criteria table: #, criterion, status (FAIL/MISSING), reason, fix target
- Action items for the implementer

**ACCEPTED** (all MUST criteria pass; a SHOULD or NICE criterion that fails does not reject the work, ARD-DK):
- Signed criteria table: #, criterion, status (PASS), evidence (file:line + test result)
- Not-passed table: every SHOULD or NICE criterion that is FAIL or MISSING, with status and reason
- Append `[SIGNED]` to each passed criterion in acceptance.md

## Quality Gates

### MUST (block)

- [ ] Level 1-2 findings filtered out, not debated
- [ ] Report always written under `raw/review/`, also when the document passes; the commit's `Spec-Review:` line cites it
- [ ] Work completion: Reviewer actually executes tests, doesn't just read code

### NICE (warn)

- [ ] Reviewer citations include specific doc line numbers or URLs

## Anti-Patterns

- **Bikeshedding.** Debating level 2 findings. The severity gate exists to prevent this.
- **Vague sign-off.** "Looks good" is not acceptance. SIGNED needs file:line and test result.

## Sources

- devil-advocate (skill-factory): 3-agent con/pro/judge debate pattern, max 5 rounds
- contrarian-review (skill-factory): 2-mode structure, web search mandate, cross-model review
- work-review (skill-factory): collector/reviewer gatekeeper pattern for work acceptance
- User requirement: severity gate (5-point scale, 1-2 skipped), "不要钻牛角尖"
- `${CLAUDE_PLUGIN_ROOT}/skills/spec-organize/SPEC-STANDARD.md`: section headings, IDs, and paths
