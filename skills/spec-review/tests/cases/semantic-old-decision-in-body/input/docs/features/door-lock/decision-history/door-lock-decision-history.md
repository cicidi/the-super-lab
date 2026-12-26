---
feature: door-lock
type: decision-history
state: draft
health: active
owner: test
last_verified: 2026-12-26
---

# Door lock — decision history

## Decision Log

| ID | Date | Decision |
|---|---|---|
| ARD-B | 2026-12-20 | The door opens with a key card. The keypad is not built, and no code is stored anywhere. This replaces ARD-A |
| ARD-A | 2026-12-10 | ~~The door opens with a four-digit code typed on a keypad~~ Replaced by [ARD-B](#ard-b) |

## Evidence Appendix

### ARD-B

- **Reason.** During the trial, visitors read the code over the shoulder of the person typing it.
- **Rejected.** A longer code: it is just as easy to read.
- **Source.** The trial from 2026-12-12 to 2026-12-19.

### ARD-A

- **Reason.** A keypad needs nothing that a person can lose.
- **Rejected.** A metal key: a lost key means a new lock.
- **Source.** The first meeting on 2026-12-10.

## Change Log

| Date | Change |
|---|---|
| 2026-12-26 | First version |
