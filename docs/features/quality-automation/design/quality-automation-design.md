---
feature: quality-automation
type: design
state: draft
final_date: 2026-11-04
health: active
owner: cicidi
last_verified: 2026-11-04
---

# Quality Automation Skills — Design

## Problem Statement

Specs and code drift without automated review and tests.

## Solution

Skill trio plus deterministic markdown linters (frontmatter, sections, IDs, size).

## User Stories

See the User Stories in the [PRD](../prd/quality-automation-prd.md). This design adds none.

## Implementation Decisions

The decisions are DSGN-A and DSGN-B under Design. This feature has no decision-history, so their reasons are `UNKNOWN`.

## Design

### DSGN-A — spec checks

`tools/run_spec_checks.py` loads checks from `skills/spec-organize/tests/checks/`.

### DSGN-B — Human+agent review

spec-review before marking docs `final`; auto-tdd during implement phase.

## Testing Decisions

See the [test-plan](../test-plan/quality-automation-test-plan.md).

## Out of Scope

Full mkdocs build in check runner

## Further Notes

None.

## Alternatives Considered

`UNKNOWN`: none were recorded.

## Drawbacks

`UNKNOWN`: none were recorded.

## Risks and Mitigations

`UNKNOWN`: none were recorded.

## Open Questions

| ID | Question | Answer so far | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | Keep this feature, or fold it into the `auto-tdd` and `bug` features under skill-factory? | Open | cicidi | no |

## Reversibility

`UNKNOWN`: not recorded.

## Change Log

| Version | Date | Description |
|---|---|---|
| 0.1 | 2026-11-04 | Initial design |
| 0.2 | 2026-12-12 | Added the sections the standard requires; they point to existing content or say `UNKNOWN`, no new facts. QUES-A added |
