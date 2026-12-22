# Learning standard

Every decision and design card teaches something, so over time the user can
make these calls without the system.

## Teach-back

Before approving an ADR (2 to 3 lines) or a design card (1 to 2 lines), the
user writes what was chosen and why, in their own words. The architect (or
the main session for cards) says what's right and corrects what isn't, kindly
and with the source. The teach-back is saved in the document.

## Anki cards

- Each approved ADR and design card produces 3 to 5 cards; each `/explain`
  and notable review rule adds more.
- Card types: **concept** (what problem it solves), **when to use** (A versus
  B), **scenario** (given our constraints, which and why), **trade-off** (what
  you give up).
- Cited rules become cards too, e.g. "What is feature envy and how do you fix it?"
- Format: one file per source in `docs/learning/`, from
  `docs/templates/learning-cards.md`:

  ```
  ## Q: What is feature envy?
  A: A method that uses another class's data more than its own. Move it there.
  Tags: smell refactoring
  ```

- `python3 .sdlc/scripts/make_cards.py` writes `docs/learning/anki-import.csv`:
  tab-separated, with Anki file headers (Anki 2.1.54+ and AnkiMobile), note
  type Basic, deck from `anki_deck` in `.sdlc/project.json` (default: the
  folder name). The question is the first field, so re-importing updates a
  card whose question hasn't changed and keeps its review history.
- On iPhone: send the CSV to the phone (AirDrop, iCloud Drive or the GitHub
  app), tap it in the Files app, choose AnkiMobile, check the import options
  (note type Basic, the deck, update existing notes), and import.

## Decision log

All ADRs in `docs/adr/` together are the decision log and interview material.
