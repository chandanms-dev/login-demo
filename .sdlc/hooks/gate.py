#!/usr/bin/env python3
"""PreToolUse hook: the plan-first gate. Runs before every edit.

1. Design cards (docs/design-cards/) can be written only when the
   constitution is approved and every requirements file is approved and
   passes check_requirements.py.
2. Code (any file outside `ungated_paths`) can be written only on a
   `task/<T-NN>-...` or `bugfix/<B-NN>-...` branch whose design card in
   docs/design-cards/ is `Status: approved`.

Exit 2 blocks the edit and tells Claude which step is missing.
"""
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import (  # noqa: E402
    block, current_branch, doc_status, is_git_repo, load_config, matches_any,
    project_dir, read_event, rel_path, tool_paths,
)

BRANCH_RE = re.compile(r"^(task|bugfix)/([TB]-\d+)(?:[-_].*)?$")


def requirements_problem(root: Path) -> str:
    docs = root / "docs"
    if doc_status(docs / "constitution.md") != "approved":
        return "docs/constitution.md is not approved. Run /constitution first."
    files = sorted((docs / "requirements").glob("*.md"))
    if not files:
        return "No requirements yet. Run /requirements <feature> first."
    drafts = [f.name for f in files if doc_status(f) != "approved"]
    if drafts:
        return ("Requirements not approved yet: " + ", ".join(drafts)
                + ". Finish /requirements and get the user's approval first.")
    script = root / ".sdlc" / "scripts" / "check_requirements.py"
    if script.exists():
        result = subprocess.run([sys.executable, str(script), *map(str, files)],
                                cwd=root, capture_output=True, text=True, check=False)
        if result.returncode != 0:
            return ("The requirements check fails:\n" + result.stdout.strip()[-2000:]
                    + "\nFix the requirements and re-approve before designing.")
    return ""


def card_for(root: Path, task_id: str) -> Path:
    cards = sorted((root / "docs" / "design-cards").glob(f"{task_id}*.md"))
    return cards[0] if cards else None


def code_problem(root: Path, rel: str) -> str:
    if not is_git_repo(root):
        return "This folder is not a git repository. Run `git init` and commit the template first."
    branch = current_branch(root)
    match = BRANCH_RE.match(branch)
    if not match:
        return (f"Code changes need a task branch, but the current branch is '{branch}'. "
                "Start the task with /implement T-NN (or /bugfix), which creates "
                "task/T-NN-<name> or bugfix/B-NN-<name>.")
    kind, task_id = match.groups()
    if (kind == "task") != task_id.startswith("T-"):
        return f"Branch '{branch}' mixes up kinds: task/ uses T-NN, bugfix/ uses B-NN."
    card = card_for(root, task_id)
    if card is None:
        return f"No design card for {task_id} in docs/design-cards/. Plan it first."
    if doc_status(card) != "approved":
        return (f"The design card {card.name} is not approved. "
                "Get it reviewed and approved before writing code.")
    return ""


def main() -> int:
    event = read_event()
    root = project_dir()
    config = load_config(root)
    for raw in tool_paths(event):
        rel = rel_path(root, raw)
        if not rel:
            continue
        if rel.startswith("docs/design-cards/") and rel.endswith(".md"):
            problem = requirements_problem(root)
            if problem:
                block("Plan-first gate: " + problem)
            continue
        if matches_any(rel, config.get("ungated_paths") or []):
            continue
        problem = code_problem(root, rel)
        if problem:
            block(f"Plan-first gate blocked editing '{rel}': " + problem)
    return 0


if __name__ == "__main__":
    sys.exit(main())
