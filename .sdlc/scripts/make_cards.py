#!/usr/bin/env python3
"""Turn docs/learning/*.md cards into an Anki import file.

Usage: python3 .sdlc/scripts/make_cards.py [--check] [--out PATH]

Card format (docs/process/learning-standard.md):

    ## Q: <question>
    A: <answer, may continue on the next lines>
    Tags: <space-separated tags>

Writes docs/learning/anki-import.csv: tab-separated with Anki file headers,
note type Basic, question first so re-imports update existing cards. A tag
for the source file is added to every card. --check only validates.
Exit 1 if any card is malformed or a question appears twice.
"""
import html
import json
import re
import sys
from pathlib import Path

Q_RE = re.compile(r"^##\s+Q:\s*(.*)$")
A_RE = re.compile(r"^A:\s*(.*)$")
TAGS_RE = re.compile(r"^Tags:\s*(.*)$")
PLACEHOLDER_RE = re.compile(r"<[a-z][^<>]{0,60}>")


def parse(path: Path):
    cards, errors, card = [], [], None
    lines = path.read_text(encoding="utf-8").splitlines()
    for number, line in enumerate(lines, 1):
        q = Q_RE.match(line)
        if q:
            card = {"q": q.group(1).strip(), "a": [], "tags": [], "line": number,
                    "in_answer": False}
            cards.append(card)
            continue
        if line.startswith("#"):
            card = None
            continue
        if card is None:
            continue
        a = A_RE.match(line)
        t = TAGS_RE.match(line)
        if a:
            card["a"].append(a.group(1).strip())
            card["in_answer"] = True
        elif t:
            card["tags"] += t.group(1).split()
            card["in_answer"] = False
        elif card["in_answer"] and line.strip():
            card["a"].append(line.strip())
    good = []
    for card in cards:
        where = f"{path}:{card['line']}"
        answer = "\n".join(x for x in card["a"] if x)
        if not card["q"]:
            errors.append(f"{where}: card has an empty question")
        elif not answer:
            errors.append(f"{where}: card '{card['q']}' has no answer (line 'A: ...')")
        elif PLACEHOLDER_RE.search(card["q"] + answer):
            errors.append(f"{where}: card '{card['q']}' still has a template placeholder")
        else:
            good.append({"q": card["q"], "a": answer, "tags": card["tags"]})
    return good, errors


def field(text: str) -> str:
    return html.escape(text, quote=False).replace("\t", " ").replace("\n", "<br>")


def tag(text: str) -> str:
    return re.sub(r"[^\w:-]+", "-", text).strip("-").lower()


def main(argv) -> int:
    root = Path.cwd()
    out = root / "docs" / "learning" / "anki-import.csv"
    if "--out" in argv:
        out = Path(argv[argv.index("--out") + 1])
    try:
        config = json.loads((root / ".sdlc" / "project.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        config = {}
    deck = (config.get("anki_deck") or "").strip() or f"SDLC::{root.name}"

    files = sorted(p for p in (root / "docs" / "learning").glob("*.md"))
    all_cards, errors, seen = [], [], {}
    for path in files:
        cards, problems = parse(path)
        errors += problems
        for card in cards:
            key = card["q"].strip().lower()
            if key in seen:
                errors.append(f"{path}: question '{card['q']}' already in {seen[key]}")
                continue
            seen[key] = path.name
            card["tags"] = sorted({tag(t) for t in card["tags"] if tag(t)} | {tag(path.stem)})
            all_cards.append(card)
    if errors:
        print("\n".join(errors))
        print(f"\n✗ {len(errors)} problem(s). See docs/process/learning-standard.md.")
        return 1
    if "--check" in argv:
        print(f"✓ {len(all_cards)} card(s) in {len(files)} file(s) are valid.")
        return 0
    lines = ["#separator:tab", "#html:true", "#notetype:Basic", f"#deck:{deck}",
             "#columns:Front\tBack\tTags", "#tags column:3"]
    for card in all_cards:
        lines.append("\t".join([field(card["q"]), field(card["a"]), " ".join(card["tags"])]))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"✓ Wrote {len(all_cards)} card(s) to {out} (deck {deck}).")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
