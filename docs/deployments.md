# Deployment log

Newest entry on top. `/deploy` adds one line per production deployment.
The SessionStart hook treats any line starting with `- ` as a deployment.

Format: `- YYYY-MM-DD <version or commit> → <URL> · smoke test: pass|fail · rolled back: yes|no`
