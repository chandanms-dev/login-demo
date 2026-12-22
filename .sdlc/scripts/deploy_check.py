#!/usr/bin/env python3
"""Deploy checklist (docs/process/deploy-standard.md section 3).

Usage: python3 .sdlc/scripts/deploy_check.py [--skip-env] [--skip-build]

Checks, in order:
  1. env vars:   every name in .env.example is set in the environment
                 (values are never printed)
  2. Dockerfile: each file in `dockerfiles` (default: Dockerfile) exists;
                 every FROM pins a version tag or digest, not latest;
                 the last USER is not root
  3. build:      commands.build succeeds
  4. migrations: commands.migrate_dry_run succeeds when a migrations folder
                 (`migrations_dir`, one folder or a list) has files
Prints a ✓/✗ line per check. Exit 1 if any check fails.
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ENV_NAME_RE = re.compile(r"^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=")


def env_names(path: Path) -> list:
    if not path.exists():
        return []
    names = []
    for line in path.read_text(encoding="utf-8").splitlines():
        match = ENV_NAME_RE.match(line)
        if match and not line.lstrip().startswith("#"):
            names.append(match.group(1))
    return names


def check_env(root: Path):
    example = root / ".env.example"
    if not example.exists():
        return False, ".env.example is missing; list every variable the app needs"
    names = env_names(example)
    missing = [n for n in names if not os.environ.get(n)]
    if missing:
        return False, "not set: " + ", ".join(missing) + " (set them in GitHub Secrets or the host)"
    return True, f"{len(names)} variable(s) set"


def resolve_args(text: str, args: dict) -> str:
    return re.sub(r"\$\{?([A-Za-z_][A-Za-z0-9_]*)\}?",
                  lambda m: args.get(m.group(1), m.group(0)), text)


def as_list(value) -> list:
    if isinstance(value, str):
        return [value] if value.strip() else []
    return [v for v in (value or []) if isinstance(v, str) and v.strip()]


def check_dockerfile(root: Path, rel: str = "Dockerfile"):
    path = root / rel
    if not path.exists():
        return False, f"{rel} is missing"
    problems, stages, user = [], set(), None
    args = {}
    logical, buffer = [], ""
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.endswith("\\"):
            buffer += line[:-1] + " "
            continue
        logical.append(buffer + line)
        buffer = ""
    for line in logical:
        words = line.split()
        keyword = words[0].upper()
        if keyword == "ARG" and len(words) > 1 and "=" in words[1]:
            name, value = words[1].split("=", 1)
            args.setdefault(name, value)
        elif keyword == "FROM":
            rest = [w for w in words[1:] if not w.startswith("--")]
            if not rest:
                problems.append("FROM without an image")
                continue
            image = resolve_args(rest[0], args)
            if len(rest) >= 3 and rest[1].upper() == "AS":
                stages.add(rest[2].lower())
            if image.lower() in stages or image == "scratch":
                continue
            if "@sha256:" in image:
                continue
            name_part = image.rsplit("/", 1)[-1]
            if ":" not in name_part:
                problems.append(f"FROM {image} has no version tag (pin a version or digest)")
            elif name_part.split(":", 1)[1] == "latest":
                problems.append(f"FROM {image} uses 'latest' (pin a version or digest)")
            user = None  # each stage starts as root
        elif keyword == "USER" and len(words) > 1:
            user = words[1].split(":")[0]
    if user is None:
        problems.append("the final stage has no USER (it runs as root)")
    elif user in ("root", "0"):
        problems.append(f"the final stage runs as USER {user}")
    if problems:
        return False, "; ".join(problems)
    return True, "base images pinned, runs as non-root"


def run(cmd: str, root: Path, timeout: int):
    try:
        result = subprocess.run(cmd, shell=True, cwd=root, capture_output=True,
                                text=True, timeout=timeout, check=False)
    except subprocess.TimeoutExpired:
        return False, f"`{cmd}` timed out after {timeout} s"
    if result.returncode != 0:
        tail = (result.stderr or result.stdout).strip().splitlines()[-5:]
        return False, f"`{cmd}` failed: " + " | ".join(tail)
    return True, f"`{cmd}` passed"


def main(argv) -> int:
    root = Path.cwd()
    try:
        config = json.loads((root / ".sdlc" / "project.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        config = {}
    commands = config.get("commands") or {}
    timeout = int(config.get("test_timeout_seconds") or 600)
    results = []

    if "--skip-env" in argv:
        ok = (root / ".env.example").exists()
        results.append(("env vars", ok, "names listed in .env.example (values checked at deploy)"
                        if ok else ".env.example is missing"))
    else:
        results.append(("env vars", *check_env(root)))
    for rel in as_list(config.get("dockerfiles")) or ["Dockerfile"]:
        results.append((rel, *check_dockerfile(root, rel)))
    if "--skip-build" in argv:
        results.append(("build", True, "skipped"))
    elif commands.get("build"):
        results.append(("build", *run(commands["build"], root, timeout)))
    else:
        results.append(("build", False, "commands.build is empty in .sdlc/project.json"))

    folders = [root / d for d in as_list(config.get("migrations_dir")) or ["migrations"]]
    has_migrations = any(d.is_dir() and any(p.is_file() and p.name != ".gitkeep"
                                            for p in d.rglob("*")) for d in folders)
    if not has_migrations:
        results.append(("migrations", True, "no migrations"))
    elif commands.get("migrate_dry_run"):
        results.append(("migrations", *run(commands["migrate_dry_run"], root, timeout)))
    else:
        results.append(("migrations", False,
                        "migrations exist but commands.migrate_dry_run is empty"))

    for name, ok, detail in results:
        print(f"{'✓' if ok else '✗'} {name}: {detail}")
    failed = [r for r in results if not r[1]]
    print(f"\n{'✗ ' + str(len(failed)) + ' check(s) failed.' if failed else '✓ Ready to deploy.'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
