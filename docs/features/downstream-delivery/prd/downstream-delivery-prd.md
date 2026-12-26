---
feature: downstream-delivery
type: prd
state: draft
final_date: 2026-11-04
health: active
owner: cicidi
last_verified: 2026-11-04
---

# Downstream Delivery Skills — PRD

## Overview

Downstream SDD skills: **spec-ingest**, **spec-ticket**, **implement** — from converged spec to shipped code. They replace to-spec and to-tickets (skill-factory spec-ingest ARD-E, spec-ticket ARD-H).
The chain also uses **spec-write**, **spec-review**, **auto-tdd** and **spec-publish**; their specs stay in SDD and skill-factory.

## Goals and Success Metrics

| Goal | Metric |
|---|---|
| **PRD-A** | spec-ingest sorts input and spec-write emits docs per SPEC-STANDARD |
| **PRD-B** | implement respects impl-plan tasks |

## User Stories

1. As a developer, I want spec-ingest after design freeze, so that conclusions land in spec docs.
2. As a developer, I want spec-ticket, so that each IMPL becomes a ticket.

## Functional Requirements

| ID | Requirement |
|---|---|
| **PRD-F1** | spec-ingest sorts chat or files into doc types; spec-write writes the spec markdown |
| **PRD-F2** | spec-ticket opens one ticket per impl-plan IMPL |
| **PRD-F3** | implement executes tasks, then runs the full test suite once and a code review |

## Non-Functional Requirements

| ID | Requirement |
|---|---|
| **PRD-N1** | Uses spec-write / spec-organize, not ad hoc paths |

## Out of Scope

Issue tracker vendor lock-in (local markdown default)

## Resources Needed

UNKNOWN: the docs name no resources beyond the skills listed in `## Overview`.

## Change Log

| Version | Date | Description |
|---|---|---|
| 0.1 | 2026-11-04 | SDD delivery bundle |
| 0.2 | 2026-11-24 | to-spec, to-tickets replaced by spec-ingest, spec-ticket |
| 0.3 | 2026-11-24 | Added the standard's required sections (pointers only, no new facts) |
| 0.4 | 2026-12-25 | Title matches the directory; Overview names the four other skills of the chain; PRD-F3 says what implement does today (design QUES-B, QUES-C, QUES-H). Chosen by the agent, not by the owner |
