---
feature: pickup-reminder
type: design
state: draft
health: active
owner: test
last_verified: 2026-12-26
---

# Pickup reminder — design

## Problem Statement

Today a customer learns that a parcel has arrived only by opening the order page, and many parcels wait for days.

## Solution

A job runs once a day, finds the parcels that arrived since the last run, and sends one email for each.

## Implementation Decisions

One daily job sends all reminders, because the pickup points report arrivals once a day, in the night.

## Design

**DSGN-A Find.** The job reads every parcel whose arrival was reported since the last run and whose customer has reminders switched on (PRD-A, PRD-C).

**DSGN-B Send.** The job starts at 09:00 UK time and sends all reminders of the day in one go ([ARD-A](../decision-history/pickup-reminder-decision-history.md#ard-a)).

**DSGN-C Text.** The email names the pickup point and its opening hours, read from the pickup point's record (PRD-B).

## Testing Decisions

The tests call the job with a fixed list of arrivals and read the emails from a test mailbox.

## Out of Scope

See Out of Scope in the [PRD](../prd/pickup-reminder-prd.md).

## Further Notes

Emails go out through the mail service the shop already uses for order confirmations.

## Alternatives Considered

Sending the reminder at the moment the arrival is reported was rejected, because arrivals are reported in the night.

## Drawbacks

A parcel that arrives after the daily report waits until the next day for its reminder.

## Risks and Mitigations

A job that fails sends nothing that day. The next run also takes the parcels of the failed day, because it reads everything since the last run that finished.

## Open Questions

| ID | Question | Answer so far | Owner | Blocking |
|---|---|---|---|---|

There is no open question.

## Reversibility

Switching the job off stops all reminders. Nothing else depends on it.

## Change Log

| Date | Change |
|---|---|
| 2026-10-05 | First version |
