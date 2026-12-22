#!/usr/bin/env python3
"""Calculate weighted scores for an ADR (docs/process/decision-standard.md).

Usage: python3 .sdlc/scripts/score_decision.py docs/adr/ADR-001-x.md [--write]

Reads the `## Weights` table (criterion | weight 1-5) and the `## Scores`
table (option | one score 1-5 per criterion), checks that every score has a
reason line ("- A / Security: ..."), and prints the weighted totals ranked.
With --write, puts the result between <!-- score:start --> and
<!-- score:end --> in the ADR. The AI never adds up scores; this script does.
Exit 1 on any validation error.
"""
import re
import sys
from pathlib import Path

START, END = "<!-- score:start -->", "<!-- score:end -->"


def section(lines, title):
    out, inside = [], False
    for line in lines:
        if line.startswith("## "):
            inside = line[3:].strip().lower() == title
            continue
        if inside:
            out.append(line)
    return out


def table(lines):
    rows = [l.strip() for l in lines if l.strip().startswith("|")]
    rows = [r for r in rows if not re.match(r"^\|[\s:|-]+\|$", r)]
    return [[c.strip() for c in r.strip("|").split("|")] for r in rows]


def option_letter(name):
    match = re.match(r"^([A-Za-z0-9]+)\s*[:.)-]", name)
    return match.group(1) if match else name.strip()


def score(text):
    lines = text.splitlines()
    errors = []
    weights_rows = table(section(lines, "weights"))
    if len(weights_rows) < 2:
        return None, ["## Weights needs a table: | Criterion | Weight |"]
    weights = {}
    for row in weights_rows[1:]:
        if len(row) < 2:
            errors.append(f"weights row {row} needs a criterion and a weight")
            continue
        try:
            value = int(row[1])
        except ValueError:
            errors.append(f"weight for '{row[0]}' must be a whole number 1-5, got '{row[1]}'")
            continue
        if not 1 <= value <= 5:
            errors.append(f"weight for '{row[0]}' must be 1-5, got {value}")
        weights[row[0]] = value
    if not 3 <= len(weights) <= 7:
        errors.append(f"use 3 to 6 criteria (plus Cost if needed); found {len(weights)}")

    score_section = section(lines, "scores")
    score_rows = table(score_section)
    if len(score_rows) < 3:
        errors.append("## Scores needs a header and at least 2 options")
        return None, errors
    header = score_rows[0][1:]
    if [h.lower() for h in header] != [w.lower() for w in weights]:
        errors.append(f"score columns {header} must match the weights {list(weights)} in order")
    reasons = "\n".join(score_section)
    results = []
    for row in score_rows[1:]:
        name, cells = row[0], row[1:]
        if len(cells) != len(weights):
            errors.append(f"'{name}' has {len(cells)} scores; expected {len(weights)}")
            continue
        total = 0
        letter = option_letter(name)
        for (criterion, weight), cell in zip(weights.items(), cells):
            try:
                value = int(cell)
            except ValueError:
                errors.append(f"'{name}' / {criterion}: score must be 1-5, got '{cell}'")
                continue
            if not 1 <= value <= 5:
                errors.append(f"'{name}' / {criterion}: score must be 1-5, got {value}")
            if not re.search(rf"^\s*-\s*{re.escape(letter)}\s*/\s*{re.escape(criterion)}\s*:\s*\S",
                             reasons, re.IGNORECASE | re.MULTILINE):
                errors.append(f"missing reason line '- {letter} / {criterion}: ...'")
            total += weight * value
        results.append((name, total))
    if errors:
        return None, errors
    maximum = 5 * sum(weights.values())
    results.sort(key=lambda item: (-item[1], item[0]))
    return (results, maximum), []


def render(results, maximum):
    lines = ["Weighted totals (calculated by score_decision.py):", "",
             "| Rank | Option | Weighted total | % of max |", "|---|---|---|---|"]
    for rank, (name, total) in enumerate(results, 1):
        lines.append(f"| {rank} | {name} | {total} / {maximum} | {round(100 * total / maximum)}% |")
    top = [n for n, t in results if t == results[0][1]]
    lines += ["", ("Top score: " + top[0]) if len(top) == 1
              else ("Tie at the top: " + ", ".join(top) + ". The user decides.")]
    return "\n".join(lines)


def main(argv) -> int:
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__)
        return 1
    path = Path(args[0])
    text = path.read_text(encoding="utf-8")
    result, errors = score(text)
    if errors:
        print("\n".join(f"{path}: {e}" for e in errors))
        print(f"\n✗ {len(errors)} problem(s). See docs/process/decision-standard.md.")
        return 1
    block = render(*result)
    print(block)
    if "--write" in argv:
        if START not in text or END not in text:
            print(f"\n✗ {path} has no {START} ... {END} markers to write into.")
            return 1
        before, rest = text.split(START, 1)
        _, after = rest.split(END, 1)
        path.write_text(f"{before}{START}\n{block}\n{END}{after}", encoding="utf-8")
        print(f"\n✓ Written into {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
