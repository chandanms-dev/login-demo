# Review checklists

Each reviewer works through its list in order and cites the item a finding
breaks. Severity: **Must** (breaks the card, the constitution, a requirement
or a security rule), **Should** (clear improvement with a cited rule),
**Nice** (optional). A Must finding is a deviation: the code goes back to the
card, or the card goes back to planning.

## Pass 1: automated (runs first, in /review and in CI)

| Check | Tool |
|---|---|
| Build | `commands.build` |
| Lint, incl. cognitive complexity | `commands.lint` (rule set from the constitution) |
| Tests, incl. architecture tests | `commands.test` |
| Secret scan | gitleaks |
| Security scan | Semgrep (CodeQL is an alternative on GitHub) |
| Dependency vulnerabilities | GitHub dependency review, Dependabot |

## Code

Source: Google Engineering Practices, "What to look for in a code review"
(https://google.github.io/eng-practices/review/reviewer/looking-for.html),
plus the project constitution.

1. **Design:** matches the approved card; parts sit in the right layer.
2. **Functionality:** does what the requirements say, including edge cases.
3. **Complexity:** no part is harder to follow than it needs to be; no
   speculative generality.
4. **Tests:** every card test case exists, tests would fail if the code broke.
5. **Naming:** clear, follows the language's conventions.
6. **Comments:** explain why, not what; sources cited for non-obvious lines.
7. **Style:** the formatter and lint rule set pass.
8. **Documentation:** README or docs updated where behaviour changed.
9. **Constitution:** inclusion list followed, nothing from the elimination list.

## Security

Sources: OWASP Top 10 (https://owasp.org/Top10/), OWASP ASVS
(https://owasp.org/www-project-application-security-verification-standard/),
OWASP Cheat Sheet Series, AGENTS.md section 4.

1. Input validated for type, format and length (ASVS V5 / validation).
2. No injection: parameterised queries, no shell or template built from input.
3. Output encoded for its context.
4. Authentication uses the framework or a hosted provider (Authentication
   Cheat Sheet); passwords hashed with a vetted algorithm.
5. Authorisation checked on every protected action and object (Broken Access
   Control).
6. Sessions and tokens: secure cookie flags, expiry, rotation.
7. No secrets in code, logs, config or commits.
8. Errors show a safe message; details go to logs without personal data.
9. Crypto only from vetted libraries; constant-time secret comparison.
10. No new dependency without an ADR; versions pinned.
11. Security headers set; HTTPS assumed.
12. Negative tests exist for security-critical paths.

## Database

Source: the official docs of the project's database (e.g.
https://www.postgresql.org/docs/current/ or SQL Server docs).

1. Parameterised queries only.
2. Only needed columns selected.
3. Indexes support the filters, joins and sort orders used.
4. No N+1 queries (a query inside a loop over results).
5. Multi-step writes in one transaction with the right isolation level.
6. Migrations: new files only, reversible, safe on tables with data. For
   ORM-generated migrations, read the generated SQL, not only the code.
7. Constraints match the requirements (NOT NULL, unique, foreign keys).
8. Lists are paginated.
9. Slow or new queries checked with EXPLAIN on the development database.
