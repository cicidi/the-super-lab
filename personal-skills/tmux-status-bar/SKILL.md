---
name: tmux-status-bar
description: |
  Use when setting up or restoring the tmux status bar: one line, Benjamin Blue
  colors, session name on the left, the current pane's folder path on the right.
  Backs up ~/.tmux.conf first and writes only after the user confirms the diff.
  Triggered by phrases like "tmux bar", "tmux status", "customize tmux",
  "setup tmux display".
license: MIT
compatibility: claude-code
metadata:
  triggers:
    - customize tmux
    - tmux bar
    - tmux status
    - tmux display
    - setup tmux
    - configure tmux
  when_to_use: |
    When the user wants their tmux status bar set up or restored to the
    single-line, folder-path-only Benjamin Blue bar. Use this skill to create
    or update only the status-bar block of ~/.tmux.conf and the path script.
  when_not_to_use: |
    For general tmux configuration (keybinds, plugins, truecolor, mouse,
    session save/restore) — leave those lines alone. For tmux session
    management only.
---

# tmux-status-bar

Set up the tmux status bar the way the user runs it today: one line, Benjamin
Blue colors, session name plus a green dot on the left, and the current pane's
folder path on the right (`~` stands for the home directory). No git fields,
no feature field.

Spec: `docs/features/skill-factory/features/tmux-status-bar/design/tmux-status-bar-design.md` in the the-super-lab repository (flow diagrams: its `Flow` section). To change this skill, change the spec there first, then this file.

In Codex resolve symlinks on the installed SKILL.md. Read local files beside it and substitute the parent of its skill folder for `${CLAUDE_PLUGIN_ROOT}` in commands.

Before outbound work (including downloads, connectors and delegated searches), check separately and wait. Read the first `offline:` line in order from the project root’s `AGENTS.local.md`, `CLAUDE.local.md`, then `~/.claude/CLAUDE.md`. Match case-insensitively. No line or a trimmed value of false permits online work. Otherwise use local resources only. Pass that limit to delegates and report skipped steps. Use the documented fallback for missing tools or services, otherwise stop at the affected step and report the dependency.

## When to Use

- Setting up the status bar on a new machine or after a reinstall
- Restoring the bar after something overwrote it
- User asks to "show the folder path in tmux" or "customize tmux"

## When NOT to Use

- Non-tmux terminal setups (zsh prompt, starship, etc.)
- tmux plugin installation or other non-status-bar tmux settings
- General shell prompt customization

## Safety Rules

- Never write `~/.tmux.conf` or `~/.tmux/scripts/status_info.sh` before the
  user has seen the diff and said yes.
- Back up both files first. Replace only the status-bar block; every other
  line of `~/.tmux.conf` (truecolor, mouse, clipboard, popup keybind,
  resurrect/continuum plugins) stays byte-for-byte the same.

## Process

### Step 1: Build the new files in a temp directory

```sh
TMP=$(mktemp -d)
sh "${CLAUDE_PLUGIN_ROOT}/tmux-status-bar/propose.sh" "$TMP"
```

`${CLAUDE_PLUGIN_ROOT}` is the root of the personal skills plugin; when it is not
filled in, use `propose.sh` next to this file. The script writes `tmux.conf` and
`status_info.sh` to `$TMP` and changes nothing else.

- It replaces only the lines that set an option of its block, wherever they stand.
  All other lines stay in their order, also those that other programs put between
  them or add to the bar (`set -ag status-right`), and the call of tmux-continuum
  that saves the sessions.
- Without old lines, the block goes before the first line that loads a plugin,
  else to the end.
- Exit code 3: walter-worker sets the bar on this machine, with the same look. Tell
  the user so, and that `ww setup` renews it and own settings go below its block in
  `~/.tmux.conf`. Write nothing and stop.

### Step 2: Back up

```sh
TS=$(date +%Y%m%d-%H%M%S)
[ -f ~/.tmux.conf ] && cp ~/.tmux.conf ~/.tmux.conf.bak-$TS
[ -f ~/.tmux/scripts/status_info.sh ] && \
  cp ~/.tmux/scripts/status_info.sh ~/.tmux/scripts/status_info.sh.bak-$TS
```

Tell the user the backup paths.

### Step 3: Show the diff and ask

```sh
diff -u ~/.tmux.conf "$TMP/tmux.conf"
diff -u ~/.tmux/scripts/status_info.sh "$TMP/status_info.sh"
```

Show both diffs (or "new file") to the user. Check that every line
the conf diff takes out sets a status-bar option, or comes back further down. If
another line is lost, write nothing, tell the
user which lines those are, and stop. If both diffs are empty, say the bar is already
up to date and stop. Otherwise ask: "Apply these changes?" Stop here and
change nothing if the user does not say yes.

### Step 4: Write and reload (only after yes)

```sh
mkdir -p ~/.tmux/scripts
cp "$TMP/status_info.sh" ~/.tmux/scripts/status_info.sh
chmod +x ~/.tmux/scripts/status_info.sh
cp "$TMP/tmux.conf" ~/.tmux.conf
tmux source-file ~/.tmux.conf
```

When no tmux server runs, `source-file` fails; tell the user that the bar appears at
the next start of tmux.

To undo, copy the `.bak-$TS` files back and run `tmux source-file` again.

### Fallback

If the right side shows nothing or only `~`, check:
- `tmux display-message -p -F '#{pane_current_path}'` returns a path
- The script has execute permission
- `status-right-length` is 200

Tell the user what each check showed, then act on the one that failed:
- No path: the problem is in tmux, not in these files. Change nothing.
- No execute permission: ask, then run `chmod +x ~/.tmux/scripts/status_info.sh`.
- Another length: run Steps 1 to 4 again.

If all three pass, say that the cause was not found and stop.

## Status Bar Layout

```
 main ●  1:zsh*  2:vim                                  📂 ~/project/the-super-lab
```

| Part | Color | Meaning |
|------|-------|---------|
| Bar background / text | `#102D46` / `#EAE7DD` | Deep Ocean background, light text |
| Session name | `#F2C94C` yellow | `#{session_name}` |
| `●` | `#5F8D4E` green | Separator dot after the session name |
| Current window | `#102D46` on `#F2C94C`, bold | ` index:name flags ` |
| Other windows | `#8EA2AF` on `#102D46` | ` index:name flags ` |
| `📂` + path | `#F2C94C` / brightwhite | Current pane's folder, `~` for home |
| Messages / active pane border | `#F2C94C` | Prompts and the active pane stand out in yellow |

## Sources

- Live setup on the user's machine, copied verbatim: the `# --- Status Bar`
  block of `~/.tmux.conf` and `~/.tmux/scripts/status_info.sh` (2026-08-01)
- User request 2026-08-01: the bar should show only the current folder path
- Spec: `docs/features/skill-factory/features/tmux-status-bar/` (ARD-C, ARD-M)
