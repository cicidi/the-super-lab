---
feature: demo
type: decision-history
state: draft
---

# Demo Decision History

## Decision Log

| ID | Date | Decision |
|---|---|---|
| ARD-D | 2026-12-28 | Output is JSON |
| ARD-C | 2026-12-27 | The parser reads one line |
| ARD-B | 2026-12-27 | Each result is one line |
| ~~ARD-A~~ | ~~2026-12-27~~ | ~~Output is plain text~~ 已被 [ARD-D](#ard-d) 取代 |

## Evidence Appendix

### ARD-D — Output is JSON

**依赖：** 无

### ARD-C — The parser reads one line

**依赖：** ARD-B

### ARD-B — Each result is one line

**依赖：** ARD-A

### ARD-A — Output is plain text

**依赖：** 无

## Change Log

| Date | Change |
|---|---|
| 2026-12-28 | ARD-D replaces ARD-A; nobody has looked at ARD-B and ARD-C yet |
