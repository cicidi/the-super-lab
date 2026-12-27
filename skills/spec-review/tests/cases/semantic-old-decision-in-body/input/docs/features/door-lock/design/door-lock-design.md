---
feature: door-lock
type: design
state: draft
health: active
owner: test
last_verified: 2026-12-26
---

# Door lock — design

## Problem Statement

The workshop door has one metal key, and nobody knows who has it.

## Solution

An electric lock opens the door for members and keeps a list of when it was opened.

## User Stories

As a member, I open the workshop door without asking for the key.

## Implementation Decisions

The decisions are in the [decision history](../decision-history/door-lock-decision-history.md).

## Design

**DSGN-A Opening.** A member types the four-digit code on the keypad next to the door. When the code is right, the lock opens for five seconds.

**DSGN-B Changing the code.** The caretaker sets a new code on the first day of each month and tells the members.

**DSGN-C List.** The lock writes the date and time of every opening to a file that only the caretaker can read.

## Testing Decisions

The caretaker tries the lock ten times on the day it is installed, and the door has to open every time.

## Out of Scope

The window locks are out of scope.

## Further Notes

The lock runs on a battery when the power is out.

## Alternatives Considered

The rejected options are in the decision history.

## Drawbacks

The lock needs power, and its battery lasts two days.

## Risks and Mitigations

An empty battery locks everybody out. The lock beeps for the last ten hours before the battery is empty.

## Open Questions

| ID | Question | Answer so far | Owner | Blocking |
|---|---|---|---|---|

There is no open question.

## Reversibility

The old metal lock stays in the door, so the electric lock can be taken off again.

## Change Log

| Date | Change |
|---|---|
| 2026-12-26 | First version |
