#!/usr/bin/env bash
# Run one command from .sdlc/project.json by name (setup, build, test, lint, e2e).
# An empty command is skipped with a notice, so CI works before /constitution.
set -euo pipefail
name="${1:?usage: run-command.sh <name>}"
cmd="$(python3 -c "import json,sys;print((json.load(open('.sdlc/project.json')).get('commands') or {}).get(sys.argv[1],'') or '')" "$name")"
if [ -z "$cmd" ]; then
  echo "::notice::commands.$name is empty in .sdlc/project.json; skipped."
  exit 0
fi
# Planning PRs merge before any code exists (docs/process/ship-standard.md).
if [ ! -d backend ] && [ ! -d frontend ]; then
  echo "::notice::no backend/ or frontend/ folder yet; commands.$name skipped."
  exit 0
fi
echo "+ $cmd"
bash -c "$cmd"
