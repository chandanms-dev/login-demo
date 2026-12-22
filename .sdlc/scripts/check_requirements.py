#!/usr/bin/env python3
"""Check requirements files against docs/process/requirements-standard.md.

Usage: python3 .sdlc/scripts/check_requirements.py [FILE ...]
With no files, checks every docs/requirements/*.md. Exit 0 when all pass,
1 when any rule fails (each problem printed as file:line: message).
Standard library only. Deterministic: same file, same result.
"""
import re
import sys
from pathlib import Path

BANNED = [
    "fast", "quick", "quickly", "slow", "user-friendly", "easy", "simple",
    "intuitive", "efficient", "robust", "flexible", "scalable", "seamless",
    "optimal", "minimal", "adequate", "appropriate", "as appropriate", "reasonable",
    "reasonably", "timely", "etc",
    "and/or", "approximately", "as soon as possible", "should", "may", "might",
    "could", "tbd",
]
BANNED_RE = re.compile(
    r"(?<![\w-])(" + "|".join(re.escape(w) for w in sorted(BANNED, key=len, reverse=True))
    + r")(?![\w-])", re.IGNORECASE)
HEADING_RE = re.compile(r"^###\s+(REQ-\S*)\s*(.*)$")
VALID_ID_RE = re.compile(r"^REQ-\d{2,}$")
STATUS_RE = re.compile(r"^\s*status\s*:\s*([A-Za-z-]+)", re.IGNORECASE)
PLACEHOLDER_RE = re.compile(r"<[a-z][^<>]{0,60}>")
EARS_RE = re.compile(
    r"^(?:WHERE\s.+?,\s*)?(?:WHILE\s.+?,\s*)?(?:WHEN\s.+?,\s*|IF\s.+?,\s*THEN\s+)?"
    r"[Tt]he\s[\w\s-]+?\sSHALL\s\S"
)
GWT_RE = re.compile(r"^\s*[-*]\s*Given\b.+\bwhen\b.+\bthen\b.+", re.IGNORECASE)
MEASURE_RE = re.compile(r"\d+(?:\.\d+)?\s*(?:%|[A-Za-z]+)")
FIELD_RE = re.compile(r"^\s*-\s*(Type|Statement|Acceptance|Edge cases)\s*:\s*(.*)$", re.IGNORECASE)


def parse(lines):
    """Return (status, sections, reqs). reqs: list of dicts with line numbers."""
    status = ""
    for line in lines[:10]:
        match = STATUS_RE.match(line)
        if match:
            status = match.group(1).lower()
            break
    reqs, sections, current, section = [], {}, None, None
    in_acceptance = False
    for number, line in enumerate(lines, 1):
        if line.startswith("## "):
            section = line[3:].strip().lower()
            sections[section] = []
            current, in_acceptance = None, False
            continue
        heading = HEADING_RE.match(line)
        if heading:
            current = {"id": heading.group(1), "title": heading.group(2).strip(),
                       "line": number, "type": None, "statement": None,
                       "acceptance": [], "edge": None}
            reqs.append(current)
            in_acceptance = False
            continue
        if section is not None and current is None:
            sections[section].append((number, line))
        if current is None:
            continue
        field = FIELD_RE.match(line)
        if field:
            name, value = field.group(1).lower(), field.group(2).strip()
            in_acceptance = name == "acceptance"
            if name == "type":
                current["type"] = (value.lower(), number)
            elif name == "statement":
                current["statement"] = (value, number)
            elif name == "edge cases":
                current["edge"] = (value, number)
            elif name == "acceptance" and value:
                current["acceptance"].append(("- " + value, number))
            continue
        if in_acceptance and line.strip().startswith(("-", "*")):
            current["acceptance"].append((line, number))
    return status, sections, reqs


def check_text(path, lines):
    problems = []
    name = str(path)

    def problem(line, message):
        problems.append(f"{name}:{line}: {message}")

    status, sections, reqs = parse(lines)
    if status not in ("draft", "approved"):
        problem(1, "first lines must contain 'Status: draft' or 'Status: approved'")
    if not reqs:
        problem(1, "no requirements found (headings must be '### REQ-NN <title>')")

    seen = {}
    for req in reqs:
        rid, line = req["id"], req["line"]
        if not VALID_ID_RE.match(rid):
            problem(line, f"'{rid}' is not a valid ID (REQ- plus at least 2 digits)")
        if rid in seen:
            problem(line, f"{rid} duplicates the ID on line {seen[rid]}")
        seen.setdefault(rid, line)
        if not req["title"]:
            problem(line, f"{rid} needs a short title after the ID")

        if req["type"] is None:
            problem(line, f"{rid} has no '- Type:' line")
        elif req["type"][0] not in ("functional", "quality"):
            problem(req["type"][1], f"{rid} Type must be 'functional' or 'quality'")

        if req["statement"] is None or not req["statement"][0]:
            problem(line, f"{rid} has no '- Statement:' line")
        else:
            text, sline = req["statement"]
            count = len(re.findall(r"\bSHALL\b", text))
            if count != 1:
                problem(sline, f"{rid} statement has {count} SHALLs; exactly one is allowed "
                        "(split it into separate requirements)")
            if not EARS_RE.match(text):
                problem(sline, f"{rid} statement doesn't follow an EARS pattern "
                        "(The system SHALL / WHEN ..., the system SHALL / WHILE / IF ..., THEN / WHERE)")
            response = re.split(r"\bSHALL\b", text, maxsplit=1)[-1]
            if req["type"] and req["type"][0] == "quality" and not MEASURE_RE.search(response):
                problem(sline, f"{rid} is a quality requirement but its response (after SHALL) "
                        "has no number with a unit, e.g. 'within 2 seconds'")
            for word in BANNED_RE.findall(text):
                problem(sline, f"{rid} statement uses the vague word '{word}'; replace it with a measure")

        gwt = [a for a in req["acceptance"] if GWT_RE.match(a[0])]
        if not gwt:
            problem(line, f"{rid} needs at least one acceptance line: 'Given ..., when ..., then ...'")
        for text, aline in req["acceptance"]:
            for word in BANNED_RE.findall(text):
                problem(aline, f"{rid} acceptance uses the vague word '{word}'")

        if req["edge"] is None or not req["edge"][0] or req["edge"][0].lower() in ("-", "none"):
            problem((req["edge"] or (None, line))[1] or line,
                    f"{rid} needs a non-empty 'Edge cases:' line (see section 4 of the standard)")

    for number, line in enumerate(lines, 1):
        for match in PLACEHOLDER_RE.findall(line):
            problem(number, f"template placeholder {match} is still in the file")

    if status == "approved":
        open_lines = [(n, l.strip()) for n, l in sections.get("open questions", [])
                      if l.strip() and l.strip() not in ("- None", "-")]
        for number, text in open_lines:
            problem(number, f"approved, but an open question remains: '{text}'")
    return problems


def default_files(root: Path):
    return sorted((root / "docs" / "requirements").glob("*.md"))


def main(argv) -> int:
    files = [Path(a) for a in argv] or default_files(Path.cwd())
    if not files:
        print("No requirements files found in docs/requirements/.")
        return 1
    problems = []
    for path in files:
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except OSError as error:
            problems.append(f"{path}: can't read ({error})")
            continue
        problems += check_text(path, lines)
    if problems:
        print("\n".join(problems))
        print(f"\n✗ {len(problems)} problem(s). See docs/process/requirements-standard.md.")
        return 1
    print(f"✓ {len(files)} requirements file(s) pass.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
