---
name: implement
description: |
  Use when the user wants any item of a ticket file, a task list, a tracker, a
  plan or a spec carried out, whatever words they use: "do ticket T-1",
  "finish the second one", "build what the spec says", 做工单, 完成第一条, 按 spec
  实现. Load it first, before you open the ticket or run a command, also when
  the ticket looks small. It drives TDD at the agreed seams, runs typechecking
  and tests, and closes with a code review before the commit.
license: MIT
compatibility: claude-code,opencode
metadata:
  triggers:
    - implement
    - build
    - implement tickets
  audience:
    - developers
  source_author: mattpocock
  source_url: https://github.com/mattpocock/skills/blob/a4351dd7ce7ab86cc94a183efb05abaccbae2470/skills/engineering/implement/SKILL.md
  imported: "2026-08-02"
---

# implement

Implement the work described by the user in the spec or tickets.

When the user passes a ticket reference, fetch the ticket, and its spec if it names one, from the tracker and state its title before starting. When it is not clear which ticket is meant, ask.

Spec: `docs/features/skill-factory/features/implement/design/implement-design.md` in the the-super-lab repository (flow diagrams: its `Flow` section). To change this skill, change the spec there first, then this file.

In Codex, for nested calls read the named installed SKILL.md in this session with the same inputs and return with its result.

Before outbound work (including downloads, connectors and delegated searches), check separately and wait. Read the first `offline:` line in order from the project root’s `AGENTS.local.md`, `CLAUDE.local.md`, then `~/.claude/CLAUDE.md`. Match case-insensitively. No line or a trimmed value of false permits online work. Otherwise use local resources only. Pass that limit to delegates and report skipped steps. Resolve slash commands through the client. If the required review has no available equivalent, stop before commit. Use the documented fallback for missing tools or services, otherwise stop at the affected step and report the dependency.

## When to Use

- A spec and its tickets are ready to be built
- The work has clear acceptance criteria, and the testing seams are agreed

## When NOT to Use

- The spec is still fuzzy or decisions are open: use wayfinder first, or research with its interview method
- There are no tickets to work from

## Process

Delegate the test-driven work to /auto-tdd at pre-agreed seams. auto-tdd is
the user's replacement for the upstream /tdd skill; let it ask basic or auto mode.

Run typechecking regularly, single test files regularly, and the full test suite once at the end.

Once done, review the work with /matt-code-review. If matt-code-review is not
installed, fall back to the generic /code-review.

Commit your work to the current branch.

**A feature before the first edit.** A hook refuses edits in a checkout where neither
`AGENTS.local.md` nor `CLAUDE.local.md`, its old name, names a feature, whether or not
the work comes from tickets. Follow its message: ask the user what the work is, activate the feature, then go on. Never switch the check off to get past it.

## Ticket status

When the work comes from tickets made by /spec-ticket, keep the tracker in step with the work, one
ticket at a time. A finished ticket that is not marked is work somebody will start again.

Load the /spec-ticket skill first. Its script does each step; the skill gives the path, and says
what to do when the script refuses or is missing, or when the tracker is Jira.

1. On a new branch, worktree or session: `resume --goal "<goal>"`, before anything else.
2. `next` lists the tickets that may be taken. Never start one that is blocked or that another
   session holds.
3. `claim <n>` before the first edit.
4. `done <n>` when the tests pass, the review is finished and the work is committed. Check that the
   commit it prints is the right one.
5. `handoff` when you stop early, after a PR merges, or when the session is ending. It says what is
   left, so the next session does not have to work it out.

The tracker never writes back into the spec documents. You write the marks below.

## The spec is part of the delivery

Work that only builds what the documents already say needs no edit of the spec, only the marks below.
For any other change, classify it first. The test-plan is delivered with the code, like the tests themselves.
`CONTENT-PRIORITY.md` and `AUTHORITY-BY-CONCERN.md` of the `spec-organize` skill say what a behavior
change is and what only changes the implementation. That skill is in another plugin; load it to find
its folder.

- **Someone outside can see the change, or it changes a decision, a task or a test:** update all
  three in the same PR, with /spec-write.
  - **design**: the behavior as it is now.
  - **impl-plan**: the task that does it.
  - **test-plan**: a case for each new or changed behavior, naming the automated test that runs it.
    A user interface needs a test in a real browser, not one that reads the page's source. Write
    "by hand" and the steps only for what cannot be automated.
- **The design states the name you change** (an interface, a method on it, a field, an error code):
  update the design where it states that name, in the same PR, with /spec-write.
- **Any other refactoring, rename, internal optimization or framework migration:** no spec edit.

When code and spec disagree, do not silently rewrite either one. Report the conflict, show the
evidence on both sides, and ask.

## Progress marks

When the feature has an impl-plan under `docs/features/`, keep its marks in step with the work. A
task without a mark does not count as done. Marks are the one edit of the spec made without /spec-write.

Write them with `spec.py mark <file> <id> <state> [text]`, which fills in the date. It is in the same
folder as the script of /spec-ticket; load that skill to find the folder:

- **Before the first edit of a task:** `IMPL-X "in progress"`.
- **When its tests pass, the review is finished and the work is committed:** `IMPL-X done <commit or PR>`.
- **After the final test run:** `TST-X pass` or `TST-X fail "<reason>"` for each case the run covered,
  a failure too. /auto-tdd has written those it ran itself. Never write a result for a case that was not run.
- **You changed the behavior of a case:** `TST-X "not run"`, until it is run again. A case that now
  fails sets its task back to `in progress`.
- A task or case without a mark gets one when you touch it. Leave the others.

In a checkout without an active feature (Process says which file names it), or without the script, use
the Edit tool instead, because the dashboard learns the feature from it. The forms are `Status: done 2026-12-26 (a1b2c3d)`,
`pass 2026-12-26` and `fail 2026-12-26: <reason>`; a checker rejects one without the date. In a table
without the column, add `Result` as the last one.

Commit the finished marks together, after the commit of the work they name. That commit needs the
`Tracker:` line, which `claim` and `resume` print, but no `Spec-Review:` line and no question about a review, as long as it changes
nothing but marks. When the ticket and the mark disagree, check the commits and the tests, then
correct both.
