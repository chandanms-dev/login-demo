---
name: deploy
description: Ship merged work to production - deploy checklist script, the deploy workflow with the user's manual approval on GitHub, smoke test against the live URL, and rollback if it fails. Use when all tasks are merged.
disable-model-invocation: true
---

# /deploy

Follow `docs/process/deploy-standard.md`.

1. Check that all tasks in `docs/tasks.md` are ticked and merged into main,
   and you're on an up-to-date main with a clean tree.
2. **First deploy only:**
   - The host must be decided by an ADR. If not, stop and ask the user to run
     `/research` on current free tiers and then `/decide host`.
   - The deploy task's card (Dockerfile, `.env.example`, migrations step)
     must be merged.
   - Copy `docs/templates/deploy-workflow.yml` to
     `.github/workflows/deploy.yml` on a `task/` branch and fill the `HOST`
     steps from the host's official docs; it goes through `/pr` like any change.
   - Walk the user through `docs/process/deploy-standard.md` section 2 (branch
     protection, `production` environment with them as required reviewer,
     secrets, `PRODUCTION_URL` variable). They do these steps on GitHub.
3. Run the checklist and show the result line by line:

   ```
   python3 .sdlc/scripts/deploy_check.py
   ```

   It checks: env vars from `.env.example` are set, each Dockerfile in `dockerfiles` pins its
   base images and runs as non-root, the build passes, migrations dry-run.
   Locally, missing secrets are expected: say which ones must be in GitHub
   Secrets instead.
4. Ask before triggering: "Start the production deploy workflow?" On a yes:
   `gh workflow run deploy.yml`. Tell the user to **approve the production
   deployment on GitHub** (Actions → the run → Review deployments).
5. Follow the run with `gh run list --workflow deploy.yml` and
   `gh run view <id>`. Report the smoke test result.
6. If the smoke test failed, the workflow's rollback step redeploys the
   previous version. Explain what failed from the log, and treat the fix as a
   `/bugfix`.
7. Add a line to the top of the list in `docs/deployments.md`:
   `- YYYY-MM-DD <commit> → <URL> · smoke test: pass|fail · rolled back: yes|no`
   (commit it on a branch with the next change, never on main directly).
