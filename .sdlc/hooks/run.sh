#!/bin/sh
# Runs one hook script with a working Python 3.10+ on macOS, Linux and
# Windows (Git Bash). Usage: sh run.sh <hook.py> [args...]
#
# Why: on Windows, "python3" is often a Microsoft Store placeholder that exits
# without running anything, and a hook that can't start doesn't block by
# itself. So each candidate is tested before it is used. If none works, this
# exits 1; the guard hooks are set to block on failure, so nothing slips past.
hook="$1"
shift
dir="${CLAUDE_PROJECT_DIR:-.}/.sdlc/hooks"

for py in python3 python "py -3"; do
  if $py -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" </dev/null >/dev/null 2>&1; then
    exec $py "$dir/$hook" "$@"
  fi
done

echo "SDLC hooks need Python 3.10+, and none was found (tried python3, python, py -3)." >&2
echo "Install it from python.org (tick 'Add python.exe to PATH'), then restart Claude Code." >&2
exit 1
