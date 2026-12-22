#!/usr/bin/env python3
"""Stop hook: Claude can't say "done" while the tests fail.

If code changed since the last passing run, run the project's test command.
- Pass: remember this state and let Claude stop.
- Fail: block the stop with the failing output, so Claude keeps working.
- After 3 blocked attempts in a row, let it stop once and tell the user,
  so it never loops forever. The count then starts again.
- If Claude's last message starts a deviation (`DEVIATION:`), let it stop:
  the task goes back to planning instead of being patched.
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import (  # noqa: E402
    command, git, is_git_repo, load_config, matches_any, project_dir,
    read_event, state_dir,
)

MAX_ATTEMPTS = 3


def changed_code_files(root: Path, config: dict) -> list:
    ungated = config.get("ungated_paths") or []
    files = set()
    status = git(root, "status", "--porcelain", "--untracked-files=all")
    for line in status.stdout.splitlines():
        path = line[3:].split(" -> ")[-1].strip().strip('"')
        if path:
            files.add(path)
    return sorted(f for f in files if not matches_any(f, ungated)
                  and not f.startswith(".sdlc/.state/"))


def fingerprint(root: Path, files: list) -> str:
    digest = hashlib.sha256()
    digest.update(git(root, "rev-parse", "HEAD").stdout.encode())
    for rel in files:
        digest.update(rel.encode())
        try:
            digest.update((root / rel).read_bytes())
        except OSError:
            digest.update(b"<deleted>")
    return digest.hexdigest()


def load_state(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def stop_blocked(reason: str) -> None:
    print(json.dumps({"decision": "block", "reason": reason}))
    sys.exit(0)


def main() -> int:
    event = read_event()
    root = project_dir()
    if not is_git_repo(root):
        return 0
    last_message = (event.get("last_assistant_message") or "").lstrip()
    if last_message.startswith("DEVIATION:") or "\nDEVIATION:" in last_message:
        return 0

    config = load_config(root)
    files = changed_code_files(root, config)
    if not files:
        return 0

    state_path = state_dir(root) / "stop_tests.json"
    state = load_state(state_path)
    fp = fingerprint(root, files)
    if state.get("passed") == fp:
        return 0

    test_cmd = command(config, "test")
    if not test_cmd:
        reason = ("Code changed but no test command is set in .sdlc/project.json. "
                  "Ask the user to run /constitution to set it.")
        attempts = state.get("attempts", 0) + 1 if state.get("failing") else 1
        state.update({"failing": fp, "attempts": attempts})
        state_path.write_text(json.dumps(state), encoding="utf-8")
        if attempts > MAX_ATTEMPTS:
            state_path.write_text("{}", encoding="utf-8")
            return 0
        stop_blocked(reason)

    timeout = int(config.get("test_timeout_seconds") or 600)
    try:
        result = subprocess.run(test_cmd, shell=True, cwd=root, capture_output=True,
                                text=True, timeout=timeout, check=False)
        passed, output = result.returncode == 0, (result.stdout + result.stderr)
    except subprocess.TimeoutExpired:
        passed, output = False, f"Tests timed out after {timeout} s."

    if passed:
        state_path.write_text(json.dumps({"passed": fp}), encoding="utf-8")
        return 0

    # Every failing run since the last pass counts as one attempt.
    attempts = state.get("attempts", 0) + 1 if state.get("failing") else 1
    state_path.write_text(json.dumps({"failing": fp, "attempts": attempts}),
                          encoding="utf-8")
    if attempts > MAX_ATTEMPTS:
        state_path.write_text("{}", encoding="utf-8")
        print(json.dumps({"systemMessage": (
            f"Tests still fail after {MAX_ATTEMPTS} attempts. Claude stopped so you can "
            "decide: keep fixing, or treat it as a DEVIATION and re-plan the card.")}))
        return 0
    tail = output.strip()[-3000:]
    stop_blocked(f"Tests fail (`{test_cmd}`), attempt {attempts} of {MAX_ATTEMPTS}. "
                 "Fix the code to match the design card, or stop with a message "
                 "starting `DEVIATION:` if the card can't work.\n\n" + tail)
    return 0


if __name__ == "__main__":
    sys.exit(main())
