---
feature: late-fee
type: design
state: draft
health: active
owner: test
last_verified: 2026-11-10
---

# Late fee — design

## Problem Statement

Today the desk works out a late fee by hand from the due date stamped in the book, and two clerks often reach two amounts.

## Solution

The loan record already holds the due date. A function works out the fee from that date and today's date, and the account page shows the result.

## Implementation Decisions

The fee is worked out when it is shown and is not stored, because a stored fee would be wrong the next day.

## Design

**DSGN-A Late.** A loan is late when today's date is after its due date (PRD-A). The number of late days is the difference between the two dates.

**DSGN-B Fee.** The fee for a late book is 0.20 euro for each of the first 7 days, 0.50 euro for each day from day 8 to day 30, and 1.00 euro for each day after day 30. The fee for one book never goes above 25.00 euro (PRD-B). The function adds up the days in each of the three ranges and then applies the cap.

**DSGN-C Show.** The account page calls the function for every late loan of the member and lists the book title, the late days and the fee (PRD-C).

## Testing Decisions

The tests pass today's date into the function, so that no test depends on the day it runs.

## Out of Scope

See Out of Scope in the [PRD](../prd/late-fee-prd.md).

## Further Notes

Amounts are kept in cents as whole numbers.

## Alternatives Considered

Storing the fee each night was rejected, because the account page would show yesterday's amount.

## Drawbacks

The fee is worked out again on every page view.

## Risks and Mitigations

A loan with no due date would break the function. Such a loan is treated as not late and is written to the error log.

## Open Questions

| ID | Question | Answer so far | Owner | Blocking |
|---|---|---|---|---|

There is no open question.

## Reversibility

Removing the function and the list from the account page brings the old behavior back. Nothing is stored, so nothing has to be cleaned up.

## Change Log

| Date | Change |
|---|---|
| 2026-11-10 | First version |
