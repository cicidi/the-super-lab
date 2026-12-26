#!/usr/bin/env bash
# Switches the commit-msg hook on in the repository it is run in, for a repository
# that has no tools/git-hooks of its own (ARD-DU). Only the user runs this.
# It writes one new file and never changes a hook that is already there.
# Switch off: delete that file.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd -P)
hook=$(git rev-parse --git-path hooks)/commit-msg
quoted=$(printf %q "$root")
# Claude Code keeps every version of a plugin in a folder of its own, and removes
# old ones: look for the newest at each commit instead of naming today's.
case "$root" in */plugins/cache/*) quoted=$(printf %q "$(dirname "$root")")/'*' ;; esac
find="ls -t $quoted/tools/git-hooks/commit-msg 2>/dev/null | head -n 1"

if grep -qs "enable_commit_hook.sh" "$hook"; then echo "Already on: $hook"; exit 0; fi
if [[ -e "$hook" || -L "$hook" || -n "$(git config core.hooksPath || true)" ]]; then
  echo "This repository has hooks of its own ($hook); nothing was changed." >&2
  echo "To check spec commits too, add this line to its commit-msg hook:" >&2
  echo "  gate=\$($find); [ -z \"\$gate\" ] || bash \"\$gate\" \"\$1\" || exit 1" >&2
  exit 1
fi

mkdir -p "$(dirname "$hook")"
cat > "$hook" <<STUB
#!/usr/bin/env bash
# Written by the-super-lab's tools/enable_commit_hook.sh. Switch off: delete this file.
gate=\$($find)
if [ -z "\$gate" ]; then
  echo "the-super-lab is not installed any more, so the spec commit lines were not checked. Delete \$0 to stop this message." >&2
  exit 0
fi
exec bash "\$gate" "\$1"
STUB
chmod +x "$hook"
echo "Switched on: $hook"
echo "Switch off: delete that file."
