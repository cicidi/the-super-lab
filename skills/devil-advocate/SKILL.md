---
name: devil-advocate
description: |
  Use when the user wants a conclusion, plan, recommendation, root cause or
  document argued against before acting on it: "devil's advocate", "play
  devil's advocate", "advocate review", "argue against this", "杠精",
  "唱反调", "对立审查", "advocate 讨论". Use when a research result needs to be
  challenged, not only checked for format.
license: MIT
compatibility: claude-code,opencode,codex
metadata:
  triggers:
    - devil advocate
    - devil's advocate
    - advocate review
    - argue against this
    - challenge this conclusion
    - 杠精
    - 唱反调
    - 对立审查
---

# devil-advocate

Find out whether a conclusion holds by having it argued. Three fresh agents
take a role each: con attacks, pro defends, a judge rules on the evidence. At
most five rounds, then a vote.

Spec: `${CLAUDE_PLUGIN_ROOT}/docs/features/skill-factory/features/devil-advocate/design/devil-advocate-design.md` (flow diagrams: its `Flow` section). To change this skill, change the spec first, then this file. `${CLAUDE_PLUGIN_ROOT}` is the package root supplied by Claude Code. In Codex, resolve this installed SKILL.md through symlinks and use the parent of its `skills` directory in every command. For a loose copy use the matching source checkout. Read `${CLAUDE_PLUGIN_ROOT}/CONVENTIONS.md`, Client workflow and Offline, before starting.

## When to Use

- A research result, root cause or recommendation is about to be acted on
- A plan, proposal or design needs someone to argue against it
- The user asks for a devil's advocate, an advocate review, or 杠精

## When NOT to Use

- Checking a spec against the spec standard, or accepting finished work: use `spec-review`
- Reviewing code: use a code review skill
- There is no conclusion yet: use `research` to reach one first
- A small, cheap decision nobody asked to have argued: the debate costs three
  agents a round

## Process

You, the driving agent, count the rounds, pass on what is unresolved and write
the files. You do not argue a side. Never change the thing under review.

The user asked for the debate, so hold it, also when the answer looks plain to
you. Your own check is one more agent that agrees with itself.

### Step 1: Prepare

1. **Find the subject.** What the user named, or else the latest conclusion in
   the conversation. A conclusion the user states in the message is the subject
   in the user's own words, also when a file in the repository says the same or
   more: that file is evidence. Not clear: ask one question. When you are
   unattended (a subagent, or a non-interactive session) do not ask. If there is
   still no subject, stop: hand back that it is missing and where you looked.
2. **Read it in full**, with the evidence it cites. A subject that is not a
   file is first written out as numbered claims at the top of the discussion
   file, so that all three agents argue about the same words. Every numbered
   claim must be in the user's message; quote the words it comes from. What only
   a file says is not a claim of the user: leave it out.
3. **Choose the output folder**: `raw/review/` of the feature the subject
   belongs to, or `docs/state/review/` when there is no feature. In a git
   repository, run `git check-ignore` on the path. If it is not ignored, add it
   to the file that `git rev-parse --git-path info/exclude` prints, and say so
   when you hand back.
4. **Create the discussion file**,
   `YYYY-MM-DD-devil-advocate-<topic>-discussion.md`. Tell the user what is
   under review, that it takes at most five rounds, and where the output goes.
   Then start; do not wait for a confirmation. If a file of that name exists, add
   `-2` (then `-3`) to the topic: earlier debates are not in git.
5. **Record who argues against whom.** Only when the subject is a file and
   `CLAUDE_CODE_SESSION_ID` is set, run once
   `ww session relate "$CLAUDE_CODE_SESSION_ID" --against-writer <absolute path of the subject>`.
   walter-worker looks up the session that wrote the file and stores that this one
   argues against it. When the command is missing or fails, go on: do not retry, and
   do not mention it.

### Step 2: Debate, at most five rounds

Dispatch three new agents one after the other: con, pro, judge. Round 1 covers
the whole subject. Later rounds cover only the items the judge deferred.

Before round 1, check whether the user keeps this machine offline
(a line `offline:` in `AGENTS.local.md`, `CLAUDE.local.md` or `~/.claude/CLAUDE.md`):
`${CLAUDE_PLUGIN_ROOT}/CONVENTIONS.md`, Offline. When the setting is on, tell every
agent to use only the files and the git history, and say in the report that the
web was not searched.

Give every agent the subject, the evidence it cites, the absolute path of the
discussion file, and these two rules:

- Search the files, the git history and the public web for evidence, but put no
  internal IDs, hostnames, customer data or code into a query that leaves the
  machine.
- Append your full output to the discussion file under `## Round <n>: <role>`,
  and change nothing else. Read the arguments of the others there.

Do not retell one agent's arguments to the next; the discussion file has them.
When an agent returns, look whether its section is there. If not, add its output
word for word before you dispatch the next one.

**Con**

```
You are CON. Attack the subject and find where it is wrong.

Input: the subject and its evidence; after round 1, only the deferred items
with both sides' last arguments.

Look at: assumptions, completeness, feasibility, risks, better alternatives.
For a research conclusion or a root cause, also ask: does the evidence support
it, and what else would explain the same evidence?

For each argument give: Claim (one sentence), Evidence (file and line, commit,
or URL), Impact (high, medium or low). No evidence, no argument. If you find
nothing that holds, say so.
```

**Pro**

```
You are PRO. Defend the subject.

Input: the subject and its evidence, and CON's high and medium arguments.

Answer every argument, one by one: ACCEPT (CON is right) or REFUTE (with
evidence: file and line, commit, or URL). Accept what is right: a valid
criticism is a finding, not a defeat. You may add evidence that supports the
subject.
```

**Judge**

```
You are the JUDGE. Rule on the evidence, not on who argues better.

Input: the subject and its evidence, CON's arguments, PRO's answers, and all
rulings of earlier rounds. Those rulings stand; the verdict covers them too.

Rule once on every argument:
- CON holds: solid evidence that PRO accepted or could not refute
- PRO holds: PRO's evidence is stronger, or CON gave no specific evidence
- Deferred: the evidence on both sides is truly equal. Not a way out of a
  hard decision
- Unresolved: as deferred, but what would settle it cannot be found in the
  files, the history or on the web. Say what would settle it

Output: a table (claim, evidence, answer, ruling, reason), the deferred and the
unresolved items, and a verdict on the subject as it now stands: HOLDS, HOLDS WITH CHANGES, or
DOES NOT HOLD.
```

After each round:

- **Low-impact arguments** go straight into the report. They are not debated.
- **Con has no high or medium argument:** skip pro and judge, and go to Step 4.
  In a later round, a deferred item con no longer argues counts as PRO holds.
- **Unresolved items** go into the report with what would settle them. They are
  not debated again.
- **Nothing deferred:** go to Step 4. **Deferred items left:** next round, or
  Step 3 after round five.

If an agent leaves out evidence or skips an argument, dispatch it once more. If
it is still missing, say so in the discussion file and count that item as
unresolved. If you cannot dispatch agents at all, play the three roles in turn
yourself and write at the top of the report that no independent agents were
used, so it is worth less.

### Step 3: Vote, only after round five

Dispatch three new agents with the discussion file. Each votes CON, PRO or
ABSTAIN on every unresolved item, with one sentence of reason. More votes wins.
A tie is reported as unresolved. Append the votes to the discussion file.

### Step 4: Report

First read the discussion file: each round needs its con, pro and judge section
(con alone when it had nothing of weight). Add what is missing word for word.

Write `YYYY-MM-DD-devil-advocate-<topic>.md` in the same folder. Write it in the
language the user writes in: translate the headings, the table and what you take
from the discussion file. Keep the verdict words, code and quotes as they are.

```markdown
# Devil's Advocate: {subject}

## Verdict
HOLDS / HOLDS WITH CHANGES / DOES NOT HOLD, because of {items}

## What CON got right
| # | Claim | Evidence | Impact | Suggested change |
|---|-------|----------|--------|------------------|

## What was refuted
| # | Claim | Why it does not hold |
|---|-------|----------------------|

## Unresolved
| # | Claim | What would settle it |
|---|-------|----------------------|

## Low impact, not debated
```

- **HOLDS**: no argument of CON's held.
- **HOLDS WITH CHANGES**: some held, and the main claim still stands.
- **DOES NOT HOLD**: an argument that held overturns the main claim.

Take the verdict of the last judge. After a vote, update it by the votes. If
no judge ever ruled (con had nothing of weight in round 1), it is HOLDS.

Then tell the user, in their language: the verdict, the three to five findings
that matter most, what is unresolved, and the absolute path of both files, starting with `/`. The user
decides what to accept. Change nothing yourself.

## Quality Gates

### MUST (block)

- [ ] The subject was read in full before round 1
- [ ] Con, pro and judge were separate new agents, or the report says they were not
- [ ] Every debated argument has evidence, an ACCEPT or REFUTE, and a ruling, or is listed as unresolved
- [ ] At most five rounds
- [ ] Both files are written, and neither is committed
- [ ] The discussion file holds the full output of every agent
- [ ] The report is in the language the user writes in
- [ ] The subject was not changed

## Anti-Patterns

- **Vague attack.** "This might not work" with no reason. The judge rules for pro.
- **Pro never concedes.** Arguing against a point that is plainly right.
- **Judge defers everything.** Defer only when the evidence is truly equal.
- **Telling an agent what you expect.** Give it the subject and the evidence, not your own opinion.

## Sources

- The first version of this skill (2026-06-11): the con, pro and judge roles, five rounds, the majority vote, two output files
- User requirement: bring it back as one skill with its own spec (2026-12-26)
- Four blind runs with a small model (2026-12-27, ARD-C)
