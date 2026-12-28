#!/bin/sh
# Writes the proposed status bar files to a folder: OUTDIR/tmux.conf and OUTDIR/status_info.sh.
# Reads ~/.tmux.conf and changes nothing outside OUTDIR.
#
#   sh propose.sh OUTDIR
#
# Exit code 3: walter-worker sets the bar on this machine; nothing is written.
#
# In tmux.conf only the lines that set an option of the block below are replaced. All
# others stay in their order: other options (status-keys, status-position), what other
# programs add (`set -ag status-right`), and lines that stand between the settings.
set -eu
out=${1:?usage: propose.sh OUTDIR}
conf=$HOME/.tmux.conf

if [ -f "$conf" ] && grep -q '^# >>> walter-worker tmux >>>' "$conf"; then
  echo "walter-worker sets the status bar here: its block in ~/.tmux.conf reads tmux/tmux.conf in ~/.ww (or ~/.coworker)." >&2
  exit 3
fi
mkdir -p "$out"

cat > "$out/status_info.sh" <<'EOF'
#!/bin/sh
# Simple status: current folder path only

# tmux passes the path of the pane this bar belongs to
PANE_PATH=$1

if [ -z "$PANE_PATH" ]; then
  echo "~"
  exit 0
fi

HOME_PFX="$HOME/"
case "$PANE_PATH" in
  "$HOME") echo "~" ;;
  "$HOME_PFX"*) echo "~/${PANE_PATH#"$HOME_PFX"}" ;;
  *) echo "$PANE_PATH" ;;
esac
EOF

cat > "$out/block" <<'EOF'
# --- Status Bar (single-line, folder path only) ---
set -g status on
set -g status-style 'bg=#102D46,fg=#EAE7DD'
set -g message-style 'bg=#F2C94C,fg=#102D46'
set -g pane-border-style 'fg=#30506B'
set -g pane-active-border-style 'fg=#F2C94C'

set -g status-left-length 40
set -g status-left "#[fg=#F2C94C]#{session_name} #[fg=#5F8D4E]● "

set -g status-right-length 200
set -g status-right "#[fg=#F2C94C]📂 #[fg=brightwhite]#(~/.tmux/scripts/status_info.sh #{q:pane_current_path}) "

setw -g window-status-current-style 'fg=#102D46,bg=#F2C94C,bold'
setw -g window-status-current-format ' #I:#W#F '
setw -g window-status-style 'fg=#8EA2AF,bg=#102D46'
setw -g window-status-format ' #I:#W#F '
EOF

if [ ! -f "$conf" ]; then
  mv "$out/block" "$out/tmux.conf"
  exit 0
fi

# The file is read twice: first to find where the block goes, then to write it.
awk -v block="$out/block" '
  function option(line,   n, w, i, name) {  # the option a line sets; "" when it is no such line or only adds (-a)
    n = split(line, w, /[ \t]+/); i = (w[1] == "") ? 2 : 1
    if (w[i] !~ /^(set|set-option|setw|set-window-option)$/) return ""
    for (i++; i <= n && w[i] ~ /^-/; i++) if (w[i] ~ /a/) return ""
    return w[i]
  }
  function put(   line, at) {
    while ((getline line < block) > 0) {
      at = index(line, "status-right \"")
      if (save != "" && at) line = substr(line, 1, at + 13) save substr(line, at + 14)
      print line
    }
  }
  BEGIN { while ((getline line < block) > 0) if (option(line) != "") ours[option(line)] = 1; close(block) }
  FNR == 1 { pass++; goes = 0 }
  {
    bar = goes || ($0 ~ /^# --- Status Bar/) || (option($0) in ours)
    goes = bar && ($0 ~ /\\$/)              # the setting goes on in the next line
  }
  pass == 1 {
    if (bar && !first) first = FNR
    if (!plugins && $0 ~ /^[ \t]*run(-shell)?[ \t].*plugins\//) plugins = FNR
    # tmux-continuum saves the sessions through a call in status-right
    if (bar && match($0, /#\([^)]*continuum_save\.sh\)/)) save = substr($0, RSTART, RLENGTH)
    next
  }
  FNR == (first ? first : plugins) { put(); done = 1; after = 1 }
  bar { blanks = 0; after = 1; next }
  after && /^[ \t]*$/ { blanks++; next }    # belongs to the old block when more of it follows
  { while (blanks > 0) { print ""; blanks-- } after = 0; print }
  END { while (blanks-- > 0) print ""; if (!done) put() }
' "$conf" "$conf" > "$out/tmux.conf"
rm "$out/block"
