---
feature: discovery-research
type: design
state: draft
final_date: 2026-11-04
health: active
owner: cicidi
last_verified: 2026-11-04
---

# Discovery & Research Skills — Design

## Problem Statement

Specs fail when problems and vocabulary are undefined.

## Solution

Skill bundle: `skills/research/SKILL.md` and `import-skills/{wayfinder,domain-modeling}/SKILL.md` ([skill chain](discovery-research-design-skill-chain.md), DSGN-C; the directory split is [skill-factory ARD-G](../../skill-factory/decision-history/skill-factory-decision-history.md#ard-g)). The interview that was grill-with-docs is `skills/research/INTERVIEW.md`.

## User Stories

See `## User Stories` in the [PRD](../prd/discovery-research-prd.md).

## Implementation Decisions

See `## Design` below: DSGN-A fixes the pipeline position and DSGN-B the pairing with spec-organize.

## Design

### DSGN-A — Pipeline position

These skills serve the first two phases of the SDD pipeline: Create names the feature and collects background; Map finds what is known and what is still undecided.
Research notes land in the feature's `raw/` and terms in `CONTEXT.md`; the map and its briefs (wayfinder's planning issues) are kept in the tracker ([SDD ARD-CT](../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-ct)).
Each handoff is DSGN-D and DSGN-E of the [skill chain](discovery-research-design-skill-chain.md).

### DSGN-B — Dependencies

Pairs with **spec-organize** for placement after synthesis.

## Testing Decisions

See `## Test Cases` in the [test plan](../test-plan/discovery-research-test-plan.md).

## Out of Scope

Automated web crawling infrastructure

## Further Notes

The shipped skills and the open work are in the [implementation plan](../impl-plan/discovery-research-impl-plan.md).

## Alternatives Considered

Rejected options are recorded with each decision in the feature that owns it; the table that links them closes the [decision history](../decision-history/discovery-research-decision-history.md).

## Drawbacks

UNKNOWN: this feature's docs record no drawbacks of the chosen design.

## Risks and Mitigations

UNKNOWN: this feature's docs record no risks or mitigations.

## Open Questions

| ID | Question | Answer so far | Owner | Blocking |
|---|---|---|---|---|

The tracker is the [Open Questions](discovery-research-design-skill-chain.md#open-questions) table of the skill-chain part.

## Reversibility

UNKNOWN: this feature's docs record no undo or rollback path.

## Change Log

| Version | Date | Description |
|---|---|---|
| 0.1 | 2026-11-04 | Initial design |
| 0.2 | 2026-11-24 | Added the standard's required sections (pointers only, no new facts) |
| 0.2 | 2026-12-12 | grill-with-docs merged into research: sentences that described it as current are updated |
| 0.3 | 2026-12-25 | Checked against `660a6b1`: Solution paths follow skill-factory ARD-G; DSGN-A says what the two phases are and where outputs land (SDD ARD-CT); Further Notes, Alternatives Considered and Open Questions link the new impl-plan, decision history and skill-chain part |
