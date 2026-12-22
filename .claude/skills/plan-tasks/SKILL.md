---
name: plan-tasks
description: Split approved requirements into vertical-slice tasks and write a reviewed design card for each, then open the planning PR. Use after requirements (and any decisions) are approved.
argument-hint: "[feature]"
disable-model-invocation: true
---

# /plan-tasks

Feature (optional): $ARGUMENTS

Follow `docs/process/design-card-standard.md` and
`docs/process/testing-standard.md`.

## Steps

1. Check the order: the constitution and the feature's requirements must be
   approved and pass `python3 .sdlc/scripts/check_requirements.py`. If not,
   say which step is missing and stop. (The plan-first gate also blocks card
   files until this passes.)
2. Create the planning branch if you're on main: `git switch -c plan/<feature>`.
3. Split the work into vertical slices that each fit one session (under about
   300 changed lines), in build order. On a new project, T-01 is the project
   skeleton with the architecture tests. Add them to `docs/tasks.md` (create it from
   `docs/templates/tasks.md` if missing) as
   `- [ ] T-NN <title> (REQ-..)`, continuing existing numbers.
4. For each task write `docs/design-cards/T-NN-<slug>.md` from
   `docs/templates/design-card.md`, `Status: draft`. Every section filled.
   The test-case table covers every acceptance line and edge case of the
   covered requirements, with a level (unit, integration, end-to-end).
   If a real design choice comes up, stop and ask the user to run
   `/decide <question>` first.
5. Use the **plan-reviewer** subagent on each card. Fix every Must finding
   before showing the card. Record the findings in the card's `## Review`.
6. Show each card to the user briefly: what gets built, how, which tests.
   Ask for a 1 to 2 line teach-back per card, correct misunderstandings, and
   on approval set `Status: approved`.
7. Write 2 to 3 learning cards per design card to `docs/learning/T-NN.md`
   (the patterns and smells it relies on).
8. Commit (`docs(plan): <feature> requirements, ADRs and design cards`), then
   ask whether to push and open the planning PR. Only on a yes, follow
   `.claude/skills/pr/SKILL.md`.
   The user merges it on GitHub; that locks the plan.
