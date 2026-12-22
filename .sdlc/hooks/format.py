#!/usr/bin/env python3
"""PostToolUse hook: run the project's formatter on the file just edited.

Reads `format_file` from .sdlc/project.json. Either one command for every
file, e.g. "gofmt -w {file}", or, for a repo with several languages, a list
of rules; the first rule whose `match` globs fit the file is used:

  "format_file": [
    {"match": ["**/*.cs"], "command": "dotnet format whitespace . --folder --include {file}"},
    {"match": ["frontend/**/*.ts", "frontend/**/*.tsx"],
     "command": "frontend/node_modules/.bin/prettier --write {file}"}
  ]

A file no rule matches is left alone. Empty means no formatting. Files in
`ungated_paths` (docs, system files) are skipped. A formatter failure is
shown to Claude (exit 2) but can't undo the edit.
"""
import shlex
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import (  # noqa: E402
    load_config, matches_any, project_dir, read_event, rel_path, tool_paths,
)


def template_for(setting, rel: str) -> str:
    if isinstance(setting, str):
        return setting.strip()
    for rule in setting or []:
        if not isinstance(rule, dict):
            continue
        match = rule.get("match") or []
        if isinstance(match, str):
            match = [match]
        if matches_any(rel, match):
            return (rule.get("command") or "").strip()
    return ""


def main() -> int:
    event = read_event()
    root = project_dir()
    config = load_config(root)
    setting = config.get("format_file")
    if not setting:
        return 0
    for raw in tool_paths(event):
        rel = rel_path(root, raw)
        if not rel or not (root / rel).is_file():
            continue
        # Docs and system files are not source code: the code formatter skips them.
        if matches_any(rel, config.get("ungated_paths") or []):
            continue
        template = template_for(setting, rel)
        if not template:
            continue
        cmd = template.replace("{file}", shlex.quote(rel))
        try:
            result = subprocess.run(cmd, shell=True, cwd=root, capture_output=True,
                                    text=True, timeout=120, check=False)
        except subprocess.TimeoutExpired:
            print(f"Formatter timed out on {rel}.", file=sys.stderr)
            return 2
        if result.returncode != 0:
            tail = (result.stderr or result.stdout).strip()[-1500:]
            print(f"Formatter failed on {rel} (`{cmd}`):\n{tail}", file=sys.stderr)
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
