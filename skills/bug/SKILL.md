---
name: bug
description: |
  Use when the user complains about how you work and it is not the first time,
  or it shall not happen again: "again", "how often do I have to say it", "the
  second time today", "you keep doing X", "never do that again", 怎么又, 每次都,
  以后别再. Load it first, before you answer or do better: it records the
  correction as a rule, which a promise in the chat does not. Also when a bug
  is to be filed as a GitHub issue. Finding the root cause of an error is the
  `research` skill's job, not this one's.
license: MIT
compatibility: claude-code,opencode
metadata:
  triggers:
    - bug
    - report bug
    - file issue
    - self heal
    - self analyze
    - record correction
    - learn from mistakes
---

# bug

Two-branch skill: report (file a GitHub issue) and heal (record corrections
and analyze patterns for prevention).

Finding and fixing the root cause (formerly Branch A, Hunt) moved to the
`research` skill: tell it what is failing and it picks the debug method.

Spec: `${CLAUDE_PLUGIN_ROOT}/docs/features/skill-factory/features/bug/design/bug-design.md` (flow diagrams: its `Flow` section). To change this skill, change the spec first, then this file. `${CLAUDE_PLUGIN_ROOT}` is the root of the-super-lab, the plugin this skill comes from; in a copied install it means the the-super-lab checkout the skill was copied from.

## When to Use

- Wanting to file a GitHub issue — on the current repo or another repo the user picks
- The AI keeps making the same mistake and needs pattern-based prevention
- User corrected the AI and wants that correction remembered

## When NOT to Use

- Finding the root cause of an error, a failing test or a production problem → use `research`
- Creating, switching or listing feature contexts → use /feature. A feature request goes through Report
- Fixing walter-worker itself now → use `walter-worker-fix`. Report only files the issue
- Code review of working code → use /spec-review (design review branch)
- General questions about how something works → just ask

## Process

### Step 0: Determine Branch

Ask the user ONE question:

> "What do you need?"
> - **Report** — file a GitHub issue (default: the current repo)
> - **Heal** — record a correction and analyze patterns to prevent future mistakes

---

## Branch B: Report — File a GitHub Issue

File a structured GitHub issue: project bugs, walter-worker system issues,
or feature requests that need discussion.

### Steps

First check whether the user keeps this machine offline (a line `offline:` in `CLAUDE.local.md` or `~/.claude/CLAUDE.md`):
`${CLAUDE_PLUGIN_ROOT}/CONVENTIONS.md`, Offline. Run no `gh` before you have the answer, not even in the same step.
When the setting is on, run no `gh` command: take the target repo from
`git remote get-url origin`, leave out step 2, choose the label by step 5 without looking it
up, and instead of step 6 write the target repo, the title, the label and the body to
`docs/state/bug-reports/YYYY-MM-DD-<slug>.md`. In a git repository run `git check-ignore` on
the path; when it prints nothing, add the path to the file
`git rev-parse --git-path info/exclude` prints. Give the user the full path and say that
nothing was filed.

1. **Detect the target repo:** default to the current repo:
   ```bash
   gh repo view --json nameWithOwner -q .nameWithOwner 2>/dev/null \
     || git remote get-url origin
   ```
   Also offer repos from the project catalog (`~/.ww/project.yaml`, or `~/.coworker/project.yaml` when that is not there)
   and "Other (enter owner/repo)".
2. **Confirm the target with the user** before filing:
   "File this issue on `{owner}/{repo}`?" Never file until the user confirms.
3. **Describe:** what happened vs what was expected, reproduction steps,
   relevant files and error messages. For an AI mistake: what the AI did
   wrong and which skill/rule was involved.
4. **Draft the issue:** sections for what happened, expected behavior,
   affected component, reproduction steps, suggested fix.
   Title: `fix: {desc}` for bugs, `feat: {desc}` for features;
   prefix `[walter-worker]` when the issue is about the walter-worker system itself.
5. **Labels:** on the same split as the title: `bug` for a bug,
   `enhancement` for a feature. `gh issue create` fails when a label does not
   exist: check with `gh label list --repo {owner}/{repo} --limit 1000` and leave out a
   missing one.
6. **Create:** with your file tool, write the title to a file `title` and the body to a
   file `body` in a temporary folder `{dir}` outside the repo. Never put their text into the
   command itself: the shell would run what stands in backticks or `$( )`.
   ```bash
   gh issue create --repo {owner}/{repo} --title "$(cat "{dir}/title")" \
     --body-file "{dir}/body" --label "{labels}"
   ```
7. **Link:** if this was an AI mistake, also run the heal branch to log a trace

---

## Branch C: Heal — Self-Healing Loop

Record corrections and generate prevention rules.

### Phase C0: Check the Hook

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
4. Inject into the project's CLAUDE.md (replace existing SELF-ANALYZE block or append)
5. Report: traces analyzed, patterns found, rules injected

A single correction does NOT trigger a rule — only repeated patterns (2+ occurrences).

## Quality Gates

### MUST (block)

A line that fails blocks the delivery until it passes: the issue is not
created, the trace or the rule is not written.

- Report: target repo detected and confirmed by the user before filing (offline: nothing is filed)
- Report: reproduction steps included in issue
- Report: affected skill/component identified
- Heal: hook status checked and reported, never assumed
- Heal: trace written with valid category
- Heal: only 2+ occurrence patterns generate rules

### NICE (warn)

- Report: suggested fix included
- Heal: suggestion to run analyze after accumulating traces
