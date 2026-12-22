Status: draft

# Constitution: <project name>

The rules every requirement, design card and line of code in this project
follows. Changing a rule needs an ADR.

## Stack

| Part | Choice | Version |
|---|---|---|
| Language | | |
| Framework | | |
| Database | | |
| Frontend | | |
| Test tools | unit: / integration: / end-to-end: | |
| Lint rule set | | |

## Commands

Copied into `.sdlc/project.json`; the hooks, scripts and CI read them from there.

| Name | Command |
|---|---|
| setup (install dependencies) | |
| build | |
| test | |
| lint | |
| format (one file, `{file}`) | |
| run | |
| e2e | |
| migrate dry-run | |

## Principles

- SOLID, applied as the official language guide describes it.
- Simple over clever. Optimise only when a measured requirement needs it.
- Comments explain why, not what.
- No new dependency without an ADR.
- No length limits; cognitive complexity is watched as a signal of
  hard-to-follow code.

## Inclusion list (approved patterns and conventions)

| Area | Rule | Source |
|---|---|---|
| Layering | e.g. handler → service → repository; no layer skips | |
| Error handling | | |
| Naming | | |
| Data access | e.g. parameterised queries only | |
| Configuration | environment variables (Twelve-Factor) | |
| Testing | | |
| Authentication | never hand-rolled; framework identity or hosted provider | OWASP Authentication Cheat Sheet |

## Elimination list (banned)

| Banned | Why | Source |
|---|---|---|
| God class / god struct | | refactoring.guru: Large Class |
| Feature envy | | refactoring.guru: Feature Envy |
| Hidden global state | | |
| Swallowed errors | | |
| String-built SQL | | OWASP: SQL injection |

## Enforced by tools

| Rule | Tool | Where it runs |
|---|---|---|
| Layering rules | architecture tests (e.g. NetArchTest, go-arch-lint, import-linter), written in T-01 | test command, CI |
| Lint rule set incl. cognitive complexity | | lint command, CI |
| Formatting | | format hook |
