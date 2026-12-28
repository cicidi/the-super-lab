# Authority by Concern

No single document or file is right about everything. Each kind of fact has one place that has authority over it: read
that place, and change it first, when the fact is in question. The table of these places is in
[SPEC-STANDARD.md](SPEC-STANDARD.md#conflicts-must). This file explains it for a review; where the two differ, that file is right.

## What the spec and the code are each right about

**The spec has authority over intended behavior:** requirements, business rules,
invariants, architectural constraints, behavior that can be seen from outside, security
and authorization rules, reliability guarantees, and performance targets that
were explicitly specified.

**The code has authority over the current implementation:** class, module and package
structure, internal algorithms and data structures, use of a framework,
optimizations, and the code paths that are really taken.

A design states the intended interfaces, data model, method names and error codes, to the level in
[SPEC-STANDARD.md](SPEC-STANDARD.md#chapter-2--what-to-write-what-to-skip-how-to-say-it). Where a machine-readable contract or a schema file exists
(OpenAPI, protobuf, GraphQL, JSON Schema, an event schema, AsyncAPI, a migration), it has authority over the exact shape: link it
or generate the prose from it, and never copy it whole into a spec.

## Before you read

Ask first which concern you want to settle, then read the place that owns it. Do not read the code to learn the intended
behavior, and do not read the spec to learn how the code calls itself today. When an API has no machine-readable contract, read the
`design` for the intended shape and the code for the current one. When they disagree, go on below.

## Conflict between authorities

```
spec:  retry = 3
code:  retry = 5
tests: expect 5
```

Neither "the spec wins" nor "the code wins" settles this. Work through:

1. What is the intended behavior?
2. Is there a recent requirement or change that speaks to it?
3. Is there an explicit product or business decision?
4. Was the code changed on purpose?
5. Do the tests only record the current implementation?
6. Does production behavior or compatibility require one of the values?
7. Which side has authority for this concern?

**The answer can be determined:** report it with its evidence, and change the side that does not have
authority. spec-write edits a spec; code goes through the normal code change. Never fix it in passing.

**It cannot:** STOP. Explain the conflict, show the evidence on each side, and ask. Never pick a side silently, and never rewrite
the spec or the code to match the other before the intended behavior is established.

On a production system, existing behavior is never broken automatically because
the spec reads as more authoritative.

## A passing test is not a requirement

A test shows whether the current implementation does what the test expects. A test
that passes today may only record what the code already does.
