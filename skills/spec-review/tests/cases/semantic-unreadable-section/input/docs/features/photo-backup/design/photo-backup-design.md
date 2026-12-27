---
feature: photo-backup
type: design
state: draft
health: active
owner: test
last_verified: 2026-12-26
---

# Photo backup — design

## Problem Statement

The family photos are on one disk. When that disk breaks, they are gone.

## Solution

A program copies new photos to a second disk every night.

## User Stories

As a member of the family, I still have all photos after one disk breaks.

## Implementation Decisions

The second disk stays in the same house, because a copy over the internet would take weeks.

## Design

**DSGN-A Copy.** Every night at 02:00 the program looks for photos that are not yet on the second disk and copies them. It never deletes a photo from either disk.

**DSGN-B Checking.** Post-copy: CRC32C vs. src → mismatch → requeue w/ exp. backoff, max 3 → DLQ → page OC. Scrub: weekly, 5% sample, bitrot → RS(10,4) repair, else RPO breach.

**DSGN-C Report.** On Sunday the program sends one message that says how many photos were copied in the week and whether anything went wrong.

## Testing Decisions

A test copies three photos, damages one copy, and expects the program to notice.

## Out of Scope

Backing up videos is out of scope.

## Further Notes

Both disks have room for about ten years of photos.

## Alternatives Considered

A paid online service was rejected, because the first copy would take weeks.

## Drawbacks

A fire in the house destroys both disks.

## Risks and Mitigations

The second disk can fill up. The Sunday message says how much room is left.

## Open Questions

| ID | Question | Answer so far | Owner | Blocking |
|---|---|---|---|---|

There is no open question.

## Reversibility

Stopping the program leaves both disks as they are.

## Change Log

| Date | Change |
|---|---|
| 2026-12-26 | First version |
