---
name: explain
description: Write a fixed-format walkthrough of the code built in a task (what changed, how it flows, why, what was rejected, how to change it, interview questions) and its learning cards. Use after /review.
argument-hint: "[T-NN]"
disable-model-invocation: true
---

# /explain

Task: $ARGUMENTS (default: the id in the current branch name)

1. Read the card, the review report, the ADRs it uses and the diff against
   main.
2. Write `docs/explanations/<task-id>.md` from
   `docs/templates/explanation.md`. All six sections, in plain words, for a
   backend developer learning system design:
   1. What changed: each file and its purpose
   2. How it flows: the path of a request through the code, by function name
   3. Why this way: each choice linked to the card, ADR, constitution or source
   4. What was rejected, and why
   5. How to change it yourself: where to edit for the most likely changes
   6. Likely interview questions, with answers
3. Write 3 to 5 cards to `docs/learning/<task-id>.md` from
   `docs/templates/learning-cards.md`, then run
   `python3 .sdlc/scripts/make_cards.py` to refresh the Anki import file.
4. Show the user a 5-line summary and invite questions. Answer until it's
   clear. Their understanding is the point of this step.
5. Commit: `docs(<task-id>): add explanation and learning cards`.

Next step: `/pr`.
