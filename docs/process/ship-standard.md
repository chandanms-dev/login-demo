# Ship standard

Code reaches `main` only through a PR that passes every automated check, and
the user merges it.

## Branches (trunk-based development)

- One short-lived branch per task, merged quickly:
  `task/T-NN-<name>`, `bugfix/B-NN-<name>`, `plan/<feature>` for planning PRs.
- The plan-first gate allows code edits only on `task/` and `bugfix/` branches
  with an approved card. Committing on `main` and pushing to `main` are blocked.

## Commits: Conventional Commits 1.0.0

`type(scope): summary`, summary at most 72 characters, imperative mood.
Types: feat, fix, docs, style, refactor, perf, test, build, ci, chore, revert.
Add `!` before the colon for a breaking change. Checked by
`.sdlc/scripts/check_commits.py` locally and in CI.

## Pull requests

- Two kinds: the **planning PR** (requirements, research, ADRs, design cards)
  merged before any code PR, then one **task PR** per task.
- The PR template links requirement IDs, the design card and ADRs.
- `/pr` asks before pushing, opens the PR and stops. The built-in `/ship`
  isn't used: it keeps pushing fixes by itself, which skips approval.

## Gates

- Branch protection on `main` (see `deploy-standard.md` section 2): PR
  required, all CI checks must pass, no direct or force pushes.
- CI (`.github/workflows/ci.yml`): secret scan, requirements check, commit
  check, lint, build, tests, end-to-end tests, security scan, dependency review.
- The user merges. Claude never merges (blocked by permissions and the
  protect hook).
