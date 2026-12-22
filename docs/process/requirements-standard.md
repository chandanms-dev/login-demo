# Requirements standard

Every feature's requirements are gathered and written the same way.
Sources: ISO/IEC/IEEE 29148 (characteristics of good requirements), EARS
(Easy Approach to Requirements Syntax, Mavin et al., Rolls-Royce), SEI quality
attribute scenarios, ISTQB test design techniques, Microsoft STRIDE.

`.sdlc/scripts/check_requirements.py` enforces the rules marked **[checked]**.

## 1. Interview order (fixed)

Ask in this order, at most 4 questions per batch. When the user doesn't know,
offer the standard default with its source and ask them to accept or change it.

1. **Actors:** who uses this feature? Any roles with different rights?
2. **Goal:** what must the user be able to do, and why?
3. **Main flow:** the normal steps, from trigger to result.
4. **Data in:** every input: format, length, required or optional.
5. **Data out:** what the user sees or receives.
6. **Rules:** validation rules and business rules.
7. **Unwanted behaviour:** what can go wrong, and what must happen then.
8. **Security and privacy:** who may see or change what; sensitive data.
9. **Quality targets:** response time, limits, availability, with numbers.
10. **Out of scope:** what this feature will not do.

## 2. Requirement format [checked]

```
### REQ-01 <short title>
- Type: functional        (or: quality)
- Statement: WHEN <trigger>, the system SHALL <response>.
- Acceptance:
  - Given <state>, when <action>, then <result>.
- Edge cases: <technique: case → expected result; ...>
```

- IDs are `REQ-` plus at least 2 digits, unique in the file, never reused.
- **Exactly one `SHALL` per statement** (29148: singular). Split otherwise.
- The statement uses one EARS pattern (keywords in capitals):

| Pattern | Form |
|---|---|
| Ubiquitous | The system SHALL <response>. |
| Event-driven | WHEN <trigger>, the system SHALL <response>. |
| State-driven | WHILE <state>, the system SHALL <response>. |
| Unwanted behaviour | IF <condition>, THEN the system SHALL <response>. |
| Optional feature | WHERE <feature is included>, the system SHALL <response>. |

  Patterns can combine: `WHILE <state>, WHEN <trigger>, the system SHALL ...`.
- At least one acceptance line in Given / when / then form.
- An `Edge cases:` line that isn't empty.
- `Type: quality` statements contain a measurable number with a unit in the
  response, after SHALL (SEI scenario: stimulus, environment, response,
  response measure). "WHEN 50 users log in, the system SHALL respond within a
  reasonable time" fails: the 50 is the stimulus, not the measure.
- No template placeholders such as `<trigger>` are left anywhere.

## 3. Banned vague words [checked]

These make a requirement unverifiable (29148). Replace them with a measure.
The check looks at statements and acceptance lines.

fast, quick, quickly, slow, user-friendly, easy, simple, intuitive, efficient,
robust, flexible, scalable, seamless, optimal, minimal, adequate, appropriate,
as appropriate, reasonable, reasonably, timely, etc, and/or, approximately, as soon as possible, should, may,
might, could, TBD.

## 4. Edge-case techniques (fixed order, applied to every requirement)

1. **Equivalence classes and boundary values:** valid and invalid classes;
   min, min-1, max, max+1, empty, null, very long, special characters.
2. **State transitions:** every state the user or data can be in; illegal moves.
3. **Decision tables:** every combination of the conditions in the rule.
4. **Failure cases:** timeouts, duplicates, concurrent requests, dependency down,
   missing or expired permissions.
5. **STRIDE:** spoofing, tampering, repudiation, information disclosure,
   denial of service, elevation of privilege.

Each finding becomes an acceptance line, a new requirement, or an explicit
"out of scope" entry. Unanswered findings go under `## Open questions`.

## 5. Approval [checked]

- The file starts with `Status: draft` until the user approves.
- A file can't be `Status: approved` while `## Open questions` lists anything
  other than `- None`.
- The check script must pass before approval, and again before design starts
  (the plan-first gate runs it before any design card is written).

## 6. Features added later

A new feature mid-project gets its own file in `docs/requirements/`. Changing
an approved file sets it back to `Status: draft` until the user re-approves.
Retired requirements are marked `(retired)` in their title, never deleted, so
IDs are never reused.
