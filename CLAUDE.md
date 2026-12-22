@AGENTS.md

## Claude Code specifics

- Hooks in `.claude/settings.json` enforce the rules above. If a hook blocks
  you, read its message, explain it to the user, and follow it. Never try to
  work around a hook.
- Use plan mode for anything beyond a one-line change.
- Delegate heavy reading (docs, research, reviews) to subagents so the main
  session stays small.
- Suggest `/handoff` and then `/clear` after a task is finished.
