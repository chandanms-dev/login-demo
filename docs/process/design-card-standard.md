# Design card standard

A design card is the low-level design for one task. Implementation only
translates an approved card into code. All design thinking happens here.

## 1. Tasks are vertical slices

- Each task delivers behaviour the user can test (not "create all tables").
- Each task covers named requirement IDs.
- Each task fits in one session: roughly under 300 changed lines.
- Order tasks so each builds on merged ones.
- **T-01 is always the project skeleton:** folder layout, build, one passing
  test, and the architecture tests that enforce the constitution's layering.

## 2. What every card contains

Use `docs/templates/design-card.md`. Every section is filled; "none" is a valid
answer, an empty section isn't.

1. **Covers:** requirement IDs, ADRs used.
2. **Files:** every file created or changed. Implementation may not touch others.
3. **Interfaces:** signatures of public functions, endpoints (method, path,
   request, response, status codes), events.
4. **Design:** each part with its pattern and source (constitution rule, ADR,
   official guide or catalog).
5. **Smells avoided:** from the constitution's elimination list, which ones this
   design could slip into and how it avoids them.
6. **Data:** tables, columns, indexes, migrations (new migrations only).
7. **Errors:** every failure case and its handling; what the user sees.
8. **Security:** input validation, authorisation check, sensitive data.
9. **Test cases:** a table with ID, level (unit, integration, end-to-end),
   given, when, then, and the requirement it proves. Every acceptance line and
   edge case of the covered requirements appears.
10. **Out of scope:** what this task deliberately leaves for later.

## 3. Review and approval

1. The plan-reviewer agent checks the card against this standard and the
   constitution, and returns Must / Should / Nice findings with sources.
2. Must findings are fixed before the user sees the card.
3. The user writes a 1 to 2 line teach-back, then approves (`Status: approved`).

## 4. Deviation

If implementation finds the card can't work, the implementer stops with a
message starting `DEVIATION:`. The card is updated, re-reviewed and
re-approved before coding continues. A short retro line in the card's
`## Changes` section says what the plan missed, and the constitution or this
standard is updated if the gap could repeat.
