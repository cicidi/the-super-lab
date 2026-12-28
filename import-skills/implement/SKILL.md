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
  when_to_use: |
    When a spec and tickets are ready for implementation. When the work has
    clear acceptance criteria and pre-agreed testing seams.
  when_not_to_use: |
    When the spec is still fuzzy or decisions are unmade — use wayfinder or
    research (its interview method) first. When there are no tickets to work from.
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

Delegate the test-driven work to /auto-tdd at pre-agreed seams. auto-tdd is
the user's replacement for the upstream /tdd skill; let it ask basic or auto mode.

Run typechecking regularly, single test files regularly, and the full test suite once at the end.

Once done, review the work with /matt-code-review. If matt-code-review is not
installed, fall back to the generic /code-review.

Commit your work to the current branch.

**A feature before the first edit.** A hook refuses edits in a checkout whose `CLAUDE.local.md`
names no feature (SDD ARD-DB). It checks every edit, whether or not the work comes from tickets.
Follow its message: ask the user what the work is, activate the feature, then go on. Never switch
the check off to get past it.

## Ticket status

When the work comes from tickets made by /spec-ticket, keep the tracker in step
with the work, one ticket at a time. The next session (often on another branch
or worktree) reads the tracker to find where to continue, so a ticket that is
finished but not marked is work someone will start again.

The tracker is the one /spec-ticket step 3 finds: `coworker tracker resolve`, or,
when `coworker` is not on PATH, has no `tracker` command, exits non-zero or does not
print one JSON object, the `tracker:` line: the project's `CLAUDE.local.md` first, then
`~/.claude/CLAUDE.md` (`local` when neither has one). In SDD it is a private
repo, `github:<owner>/<tracker repo>`. Every tracker change goes through the
operations in /spec-ticket's "Claim, handoff, resume" section (SDD ARD-CT).

- **Resume first.** On a new branch, worktree or session, run spec-ticket
  `resume` for the feature before anything else.
- **Pick.** Take a ticket whose blockers are all done. Never start a blocked
  one, and never one another session holds (spec-ticket `claim` stops you).
- **Claim it before the first edit:** spec-ticket `claim`.
- **Mark it done** once its tests pass, the review is finished and the work is
  committed: spec-ticket `done` (it names the commit).
- **Stopping early, after a PR merges, or the session is ending.** Run spec-ticket `handoff`: the
  ticket stays claimed and the handoff says what is left, so the next session
  does not have to work it out.

spec-ticket's claim, done, handoff and resume cover GitHub, local and Jira. The
Jira steps were never tested: when one fails, report it and suggest opening an
issue (spec-ticket ARD-W).

The tracker never writes back into the spec documents. The marks below are
written by this skill, not by the tracker.

## The spec is part of the delivery

The test-plan is delivered with the code, like the tests themselves (SDD ARD-CZ).
When the work changes behavior someone outside can see, a decision, a task or a
test, update all three in the same PR, with /spec-write:

- **design**: the behavior as it is now.
- **impl-plan**: the task that does it.
- **test-plan**: a case for each new or changed behavior, naming the automated
  test that runs it. A user interface needs a test in a real browser, not one
  that reads the page's source. Write "by hand" and the steps only for what
  cannot be automated.

A refactoring, a rename or an internal optimization changes none of them. One
exception: when the thing renamed or changed is a name the design states (an
interface, a method on it, a field, an error code), update the design where it
states that name, in the same PR, with /spec-write.

## Progress marks

When the feature has an impl-plan under `docs/features/`, keep its marks in step
with the work. The coworker dashboard counts them on each session's row; a task
without a mark is shown as "without a mark" and does not count as done (SDD
ARD-CY; the forms are in `SPEC-STANDARD.md`, "impl-plan tasks" and "test-plan
results"). Marks are the one edit of the spec made without /spec-write.

- **Before the first edit of a task**, set the status line of its `IMPL-*` to
  `Status: in progress`.
- **When its tests pass, the review is finished and the work is committed**, set
  it to done with the date and that commit or the PR, in this form:
  `Status: done 2026-12-26 (a1b2c3d)`.
  A checker rejects a line where the date is missing or stands inside the brackets.
- **After the final test run**, write the result of each `TST-*` case the run
  covered, a failure too, with the date: `pass 2026-12-26`, or
  `fail 2026-12-26: <reason>`. The checker rejects one without it.
  /auto-tdd has written those it ran itself. Never write
  a result for a case that was not run. A case whose behavior you changed goes
  back to `not run` until it is run again; a case that now fails sets
  its task back to `in progress`.
- A task or case without the mark gets one when you touch it. Leave the others.
  In a table without the column, add `Result` as the last one.
- Use the Edit tool for these edits, not a shell command: the dashboard learns
  from it which feature the session works on.
- Commit the finished marks together, after the commit of the work they name.
  In a repo with the SDD git hooks that commit needs the `Tracker:` line. It
  needs no `Spec-Review:` line and no question about a review, as long as it
  changes nothing but marks (SDD ARD-DE).
- When the ticket and the mark disagree, check the commits and the tests, then
  correct both.

## Skill Dependencies

Classify the change before touching the spec. `CONTENT-PRIORITY.md` and `AUTHORITY-BY-CONCERN.md`
of the `spec-organize` skill define the difference between a
behavior change and an implementation-only change. Refactoring, renaming, internal
optimization, and framework migration do not require a spec edit; a change to
externally observable behavior does, and so does a rename or change of a name the
design states — make that spec edit with /spec-write.
The-super-lab's own skills are a different plugin from this one, so their files are named by skill and file, not by path: load that skill to find its folder.

When code and spec disagree, do not silently rewrite either one. Report the
conflict, show the evidence on both sides, and ask.
