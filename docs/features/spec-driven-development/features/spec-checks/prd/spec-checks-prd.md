---
feature: spec-checks
type: prd
state: draft
final_date: 2026-11-04
health: active
owner: cicidi
last_verified: 2026-12-25
---

# Spec Checks — PRD

## Overview

The tools that check specs and skills automatically: the spec checker (`tools/run_spec_checks.py`), the evaluation tools, the git hooks and the CI gate.
This is a sub-feature of spec-driven-development. It was the top-level feature quality-automation until 2026-12-26 ([SDD ARD-DL](../../../decision-history/spec-driven-development-decision-history.md#ard-dl)).

其余检查、评测和闸门工具的需求（PRD-C 到 PRD-V）在[工具分篇](spec-checks-prd-tooling.md)里。

## Goals and Success Metrics

| Goal | Metric |
|---|---|
| **PRD-B** | every commit that changes a spec carries a `Spec-Review:` record: the path of a review report inside this repository, or `skipped by user` when the user declined. A commit that only sets task status and test results needs none (SDD ARD-DE) |

## User Stories

1. As a maintainer, I want run_spec_checks, so that docs lint in CI.

## Functional Requirements

| ID | Requirement |
|---|---|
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
- Tools: git and pytest; the full list is in the [tooling part](spec-checks-prd-tooling.md#resources-needed)

## Change Log

| Version | Date | Description |
|---|---|---|
| 0.1 | 2026-11-04 | Quality skill bundle PRD |
| 0.2 | 2026-12-12 | Added Resources Needed; items not recorded say `UNKNOWN` |
| 0.3 | 2026-12-25 | Overview 链到新的工具分篇（PRD-C 到 PRD-M） |
| 0.4 | 2026-12-25 | PRD-B says the rule the `commit-msg` hook enforces (design QUES-J). Chosen by the agent, not by the owner |
| 0.5 | 2026-12-26 | Removed PRD-A, PRD-F1, PRD-F2 and PRD-F3: the specs of auto-tdd, bug and spec-review state them (SDD ARD-DL). The removed ids are not reused |
| 0.6.0 | 2026-12-26 | PRD-B: no record for a commit that only sets task status and test results (SDD ARD-DE); the report must be inside the repository (tracker #156) |
