# Spec Scope, Size, and Context

Path, permission, and evidence: [SPEC-STANDARD.md](SPEC-STANDARD.md#chapter-1--path-permission-scope) chapters 1–3. Expression: `${CLAUDE_PLUGIN_ROOT}/skills/spec-html-standard/SPEC-PRESENTATION.md`.

## What a spec is for

A healthy spec is not a complete description of the code. It is a precise
description of the behavior, contracts, constraints, and architecture that
developers and agents must preserve.

Describe:

- What and Why
- Contract
- Invariants
- Constraints
- Expected behavior
- Error semantics
- State transitions
- External interactions

How much code detail a design holds (the six kinds that are in, what stays out, and the test) is
written once: [SPEC-STANDARD.md](SPEC-STANDARD.md#chapter-2--what-to-write-what-to-skip-how-to-say-it).

Prefer:

```
Authorization must reject an expired payment method.
```

or, where the design names the interface:

```
authorize(paymentMethod) returns EXPIRED_METHOD for an expired payment method.
```

over:

```
PaymentAuthorizationService.validateExpiration() calls
ExpirationValidator.validate(), which reads PaymentMethod.expiresAt.
```

## Size guidelines

| Document | Typical range |
|---|---|
| Feature / change spec | at or under the hard cap |
| Architecture / design spec | at or under the hard cap (design 1000) |
| A single implementation task | 100-500 lines |
| Spec context one agent task needs | roughly 5-10k tokens |

Every document stays at or under its type's DSGN-B hard cap ([SPEC-STANDARD.md](SPEC-STANDARD.md#size-must)). `decision-history` is exempt and only splits. Split on boundaries, not on line counts:

- bounded context
- domain boundary
- ownership boundary
- independent lifecycle
- independent change frequency
- agent context requirements

A spec describing several independent domains, lifecycles, or behavior models
should be split. Do not split mechanically to satisfy a line count.

## Loading spec context

An agent should not load the whole documentation hierarchy. Load in this order
and stop as soon as the task is answerable:

1. Global rules
2. The relevant domain spec
3. The relevant architecture
4. The relevant contract
5. The relevant examples and tests
6. The code

If an agent routinely needs most of a spec to answer a narrow question, the spec
boundary is wrong. Re-cut it rather than raising the context budget.

## Invariants as data

Write an invariant as a table: the record that exists after a step, or a state that must not occur, with why it is impossible and who guarantees that. A slogan is not an invariant (ARD-AR).

## Diagrams for what prose cannot carry

Use a sequence diagram for an interaction, one flow per diagram. State combinations go in a table. Sample records go in a table. A heading that names steps a–b and contains a sequence diagram has b−a+1 messages. The diagram does not add a fact the prose does not state (ARD-BE).
