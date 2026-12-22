#!/usr/bin/env python3
"""Check commit messages against Conventional Commits 1.0.0.

Usage:
  python3 .sdlc/scripts/check_commits.py                 # commits on this branch not on main
  python3 .sdlc/scripts/check_commits.py BASE..HEAD      # a range (used in CI)
  python3 .sdlc/scripts/check_commits.py --message-file F  # one message (commit-msg hook)

Header: type(scope)!: summary, at most 72 characters. Merge and revert
commits made by git are accepted. Exit 1 if any message fails.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

TYPES = ("feat", "fix", "docs", "style", "refactor", "perf", "test", "build",
         "ci", "chore", "revert")
HEADER_RE = re.compile(r"^(?P<type>[a-z]+)(?:\((?P<scope>[\w./ -]+)\))?(?P<bang>!)?: (?P<summary>\S.*)$")
MAX_HEADER = 72


def check_message(message: str) -> list:
    lines = message.strip("\n").splitlines()
    if not lines or not lines[0].strip():
        return ["empty commit message"]
    header = lines[0].rstrip()
    if header.startswith(("Merge ", "Revert \"")):
        return []
    problems = []
    match = HEADER_RE.match(header)
    if not match:
        problems.append(f"'{header}' isn't 'type(scope): summary' (types: {', '.join(TYPES)})")
        return problems
    if match.group("type") not in TYPES:
        problems.append(f"'{match.group('type')}' isn't a known type ({', '.join(TYPES)})")
    if len(header) > MAX_HEADER:
        problems.append(f"header is {len(header)} characters; keep it to {MAX_HEADER}")
    if match.group("summary").endswith("."):
        problems.append("summary shouldn't end with a full stop")
    if len(lines) > 1 and lines[1].strip():
        problems.append("leave a blank line between the header and the body")
    return problems


def git(*args) -> str:
    result = subprocess.run(["git", *args], capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise SystemExit(f"git {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout


def main_branch() -> str:
    try:
        config = json.loads(Path(".sdlc/project.json").read_text(encoding="utf-8"))
        return config.get("main_branch") or "main"
    except (OSError, json.JSONDecodeError):
        return "main"


def main(argv) -> int:
    if "--message-file" in argv:
        path = Path(argv[argv.index("--message-file") + 1])
        text = "\n".join(l for l in path.read_text(encoding="utf-8").splitlines()
                         if not l.startswith("#"))
        problems = check_message(text)
        for p in problems:
            print(f"✗ {p}")
        return 1 if problems else 0

    if argv:
        rng = argv[0]
    else:
        base = main_branch()
        for candidate in (f"origin/{base}", base):
            if subprocess.run(["git", "rev-parse", "--verify", "--quiet", candidate],
                              capture_output=True).returncode == 0:
                rng = f"{candidate}..HEAD"
                break
        else:
            rng = "HEAD"
    shas = [s for s in git("rev-list", "--reverse", rng).split() if s]
    failed = 0
    for sha in shas:
        message = git("log", "-1", "--format=%B", sha)
        problems = check_message(message)
        if problems:
            failed += 1
            print(f"✗ {sha[:8]} {message.splitlines()[0] if message.strip() else ''}")
            for p in problems:
                print(f"    {p}")
    if failed:
        print(f"\n{failed} of {len(shas)} commit(s) fail. See docs/process/ship-standard.md.")
        return 1
    print(f"✓ {len(shas)} commit(s) follow Conventional Commits.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
