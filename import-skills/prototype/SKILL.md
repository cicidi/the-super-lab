---
name: prototype
description: |
  Use when building a throwaway prototype to answer a design question.
  Two branches: a clickable logic/state-model demo (an HTML page or a
  terminal app), or UI variations on a single route. Use when sanity-checking whether a state model feels
  right, or exploring what a UI should look like.
license: MIT
compatibility: claude-code,opencode
metadata:
  triggers:
    - prototype
    - throwaway
    - state model
    - UI exploration
    - sanity check
  when_to_use: |
    When a design question is best answered by a concrete artifact. When
    "how should it look" or "how should it behave" needs a visual or
    interactive answer.
  when_not_to_use: |
    When the answer is already clear from documentation. When building
    production code directly is faster than prototyping.
  audience:
    - developers
    - designers
  source_author: mattpocock
  source_url: https://github.com/mattpocock/skills/blob/c00d7366b32ef2322bdf338c32962d7599c189d9/skills/engineering/prototype/SKILL.md
  imported: "2026-08-02"
---

# Prototype

A prototype is **throwaway code that answers a question**. The question decides the shape.

Spec: `docs/features/skill-factory/features/prototype/design/prototype-design.md` in the the-super-lab repository (flow diagrams: its `Flow` section). To change this skill, change the spec there first, then this file.

## Pick a branch

Identify which question is being answered, using the user's prompt, the surrounding code, or by asking if the user is around:

- **"Does this logic / state model feel right?"** → first look which language the project is written in (its build file, the code around the question); open a method file only after that. Then read [LOGIC.md](LOGIC.md): one HTML page with buttons that anyone can open. When the validated logic will move into a project that is not written in JavaScript or TypeScript, read [LOGIC-TERMINAL.md](LOGIC-TERMINAL.md) instead: a terminal app in that project's own language, so the logic moves over without a rewrite. When the user names one of the two, make that one. Say at the top of the prototype which one you made and why.
- **"What should this look like?"** → read [UI.md](UI.md): several different designs on one page address, with a bar to switch between them.

The two branches produce very different artifacts, so getting this wrong wastes the whole prototype. If the question is genuinely ambiguous and the user isn't reachable, default to whichever branch better matches the surrounding code (a backend module → logic; a page or component → UI) and state the assumption at the top of the prototype.

## Rules that apply to both

1. **Throwaway from day one, and clearly marked as such.** Locate the prototype code close to where it will actually be used (next to the module or page it's prototyping for) so context is obvious, but name it so a casual reader can see it's a prototype, not production. For throwaway UI routes, obey whatever routing convention the project already uses; don't invent a new top-level structure. This also holds for sub-shape B in [UI.md](UI.md): the `/prototype/<name>` path there is only an example.
2. **Trivial to run.** A UI prototype starts from one command in the project's task runner: `pnpm <name>`, `python <path>`, `bun <path>`, etc. A logic demo is a single HTML file the user double-clicks; its terminal version also starts from one command. Either way, no thinking required to start it.
3. **No persistence by default.** State lives in memory. Persistence is the thing the prototype is _checking_, not something it should depend on. If the question explicitly involves a database, hit a scratch DB or a local file with a clear "PROTOTYPE, wipe me" name.
4. **Skip the polish.** No tests, no error handling beyond what makes the prototype _runnable_, no abstractions. The point is to learn something fast.
5. **Surface the state.** After every action (logic) or on every variant switch (UI), print or render the full relevant state so the user can see what changed.
6. **Capture it when done.** Fold any validated decision into the real code, then capture the prototype itself as a **primary source**: commit it to a throwaway branch, out of main, and leave a context pointer to that branch on the implementation issue. Capture the answer too (the verdict and the question it settled) in the issue or a commit. The main branch keeps only the validated decision.
   - The part folded into the real code gets the project's normal code review. The prototype itself does not.
   - When the user says not to commit the prototype, leave it uncommitted and tell them where it is, instead of making the branch and the pointer. Still capture the answer.
7. **No answer yet.** When the prototype has not answered its question, or no variant has won, say what is still open and ask the user: change the prototype, or stop? Change: change it and hand it over again. Stop: fold nothing into the real code, keep the prototype as rule 6 says, and record the question with "no verdict".
