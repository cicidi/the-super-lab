#!/usr/bin/env bash
# Runs before WebSearch and WebFetch. Refuses the call when the user has written the line `offline: true`
# (CONVENTIONS.md, Offline). A rule in the text alone was not enough: an agent asked to search the web
# sent the search together with the check (skill-factory ARD-T).
root=$(git rev-parse --show-toplevel 2>/dev/null || pwd)
project=${CLAUDE_PROJECT_DIR:-$root}
line=$(grep -hi '^offline:' "$root/AGENTS.local.md" "$root/CLAUDE.local.md" "$project/AGENTS.local.md" \
  "$project/CLAUDE.local.md" "$HOME/.claude/CLAUDE.md" 2>/dev/null | head -1)
value=$(printf '%s' "${line#*:}" | tr -d '[:space:]' | tr '[:upper:]' '[:lower:]')
[ -z "$line" ] || [ "$value" = false ] && exit 0
printf '%s\n' '{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "The user keeps this machine offline: the line `offline:` in the AGENTS.local.md or CLAUDE.local.md of the project or in ~/.claude/CLAUDE.md. Do not search or read the web in another way either. Use the files here, and say in the reply that the web was not searched."}}'
