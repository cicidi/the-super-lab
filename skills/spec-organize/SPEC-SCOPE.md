# Spec Scope, Size, and Context

## What a spec is for

A good spec is not a complete description of the code. It describes precisely the behavior, contracts, constraints
and architecture that developers and agents must keep. What goes in and how much code detail a design holds is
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

The limit of each type is in [SPEC-STANDARD.md](SPEC-STANDARD.md#size-must). One implementation task usually takes 100 to 500
lines, and the spec context that one agent task needs is roughly 5,000 to 10,000 tokens.

A spec that describes several independent areas, life cycles or behavior models should be split. Split on one of
these boundaries, not on a line count:

- business area (bounded context) or domain
- owner
- independent life cycle
- how often it changes
- what an agent needs together for one task

## Loading spec context

An agent should not load every document. Load in this order, and stop as soon as the task can be answered:

1. Global rules
2. The spec of the area
3. The architecture
4. The contract
5. The examples and tests
6. The code

When an agent often needs most of a spec to answer a narrow question, the boundary of the spec is wrong. Cut it
differently instead of loading more.

## Invariants as data

Write an invariant as a table: the record that exists after a step, or a state that must not occur, with why it is impossible and who guarantees that. A slogan is not an invariant (ARD-AR).

## Diagrams for what prose cannot carry

Use a sequence diagram for an interaction, one flow per diagram. State combinations and sample records go in a table. A heading that names steps a–b and contains a sequence diagram has b−a+1 messages. The diagram does not add a fact the prose does not state (ARD-BE).
