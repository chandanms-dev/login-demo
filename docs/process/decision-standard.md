# Design decision standard

When a design has more than one valid option, the decision is made with this
procedure. The AI finds and explains options; standards supply the criteria;
a script does the arithmetic; the user decides.

## 1. Criteria: ISO/IEC 25010 quality characteristics

Pick the 3 to 6 that matter for this decision:

| Characteristic | Plain meaning |
|---|---|
| Functional suitability | Does it do what the requirements need? |
| Performance efficiency | Speed, resource use, capacity |
| Compatibility | Works with the other parts and tools we use |
| Interaction capability (usability) | Easy for users and developers to work with |
| Reliability | Keeps working, recovers from failure |
| Security | Confidentiality, integrity, authenticity, accountability |
| Maintainability | Easy to understand, change, test |
| Flexibility (portability) | Easy to move, install, adapt |
| Safety | Doesn't cause harm when it fails |

Add **Cost** (money or effort) when it matters to the user.

## 2. Weights first

The user sets a weight from 1 (minor) to 5 (critical) for each criterion
**before** seeing the options, so the criteria can't be bent to fit an option.

## 3. Targets come from the requirements

Use the quality requirements (SEI quality attribute scenarios) as targets,
e.g. "50 concurrent agents, 95% of queries under 2 s". An option that misses a
target scores 1 on that criterion, whatever its other merits.

## 4. Approved sources for options

- Official docs of the language, framework, database and cloud provider
  (via the docs MCP or web fetch), with version
- refactoring.guru (design patterns, code smells)
- Azure Architecture Center: cloud design patterns
- microservices.io (Chris Richardson's patterns)
- martinfowler.com (patterns, refactoring catalog)
- AWS Well-Architected Framework (AWS Knowledge MCP)
- OWASP cheat sheets for anything security-related

Every option quotes its source's "when to use / when not to use" with a link.
No source, no option.

## 5. Scoring

Each option gets a score from 1 to 5 per criterion, each with a one-line reason.
`python3 .sdlc/scripts/score_decision.py docs/adr/<file> --write` calculates the
weighted totals and writes them into the ADR. The AI never adds up scores.

## 6. The brief shown to the user

For each option: what it is in plain words, a real-life analogy, where it's used
in practice, fit against each criterion, and its source. Then: the
recommendation, why, and **what would change the recommendation**.

## 7. Teach-back and approval

The user writes 2 to 3 lines in their own words: what was chosen and why. The
architect corrects misunderstandings. Then the user approves (`Status:
approved`). Picking an option other than the top score is allowed; the ADR
records the reason. Learning cards are written to `docs/learning/`.

## 8. ADRs are reused

Search `docs/adr/` before starting. If a question is already decided, reuse the
ADR. Changing a decision needs a new ADR that supersedes the old one.
