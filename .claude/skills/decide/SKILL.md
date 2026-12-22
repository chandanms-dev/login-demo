---
name: decide
description: Make a design decision with options from approved catalogs, the user's weights, a script-calculated score, a teach-back and an ADR. Use whenever a design has more than one valid option.
argument-hint: "<question, e.g. login method>"
disable-model-invocation: true
---

# /decide

Question: $ARGUMENTS

Follow `docs/process/decision-standard.md` exactly.

## Steps

1. Search `docs/adr/` for this question. If an approved ADR already answers
   it, show it and stop: decisions are reused, not remade.
2. Pick 3 to 6 criteria from ISO/IEC 25010 (plus Cost if it matters), and the
   quality targets from the requirements. Show them to the user and **ask for
   a weight 1 to 5 for each, before any option is shown.**
3. If research is missing or stale, follow `.claude/skills/research/SKILL.md`
   first (the researcher subagent does the reading).
4. Use the **architect** subagent with: the question, the criteria, weights,
   targets, the research notes and the constitution. It returns 2 to 4
   options from the approved sources, each quoting "when to use / when not"
   with a link, plus a score 1 to 5 per criterion with a one-line reason.
5. Write `docs/adr/ADR-NNN-<slug>.md` from `docs/templates/adr.md`
   (next free number, `Status: draft`), with the weights, options, score table
   and reasons.
6. Calculate the totals. Never add them up yourself:

   ```
   python3 .sdlc/scripts/score_decision.py docs/adr/ADR-NNN-<slug>.md --write
   ```

7. Show the brief: each option in plain words with an analogy, where it's
   used, its fit per criterion, its source; then the script's ranking, the
   recommendation, and what would change it.
8. Ask for the teach-back: 2 to 3 lines in the user's own words. Correct any
   misunderstanding gently and specifically. Record it in the ADR.
9. The user picks. If they pick another option than the top score, record why.
   On approval set `Status: approved`.
10. Write 3 to 5 learning cards to `docs/learning/ADR-NNN.md` (concept, when to
    use, scenario, trade-off) from `docs/templates/learning-cards.md`.
11. Tell the user the next step.
