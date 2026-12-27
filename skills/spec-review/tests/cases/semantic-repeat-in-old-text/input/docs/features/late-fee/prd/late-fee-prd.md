---
feature: late-fee
type: prd
state: draft
health: active
owner: test
last_verified: 2026-11-10
---

# Late fee — PRD

## Overview

A library member who brings a book back late pays a fee, so that books come back in time for the next reader.

## Goals and Success Metrics

Books come back on time. The measure is the share of loans returned by the due date, which should rise above 90%.

## User Stories

As a member, I see on my account page how much I owe for a late book before I come to the desk.

## Functional Requirements

- **PRD-A** A loan has a due date. A book returned after that date is late.
- **PRD-B** The fee for a late book is 0.20 euro for each of the first 7 days, 0.50 euro for each day from day 8 to day 30, and 1.00 euro for each day after day 30. The fee for one book never goes above 25.00 euro.
- **PRD-C** A member sees the fee on the account page.

## Out of Scope

Paying the fee online.

## Resources Needed

One developer for one week.

## Change Log

| Date | Change |
|---|---|
| 2026-11-10 | First version |
