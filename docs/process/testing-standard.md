# Testing standard

Tests follow the test pyramid, are decided in planning (the design card's
test-case table), and run against real dependencies without manual setup.

| Level | Checks | Tooling | How many |
|---|---|---|---|
| Unit | One function on its own, no network or database | The language's standard test framework | Many |
| Integration | Code plus a real database or API | Testcontainers: a throwaway real database with data created by the test | Some |
| End-to-end | The whole app, as a user | Playwright driving a real browser | Few |

## Rules

1. Test cases come from the requirements' acceptance lines and edge cases,
   through the design card. Every row in the card's table becomes one test.
2. The **test-writer** writes them first, and they must fail for the right
   reason before any code is written. It can't edit source code, so tests
   can't be bent to fit the code.
3. Each test names its case ID, e.g. `TC03_rejects_wrong_password`.
4. Tests are independent and repeatable: no order dependence, no shared
   state, no real clock or network in unit tests.
5. Architecture tests (written in T-01) enforce the constitution's layering
   and run with the normal test command.
6. The end-to-end command (`commands.e2e`) reads the target URL from
   `BASE_URL`, so the same test is the smoke test after deployment. When
   `BASE_URL` is unset (locally and in CI) it starts the app itself, e.g.
   with Playwright's `webServer` setting.
7. Coverage is reported, not targeted. Mutation testing is left out for now.
8. Security-critical code has negative tests (wrong password, missing token,
   someone else's resource).
