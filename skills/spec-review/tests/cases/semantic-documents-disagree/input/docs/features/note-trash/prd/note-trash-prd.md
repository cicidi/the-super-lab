---
feature: note-trash
type: prd
state: draft
health: active
owner: test
last_verified: 2026-12-26
---

# Note trash — PRD

## Overview

A note that a user deletes goes to the trash first, so that a mistake can be undone.

## Goals and Success Metrics

A user can get back a note deleted by mistake. The measure is the number of support requests about lost notes, which should fall to zero.

## User Stories

As a user, I open the trash and put a deleted note back where it was.

## Functional Requirements

- **PRD-A** Deleting a note moves it to the trash.
- **PRD-B** A note stays in the trash for 30 days. After that it is removed for good.
- **PRD-C** A user can restore any note that is still in the trash.

## Out of Scope

Sharing the trash with other users.

## Resources Needed

One developer for one week.

## Change Log

| Date | Change |
|---|---|
| 2026-12-26 | First version |
