---
name: research
description: |
  research, look up, find out, investigate, debug, a failing test, "this test
  failed", 测试挂了, 报错, why is this failing, root cause, grill me, interview
  me, stress-test a plan, compare approaches, which option, design doc,
  brainstorm, quiz me. Load this BEFORE looking into any failing test, error
  or production problem, even when the fix looks like one line. The one entry
  for finding things out: it picks the method itself. Also use when the user
  is unsure how to start or asks "what am I missing", wants a plan
  stress-tested, has to choose between approaches or wants a design document,
  needs a fact from the docs, the code, past sessions or the web, or asks to
  be quizzed.
license: MIT
compatibility: claude-code,opencode
metadata:
  triggers:
    - research
    - look up
    - find out
    - investigate
    - debug
    - why is this failing
    - fix this error
    - what's wrong
    - root cause
    - grill
    - grill me
    - interview me
    - stress-test a plan
    - compare approaches
    - design spec
    - brainstorm
    - discover
    - clarify requirements
    - what am I missing
    - I'm not sure how to
    - help me think through this
    - surface unknowns
    - find my unknowns
    - quiz me
    - 考考我
  source: Thariq Shihipar, "Finding Your Unknowns"; merged from mattpocock/skills (grilling, grill-with-docs); COMPARE.md from obra/superpowers (brainstorming)
  source_url: https://github.com/mattpocock/skills
---

# research

The one entry for finding things out. Work out what the user wants, read the
one method file for it, and do the work. The user does not pick a method.

Spec: `${CLAUDE_PLUGIN_ROOT}/docs/features/skill-factory/features/find-unknowns/design/find-unknowns-design.md` (flow diagrams: its `Flow` section). To change this skill, change the spec first, then this file. `${CLAUDE_PLUGIN_ROOT}` is the root of the-super-lab, the plugin this skill comes from; in a copied install it means the the-super-lab checkout the skill was copied from.

## When to Use

- The user has a task or idea in mind and is not sure what they do not know
- A plan or design should be stress-tested before building
- The user has to choose between approaches, or wants a design document
- Something is broken and the user wants the root cause
- The user needs a fact or an answer
- The user asks to be quizzed

## When NOT to Use

- Trivial edits where nothing needs finding out (a typo, a one-line change)
- For the interview method only: the requirements are already fully specified,
  or the user says they have already planned thoroughly
- Planning work too large for one session: use `wayfinder`
- Filing an issue, or recording a correction as a rule: use `/bug` (Report, Heal)

## Process

### Step 1: Work out what the user wants

Judge the purpose, not the wording. Go down this list and stop at the first
line that fits.

| # | What the user wants | Typical signals | Read |
|---|---------------------|-----------------|------|
| 1 | A method the caller or user names | "use the interview method", a wayfinder call that names one | that method's file, with no further judging |
| 2 | To be quizzed | "quiz me", "考考我" | `QUIZ.md` |
| 3 | To find a root cause | a failing test, an error, a stack trace, a production problem, "why is this failing", "investigate" | `DEBUG.md` |
| 4 | To choose between approaches | "A or B", "which approach", "fix or rewrite", "write a design doc" | `COMPARE.md` |
| 5 | To answer a factual question | "what is the limit of X", "how does Y work", "find out about Z" | `LOOKUP.md` |
| 6 | To get an idea straight | "I'm not sure how to", "what am I missing", "brainstorm", "grill me", "interview me", "stress-test this plan" | `INTERVIEW.md` |

**A named method is used directly.** The methods are called interview,
compare, debug, lookup and quiz. When the caller or the user names one, do not
judge the purpose again. A wayfinder `research` brief names lookup, and a
wayfinder `grilling` brief names interview. The word "research" on its own
names no method.

**Unattended is a condition of the run, not a purpose.** You are unattended
when you run as a subagent, were handed a wayfinder brief, or the session is
non-interactive. Then never ask anything. Still judge the purpose from the
list above, read that method file, and follow its "Unattended" section. If the
purpose is unclear, take the most likely reading and state it at the top of
what you hand back.

**When the purpose is unclear, ask at most two multiple-choice questions.**
Look at the context you already have first. If it is still unclear, the first
question asks the purpose. Ask a second one only when one key piece of
information is still missing. If it is still unclear after that, start on the
most likely reading and say which assumption you made.

**The purpose is clear but the subject is missing.** "Research this" or "this
test failed", with nothing in the context that says which one: look for it
first (the conversation, the uncommitted changes, a test run). If you still
cannot tell, ask one plain question for it. It counts as one of the two.
Unattended, do not ask and do not pick one for the user: hand back that the
subject is missing and where you looked.

**Several purposes are done in order of dependency.** What a later purpose
needs comes first: a fact or a root cause before the comparison that rests on
it. "This feature keeps breaking: fix it or rewrite it?" is a root cause first
and a comparison second. Read one method file per purpose. Finish one, say in
one line what comes next, and go on without waiting. When a comparison follows
a root cause, stop at the root cause: do not fix anything before the comparison
is made.

### Step 2: Read one method file

Read only the file chosen in Step 1 (one per purpose). Read `SOURCES.md` as
well when the method needs facts gathered.

| File | Read it when |
|------|--------------|
| `INTERVIEW.md` | the user needs to get an idea straight, or wants a plan stress-tested |
| `COMPARE.md` | the user has to choose between approaches, or wants a design document |
| `DEBUG.md` | something is broken and the user wants the root cause |
| `LOOKUP.md` | the user wants a fact or an answer |
| `QUIZ.md` | the user asks to be quizzed |
| `SOURCES.md` | any method is about to gather facts: past sessions, the repo, the public web |

### Step 3: Say one line, then start

After reading the method file, and before the next tool call, tell the user in
one line, in their language, which method you are using (and which mode, if the
method has modes), why, and where you will look first. Then start. Do not wait
for a confirmation.

Text written between tool calls is easy to miss, so the first reply also names
the method and mode, in a few words near the top. When unattended, the whole
line goes at the top of what you hand back.

### Rules for gathering facts (all methods)

1. **Search before asking.** Narrow the question yourself first.
2. **Ask only when it matters.** Stop and ask only at a critical yes/no, or at
   a point that strongly affects later decisions. Unattended, you cannot ask:
   return the question as a blocker instead (the Unattended section of the
   method file).
3. **A guess only narrows the next search.** Use a guess or an assumption to
   choose what to look up next, or to give the human a hint. Label it as an
   assumption. Never write it as a conclusion.

These rules cover fact-gathering. Questions about the user's own decisions (the
interview questions in `INTERVIEW.md`, Phase B2 in `COMPARE.md`) follow the
method file.
