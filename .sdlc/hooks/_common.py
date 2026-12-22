"""Shared helpers for the SDLC hooks and scripts. Standard library only."""
import fnmatch
import json
import os
import re
import subprocess
import sys
from pathlib import Path


def project_dir() -> Path:
    return Path(os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()).resolve()


def read_event() -> dict:
    try:
        data = json.load(sys.stdin)
        return data if isinstance(data, dict) else {}
    except (json.JSONDecodeError, ValueError):
        return {}


def load_config(root: Path) -> dict:
    path = root / ".sdlc" / "project.json"
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def command(config: dict, name: str) -> str:
    return ((config.get("commands") or {}).get(name) or "").strip()


def main_branch(config: dict) -> str:
    return (config.get("main_branch") or "main").strip()


def state_dir(root: Path) -> Path:
    path = root / ".sdlc" / ".state"
    path.mkdir(parents=True, exist_ok=True)
    return path


STATUS_RE = re.compile(r"^\s*status\s*:\s*([A-Za-z-]+)", re.IGNORECASE)


def doc_status(path: Path) -> str:
    """Return the Status: value from the first 10 lines, lowercased, or ''."""
    try:
        with path.open(encoding="utf-8") as handle:
            for _, line in zip(range(10), handle):
                match = STATUS_RE.match(line)
                if match:
                    return match.group(1).lower()
    except OSError:
        pass
    return ""


def git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", *args], cwd=root, capture_output=True, text=True, check=False
    )


def is_git_repo(root: Path) -> bool:
    return git(root, "rev-parse", "--is-inside-work-tree").returncode == 0


def current_branch(root: Path) -> str:
    result = git(root, "rev-parse", "--abbrev-ref", "HEAD")
    if result.returncode != 0:
        # A repo with no commits yet: read the symbolic ref instead.
        result = git(root, "symbolic-ref", "--short", "HEAD")
    return result.stdout.strip() if result.returncode == 0 else ""


def rel_path(root: Path, file_path: str) -> str:
    """Path relative to the project root with forward slashes, or '' if outside."""
    if not file_path:
        return ""
    path = Path(file_path)
    if not path.is_absolute():
        path = root / path
    try:
        return path.resolve().relative_to(root).as_posix()
    except ValueError:
        return ""


def as_list(value) -> list:
    """A config value that may be one string or a list of strings."""
    if isinstance(value, str):
        return [value] if value.strip() else []
    return [v for v in (value or []) if isinstance(v, str) and v.strip()]


def matches_any(rel: str, patterns, ignore_case: bool = False) -> bool:
    """Glob match where '**/' may also match zero folders."""
    if ignore_case:
        rel = rel.lower()
        patterns = [p.lower() for p in patterns or []]
    name = rel.rsplit("/", 1)[-1]
    for pattern in patterns or []:
        candidates = {pattern}
        if pattern.startswith("**/"):
            candidates.add(pattern[3:])
        for pat in candidates:
            if fnmatch.fnmatchcase(rel, pat):
                return True
            if "/" not in pat and fnmatch.fnmatchcase(name, pat):
                return True
    return False


def tool_paths(event: dict) -> list:
    """Every file path a tool call names (Read, Edit, Write, MultiEdit, NotebookEdit, Grep, Glob)."""
    tool_input = event.get("tool_input") or {}
    paths = []
    for key in ("file_path", "notebook_path", "path"):
        value = tool_input.get(key)
        if isinstance(value, str) and value:
            paths.append(value)
    return paths


def block(reason: str) -> None:
    """Block a PreToolUse call: exit 2 with the reason on stderr."""
    print(reason, file=sys.stderr)
    sys.exit(2)
