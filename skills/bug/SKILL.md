---
name: bug
description: |
  Use when the user complains about how you work and it is not the first time,
  or it shall not happen again: "again", "how often do I have to say it", "the
  second time today", "you keep doing X", "never do that again", 怎么又, 每次都,
  以后别再. Load it first, before you answer or do better: it records the
  correction as a rule, which a promise in the chat does not. Not for a GitHub
  issue (`github-issue-reporter`) and not for the root cause of an error
  (`research`).
license: MIT
compatibility: claude-code,opencode,codex
metadata:
  triggers:
    - bug
    - self heal
    - self analyze
    - record correction
    - learn from mistakes
---

# bug

Heal: record the user's corrections, and analyze patterns to prevent the same
mistake.

Two former branches have their own skills: `research` finds the root cause of
an error (Hunt), and `github-issue-reporter` files a GitHub issue (Report).

Spec: `${CLAUDE_PLUGIN_ROOT}/docs/features/skill-factory/features/bug/design/bug-design.md` (flow diagrams: its `Flow` section). To change this skill, change the spec first, then this file. `${CLAUDE_PLUGIN_ROOT}` is the package root supplied by Claude Code. In Codex, resolve this installed SKILL.md through symlinks and use the parent of its `skills` directory in every command. For a loose copy use the matching source checkout. Read `${CLAUDE_PLUGIN_ROOT}/CONVENTIONS.md`, Client workflow and Offline, before starting.

## When to Use

- The AI keeps making the same mistake and needs pattern-based prevention
- User corrected the AI and wants that correction remembered

## When NOT to Use

- Finding the root cause of an error, a failing test or a production problem → use `research`
- Filing or changing a GitHub issue, for a bug or a feature request → use `github-issue-reporter`
- Creating, switching or listing feature contexts → use /feature
- Fixing walter-worker itself now → use `walter-worker-fix`
- Code review of working code → use /spec-review (design review branch)
- General questions about how something works → just ask

## Process

Record corrections and generate prevention rules.

### Phase C0: Check the Hook

In Codex report manual logging only. Neither check below verifies a Codex hook.

Automatic logging depends on a global `UserPromptSubmit` hook. Check it,
do not assume it is active:

```bash
ls ~/.claude/hooks/on-self-heal.sh 2>/dev/null                # Claude Code: script exists?
grep -q on-self-heal.sh ~/.claude/settings.json && echo registered
ls ~/.config/opencode/hooks/on-self-heal.sh 2>/dev/null       # OpenCode: script exists?
grep -qs on-self-heal.sh ~/.config/opencode/config.json ~/.config/opencode/opencode.json && echo registered
```

walter-worker can record suspected corrections by itself, in another place:

```bash
W=~/.ww; [ -e "$W/.walter-worker" ] || W=~/.coworker   # the old name, on a machine that has not moved
find "$W/analytics/traces" -name 'correction-*.md' 2>/dev/null | wc -l            # how many
find "$W/analytics/traces" -name 'correction-*.md' 2>/dev/null | sort | tail -1   # the newest
```

If there are any, tell the user how many and which is the newest, and that Heal does not
read them: some are false alarms, and none says which project it belongs to.
If there are none and a script is missing or not registered, tell the user:
"Self-heal hook is not active for {ide} — corrections are only logged when
you run Heal yourself." Do NOT install or register the hook unless the user
explicitly asks. When the user does ask:

- The script exists but is not registered: show the exact entry you would add to
  that IDE's config file. After the user confirms, add only that entry and change
  nothing else in the file. If they do not confirm, leave the file alone.
- The script is missing: say so and install nothing. This skill ships no hook script.

Then go on to Phase C1 or C2.

### Phase C1: Record Correction

When the user corrects the AI:
1. Detect the correction (trigger keywords: no, don't, stop, wrong, never, "not like that", "I told you")
2. The trace quotes the user, so it must not be committed. In a git repository run
   `git check-ignore .self-healing/traces/x.yaml`; when it prints nothing, add
   `.self-healing/` to the file `git rev-parse --git-path info/exclude` prints.
   Then write the trace to `.self-healing/traces/YYYY-MM-DD.yaml`:
   ```yaml
   - id: <uuid>
     timestamp: <ISO8601>
     context: |
       <what the AI did wrong>
     correction: |
       <what the user said>
     category: code-conventions | workflow | security | architecture | tool-use
   ```
3. Confirm: "Logged. Run /bug → Heal → Analyze Patterns later to generate prevention rules."

### Phase C2: Analyze Patterns

When the user wants to generate prevention rules from accumulated traces:
1. Read all `traces/*.yaml` files, group by category, count frequency
2. Find patterns: same correction occurring 2+ times
3. Generate a markdown block with the rules
4. Choose one file of the project's shared rules, `AGENTS.md` or `CLAUDE.md`. Which of the two, and what
   to tell the user when Claude Code does not load it: `${CLAUDE_PLUGIN_ROOT}/CONVENTIONS.md`, Project Files
5. When that file has a SELF-ANALYZE block, compare its rules with the new ones. Keep an old rule that has
   no trace on this machine, unless the user says otherwise: somebody else may have added it
6. Show the user the file, whether git shares it, the new block, and each old rule of that block that would
   be dropped. Write only after a yes: replace the block in that file, or append one. Without a yes write nothing
   ```bash
   if [ -z "$(git ls-files -- '<file>')" ] && git check-ignore -q '<file>'; then echo private; else echo shared; fi
   ```
7. Never move or remove a block in another file. When there is one, leave it alone and tell the user in one
   sentence that it exists and where. A link to the chosen file, or a file that has the block only through
   an import of it, is the same file, not a second one
8. Report: traces analyzed, patterns found, rules injected, into which file, and whether Claude Code loads it

A single correction does NOT trigger a rule — only repeated patterns (2+ occurrences).

## Quality Gates

### MUST (block)

A line that fails blocks the delivery until it passes: the trace or the rule is
not written.

- Heal: hook status checked and reported, never assumed
- Heal: trace written with valid category
- Heal: only 2+ occurrence patterns generate rules

### NICE (warn)

- Heal: suggestion to run analyze after accumulating traces
