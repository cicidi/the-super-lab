---
feature: downstream-delivery
type: design
state: draft
final_date: 2026-11-04
health: active
owner: cicidi
last_verified: 2026-11-04
---

# Delivery Pipeline Skills — Design

## Problem Statement

Specs without delivery skills stall at markdown.

## Solution

Skills orchestrate spec-write → tickets → code changes with verification-before-completion.
What the skills do today is DSGN-D of the [skill chain](downstream-delivery-design-skill-chain.md); implement does not name verification-before-completion, which is its QUES-B.

## User Stories

See `## User Stories` in the [PRD](../prd/downstream-delivery-prd.md).

## Implementation Decisions

See `## Design` below: DSGN-A fixes the skill chain and DSGN-B points to the phase gates.

## Design

### DSGN-A — Chain

The spec-pipeline Downstream phase runs spec-ingest, then spec-write, then spec-review, then spec-ticket, then implement (skill-factory spec-ingest ARD-E, spec-ticket ARD-H).
The last step is written two ways (QUES-A), and spec-publish follows the merge ([SDD ARD-DA](../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-da)): DSGN-G and DSGN-H of the [skill chain](downstream-delivery-design-skill-chain.md).
Whether "Downstream phase" is still the right name for this order is its QUES-I.

### DSGN-B — Integration

See `skills/spec-pipeline/INTEGRATIONS.md` for phase gates.
That file lists no gates (QUES-D); the checks the skills apply are DSGN-E of the [skill chain](downstream-delivery-design-skill-chain.md).

## Testing Decisions

See `## Test Cases` in the [test plan](../test-plan/downstream-delivery-test-plan.md).

## Out of Scope

CI deploy automation

## Further Notes

The shipped skills and the open work are in the [implementation plan](../impl-plan/downstream-delivery-impl-plan.md).

## Alternatives Considered

Rejected options are recorded with each decision in the feature that owns it; the table that links them closes the [decision history](../decision-history/downstream-delivery-decision-history.md).

## Drawbacks

UNKNOWN: this feature's docs record no drawbacks of the chosen design.

## Risks and Mitigations

UNKNOWN: this feature's docs record no risks or mitigations.

## Open Questions

| ID | Question | Answer so far | Owner | Blocking |
|---|---|---|---|---|

The tracker is the [Open Questions](downstream-delivery-design-skill-chain.md#open-questions) table of the skill-chain part.

## Reversibility

UNKNOWN: this feature's docs record no undo or rollback path.

## Change Log

| Version | Date | Description |
|---|---|---|
| 0.1 | 2026-11-04 | Initial design |
| 0.2 | 2026-11-24 | DSGN-A chain names spec-ingest, spec-ticket |
| 0.3 | 2026-11-24 | Added the standard's required sections (pointers only, no new facts) |
| 0.4 | 2026-12-25 | Checked against `660a6b1`: Solution, DSGN-A and DSGN-B keep their wording and each gain a pointer to the skill-chain part and its open question (QUES-A, QUES-B, QUES-D, QUES-I); Further Notes, Alternatives Considered and Open Questions link the new impl-plan, decision history and skill-chain part |
