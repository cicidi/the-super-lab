---
name: auto-tdd
description: |
  Use when a test has to exist before the code does, whatever words the user
  has for it: "TDD", "test-first", "write the tests first", "no code until a
  test fails", "red before green", 先写测试, 测试驱动. For a new feature and for
  a bug fix. Load it first, before you open a file or run a command, also when
  the change looks small. It sets the order: agree on what is tested, one
  failing test, just enough code. Two modes: basic red-green-refactor and a
  full multi-agent loop that corrects itself.
license: MIT
compatibility: claude-code,opencode,codex
metadata:
  triggers:
    - tdd
    - auto tdd
    - test driven
    - test first
    - red green refactor
    - write tests first
  source: basic mode adapted from upstream mattpocock/skills (tdd)
  source_url: https://github.com/mattpocock/skills
---

# auto-tdd

Two-mode test-driven development. Basic mode is classic red-green-refactor
through public interfaces. Auto mode is a continuous multi-agent TDD loop
with arbitration judge and quality judge — never stops until the Completion Criteria are met.

Spec: `${CLAUDE_PLUGIN_ROOT}/docs/features/skill-factory/features/auto-tdd/design/auto-tdd-design.md` (flow diagrams: its `Flow` section). To change this skill, change the spec first, then this file. `${CLAUDE_PLUGIN_ROOT}` is the package root supplied by Claude Code. In Codex, resolve this installed SKILL.md through symlinks and use the parent of its `skills` directory in every command. For a loose copy use the matching source checkout. Read `${CLAUDE_PLUGIN_ROOT}/CONVENTIONS.md`, Client workflow and Offline, before starting.

## When to Use

- Building features or fixing bugs where correctness matters
- Wanting test-first discipline enforced by process
- Complex work needing multi-agent quality assurance (auto mode)

## When NOT to Use

- Trivial one-line changes with no behavioral impact
- Pure configuration or documentation changes
- Prototyping where tests would be thrown away

## Process

### Step 0: Determine Mode

Ask the user ONE question:

> "Basic TDD (red-green-refactor, one test at a time) or auto TDD
> (multi-agent continuous loop with quality judge)?"

### Before the first test (both modes)

1. **Run the existing tests** and note the ones that already fail. Name them in the plan and in the report, and write
   them in the commit messages as `N passing, M failing before this work`. Basic mode leaves them alone unless the
   user asks; auto mode makes each one a task.
2. **Check the branch** (`git branch --show-current`). On the default branch (`main`, `master`) create a branch
   `<type>/<short-name>` before the first commit, unless the user or the repo's own rules say to commit there.
3. **Check for the user's unfinished work** (`git status --short`). When a file you have to change holds changes that
   are not yours, ask the user before you touch it.

---

## Branch A: Basic TDD — Red-Green-Refactor

Classic test-driven development. Tests verify behavior through public
interfaces, not implementation details.

### Phase 1: Plan

1. Confirm interface changes needed
2. Prioritize behaviors to test
3. Design interfaces for testability
4. Get user approval. If the user does not approve, change the plan as they say
   and ask again; write no test before approval

### Phase 2: Tracer Bullet

1. Write ONE test for ONE behavior → RED (it fails)
2. Write minimal code to pass → GREEN
3. This proves the end-to-end path works

### Phase 3: Incremental Loop

For each remaining behavior:
1. RED — write the next test, confirm it fails. A test that passes at once has
   shown nothing yet: break the line it guards, see it fail, put the line back.
   When you cannot, say in the commit message that it never failed
2. GREEN — write minimal code to pass, one test at a time
3. COMMIT — commit this green step now (see Incremental Commits below). When one
   of the Basic TDD MUST gates below about the test or the code is not met, fix
   that and rerun the tests before you commit
4. Never anticipate future tests
5. Keep tests focused on observable behavior

### Phase 4: Refactor

After ALL tests pass (those that failed before you began do not count):
1. Extract duplication
2. Deepen modules (SOLID)
3. Run tests after each refactor step
4. Never refactor while RED

A test still fails? Do not refactor. Fix it first; if you cannot, tell the user
which tests fail and stop.

**Anti-pattern:** Horizontal slicing (writing all tests first, then all code).
Always vertical slicing — one test, one implementation, repeat.

### Incremental Commits (both modes)

- **Commit incrementally.** Commit after every meaningful change — each green
  step, each bug fix, each test added, each refactor. Do NOT batch unrelated
  changes into one commit. The PR can bundle everything at the end.
- **Commit only your own files, by path** (`git commit -m … -- <paths>` after
  `git add <new files>`). Never `git add -A` or `git add .`. In a folder that is
  no git repository there are no commits; say so in the report.
- **Commit with proof.** Every commit message includes the number of passing
  tests (and, in auto mode, the current tier).

### The test-plan (both modes)

The test-plan is part of the delivery (SDD ARD-CZ). When the feature has none
under `docs/features/`, skip this section. When it has one:

- **Plan:** each behavior you are about to test has a `TST-*` case that names its
  test. Add the missing cases with /spec-write.
- **After the final run:** write the result of each case you ran, with
  `python3 "${CLAUDE_PLUGIN_ROOT}/tools/spec.py" mark <test-plan file> TST-X pass`,
  or `fail "<reason>"`; it adds the date. Without the script, write `pass <date>` or
  `fail <date>: <reason>` by hand (SDD ARD-CY). A case
  passes when all its tests pass. Do not write the planned RED, and never write
  a result for a case that was not run. Commit the results together at the end,
  not with each green step.

---

## Branch B: Auto TDD — Multi-Agent Continuous Loop

Four specialized agents in a self-sustaining loop. The loop continues until
all four Completion Criteria below are met. The four agents are roles that you
play in turn; start subagents for them only when the user asks.

### Agent A — Implementation

Writes or refines code. Follows framework conventions, max 1000 lines/file,
max 50 lines/method. Anti-stall: pre-existing bugs become tasks immediately.

### Agent B — Three-Tier Testing

**Tier 1 — Deterministic:** Fixed-scenario tests with MockGateway. For every
test, write 2-3 variant tests by changing one dimension.

**Tier 2 — Simulated LLM:** An actual LLM role-plays as the user. At least
2 different models. Same variant protocol.
Tier 2 calls real models and costs money: ask the user once before the first
Tier 2 run. If they decline, skip it and say so in the report (ARD-M).
When the code under test holds no conversation (a plain function, an API), there
is no user to play: skip Tier 2 and say so in the report.

**Tier 3 — Quality Judge:** Run by Agent D (below), not by Agent B.
Turn-by-turn analysis of response quality, error detection, multi-turn
coherence. Score 1-10. When there is no conversation, judge the output and the
error handling against the spec instead, with the same score.

### Agent C — Arbitration Judge

When A and B disagree on root cause: reads failing test, implementation, spec.
Priority: spec > framework conventions > style. Rulings must cite spec sections.

### Agent D — Quality Judge

Runs Tier 3 after every test pass. Produces a quality report with score and
specific recommendations. Sign-off required for completion.

### Completion Criteria

ALL of: todo list empty, every tier that ran passes (Tier 2 is skipped when
the user declined it, ARD-M, or when there is no conversation to test),
Agent-D quality judge signs off,
contrarian review produces zero CRITICAL + HIGH gaps. The contrarian review
is `/spec-review` (it absorbed contrarian-review): run its Quick Scan and
count level 5 (Critical) and level 4 (Important) findings as CRITICAL + HIGH
gaps; each one becomes a new task and the loop continues. Closed-loop rule:
when fixing code, also fix specs and skills that allowed the bug.

The final report has one line of evidence for each of the four criteria: the
empty list, the result of each tier, the score of Agent D, and the path of the
`/spec-review` report. A criterion without evidence is the next task, not a line
that says it was not done.

### Loop Discipline

- **Commit incrementally** after every green step and every fix (see
  Incremental Commits above).
- **Self-audit every 30 minutes.** Check whether the work is done. If it is,
  go to the Completion Criteria. If not, keep going; if there was no progress in
  the last interval, analyze why and add corrective tasks. The agent may add tasks to its own todo list.

## Quality Gates

### Basic TDD MUST
- [ ] Test describes behavior, not implementation
- [ ] Test uses public interface only
- [ ] Code is minimal for this test
- [ ] Never refactor while RED
- [ ] Every new test was seen to fail, or its commit says it never did
- [ ] No commit on the default branch, unless the user or the repo's rules allow it
- [ ] Each green step committed (no batched commits)
- [ ] Each tested behavior has a `TST-*` case with its result, when the feature has a test-plan

### Auto TDD MUST
- [ ] Never stop before complete; the report shows the evidence for each criterion
- [ ] No commit on the default branch, unless the user or the repo's rules allow it
- [ ] Commit after every green step / fix, with passing-test count and tier
- [ ] Self-audit every 30 minutes; no-progress intervals produce corrective tasks
- [ ] Tiers run strictly 1 → 2 → 3
- [ ] Agent-C rulings cite spec sections
- [ ] Every failure becomes a tracked task
- [ ] Agent-D runs after every test pass
- [ ] Each tested behavior has a `TST-*` case with its result, when the feature has a test-plan

## Upstream notice

Basic mode is adapted from `tdd` in mattpocock/skills, used under the MIT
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
