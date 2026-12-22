---
name: handoff
description: End a session cleanly - add the newest entry to docs/progress.md so the next session continues from it. Use before /clear, at the end of every session.
disable-model-invocation: true
---

# /handoff

1. Add a new entry at the **top** of `docs/progress.md` (below the header),
   in this format:

   ```
   ## YYYY-MM-DD — <task or step>
   - Done: <what got finished, with file names>
   - Decisions: <ADRs approved, choices made, or none>
   - Next step: <the exact next command, e.g. /implement T-03>
   - Open issues: <anything unresolved, or none>
   ```

2. If the file passes about 100 lines, compress the oldest entries into one
   `## Earlier` summary of a few lines.
3. Commit it on the current branch if it isn't main
   (`docs: update progress`); on main, leave it for the next branch.
4. Tell the user: "Saved. Run `/clear` to start fresh; the next session will
   show this entry automatically."
