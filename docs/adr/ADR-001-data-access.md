Status: approved

# ADR-001: Data access from the API to PostgreSQL

Format: MADR (Markdown Architectural Decision Records).
Supersedes: none

## Context and problem

The .NET 10 Minimal API needs a way to read and write PostgreSQL 18. It has to be decided before the constitution can set data access rules.

## Decision drivers

No requirements files exist yet. Targets given by the user: a learning project with a single user; login by username and password, plus logout.

## Weights

Set by the user before options were shown. 1 = minor, 5 = critical.

| Criterion | Weight |
|---|---|
| Security | 5 |
| Maintainability | 5 |
| Cost | 5 |
| Performance efficiency | 4 |
| Interaction capability | 3 |

## Considered options

### A: EF Core
- What it is: you write C# classes and queries; it produces the SQL and manages schema migrations. Like a translator between you and the database.
- Where it's used: the default storage for ASP.NET Core Identity.
- When to use / when not: "A framework that allows me to avoid 80% of that is worthwhile even if it is only 80%." Not needed when "you're only reading from the database." ([Fowler, ORM Hate](https://martinfowler.com/bliki/OrmHate.html), about ORMs in general)

### B: Dapper
- What it is: you write the SQL; it copies result rows into C# objects. Like writing the letter yourself while an assistant files the replies.
- Where it's used: "Dapper is in production use at Stack Overflow."
- When to use / when not: "many features that ORMs ship with are stripped out. It worries about the 95% scenario ... It doesn't attempt to solve every problem." ([README](https://github.com/DapperLib/Dapper))

### C: Plain Npgsql
- What it is: you write the SQL and also read each row by hand. Like a manual gearbox.
- Where it's used: the PostgreSQL driver layer under .NET data tools (not verified).
- When to use / when not: no-ORM approaches "work very well for applications where you're just pushing data to the screen and back"; "its flaw is that often you can't." ([Fowler](https://martinfowler.com/bliki/OrmHate.html); applying this to Npgsql is our reading) ([Npgsql usage](https://www.npgsql.org/doc/basic-usage.html))

## Scores

1 to 5 per criterion. Reasons below the table.

| Option | Security | Maintainability | Cost | Performance efficiency | Interaction capability |
|---|---|---|---|---|---|
| A: EF Core | 4 | 5 | 5 | 4 | 4 |
| B: Dapper | 3 | 3 | 3 | 5 | 3 |
| C: Plain Npgsql | 3 | 2 | 2 | 5 | 2 |

Reasons:
- A / Security: LINQ queries are parameterised; raw SQL APIs can still be misused.
- A / Maintainability: typed queries and built-in migrations.
- A / Cost: free, least code, Identity storage is ready.
- A / Performance efficiency: some overhead, irrelevant for one user.
- A / Interaction capability: quick to start; the generated SQL takes time to understand.
- B / Security: safe only if every hand-written query uses parameters.
- B / Maintainability: SQL strings, and migrations need a separate tool.
- B / Cost: free, but migrations and login storage are extra work.
- B / Performance efficiency: thin layer.
- B / Interaction capability: simple idea, more manual steps.
- C / Security: safe only if every hand-written query uses parameters.
- C / Maintainability: SQL plus hand-written row mapping.
- C / Cost: free, but the most code to write.
- C / Performance efficiency: no mapping layer.
- C / Interaction capability: repetitive.

Scores are judgement, not measurements.

<!-- score:start -->
Weighted totals (calculated by score_decision.py):

| Rank | Option | Weighted total | % of max |
|---|---|---|---|
| 1 | A: EF Core | 98 / 110 | 89% |
| 2 | B: Dapper | 74 / 110 | 67% |
| 3 | C: Plain Npgsql | 61 / 110 | 55% |

Top score: A: EF Core
<!-- score:end -->

## Decision

Chosen option: A (EF Core), the top score, because it is the simplest to develop and maintain for this project.

## What would change this decision

- The main goal becomes learning SQL: B.
- The work becomes mostly read-only or SQL-heavy: B.
- A measured query is too slow: first use raw SQL inside EF for that query.
- Login does not use Identity (ADR-002): the gap between A and B narrows.

## Teach-back (user's own words)

In the user's words: "ef core because it is the simplest to develop and maintain and i dont see any cases where this would fail".

Corrected and approved wording: EF Core, because it is the simplest to develop and maintain for this project. Complex cases can use raw SQL inside EF. EF Core can still go wrong (N+1 queries with lazy loading, inefficient generated SQL, some grouping that does not translate).

## Consequences

- Good: little code, built-in migrations, ready storage for Identity.
- Bad: generated SQL must be watched; raw SQL is needed for some queries.
