#!/usr/bin/env python3
"""PreToolUse hook: block access to secrets and dangerous actions.

Runs before Read, Grep, Glob, Edit, Write, MultiEdit, NotebookEdit and Bash.
Permission deny rules are the first net; this hook is the second, and it also
inspects shell commands, because `cat .env` dodges a Read deny rule.
Exit 2 blocks the call and shows the reason to Claude.
"""
import re
import shlex
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import (  # noqa: E402
    as_list, block, current_branch, git, is_git_repo, load_config, main_branch,
    matches_any, project_dir, read_event, rel_path, tool_paths,
)

SECRET_PATTERNS = [".env", ".env.*", "**/.env", "**/.env.*", "secrets/**",
                   "**/secrets/**", "*.pem", "*.key", "**/*.pem", "**/*.key",
                   # certificates and key stores
                   "**/*.p12", "**/*.pfx", "**/*.jks", "**/*.keystore",
                   # SSH private keys
                   "**/id_rsa", "**/id_dsa", "**/id_ecdsa", "**/id_ed25519",
                   # credential files
                   "**/credentials", "**/credentials.json", "**/credentials.yml",
                   "**/credentials.yaml", "**/.credentials", "**/.npmrc", "**/.pypirc",
                   "**/.netrc", "**/.git-credentials"]
SECRET_ALLOWED = [".env.example", "**/.env.example"]
EDIT_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}

# Shell patterns: (regex, reason). Matched case-insensitively against the command.
BASH_RULES = [
    (r"\brm\s+(-[a-z]*r[a-z]*f|-[a-z]*f[a-z]*r)\b|\brm\s+-r\s+-f\b|\brm\s+-f\s+-r\b|\brm\s+--recursive\b",
     "Bulk delete (rm -rf) is blocked. Delete specific files, and ask the user first."),
    (r"\bgit\s+push\b[^;&|]*(\s--force\b|\s--force-with-lease\b|\s-f\b|\s\+\S)",
     "Force push is blocked."),
    (r"\bgit\s+reset\s+[^;&|]*--hard\b", "git reset --hard is blocked: it destroys work."),
    (r"\bgit\s+clean\s+[^;&|]*-[a-z]*f", "git clean -f is blocked: it deletes untracked files."),
    (r"\bgh\s+pr\s+merge\b", "Merging PRs is the user's job. Ask them to merge on GitHub."),
    (r"\bgh\s+api\b[^;&|]*/merge\b", "Merging PRs is the user's job. Ask them to merge on GitHub."),
    (r"\bdrop\s+(table|database|schema|index|view)\b",
     "DROP is blocked. Write a reviewed migration instead."),
    (r"\btruncate\s+(table\s+)?\w", "TRUNCATE is blocked. Write a reviewed migration instead."),
    (r"\bgit\s+commit\b[^;&|]*--no-verify\b", "Skipping git hooks (--no-verify) is blocked."),
    (r"\bgit\s+push\b[^;&|]*--no-verify\b", "Skipping git hooks (--no-verify) is blocked."),
    (r"(^|[\s'\"=/])\.git/", "Touching .git/ directly is blocked. Use git commands."),
]
SECRET_IN_COMMAND = re.compile(
    r"(^|[\s'\"=/<>|;&(])\.env(\.(?!example\b)[\w.-]+)?(?=$|[\s'\"|;&)<>])"
    r"|(^|[\s'\"=/<>|;&(])secrets/"
    r"|\S+\.(pem|key|p12|pfx|jks|keystore)(?=$|[\s'\"|;&)<>])"
    r"|(^|[\s'\"=/<>|;&(])(id_rsa|id_dsa|id_ecdsa|id_ed25519)(?=$|[\s'\"|;&)<>])"
    r"|(^|[\s'\"=/<>|;&(])\.?(credentials(\.(json|ya?ml))?|npmrc|pypirc|netrc|git-credentials)(?=$|[\s'\"|;&)<>])",
    re.IGNORECASE,
)


def is_secret(rel: str) -> bool:
    if not rel:
        return False
    rel = rel.replace("\\", "/")  # Windows separators count the same
    if matches_any(rel, SECRET_ALLOWED, ignore_case=True):
        return False
    return matches_any(rel, SECRET_PATTERNS, ignore_case=True)


def is_committed_migration(root: Path, rel: str, config: dict) -> bool:
    # migrations_dir may be one folder or a list (a monorepo, or one per DbContext).
    folders = [d.strip("/") for d in as_list(config.get("migrations_dir"))]
    if not any(rel == d or rel.startswith(d + "/") for d in folders if d):
        return False
    if not is_git_repo(root):
        return False
    return git(root, "ls-files", "--error-unmatch", rel).returncode == 0


def check_file_tool(root: Path, event: dict, config: dict) -> None:
    tool = event.get("tool_name", "")
    for raw in tool_paths(event):
        rel = rel_path(root, raw)
        if not rel:
            # Outside the project (e.g. ~/.ssh/id_rsa), or a path the project root
            # can't be matched against (Git Bash /e/... vs Windows E:\...). Secret
            # rules still apply, judged on the path as given.
            outside = raw.replace("\\", "/").lstrip("/")
            if is_secret(outside):
                block(f"Access to secret file '{raw}' is blocked. Secrets are never "
                      "read, printed or edited, inside or outside the project.")
            if tool in EDIT_TOOLS:
                block(f"Editing outside the project is blocked: {raw}")
            continue
        if is_secret(rel):
            block(f"Access to secret file '{rel}' is blocked. Secrets live in .env and "
                  "are never read, printed or edited. Use .env.example for variable names.")
        if tool in EDIT_TOOLS:
            if rel == ".git" or rel.startswith(".git/"):
                block("Editing .git/ is blocked. Use git commands.")
            # Case-insensitive, so appsettings.Production.json matches *production*.
            if matches_any(rel, config.get("protected_paths") or [], ignore_case=True):
                block(f"'{rel}' is production configuration and is protected. "
                      "Ask the user to change it themselves.")
            if is_committed_migration(root, rel, config):
                block(f"'{rel}' is a committed migration and must not change. "
                      "Write a new migration instead.")


def pushes_to_main(cmd: str, branch: str, main: str) -> bool:
    for segment in re.split(r"&&|\|\||;|\|", cmd):
        try:
            words = shlex.split(segment)
        except ValueError:
            words = segment.split()
        if len(words) < 2 or words[0] != "git" or "push" not in words:
            continue
        args = [w for w in words[words.index("push") + 1:] if not w.startswith("-")]
        refs = args[1:]  # args[0] is the remote
        if not refs:
            if branch in (main, "master"):
                return True
            continue
        for ref in refs:
            target = ref.split(":")[-1].replace("refs/heads/", "")
            if target in (main, "master") or (target == "HEAD" and branch in (main, "master")):
                return True
    return False


def commits_on_main(cmd: str, branch: str, main: str) -> bool:
    return bool(re.search(r"\bgit\s+commit\b", cmd)) and branch in (main, "master")


def check_bash(root: Path, event: dict, config: dict) -> None:
    cmd = (event.get("tool_input") or {}).get("command") or ""
    if not cmd.strip():
        return
    for pattern, reason in BASH_RULES:
        if re.search(pattern, cmd, re.IGNORECASE):
            block(reason)
    if SECRET_IN_COMMAND.search(cmd):
        block("This command touches a secret file (.env, secrets/, keys, certificates, "
              "credential files). "
              "Secrets are never read or printed. Use .env.example for variable names.")
    main = main_branch(config)
    branch = current_branch(root) if is_git_repo(root) else ""
    if pushes_to_main(cmd, branch, main):
        block(f"Pushing to {main} is blocked. Push the task branch and open a PR with /pr.")
    if commits_on_main(cmd, branch, main):
        block(f"Committing on {main} is blocked. Create a branch first: "
              "task/<id>-<name>, bugfix/<id>-<name> or plan/<feature>.")


def main() -> int:
    event = read_event()
    root = project_dir()
    config = load_config(root)
    if event.get("tool_name") == "Bash":
        check_bash(root, event, config)
    else:
        check_file_tool(root, event, config)
    return 0


if __name__ == "__main__":
    sys.exit(main())