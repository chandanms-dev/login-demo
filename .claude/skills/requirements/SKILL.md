---
name: requirements
description: Gather and write one feature's requirements in EARS wording with the fixed interview, edge-case techniques and a script check. Use for every new feature, including later features mid-project.
argument-hint: "<feature name>"
disable-model-invocation: true
---

# /requirements

Feature: $ARGUMENTS

Follow `docs/process/requirements-standard.md` exactly. Requirements are
feature level: one file per feature, never one per endpoint.

## Steps

1. If no feature was given, ask for it. Make a file name from it:
   `docs/requirements/<feature-slug>.md`. If the file exists, you're adding to
   it: set it back to `Status: draft`, keep existing IDs, and continue the
   numbering.
2. Read `docs/constitution.md` and any existing requirements and ADRs, so you
   don't ask what is already decided.
3. Interview in the standard's fixed order (section 1), at most 4 questions
   per batch. When the user doesn't know, offer the standard default with its
   source (e.g. OWASP Authentication Cheat Sheet for lockouts) and ask them to
   accept or change it.
4. Write the requirements from `docs/templates/requirements.md`: one SHALL per
   statement, an EARS pattern, Given/when/then acceptance, edge cases.
5. Apply the five edge-case techniques (section 4) to every requirement, in
   order. Each finding becomes an acceptance line, a new requirement, or an
   "Out of scope" entry. Anything unanswered goes under `## Open questions`.
6. Run the check and fix every problem, asking the user where the fix needs a
   decision (e.g. a number for a vague word):

   ```
   python3 .sdlc/scripts/check_requirements.py docs/requirements/<file>.md
   ```

7. Show the requirements to the user as a short numbered list in plain words,
   plus the open questions. Ask them to approve or change.
8. On approval, set `Status: approved` (only when open questions are `- None`)
   and run the check once more. It must pass.
9. Tell the user the next step: `/research` or `/decide` if a real design
   choice is open, otherwise `/plan-tasks <feature>`.
