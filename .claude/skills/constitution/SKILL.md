---
name: constitution
description: Set up a project's constitution (stack, commands, allowed and banned patterns with sources). Run once at the start of a project, or to change a rule through an ADR.
argument-hint: "[stack, e.g. Go + Postgres + HTML]"
disable-model-invocation: true
---

# /constitution

Goal: an approved `docs/constitution.md` and filled-in commands in
`.sdlc/project.json`. This is project level: done once, changed only by ADR.

Stack given by the user (may be empty): $ARGUMENTS

## Steps

1. Read `docs/templates/constitution.md`, `AGENTS.md` and, if it exists,
   `docs/constitution.md`. If the constitution is already approved, say so and
   ask whether the user wants to change a rule; a change needs `/decide` and an
   ADR first.
2. If no stack was given, ask for it: language, framework, database, frontend.
   If the user isn't sure, offer to run `/decide` for the stack instead.
3. Use the **researcher** subagent to check, for this stack and its current
   versions: the official style guide, the standard test tools (unit,
   integration with Testcontainers, end-to-end with Playwright), the standard
   lint rule set with rule IDs (including cognitive complexity), the formatter,
   and the architecture-test tool (NetArchTest, go-arch-lint, import-linter or
   the stack's equivalent). Save its note in `docs/research/`.
4. Draft `docs/constitution.md` from `docs/templates/constitution.md`,
   `Status: draft`:
   - Stack with versions.
   - Commands: setup (install dependencies on a fresh checkout), build,
     test, lint, format for one file (`{file}`), run, e2e, migrate dry-run.
     Each must be a real command from official docs. Tests must run once and
     exit (no watch mode), because the Stop hook and CI wait for them.
   - Inclusion list and elimination list: every row has a source link
     (official language guide, lint rule ID, refactoring.guru, Fowler, OWASP).
   - Enforced by tools: which rule each tool enforces.
5. Show the rules to the user grouped as: stack, commands, layering, errors,
   data access, banned. Explain any rule they ask about in plain words.
6. On approval:
   - Set `Status: approved`.
   - Copy the commands into `.sdlc/project.json` (`commands.*`, `format_file`),
     and adjust `test_patterns`, `migrations_dir` and `dockerfiles` to the
     stack's layout. For a repo with several languages (e.g. a backend and a
     frontend), make `format_file` a list of `{"match": [...], "command": ...}`
     rules, one per language, `migrations_dir` and `dockerfiles` lists, and
     add each package's own test command to `test_commands` so the
     test-writer can run one package's tests.
   - Add the build, test and lint commands to `permissions.allow` in
     `.claude/settings.json` as `Bash(<command>*)` entries.
   - Fill the language setup step in `.github/workflows/ci.yml` (the block
     marked `LANGUAGE SETUP`) using the official setup action for each
     language in the stack, and add each package ecosystem to
     `.github/dependabot.yml` with its folder (e.g. `/backend`, `/frontend`).
   - Write 3 to 5 learning cards to `docs/learning/constitution.md` using
     `docs/templates/learning-cards.md` (e.g. one per banned smell).
7. The architecture tests are written later, in task T-01 (project skeleton),
   because code is only written from an approved design card.
8. Tell the user the next step: `/requirements <feature>`.

Never approve on the user's behalf. Never invent a command: if unsure, ask.
