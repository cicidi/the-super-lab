---
name: english-grammar-fix
description: Correct minor English grammar errors in AI-written text for non-native speakers. Manual only — runs when the user invokes it on a piece of text; no hook runs it automatically.
license: MIT
compatibility: claude-code,opencode,gemini
metadata:
  triggers:
    - english-grammar-fix
    - fix grammar
    - correct english
  when_to_use: When the user asks to correct minor English grammar errors in a specific piece of AI-generated text.
  audience: walter-worker
---

# English Grammar Fix

Corrects minor English grammar and phrasing errors in AI-written content
(comments, commit messages, PR descriptions, docs). Runs only when the user invokes it.
Text the user wrote is corrected only when the user points at it; the same rules apply.

Spec: `${CLAUDE_PLUGIN_ROOT}/docs/features/skill-factory/features/english-grammar-fix/design/english-grammar-fix-design.md` (flow diagrams: its `Flow` section). To change this skill, change the spec first, then this file. `${CLAUDE_PLUGIN_ROOT}` is the root of the-super-lab, the plugin this skill comes from; in a copied install it means the the-super-lab checkout the skill was copied from.

## When to Use

- When reviewing AI-generated text before publishing
- When the user requests grammar correction on a specific piece of text
- For commit messages, PR descriptions, and documentation

## When NOT to Use

- For technical terminology or variable/function names
- For code comments that are intentionally terse
- For language that is correct but informal
- When the user prefers to review manually

## Process

### 1. Scan
Read the target text and identify grammar, style, and phrasing issues.

### 2. Classify
Categorize each issue: grammar (auto-fix silently), style (show in *italics* for review).
"Which" vs "that" and a missing Oxford comma count as style, because the original is not wrong.

### 3. Apply
Apply corrections inline — the corrected version replaces the original without comment for minor fixes.

### 4. Review
Style changes shown with original for comparison. User confirms or rejects each one.
Confirmed: the change replaces the original. Rejected, or no answer: the original stays.

## What It Fixes

### Grammar
- Subject-verb agreement: "The functions are..." not "The functions is..."
- Article usage: "a function" vs "an error"
- Tense consistency within a sentence
- Plural/singular consistency

### Common Technical Writing Errors
- "it's" vs "its"
- "affect" vs "effect"
- "which" vs "that" in relative clauses (style)
- Missing Oxford comma, standardize to include (style)

### Commit Message Style
- Ensure imperative mood: "Add feature" not "Added feature"
- Conventional commits format: `type(scope): description`
- Max 72 chars for subject line
- When the project or its commit skill sets other rules, those rules win

## What It Does NOT Change
- Technical terminology
- Variable/function names
- Code comments that are intentionally terse
- Language that is correct but informal
