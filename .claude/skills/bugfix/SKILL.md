---
name: bugfix
description: The short path for a bug - reproduce it, find the cause, a small bugfix card the user approves, a failing test, the fix, then the normal review and PR. Use for defects, not new features.
argument-hint: "<what is wrong>"
disable-model-invocation: true
---

# /bugfix

Bug: $ARGUMENTS

A bug is behaviour that breaks an approved requirement. New behaviour is a
feature: use `/requirements` instead, and say so.

1. Find the requirement the bug breaks. If none fits, ask whether the
   requirement is missing (then it's a feature).
2. Reproduce it: exact steps, expected versus actual. Read code and logs to
   find the cause. Don't change code yet.
3. Add `- [ ] B-NN <title> (REQ-..)` to `docs/tasks.md` (next free B number)
   and write `docs/design-cards/B-NN-<slug>.md` from
   `docs/templates/bugfix-card.md`: bug, cause, the smallest fix, files, and
   test cases whose first case reproduces the bug.
4. Use the **plan-reviewer** subagent on it; fix Must findings. Show the user
   the cause and fix in 3 lines, take a one-line teach-back, and on approval
   set `Status: approved`.
5. Create `bugfix/B-NN-<slug>` from main. The **test-writer** writes the
   failing test that reproduces the bug. Then fix only what the card says.
   The Stop hook runs the tests. If the fix needs more than the card says,
   stop with `DEVIATION:`.
6. Commit `fix(<scope>): <summary> (B-NN)`, then continue with `/review`,
   `/explain` (short) and `/pr`, like any task.
