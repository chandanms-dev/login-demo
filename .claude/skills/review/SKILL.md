---
name: review
description: Review the current task branch - automated checks first, then the code, security and database reviewers with cited checklist findings. Use after /implement, before /explain and /pr.
argument-hint: "[T-NN]"
disable-model-invocation: true
---

# /review

Task: $ARGUMENTS (default: the id in the current branch name)

## Pass 1: automated (deterministic)

Run, using `.sdlc/project.json`: build, lint, test (includes the architecture
tests). Then, if installed: `gitleaks git --staged` or `gitleaks dir .` for
secrets, and `semgrep scan --config p/default --error` for security. Record each
result. A failing check is fixed before pass 2.

## Pass 2: reviewers

1. Save the diff for the reviewers:
   `git diff <main>...HEAD > .sdlc/.state/review.diff` (main from
   `.sdlc/project.json`, usually `main`).
2. Use these subagents, each with the card's path and `.sdlc/.state/review.diff`:
   - **code-reviewer** (always)
   - **security-reviewer** (always)
   - **db-reviewer** (only when the diff touches queries, migrations or data
     access)
3. Merge their findings into `docs/reviews/<task-id>.md` from
   `docs/templates/review-report.md`. Each finding has a severity (Must,
   Should, Nice) and the checklist item it breaks.

## Act on findings

- **Must** = the code doesn't match the card or the constitution, or breaks a
  security rule. Treat it as a deviation: if the card was right, fix the code;
  if the card was wrong, stop with `DEVIATION:` and re-plan.
- **Should** and **Nice**: show them and ask the user which to fix.
- Show the user a short report: counts by severity, each Must and Should in
  one line with its rule. Offer `/explain` for anything unclear.
- Write learning cards for cited rules worth remembering to
  `docs/learning/<task-id>-review.md`.

Next step: `/explain`.
