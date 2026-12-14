---
feature: discovery-research
type: prd
state: draft
final_date: 2026-11-04
health: active
owner: cicidi
last_verified: 2026-11-04
---

# Discovery & Research Skills — PRD

## Overview

Completed agent skills in `skills/`: **wayfinder**, **research** (it now holds the interview that was grill-with-docs), **domain-modeling** — problem framing before specs.

## Goals and Success Metrics

| Goal | Metric |
|---|---|
| **PRD-A** | Each skill has SKILL.md with triggers and workflow |
| **PRD-B** | Outputs feed SDD pipeline (spec-pipeline / spec-ingest; to-spec removed, skill-factory spec-ingest ARD-E) |

## User Stories

1. As a PM, I want wayfinder import, so that messy inputs become structured context.
2. As an architect, I want the interview method of research (formerly grill-with-docs), so that gaps surface before PRD.

## Functional Requirements

| ID | Requirement |
|---|---|
| **PRD-F1** | wayfinder: ingest + map conversation to docs |
| **PRD-F2** | research: structured external lookup |
| **PRD-F3** | research interview method (formerly grill-with-docs): interview against CONTEXT |
| **PRD-F4** | domain-modeling: glossary / CONTEXT.md |

## Non-Functional Requirements

| ID | Requirement |
|---|---|
| **PRD-N1** | Skills copy cleanly into consumer projects |

## Out of Scope

Runtime code beyond SKILL.md orchestration

## Resources Needed

UNKNOWN: the docs name no resources beyond the four skills listed in `## Overview`.

## Change Log

| Version | Date | Description |
|---|---|---|
| 0.1 | 2026-11-04 | SDD feature bundle for discovery skills |
| 0.2 | 2026-11-24 | PRD-B names spec-ingest |
| 0.3 | 2026-11-24 | Added the standard's required sections (pointers only, no new facts) |
| 0.2 | 2026-12-12 | grill-with-docs merged into research: sentences that described it as current are updated |
