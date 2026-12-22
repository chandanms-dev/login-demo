#!/usr/bin/env python3
"""PreToolUse hook: keep the test-writer subagent inside test files.

Wired two ways: in the test-writer's own frontmatter (with --always), and in
.claude/settings.json, where it acts only when the hook input says the call
comes from the `test-writer` subagent (agent_type). So the test-writer can't
bend source code to make tests pass, and tests can't be bent to fit code.

- Edit/Write/MultiEdit/NotebookEdit: only paths matching `test_patterns`.
- Bash: only the project's test, e2e and build commands, plus any extra
  test commands listed in `test_commands` (e.g. one package's tests in a
  monorepo). Each may be followed by arguments, never by a second command.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import (  # noqa: E402
    as_list, block, command, load_config, matches_any, project_dir, read_event,
    rel_path, tool_paths,
)

AGENT = "test-writer"


def main() -> int:
    event = read_event()
    always = "--always" in sys.argv[1:]
    if not always and event.get("agent_type") != AGENT:
        return 0
    root = project_dir()
    config = load_config(root)
    tool = event.get("tool_name", "")

    if tool == "Bash":
        cmd = ((event.get("tool_input") or {}).get("command") or "").strip()
        allowed = [c for c in (command(config, "test"), command(config, "e2e"),
                               command(config, "build"), *as_list(config.get("test_commands")))
                   if c]
        # Longest first, so "npm test" doesn't hide "npm test -- --run".
        allowed.sort(key=len, reverse=True)
        extra = cmd[len(next((c for c in allowed if cmd == c or cmd.startswith(c + " ")), "")):]
        chained = any(mark in extra for mark in (";", "&", "|", ">", "<", "`", "$(", "\n"))
        if any(cmd == c or cmd.startswith(c + " ") for c in allowed) and not chained:
            return 0
        block("The test-writer may only run the project's test or build commands "
              f"({', '.join(allowed) or 'none set in .sdlc/project.json'}).")

    patterns = config.get("test_patterns") or []
    for raw in tool_paths(event):
        rel = rel_path(root, raw)
        if not rel or not matches_any(rel, patterns):
            block(f"The test-writer may only edit test files; '{raw}' is not one "
                  "(see test_patterns in .sdlc/project.json). If source code must change, "
                  "report it back instead.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
