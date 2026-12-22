#!/usr/bin/env python3
"""SessionStart hook: detect the project phase from docs/ and report it.

Deterministic: the phase depends only on which files exist and their
`Status:` lines (plus the requirements check), so every session starts from
the same facts. Plain stdout from a SessionStart hook becomes context.
"""
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import (  # noqa: E402
    command, current_branch, doc_status, is_git_repo, load_config,
    project_dir, read_event,
)

TASK_RE = re.compile(r"^\s*-\s*\[( |x|X)\]\s*([TB]-\d+)\b(.*)$")
REQUIRED_COMMANDS = ("build", "test", "lint")


def read_tasks(path: Path) -> list:
    tasks = []
    if not path.exists():
        return tasks
    for line in path.read_text(encoding="utf-8").splitlines():
        match = TASK_RE.match(line)
        if match:
            tasks.append(
                {"done": match.group(1).lower() == "x", "id": match.group(2),
                 "title": match.group(3).strip(" -:")}
            )
    return tasks


def card_status(cards_dir: Path, task_id: str) -> str:
    for card in sorted(cards_dir.glob(f"{task_id}*.md")):
        return doc_status(card)
    return "missing"


def has_deployment(path: Path) -> bool:
    if not path.exists():
        return False
    return any(line.startswith("- ")
               for line in path.read_text(encoding="utf-8").splitlines())


def latest_progress(path: Path, max_lines: int = 30) -> str:
    if not path.exists():
        return ""
    lines = path.read_text(encoding="utf-8").splitlines()
    start = next((i for i, l in enumerate(lines) if l.startswith("## ")), None)
    if start is None:
        return ""
    entry = [lines[start]]
    for line in lines[start + 1:]:
        if line.startswith("## "):
            break
        entry.append(line)
    return "\n".join(entry[:max_lines]).strip()


def requirements_check_fails(root: Path, files: list) -> bool:
    script = root / ".sdlc" / "scripts" / "check_requirements.py"
    if not script.exists() or not files:
        return False
    result = subprocess.run(
        [sys.executable, str(script), *[str(f) for f in files]],
        cwd=root, capture_output=True, text=True, check=False,
    )
    return result.returncode != 0


def detect(root: Path) -> tuple:
    """Return (phase, next_step, details)."""
    docs = root / "docs"
    config = load_config(root)

    missing = [name for name in REQUIRED_COMMANDS if not command(config, name)]
    constitution = doc_status(docs / "constitution.md")
    if constitution != "approved" or missing:
        detail = []
        if constitution != "approved":
            detail.append("docs/constitution.md is missing or not approved")
        if missing:
            detail.append("commands not set in .sdlc/project.json: " + ", ".join(missing))
        return "SETUP", "/constitution", detail

    req_files = sorted((docs / "requirements").glob("*.md"))
    if not req_files:
        return "REQUIREMENTS", "/requirements <feature>", ["no requirements files yet"]
    drafts = [f.name for f in req_files if doc_status(f) != "approved"]
    if drafts:
        return ("REQUIREMENTS", "/requirements <feature> (finish and approve)",
                ["not approved: " + ", ".join(drafts)])
    if requirements_check_fails(root, req_files):
        return ("REQUIREMENTS", "fix the requirements check, then re-approve",
                ["python3 .sdlc/scripts/check_requirements.py reports errors"])

    tasks = read_tasks(docs / "tasks.md")
    open_tasks = [t for t in tasks if not t["done"]]
    if not tasks:
        return "PLANNING", "/research and /decide where needed, then /plan-tasks", [
            "docs/tasks.md has no tasks yet"]
    unplanned = [t["id"] for t in open_tasks
                 if card_status(docs / "design-cards", t["id"]) != "approved"]
    if unplanned:
        return "PLANNING", "/plan-tasks (finish and approve the cards)", [
            "tasks without an approved design card: " + ", ".join(unplanned)]

    if open_tasks:
        nxt = open_tasks[0]
        cmd = "/bugfix" if nxt["id"].startswith("B-") else "/implement"
        return "BUILDING", f"{cmd} {nxt['id']} ({nxt['title']})", []

    if not has_deployment(docs / "deployments.md"):
        return "SHIPPING", "/deploy", ["all tasks are done; nothing deployed yet"]

    return "MAINTAINING", "/requirements <feature> for a new feature, /bugfix <bug> for a bug", []


def task_line(tasks: list) -> str:
    if not tasks:
        return ""
    return "Tasks: " + "  ".join(f"{t['id']} {'✓' if t['done'] else 'open'}" for t in tasks)


def main() -> int:
    event = read_event()
    root = project_dir()
    phase, next_step, details = detect(root)

    out = [f"[sdlc] Phase: {phase}"]
    out += [f"       {d}" for d in details]
    tasks_text = task_line(read_tasks(root / "docs" / "tasks.md"))
    if tasks_text:
        out.append("       " + tasks_text)
    if is_git_repo(root):
        out.append(f"       Branch: {current_branch(root) or '(none)'}")
    else:
        out.append("       Not a git repository yet: run `git init` first.")
    out.append(f"       Next: {next_step}")

    progress = latest_progress(root / "docs" / "progress.md")
    if progress:
        out += ["", "Last progress entry (docs/progress.md):", progress]

    if event.get("source") in ("resume", "compact"):
        out += ["", "This session was resumed or compacted: re-read the design card "
                "of the current task before continuing."]
    out += ["", "Tell the user the phase and the next step in one or two lines."]
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
