Status: approved

# ADR-002: Login method

Format: MADR (Markdown Architectural Decision Records).
Supersedes: none

## Context and problem

The demo needs login and logout between a Next.js frontend and a .NET 10 Minimal API. It has to be decided before the constitution can set authentication rules.

## Decision drivers

No requirements files exist yet. Targets given by the user: a learning project with a single user; username (not email) and password, plus logout. No social login, password reset or second factor.

`MapIdentityApi` as shipped expects an email address and maps no logout ([.NET 10 source](https://github.com/dotnet/aspnetcore/blob/release/10.0/src/Identity/Core/src/IdentityApiEndpointRouteBuilderExtensions.cs)), so options A and B use our own endpoints.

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

### A: ASP.NET Core Identity with a cookie
- What it is: Microsoft's user system keeps users in our database; the browser holds a login cookie. Like a club with its own member list that hands you a wristband.
- Where it's used: the built-in user system of ASP.NET Core.
- When to use / when not: "For apps that don't share logins with other apps, the simplest way to quickly secure an app is to use the built-in ASP.NET Core Identity provider." "Otherwise, an OIDC server provided by a third-party identity management solution is needed." ([Choose an identity solution](https://learn.microsoft.com/en-us/aspnet/core/security/how-to-choose-identity-solution))

### B: Cookie authentication without Identity
- What it is: our own users table, the built-in password hasher and cookie sign-in. Like keeping the member list in your own notebook with a bought lock.
- Where it's used: small apps with their own user table (not sourced).
- When to use / when not: "Once a cookie is created, the cookie is the single source of identity", so disabling a user needs an extra check ([Cookie authentication without Identity](https://learn.microsoft.com/en-us/aspnet/core/security/authentication/cookie?view=aspnetcore-10.0)). No explicit "use this when" statement was found.

### C: Hosted identity provider (Auth0 as the example)
- What it is: an outside company shows the login page and stores the passwords. Like hiring a security firm to check IDs.
- Where it's used: apps that share one login across several apps.
- When to use / when not: a third-party server is needed when logins are shared ([Choose an identity solution](https://learn.microsoft.com/en-us/aspnet/core/security/how-to-choose-identity-solution)). Username sign-in is supported through [Flexible Identifiers](https://auth0.com/docs/authenticate/database-connections/flexible-identifiers-and-attributes), with limitations. Free up to 25,000 monthly users ([pricing](https://auth0.com/pricing)). Logout with this setup is not verified.

### D: Tokens (bearer or JWT)
- What it is: the client keeps a signed pass and sends it with each request. Like a day ticket that still works after you say you are leaving.
- Where it's used: non-browser clients and APIs called by other apps.
- When to use / when not: "an alternative to the cookie option for clients that can't use cookies"; it "isn't intended to be a full-featured identity service provider or token server" ([Identity API](https://learn.microsoft.com/en-us/aspnet/core/security/authentication/identity-api-authorization?view=aspnetcore-10.0)). "if you use JWTs for user sessions, you will need a solution for managing session invalidation." ([OWASP JWT](https://cheatsheetseries.owasp.org/cheatsheets/JSON_Web_Token_Cheat_Sheet.html))

## Scores

1 to 5 per criterion. Reasons below the table.

| Option | Security | Maintainability | Cost | Performance efficiency | Interaction capability |
|---|---|---|---|---|---|
| A: Identity with cookie | 4 | 4 | 5 | 4 | 4 |
| B: Cookie without Identity | 3 | 3 | 4 | 5 | 4 |
| C: Hosted provider | 4 | 3 | 3 | 3 | 2 |
| D: Tokens | 2 | 2 | 3 | 4 | 2 |

Reasons:
- A / Security: hashing and lockout built in; a copied cookie needs extra handling.
- A / Maintainability: standard parts, some framework weight.
- A / Cost: free and mostly built in.
- A / Performance efficiency: local database lookups.
- A / Interaction capability: one app and database, many Identity concepts.
- B / Security: lockout and revocation are built by us.
- B / Maintainability: little code, but the security rules are ours to maintain.
- B / Cost: free, more to write and test.
- B / Performance efficiency: lightest.
- B / Interaction capability: few concepts, more hand work.
- C / Security: the vendor handles passwords, but there are more parts to configure.
- C / Maintainability: less password code, plus vendor configuration.
- C / Cost: free tier, but setup effort and vendor dependency.
- C / Performance efficiency: redirects to an outside service.
- C / Interaction capability: external setup and redirect flow.
- D / Security: the client must protect tokens, and logout does not revoke them.
- D / Maintainability: refresh, storage and revocation to manage.
- D / Cost: free, more work on both sides.
- D / Performance efficiency: local checks.
- D / Interaction capability: token handling in Next.js.

Scores are judgement, not measurements.

<!-- score:start -->
Weighted totals (calculated by score_decision.py):

| Rank | Option | Weighted total | % of max |
|---|---|---|---|
| 1 | A: Identity with cookie | 93 / 110 | 85% |
| 2 | B: Cookie without Identity | 82 / 110 | 75% |
| 3 | C: Hosted provider | 68 / 110 | 62% |
| 4 | D: Tokens | 57 / 110 | 52% |

Top score: A: Identity with cookie
<!-- score:end -->

## Decision

Chosen option: A (ASP.NET Core Identity with a cookie), the top score, because it is the standard approach and adds security features around the login cookie.

## What would change this decision

- Logins shared across apps, or a wish to learn OpenID Connect: C.
- A mobile app or third-party client appears: add tokens (D).
- A wish to build each login step by hand, or Dapper in ADR-001: B.

## Open for later (requirements and design)

- CSRF protection, and Next.js rewrites so the browser sees one origin ([rewrites](https://nextjs.org/docs/app/api-reference/config/next-config-js/rewrites), [OWASP CSRF](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)). Cookie pass-through is not verified.
- Whether logout invalidates a copied cookie ([OWASP Session Management](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)).
- Password minimum length (Identity default is 6), one generic error message, and a register screen or a seeded user ([OWASP Authentication](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)).

## Teach-back (user's own words)

In the user's words: "identity plus cookie becuase of the standardness adn added secruty arund using geneirc cookeis".

Corrected and approved wording: ASP.NET Core Identity with a cookie, because it is the standard approach and adds security features around the ordinary login cookie (password hashing, lockout, security stamp). The cookie itself is the same as in option B.

## Consequences

- Good: standard, built-in password hashing and lockout, no outside service.
- Bad: many Identity concepts to learn; our own register, login and logout endpoints.
