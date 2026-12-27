---
feature: csv-export
type: design
state: draft
health: active
owner: test
last_verified: 2026-12-26
---

# CSV export — design

## Problem Statement

The office staff copy orders into a spreadsheet by hand.

## Solution

A button on the orders page downloads all orders as one CSV file. CSV is a plain text table with one row per line and commas between the cells.

## User Stories

As a member of the office staff, I download the orders and open them in a spreadsheet.

## Implementation Decisions

The file is built in memory, because there are fewer than ten thousand orders.

## Design

**DSGN-A File.** The file has one line per order and three columns: the order number, the customer and the comment. The function `to_csv` in `src/export.py` builds it.

**DSGN-B Special characters.** `to_csv` already puts a cell in quotation marks when the cell contains a comma, a quotation mark or a line break. A comment such as "blue, not red" therefore stays in one cell, and nothing has to be changed for it.

**DSGN-C Download.** The button sends the text with the content type `text/csv` and the file name `orders.csv`.

## Testing Decisions

One test exports two orders and compares the text with the expected file.

## Out of Scope

Importing a CSV file is out of scope.

## Further Notes

The export needs no new library.

## Alternatives Considered

A spreadsheet file in the Excel format was rejected, because it needs an extra library.

## Drawbacks

A CSV file carries no column types, so a spreadsheet may show an order number as a date.

## Risks and Mitigations

The export would be slow with very many orders. The page shows how many orders there are before the download.

## Open Questions

| ID | Question | Answer so far | Owner | Blocking |
|---|---|---|---|---|

There is no open question.

## Reversibility

Removing the button takes the feature away. It stores no data.

## Change Log

| Date | Change |
|---|---|
| 2026-12-26 | First version |
