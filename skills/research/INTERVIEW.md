<!-- Sources: merged from mattpocock/skills, skills `grilling` and `grill-with-docs` (MIT License, see the notice at the end of this file); Thariq Shihipar, "Finding Your Unknowns". -->

# Interview

Use this when the user needs to get an idea straight: they have a task or a
plan in mind but are not sure what they do not know, or they want a plan
stress-tested before building.

Interview-first approach. Do homework silently first, then ask ONE question
at a time. Based on Thariq Shihipar's "Finding Your Unknowns" framework.

## Rules for every interview

- **Facts you look up; decisions you ask.** If a fact can be found by exploring
  the codebase or another source, look it up (see [SOURCES.md](SOURCES.md)). A decision
  belongs to the user: put it to them and wait.
- **One question at a time.** Wait for the answer before the next one.
- **Every question carries your recommended answer.**
- Do not act on the plan until the user confirms you have reached a shared
  understanding.

## How deep to go

There are two depths. Pick one before the first question.

| Depth | When | Where to stop |
|-------|------|---------------|
| **By cost of error** (default) | Every other case | Go deep where a wrong answer is expensive to fix, shallow where it is cheap. See the depth heuristic in Phase A2 |
| **Until you agree** | The user says "grill", "grill me", "stress-test this plan" or "interview me", or a wayfinder `grilling` brief calls this method | Keep going until you and the user reach a shared understanding. See [Until you agree](#until-you-agree) below |

## By cost of error

### Phase A1: Scan & Prepare (silent)

Before asking anything:
1. Read relevant code, project governance (`CONVENTIONS.md`; `AGENTS.md` and
   `CLAUDE.md`, see `${CLAUDE_PLUGIN_ROOT}/CONVENTIONS.md`, Project Files)
2. Map the territory — what exists, what constraints are in play
3. Identify gaps — what decisions are unmade?
4. Use Blind Spot Scan if territory is unfamiliar

### Phase A2: Interview — One Question at a Time

**Question priority:**
1. Architecture-changing decisions (data model, API shape, auth)
2. Scope decisions (what's in vs. out)
3. Convention preferences (follow existing vs. new)
4. Optimization choices (library, config values)
5. Unknowns surfaced during the interview

**Depth heuristic:**
| Go DEEP (2-3 rounds) | Go SHALLOW (1 round) |
|----------------------|---------------------|
| Backend architecture | Library/package choice |
| API design | LLM provider |
| Data model / schema | Config values with defaults |
| Auth / permissions | UI styling |

Litmus: "If I get this wrong, how expensive is the fix?" Expensive → deep.

**Interview rules:**
- ONE question at a time. Wait for the answer.
- 2-3 rounds max per topic, then summarize and pivot.
- "I don't know" is valid → offer to explain options, pick a default, or research.
- **Stop condition:** user says "whatever you think is best" on 2+ consecutive questions.

**Auxiliary tools** (serve the interview, not replace it):
- **Blind Spot Scan:** when the user seems unaware of codebase constraints,
  explore silently then surface as a question
- **Brainstorming & Prototyping:** when the user says "I'll know it when I
  see it," generate 2-3 HTML prototypes for them to react to
- **References:** when the user says "make it like X," read X and extract
  the semantics

### Phase A3: Summarize

After the interview: summarize all decisions, highlight remaining open questions, offer to proceed to design spec or implementation.

When the user confirms the shared understanding, go on with the one they picked.
If they want neither, stop at the summary.

### During implementation: when the work departs from what was agreed

This applies when the implementation follows in the same session.

- The point changes the architecture, an API contract or the data model: ask one
  question, with your recommended answer, and wait.
- Any other point that existing code already answers: decide it yourself and tell
  the user what was agreed, what came up, what you decided and why.
- Existing code does not answer it: ask one question.

## Until you agree

Prepare as in [Phase A1](#phase-a1-scan--prepare-silent) and close with the summary of [Phase A3](#phase-a3-summarize). The limits of
[Phase A2](#phase-a2-interview--one-question-at-a-time) (two or three rounds per topic, the stop condition) do not apply at
this depth: here you stop when the user confirms a shared understanding.

This is the `grilling` interview. Its instructions, in the user's voice:

Interview me relentlessly about every aspect of this plan until we reach a shared understanding. Walk down each branch of the design tree, resolving dependencies between decisions one-by-one. For each question, provide your recommended answer.

Ask the questions one at a time, waiting for feedback on each question before continuing. Asking multiple questions at once is bewildering.

If a *fact* can be found by exploring the codebase, look it up rather than asking me. The *decisions*, though, are mine — put each one to me and wait for my answer.

Do not enact the plan until I confirm we have reached a shared understanding.

## Optional: domain modeling

Run the interview together with the separate `domain-modeling` skill when the
user or the caller asks for it: the user says "grill with docs", "sharpen this
plan" or "domain interview", or wayfinder names `domain-modeling` in its call.
It writes the glossary (`CONTEXT.md`) and decision records (ADRs) inline as
terms settle. This is what `grill-with-docs` did before it was merged in: a grilling session using the
domain-modeling skill.

Nobody asked, but terminology is clearly settling during the interview? Offer
this step and wait for the answer. Do not start writing those files on your
own.

## Unattended

An interview needs a person to answer. With no human present, do not interview
and do not answer the questions yourself: hand back "needs a human present",
with the list of questions you would ask, in priority order, each with your
recommended answer.

## Upstream notice

The "Until you agree" and "Optional: domain modeling" sections are adapted from
`grilling` and `grill-with-docs` in mattpocock/skills, used under the MIT
License:

```
MIT License

Copyright (c) 2026 Matt Pocock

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
