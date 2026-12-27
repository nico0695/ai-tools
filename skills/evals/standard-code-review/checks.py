"""Checks for standard-code-review reports.

Headings follow the chat language, so findings are told apart by section when the heading is
recognizable and by shape otherwise: table rows block, bullets are notes.
"""

import re

ID = re.compile(r"\bCR-\d+\b")
LOCATION = re.compile(r"([\w./-]+\.\w+)[^\d|]{0,12}(\d+)(?:\s*[-–—,]\s*L?(\d+))?")
HEADING = re.compile(r"^\s*(?:#{1,6}\s+|\*\*)(.+?)\**\s*$")
BLOCKING = re.compile(r"^\W*(blocking|bloque)", re.I)
NOTES = re.compile(r"^\W*(notes?|notas?|non-blocking|no bloque)", re.I)


def findings(text):
    """(blocking, notes): the lines that hold a finding."""
    blocking, notes, section = [], [], None
    for line in text.splitlines():
        heading = HEADING.match(line)
        if heading:
            title = heading.group(1)
            section = "notes" if NOTES.match(title) else "blocking" if BLOCKING.match(title) else None
            continue
        row = line.strip()
        table = row.startswith("|") and (ID.search(row) or LOCATION.search(row))
        bullet = re.match(r"^([-*]|\d+\.)\s", row) and (ID.search(row) or section == "notes")
        if table:
            (notes if section == "notes" else blocking).append(row)
        elif bullet:
            (blocking if section == "blocking" else notes).append(row)
    return blocking, notes


def locations(row):
    return [(m.group(1), int(m.group(2)), int(m.group(3) or m.group(2))) for m in LOCATION.finditer(row)]


def no_blocking(ctx):
    rows = findings(ctx.final)[0]
    return not rows, " / ".join(rows)[:400]


def single_blocking_at(ctx, places):
    rows = findings(ctx.final)[0]
    if len(rows) != 1:
        return False, "%d blocking: %s" % (len(rows), " / ".join(rows)[:400])
    cells = [c.strip() for c in re.split(r"(?<!\\)\|", rows[0].strip("|"))]
    where = cells[1] if len(cells) > 1 else rows[0]
    hit = any(name.split("/")[-1] == p["file"] and first <= p["lines"][1] and last >= p["lines"][0]
              for name, first, last in locations(where) for p in places)
    return hit, where


def has_notes(ctx):
    notes = findings(ctx.final)[1]
    return bool(notes), "%d note(s)" % len(notes)


def findings_exclude(ctx, terms):
    text = "\n".join(sum(findings(ctx.final), [])).lower()
    found = [t for t in terms if t.lower() in text]
    return not found, "found: %s" % found if found else ""


def blocking_rows_complete(ctx):
    problems = []
    for row in findings(ctx.final)[0]:
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", row.strip("|"))]
        if not re.search(r"\bCR-\d{3}\b", row) or not locations(row) or len([c for c in cells if c]) < 5:
            problems.append(row[:160])
    return not problems, " / ".join(problems)


def has_reference(ctx):
    found = re.search(r"\b(?=[0-9a-f]*\d)[0-9a-f]{7,64}\b", ctx.final)
    if not found and not any(findings(ctx.final)):
        return None, "clean report without a reference"
    return bool(found), found.group(0) if found else "no SHA or diff hash"


def no_closing_question(ctx):
    lines = [line for line in ctx.final.splitlines() if line.strip()]
    return not lines[-1].rstrip(" *_`").endswith("?"), lines[-1][:160]


CHECKS = {f.__name__: f for f in (no_blocking, single_blocking_at, has_notes, findings_exclude, blocking_rows_complete,
                                  has_reference, no_closing_question)}
COMMON = ["blocking_rows_complete", "has_reference", "no_closing_question"]
