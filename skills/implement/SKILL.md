---
name: implement
description: |
  Use when implementing work described in a spec or set of tickets. Drives TDD
  at pre-agreed seams, runs typechecking and tests, and closes out with code
  review before committing.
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
  source_url: https://github.com/mattpocock/skills/blob/main/skills/engineering/implement/SKILL.md
---

# implement

Implement the work described by the user in the spec or tickets.

Delegate the test-driven work to /auto-tdd at pre-agreed seams. auto-tdd is
the user's replacement for the upstream /tdd skill; let it ask basic or auto mode.

Run typechecking regularly, single test files regularly, and the full test suite once at the end.

Once done, review the work with /matt-code-review. If matt-code-review is not
installed, fall back to the generic /code-review.

Commit your work to the current branch.

## Ticket status

When the work comes from tickets made by /spec-ticket, keep the tracker in step
with the work, one ticket at a time. The next session (often on another branch
or worktree) reads the tracker to find where to continue, so a ticket that is
finished but not marked is work someone will start again.

The tracker is the `tracker:` line: the project's `CLAUDE.local.md` first, then
`~/.claude/CLAUDE.md` (`local` when neither has one). In SDD it is the private
repo `github:cicidi/agent-job-tracker`. Every tracker change goes through the
operations in /spec-ticket's "Claim, handoff, resume" section (SDD ARD-CT).

- **Resume first.** On a new branch, worktree or session, run spec-ticket
  `resume` for the feature before anything else.
- **Pick.** Take a ticket whose blockers are all done. Never start a blocked
  one, and never one another session holds (spec-ticket `claim` stops you).
- **Claim it before the first edit:** spec-ticket `claim`.
- **Mark it done** once its tests pass and the review is finished: spec-ticket
  `done` (it names the commit).
- **Stopping early, or the session is ending.** Run spec-ticket `handoff`: the
  ticket stays claimed and the handoff says what is left, so the next session
  does not have to work it out.

spec-ticket's claim, done, handoff and resume cover GitHub and local. On Jira,
move the issue to In Progress and then Done, and write the handoff as a comment
by hand.

Only the ticket changes. The spec documents stay as they are: the tracker never
writes back into them.

## Skill Dependencies

Classify the change before touching the spec. `skills/spec-organize/CONTENT-PRIORITY.md`
and `skills/spec-organize/AUTHORITY-BY-CONCERN.md` define the difference between a
behavior change and an implementation-only change. Refactoring, renaming, internal
optimization, and framework migration do not require a spec edit; a change to
externally observable behavior does — make that spec edit with /spec-write.

When code and spec disagree, do not silently rewrite either one. Report the
conflict, show the evidence on both sides, and ask.
