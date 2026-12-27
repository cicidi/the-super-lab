---
name: domain-modeling
description: |
  Use when building or sharpening a project's domain model. Challenges fuzzy
  terminology, stress-tests with scenarios, writes GLOSSARY.md glossary and
  ADRs inline. Use when terms need pinning down or another skill needs to
  maintain the domain model.
license: MIT
compatibility: claude-code,opencode
metadata:
  triggers:
    - domain model
    - glossary
    - ubiquitous language
    - terminology
    - ADR
    - architectural decision
  when_to_use: |
    When domain terminology is fuzzy or overloaded. When a project glossary
    needs to be created or maintained. When an architectural decision must
    be recorded as an ADR.
  when_not_to_use: |
    When just reading existing terminology (that's a one-line habit). When
    no domain changes are being made.
  audience:
    - developers
    - architects
  source_author: mattpocock
  source_url: https://github.com/mattpocock/skills/blob/a4351dd7ce7ab86cc94a183efb05abaccbae2470/skills/engineering/domain-modeling/SKILL.md
---

# Domain Modeling

Actively build and sharpen the project's domain model as you design. This is the *active* discipline: challenging terms, inventing edge-case scenarios, and writing the glossary and decisions down the moment they crystallise. (Merely *reading* `GLOSSARY.md` for vocabulary is not this skill: that's a one-line habit any skill can do. This skill is for when you're changing the model, not just consuming it.)

Spec: `docs/features/skill-factory/features/domain-modeling/design/domain-modeling-design.md` in the the-super-lab repository (flow diagrams: its `Flow` section). To change this skill, change the spec there first, then this file.

## File structure

Most repos have a single [bounded context](https://martinfowler.com/bliki/BoundedContext.html), in the DDD sense:

```
/
├── GLOSSARY.md
├── docs/
│   └── adr/
│       ├── 0001-event-sourced-orders.md
│       └── 0002-postgres-for-write-model.md
└── src/
```

If a `GLOSSARY-MAP.md` exists at the root, the repo has multiple contexts. The map points to where each one lives:

```
/
├── GLOSSARY-MAP.md
├── docs/
│   └── adr/                          ← system-wide decisions
├── src/
│   ├── ordering/
│   │   ├── GLOSSARY.md
│   │   └── docs/adr/                 ← context-specific decisions
│   └── billing/
│       ├── GLOSSARY.md
│       └── docs/adr/
```

Create files lazily: only when you have something to write. If no `GLOSSARY.md` exists, create one when the first term is resolved. If no `docs/adr/` exists, create it when the first ADR is needed.

**An older name.** This skill used to call the files `CONTEXT.md` and `CONTEXT-MAP.md`. When a repo has one of those that holds the glossary and has no `GLOSSARY.md`, keep using that file under its old name. Never start a second glossary beside it. Rename it only when the user agrees.

## During the session

### Challenge against the glossary

When the user uses a term that conflicts with the existing language in `GLOSSARY.md`, call it out immediately. "Your glossary defines 'cancellation' as X, but you seem to mean Y. Which is it?"

Until the user has answered, leave the definition in `GLOSSARY.md` as it is, and add no term that rests on the new meaning. A word used differently is a question to settle, not the settled answer.

### Sharpen fuzzy language

When the user uses vague or overloaded terms, propose a precise canonical term. "You're saying 'account': do you mean the Customer or the User? Those are different things."

### Qualify generic nouns

When a generic noun (action, event, status, type) would mean two things in one context, **qualify** it with the concept that owns it: **Message Action**, not **Action**. Across contexts, leave it bare: the context already **qualifies** it.

### Discuss concrete scenarios

When domain relationships are being discussed, stress-test them with specific scenarios. Invent scenarios that probe edge cases and force the user to be precise about the boundaries between concepts.

### Cross-reference with code

When the user states how something works, check whether the code agrees. If you find a contradiction, surface it: "Your code cancels entire Orders, but you just said partial cancellation is possible. Which is right?" If the code agrees, there is nothing to raise; carry on.

### Update GLOSSARY.md inline

When a term is resolved, update `GLOSSARY.md` right there. Don't batch these up: capture them as they happen. Use the format in [GLOSSARY-FORMAT.md](./GLOSSARY-FORMAT.md).

`GLOSSARY.md` should be totally devoid of implementation details. Do not treat `GLOSSARY.md` as a spec, a scratch pad, or a repository for implementation decisions. It is a glossary and nothing else.

### Offer ADRs sparingly

Only offer to create an ADR when all three are true:

1. **Hard to reverse**: the cost of changing your mind later is meaningful
2. **Surprising without context**: a future reader will wonder "why did they do it this way?"
3. **The result of a real trade-off**: there were genuine alternatives and you picked one for specific reasons

If any of the three is missing, skip the ADR. Use the format in [ADR-FORMAT.md](./ADR-FORMAT.md).

If the user declines the offer, write nothing, and do not offer the same decision again in this session unless it changes.

**In an SDD repo** (one with `docs/features/spec-driven-development/`), do not create `docs/adr/`. Hand an accepted decision to the `spec-write` skill, which records it in the feature's decision-history. This replaces the `docs/adr/` location and ADR-FORMAT.md there; the three conditions above still hold.
