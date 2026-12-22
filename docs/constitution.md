Status: approved

# Constitution: login-demo

The rules every requirement, design card and line of code in this project
follows. Changing a rule needs an ADR.

## Stack

| Part | Choice | Version |
|---|---|---|
| Language | C# (backend), TypeScript (frontend) | C# 14, TypeScript 6.0 |
| Framework | ASP.NET Core Minimal API on .NET | 10 (LTS) |
| Database | PostgreSQL, accessed with EF Core ([ADR-001](adr/ADR-001-data-access.md)) | 18; EF Core 10 |
| Login | ASP.NET Core Identity with a cookie ([ADR-002](adr/ADR-002-login-method.md)) | .NET 10 |
| Frontend | Next.js on Node | Next.js 16, Node 24 |
| Test tools | unit: xUnit v3, Vitest / integration: WebApplicationFactory, Testcontainers / end-to-end: Playwright | see [research note](research/2026-12-22-stack.md) |
| Lint rule set | .NET analyzers `latest-Recommended`, SonarAnalyzer.CSharp; ESLint with `eslint-config-next`, eslint-plugin-sonarjs | |
| Architecture tests | ArchUnitNET | |

Each third-party package needs an ADR before it is installed (`AGENTS.md` section 5).

## Repository layout

| Folder | Contents |
|---|---|
| `backend/LoginDemo.slnx` | .NET solution |
| `backend/src/Api` | Minimal API |
| `backend/tests/` | .NET tests |
| `frontend/` | Next.js app, its unit and end-to-end tests |

## Commands

Copied into `.sdlc/project.json`; the hooks, scripts and CI read them from there.
The paths follow the layout above. They have **not been run yet**: the code does not exist until T-01, which must confirm each one.

| Name | Command |
|---|---|
| setup (install dependencies) | `dotnet tool restore && dotnet restore backend/LoginDemo.slnx --locked-mode && npm --prefix frontend ci` |
| build | `dotnet build backend/LoginDemo.slnx && npm --prefix frontend run build` |
| test | `dotnet test backend/LoginDemo.slnx && npm --prefix frontend test` (the `test` script is `vitest run`, so it runs once) |
| lint | `dotnet build backend/LoginDemo.slnx -warnaserror && npm --prefix frontend run lint` |
| format (one file, `{file}`) | `*.cs`: `dotnet format backend/LoginDemo.slnx --include {file}`; `frontend/**`: `npm --prefix frontend exec -- prettier --write {file}` |
| run | `dotnet run --project backend/src/Api` (frontend, in a second terminal: `npm --prefix frontend run dev`) |
| e2e | `npm --prefix frontend run e2e` |
| migrate dry-run | `dotnet tool restore && dotnet ef migrations script --idempotent --project backend/src/Api` |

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
| Layering | endpoint → service → EF Core `DbContext`. Endpoints handle HTTP only; business logic lives in services; no separate repository layer | [Fowler: Service Layer](https://martinfowler.com/eaaCatalog/serviceLayer.html) |
| API structure | endpoints grouped with route groups, in separate files per feature | [Minimal API route handlers](https://learn.microsoft.com/en-us/aspnet/core/fundamentals/minimal-apis/route-handlers) |
| Error handling | one central exception handler returning Problem Details; no internal details to users | [Handle errors in Minimal APIs](https://learn.microsoft.com/en-us/aspnet/core/fundamentals/minimal-apis/handle-errors?view=aspnetcore-10.0), [OWASP Error Handling](https://cheatsheetseries.owasp.org/cheatsheets/Error_Handling_Cheat_Sheet.html) |
| Exceptions | catch only what the code can recover from | [.NET exception best practices](https://learn.microsoft.com/en-us/dotnet/standard/exceptions/best-practices-for-exceptions) |
| Naming (C#) | Microsoft C# coding conventions | [C# conventions](https://learn.microsoft.com/en-us/dotnet/csharp/fundamentals/coding-style/coding-conventions) |
| Naming (TypeScript) | Google TypeScript style guide; Next.js file conventions | [TS guide](https://google.github.io/styleguide/tsguide.html), [Next.js structure](https://nextjs.org/docs/app/getting-started/project-structure) |
| Data access | EF Core with LINQ; raw SQL only through parameterising APIs such as `FromSql` | [EF Core SQL queries](https://learn.microsoft.com/en-us/ef/core/querying/sql-queries), [OWASP SQL Injection Prevention](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html) |
| Query efficiency | select only the columns needed; no lazy loading | [EF Core efficient querying](https://learn.microsoft.com/en-us/ef/core/performance/efficient-querying) |
| Configuration | environment variables; no secrets in source or config files | [Twelve-Factor](https://12factor.net/config), [App secrets](https://learn.microsoft.com/en-us/aspnet/core/security/app-secrets?view=aspnetcore-10.0) |
| Testing | unit tests for logic; API integration tests against real PostgreSQL; negative tests for login | [Test Minimal APIs](https://learn.microsoft.com/en-us/aspnet/core/fundamentals/minimal-apis/test-min-api), `AGENTS.md` section 4 |
| Authentication | ASP.NET Core Identity with a cookie (`HttpOnly`, `Secure`, `SameSite`); state-changing requests protected against CSRF | [ADR-002](adr/ADR-002-login-method.md), [OWASP CSRF](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html) |

## Elimination list (banned)

| Banned | Why | Source |
|---|---|---|
| God class | does too many jobs, hard to change | [refactoring.guru: Large Class](https://refactoring.guru/smells/large-class) |
| Feature envy | logic sits far from the data it uses | [refactoring.guru: Feature Envy](https://refactoring.guru/smells/feature-envy) |
| Hidden global state (stateful static classes) | hard to test, surprising behaviour | [.NET dependency injection guidelines](https://learn.microsoft.com/en-us/dotnet/core/extensions/dependency-injection/guidelines) |
| Swallowed errors (empty `catch`) | failures become invisible | [.NET exception best practices](https://learn.microsoft.com/en-us/dotnet/standard/exceptions/best-practices-for-exceptions), `AGENTS.md` section 4 |
| String-built SQL | SQL injection | [OWASP SQL Injection Prevention](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html) |
| Hand-rolled password hashing or crypto | easy to get wrong | `AGENTS.md` section 4, [ADR-002](adr/ADR-002-login-method.md) |
| Passwords, cookies, tokens or personal data in logs | leaks through log files | [OWASP Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) |

## Enforced by tools

| Rule | Tool | Where it runs |
|---|---|---|
| Layering rules | ArchUnitNET architecture tests, written in T-01 | test command, CI |
| Cognitive complexity | SonarAnalyzer S3776; `sonarjs/cognitive-complexity` | lint command, CI |
| Empty catch blocks | SonarAnalyzer S108, S2486; `sonarjs/no-ignored-exceptions` | lint command, CI |
| String-built SQL | EF Core analyzer warnings, CA2100 switched on (coverage for PostgreSQL not verified) | lint command, CI |
| Formatting | `dotnet format`, Prettier | format hook |

The other rules are checked in review.
