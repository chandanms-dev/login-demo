---
name: implement
description: Build one task from its approved design card - failing tests first (test-writer), then code that follows the card only, with tests run by the Stop hook. Use once per task, one task per session.
argument-hint: "T-NN"
disable-model-invocation: true
---

# /implement

Task: $ARGUMENTS

Implementation only translates the approved card into code. All design
happened in planning.

## Steps

1. Find `docs/design-cards/$0-*.md`. If it's missing or not
   `Status: approved`, stop and say which planning step is missing.
   Check `docs/tasks.md` for tasks it depends on: they must be ticked.
2. Make sure the working tree is clean and you're up to date with main, then
   create the branch `task/$0-<slug>` from main. Ask before pulling if there
   are local changes.
3. Read the card, the constitution and the ADRs it names. Summarise the plan
   to the user in 3 to 5 lines: files, interfaces, number of test cases.
4. **Tests first.** Use the **test-writer** subagent with the card's path. It
   writes every test case in the card's table, in the files the card lists,
   and runs the test command to confirm they fail for the right reason. It can
   edit test files only.
5. **Code.** Write the code the card describes, only in the files it lists,
   using the interfaces exactly as written. Follow the constitution and cite
   the source for any non-obvious line in a short comment.
6. Run the build, lint and test commands from `.sdlc/project.json`. When you
   finish, the Stop hook runs the tests again; it won't let you stop while
   they fail.
7. **Deviation.** If the card can't work as written (missing case, wrong
   interface, a needed file not listed), stop. Write a message starting
   `DEVIATION:` with what's wrong and a proposed card change. Don't improvise.
   The card goes back through plan-reviewer and the user's approval.
8. Commit with Conventional Commits, e.g. `feat(auth): add login endpoint (T-02)`.
   Local commits need no approval; pushing does.
9. Tell the user the next step: `/review`.
