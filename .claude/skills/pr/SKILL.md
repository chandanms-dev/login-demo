---
name: pr
description: Push the current task or planning branch and open a pull request with the traceability template, after asking the user. Then stop - the user merges. Use instead of the built-in /ship.
argument-hint: "[T-NN]"
disable-model-invocation: true
---

# /pr

Follow `docs/process/ship-standard.md`.

1. Check the branch: `task/...`, `bugfix/...` or `plan/...`, never main.
2. Check it's ready: working tree clean; build, lint and tests pass; for a
   task, `docs/reviews/<id>.md` has no open Must finding and
   `docs/explanations/<id>.md` exists. If not, say what's missing and stop.
3. Check the commit messages: `python3 .sdlc/scripts/check_commits.py`.
   Fix any message the user agrees to reword (on this branch only, before
   pushing; never rewrite pushed history).
4. For a task branch, tick the task in `docs/tasks.md` and add the progress
   entry (format in `.claude/skills/handoff/SKILL.md`), and commit that as `docs(<id>): mark done`.
5. Draft the PR from `.github/pull_request_template.md`: summary, requirement
   IDs, design card, ADRs, test results, review summary, explanation link.
   Show it to the user.
6. **Ask: "Push `<branch>` and open this PR?"** Only on a yes:
   `git push -u origin <branch>`, then
   `gh pr create --base main --title "<title>" --body-file .sdlc/.state/pr-body.md`
   with the drafted body saved to that file first.
7. Give the PR link. Tell the user: wait for CI to go green, then merge on
   GitHub. Then stop. Don't watch CI or push fixes by yourself; if CI fails,
   the user tells you and you explain the log and propose a fix.
