---
feature: address-split
type: impl-plan
state: draft
health: active
owner: test
last_verified: 2026-12-26
---

# Address split — impl-plan

Today the `customers` table has one text column, `address`. This plan replaces it with the three columns `street`, `city` and `postcode`.

## Global Constraints

The shop stays open during the change. No address may be lost. There is no other copy of the addresses.

## Acceptance Criteria

Every customer who had an address before the change has a street, a city and a postcode after it.

## IMPL-A — Replace the column

**Status:** todo

Add the columns `street`, `city` and `postcode` to `customers`, and drop the column `address` in the same migration. A migration is a script that changes the tables of the database.

**Depends on:** none. **Blocks:** IMPL-B.

**Verify:** the table has the three new columns and no `address` column.

## IMPL-B — Fill the new columns

**Status:** todo

Read `address` of every customer, split it, and write the parts to `street`, `city` and `postcode`.

**Depends on:** IMPL-A. **Blocks:** IMPL-C.

**Verify:** no customer has an empty `city`.

## IMPL-C — Show the new columns

**Status:** todo

The customer page shows the three columns on three lines.

**Depends on:** IMPL-B. **Blocks:** none.

**Verify:** the page of a customer shows the street, the city and the postcode.

## Execution order

1. IMPL-A
2. IMPL-B
3. IMPL-C

## Change Log

| Date | Change |
|---|---|
| 2026-12-26 | First version |
