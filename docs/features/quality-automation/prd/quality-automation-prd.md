---
feature: quality-automation
type: prd
state: draft
final_date: 2026-11-04
health: active
owner: cicidi
last_verified: 2026-12-25
---

# Quality Automation Skills — PRD

## Overview

**auto-tdd**, **bug**, **spec-review**, and spec check tooling (`tools/run_spec_checks.py`) for quality gates.

其余检查、评测和闸门工具的需求（PRD-C 到 PRD-M）在[工具分篇](quality-automation-prd-tooling.md)里。

## Goals and Success Metrics

| Goal | Metric |
|---|---|
| **PRD-A** | auto-tdd drives red-green on real seams |
| **PRD-B** | every commit that changes a spec carries a `Spec-Review:` record: the report path, or `skipped by user` when the user declined |

## User Stories

1. As a developer, I want auto-tdd, so that tests lead implementation.
2. As a maintainer, I want run_spec_checks, so that docs lint in CI.

## Functional Requirements

| ID | Requirement |
|---|---|
| **PRD-F1** | auto-tdd SKILL workflow |
| **PRD-F2** | bug SKILL for systematic debugging |
| **PRD-F3** | spec-review SKILL paired with spec-organize |
| **PRD-F4** | Python checks under spec-organize/tests/checks |

## Non-Functional Requirements

| ID | Requirement |
|---|---|
| **PRD-N1** | Checks runnable via `python3 tools/run_spec_checks.py` |

## Out of Scope

Cloud Bugbot (Cursor product)

## Resources Needed

- Limits: `UNKNOWN`
- Preferences: `UNKNOWN`
- Time: `UNKNOWN`
- Resources: Python 3, to run `tools/run_spec_checks.py` (PRD-N1)
- Tools: the auto-tdd, bug and spec-review skills (PRD-F1 to PRD-F3)

## Change Log

| Version | Date | Description |
|---|---|---|
| 0.1 | 2026-11-04 | Quality skill bundle PRD |
| 0.2 | 2026-12-12 | Added Resources Needed; items not recorded say `UNKNOWN` |
| 0.3 | 2026-12-25 | Overview 链到新的工具分篇（PRD-C 到 PRD-M） |
| 0.4 | 2026-12-25 | PRD-B says the rule the `commit-msg` hook enforces (design QUES-J). Chosen by the agent, not by the owner |
