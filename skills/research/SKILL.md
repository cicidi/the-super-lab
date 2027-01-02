---
name: research
description: |
  Use when something has to be found out. Load it first, before you open a file
  or run a command, also when the answer looks easy: for a failing test, an
  error, a customer complaint or a production problem ("why", "find out why",
  测试挂了, 报错, root cause, investigate, debug), or a fact from the docs, the
  code, past sessions or the web ("look up", "how many", "how does it work",
  "find out"). It says what may be changed and how the answer is proven.
  The one entry for research: it picks the method itself. Also for grill me,
  interview me, stress-test a plan, "what am I missing", brainstorm, compare
  approaches, which option, design doc, quiz me.
license: MIT
compatibility: claude-code,opencode,codex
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

Spec: `${CLAUDE_PLUGIN_ROOT}/docs/features/skill-factory/features/research/design/research-design.md` (flow diagrams: its `Flow` section). To change this skill, change the spec first, then this file. `${CLAUDE_PLUGIN_ROOT}` is the package root supplied by Claude Code. In Codex, resolve this installed SKILL.md through symlinks and use the parent of its `skills` directory in every command. For a loose copy use the matching source checkout. Read `${CLAUDE_PLUGIN_ROOT}/CONVENTIONS.md`, Client workflow and Offline, before starting.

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
- Filing an issue: use `github-issue-reporter`. Recording a correction as a rule: use `/bug`

## Process

### Step 1: Work out what the user wants

Judge the purpose, not the wording. A request can hold more than one purpose:
find every one, and what each is about (its subject). Then pick one method per
purpose from this table.

| What the user wants | Typical signals | Read |
|---------------------|-----------------|------|
| To find a root cause | a failing test, an error, a stack trace, a production problem, "why is this failing", "investigate" | `DEBUG.md` |
| To choose between approaches, or to get a design document | "A or B", "which approach", "fix or rewrite", "write a design doc" | `COMPARE.md` |
| To answer a factual question | "what is the limit of X", "how does Y work", "find out about Z" | `LOOKUP.md` |
| To get an idea straight and find what they do not know yet | "I'm not sure how to", "what am I missing", "brainstorm", "grill me", "interview me", "stress-test this plan" | `INTERVIEW.md` |
| To be quizzed | "quiz me", "考考我" | `QUIZ.md` |

**Interview or compare.** Two or more candidate approaches are on hand (the
user named them, or the context holds them): compare. None yet: compare if the
user wants a recommendation ("which approach should we use?"), interview if
they are still working out what they want ("brainstorm"). A yes-or-no about one approach ("should we rewrite it?") compares doing it with
not doing it: compare. A request to grill or stress-test one plan is an
interview. A request for a design document is a comparison. A request to be
quizzed is a quiz, whatever its subject.

**A named method is used directly, for the purpose it names.** The methods are
called interview, compare, debug, lookup and quiz. When the caller or the user
names one, do not judge that purpose again. Any other purpose in a user's request is
still judged from the table; a wayfinder brief has no other purpose. A wayfinder `research` brief names lookup, and a
wayfinder `grilling` brief names interview. A wayfinder `research` brief holds
only the lookup: a decision inside it goes back as a blocker. The word "research" on its own
names no method.

**Several purposes are done in order of dependency.** What a later purpose
needs comes first: a fact or a root cause before the comparison that rests on
it. "This feature keeps breaking: fix it or rewrite it?" is a root cause first
and a comparison second. Read one method file per purpose. Finish one and go
on to the next without waiting; the reply gives the results in that order. When
a comparison follows a root cause, stop at the root cause: do not fix anything
before the comparison is made. Facts a method gathers for itself are not a separate purpose. Purposes
that do not depend on each other are done in the order the
user gave them.

**When a purpose or its subject is unclear, look first, then ask at most two
questions.** "Research this" or "this test failed", with nothing that says
which one, has no subject. Look for what is missing first: the conversation,
the uncommitted changes, a test run, the active feature. If it is still
unclear, ask: one plain question for a subject, a multiple-choice question for
a purpose, two questions in total for the request, one after the other. The
questions a method file asks are not counted. Ask before you read a method
file; the Step 3 line opens the first reply once the method is known. When both
are missing, ask for the subject first, because it often shows the purpose. If a
purpose is still unclear after that, start on the most likely reading and say which
assumption you made. If the subject is still missing, do not pick one: say
what is missing and where you looked, leave out that purpose and any that
depend on it, and carry on with the rest.

**Unattended is a condition of the run, not a purpose.** You are unattended
when you run as a subagent, were handed a wayfinder `research` brief, or the session is
non-interactive. Then never ask anything. Still judge each purpose from the
table, read that method file, and follow its "Unattended" section. One
exception: a choice that comes along with another purpose is not compared,
unless the caller named compare. Examples: "how often does it retry, and do we
drop or queue what fails?" and "this keeps breaking: fix it or rewrite it?". Do
the other purpose, and hand the choice back as a blocker with the facts that
bear on it and no recommendation. When the choice is fix or rewrite, stop at
the root cause and change no code: fixing would make the choice. A request that
is only a choice still goes to compare.
If a purpose is unclear, take the most likely reading and state it at the top of
what you hand back. If a subject is missing, do not pick one for the user and
do not read a method file for it: hand back that the subject is missing and
where you looked, and carry on with the purposes that do not depend on it.

### Step 2: Read one method file

**First check whether the user keeps this machine offline** (a line `offline:` in `AGENTS.local.md`, `CLAUDE.local.md` or `~/.claude/CLAUDE.md`), also when the
request says to search the web: `${CLAUDE_PLUGIN_ROOT}/CONVENTIONS.md`, Offline. Make no
web call before you have the answer, not even in the same step. When the setting is
on, send nothing outside in any method, use the other sources, and say so in the reply.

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

### Step 3: Start, and open the first reply with one line

After reading the method file, start. Do not wait for a confirmation.

The first reply after the method is known (with several purposes, after every
method is known) opens with one line, above any heading, conclusion or
question, in the user's language. It says three things:

- **Method**: which method, and which mode if the method has modes. With
  several purposes, name each method in order. If the mode is still open, say
  so.
- **Why**: what in the request led to it.
- **Looked first**: the source you went to first. If you have not looked yet,
  say where you will; if nothing needs looking up, say that.

For example: "Method: lookup (targeted). Why: you ask for a number our own docs
may hold. Looked first: `docs/api.md`."

When unattended, it is the first line of your final message, with any
assumption right after it. A file you write keeps the format its method file
gives.

Text written between tool calls is easy to miss. Saying the line there too is
fine, but it does not replace the line in the reply.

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
interview questions in [INTERVIEW.md](INTERVIEW.md#phase-a2-interview--one-question-at-a-time), Phase B2 in [COMPARE.md](COMPARE.md#phase-b2-clarify)) follow the
method file.
