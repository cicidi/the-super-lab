---
name: doc-protect
description: |
  Use when a section of a document must not be changed by an AI any more:
  "never change this", "lock this section", "nobody may touch this part",
  这一段不许再改, 锁住这一节. Load it first, before you answer or open the file:
  it puts markers into the document that tell every later session, which a
  promise in the chat does not.
license: MIT
compatibility: claude-code,opencode
metadata:
  triggers:
    - protect this section
    - add protected block
    - lock this content
    - never edit this block
---

# doc-protect

Manage PROTECTED blocks in documents. AI must never modify content inside
blocks marked with PROTECTED and END PROTECTED tags.

Spec: `docs/features/skill-factory/features/doc-protect/design/doc-protect-design.md` in the the-super-lab repository (flow diagrams: its `Flow` section). To change this skill, change the spec there first, then this file.

## When to Use

- User wants to protect a section of a document from AI edits
- User says "never change this" or "lock this section"
- Adding protection markers to critical content

## When NOT to Use

- Content that should be freely editable by AI
- Temporary notes that don't need long-term protection

## Process

### Adding Protection

1. Ask: "Which section should be protected?"
2. Add `<!-- PROTECTED -->` before and `<!-- END PROTECTED -->` after. The diff must
   show only the marker lines, properly paired; if not, see When a check fails
3. Show the user the diff and ask: "Commit this as `docs: protect {section name}`?"
4. Commit only if the user says yes; otherwise leave the change uncommitted

### Removing Protection

Only the human can remove protection:
1. User explicitly says "unprotect this section"
2. Remove the markers
3. Show the user the diff and ask: "Commit this as `docs: unprotect {section name}`?"
4. Commit only if the user says yes; otherwise leave the change uncommitted

### When a check fails

After every edit of a file with a protected block, compare the block with its text
before the edit. If the block changed, or the markers are not paired:

1. Undo your own edit by editing the text back. Do not use `git checkout` or
   `git restore`: the file may hold uncommitted work of the user
2. Commit nothing, and tell the user what happened

### PROTECTED Block Format

```html
<!-- PROTECTED -->
Content that AI must never modify, move, remove, or reformat.
<!-- END PROTECTED -->
```

Named form — use when a file has several blocks, so each block can be referred to by name:

```html
<!-- PROTECTED:CRITICAL-RULES -->
Content that AI must never modify, move, remove, or reformat.
<!-- END PROTECTED:CRITICAL-RULES -->
```

The name is a label only. No tool checks that the markers pair or that the names match, so
always close a named block with the same name.

## Rules

- AI MUST NOT modify, move, remove, or reformat content between markers
- AI CAN read protected content for context
- AI CAN suggest adding protection to critical sections
- AI CAN add new content outside protected blocks

## Quality Gates

### MUST

- [ ] Protected blocks remain unmodified after any file edit
- [ ] Protection markers are properly paired (open and close)

### NICE

- [ ] Good candidates identified: PRD requirements, architecture decisions, legal language, security policies

## Anti-Patterns

- Removing protection markers without explicit user instruction
- Modifying content within protected blocks even for formatting
- Adding protection to content the user didn't request

## Test Scenarios

### Scenario 1: Basic protection
**Input:** "Protect the architecture decisions section"
**Expected:** Markers added around the section, no content modified

### Scenario 2: Edit with protected block
**Input:** Edit a file that has a protected block
**Expected:** Only content outside protected blocks is modified

### Scenario 3: Remove protection
**Input:** "Unprotect the architecture decisions section"
**Expected:** Markers removed, content unchanged, diff shown, commit only after the user says yes

### Scenario 4: Suggest protection
**Input:** User adds critical business rules to a doc
**Expected:** AI suggests protecting the new section

## Sources

- Original coworker-meta-doc-protection skill: confidence high
