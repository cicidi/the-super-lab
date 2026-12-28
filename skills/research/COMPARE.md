# Compare approaches

Use this when the user wants to choose between ways of doing something:
"A or B?", "which approach?", "should we fix it or rewrite it?", or "write a
design doc".

Structured brainstorming → design → spec → transition to implementation plan.

## Light first

This method has a light part and a heavy part.

- **Default: stop after Phase B3.** Reply in chat with the recommended approach
  and the trade-offs. Do not write a document.
- **Go on to Phases B4 to B7 only when the user asks for a design document**,
  in this request ("write a design doc for X") or after reading the
  recommendation.

Before gathering facts in Phase B1, read [SOURCES.md](SOURCES.md) and follow the three
fact-gathering rules in [SKILL.md](SKILL.md#rules-for-gathering-facts-all-methods).

## The light part

### Phase B1: Explore Context

Check files, docs, recent commits. Understand the current project state.

### Phase B2: Clarify

Ask questions one at a time. Understand purpose, constraints, success criteria.
Prefer multiple choice when possible, open-ended when needed.
Ask only what Phase B1 did not already tell you.

### Phase B3: Propose Approaches

Present 2-3 approaches with trade-offs. Lead with the recommended option.
When the user has already named the options, compare those; add another only
when it is clearly better than all of them.
YAGNI ruthlessly — remove unnecessary features from every approach.

Stop here unless the user wants a design document.

## The heavy part: only when a design document is asked for

### Phase B4: Present Design

Scale each section to its complexity. Cover: architecture, components,
data flow, error handling, testing. Get user approval section by section.
When the user does not approve a section, change it as they say and present it
again before the next one.

### Phase B5: Write Spec

If the repo has `docs/features/spec-driven-development/`, write the design
through the `spec-write` skill (it owns the spec format; pass it the approved
design from B4). Otherwise write to `docs/features/<feature>/design/<topic>-design.md`
with: purpose, design decisions, architecture diagram, interface definitions,
error handling, testing strategy.

### Phase B6: Spec Self-Review

Check for: placeholders (TBD/TODO), internal consistency, scope creep, ambiguity.

### Phase B7: Transition

When the user does not approve the written spec, change it as they say, repeat
Phase B6 and ask again. Write no plan before approval.

After user approves the written spec, offer to go on to the test plan and the
implementation plan. If the user wants them, hand over to the `spec-write` skill
to write the `test-plan` first, then the `impl-plan`.

## Unattended

With no human present, do the light part only and hand back the recommendation
and the trade-offs. Do not ask the Phase B2 questions. Where an answer would
not change the recommendation, state the assumption you made. Where an answer
would change the recommendation, do not choose for the user: hand that question
back as an open question, with the recommendation for each possible answer. Do
not write a design document.

## Upstream notice

The phases are adapted from the `brainstorming` skill in obra/superpowers, used
under the MIT License:

```
MIT License

Copyright (c) 2025 Jesse Vincent

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
