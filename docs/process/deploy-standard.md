# Deploy standard

Deployment follows the Twelve-Factor App (https://12factor.net), ships as a
container, and needs the user's approval before production.

## 1. Rules

1. **Config in environment variables**, never in code. Every variable is
   listed in `.env.example` with a blank or dummy value.
2. **Secrets** live in GitHub Secrets or the host's secret store, never in
   the repo. `.env` is local only and never read by Claude.
3. **Dev/prod parity** through a `Dockerfile`: base images pinned to a version
   (a digest is better), the app runs as a non-root `USER`, one process.
4. **Logs** go to standard output.
5. **Migrations** are versioned, reversible, never edited once committed, and
   run as their own step before the new version starts.
6. **Environments:** local, then production. Staging is added for real
   projects.
7. **Approval:** production deploys wait for the user's approval in GitHub
   Environments.
8. **Smoke test:** the end-to-end test runs against the live URL
   (`BASE_URL`) right after deploy.
9. **Rollback:** if the smoke test fails, redeploy the previous image, log it
   in `docs/deployments.md`, and fix through `/bugfix`.
10. **Host and login** are decided by ADR (`/research` free tiers, `/decide`).
    Login is never hand-rolled: framework identity or a hosted provider,
    following the OWASP Authentication Cheat Sheet.

## 2. One-time GitHub setup (the user does these)

1. **Branch protection** (Settings → Branches, or a ruleset on `main`):
   require a pull request before merging; require status checks to pass
   (select the CI jobs after the first run); block force pushes; restrict
   deletions. Keep "include administrators" on, so nobody skips it.
2. **Production environment** (Settings → Environments → New environment
   `production`): add yourself as **required reviewer**; limit deployment
   branches to `main`.
3. **Secrets** (Settings → Secrets and variables → Actions, or the
   environment's secrets): every real value from `.env.example`, plus the
   host's deploy token.
4. **Variable** `PRODUCTION_URL`: the live site's address, used by the smoke
   test.
5. **Dependency graph and Dependabot alerts** (Settings → Code security):
   turn on. Dependency review in CI needs the dependency graph (public repos,
   or private repos with GitHub Advanced Security).

## 3. Checklist script

`python3 .sdlc/scripts/deploy_check.py` runs before every deploy:

| Check | Pass when |
|---|---|
| Env vars | every name in `.env.example` is set in the environment (skip with `--skip-env` in CI before secrets load) |
| Dockerfile(s) | each file in `dockerfiles` (default `Dockerfile`) exists, every `FROM` pins a version tag or digest (not `latest`), last `USER` is not root |
| Build | `commands.build` succeeds (skip with `--skip-build`) |
| Migrations | `commands.migrate_dry_run` succeeds, when the migrations folder has files |
