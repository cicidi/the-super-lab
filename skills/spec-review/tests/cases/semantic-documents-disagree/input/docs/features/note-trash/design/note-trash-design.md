---
feature: note-trash
type: design
state: draft
health: active
owner: test
last_verified: 2026-12-26
---

# Note trash — design

## Problem Statement

Today a deleted note is gone at once, and users ask support to bring it back.

## Solution

Deleting sets a deletion date on the note instead of removing its row. A job that runs once a day removes old rows.

## User Stories

The user stories are in the [PRD](../prd/note-trash-prd.md).

## Implementation Decisions

The trash is a column on the notes table, not a second table, because restoring is then one update.

## Design

**DSGN-A Delete.** Deleting a note sets its `deleted_at` column to the current time (PRD-A). The note list leaves out every note with a value in that column.

**DSGN-B Clean up.** A job runs every night at 03:00 and removes every note whose `deleted_at` is more than 7 days ago (PRD-B).

**DSGN-C Restore.** Restoring a note clears `deleted_at`, and the note is back in the list at once (PRD-C).

## Testing Decisions

The tests set `deleted_at` by hand and call the clean-up function directly, so that no test has to wait.

## Out of Scope

Sharing the trash with other users is out of scope, as in the PRD.

## Further Notes

The database is SQLite.

## Alternatives Considered

A second table for deleted notes was rejected, because every new column would have to be added twice.

## Drawbacks

Every query on notes has to leave out the deleted ones.

## Risks and Mitigations

A query that forgets the filter shows deleted notes. All queries go through one function that adds the filter.

## Open Questions

| ID | Question | Answer so far | Owner | Blocking |
|---|---|---|---|---|

There is no open question.

## Reversibility

Dropping the column brings the old behavior back. Notes in the trash at that moment would show up in the list again.

## Change Log

| Date | Change |
|---|---|
| 2026-12-26 | First version |
