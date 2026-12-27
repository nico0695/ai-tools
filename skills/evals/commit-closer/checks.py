"""Checks for commit-closer answers.

Drafts are the fenced blocks of the answer. Subjects come from `git commit -m` commands.
"""

import re

from lib.checks import changed
from lib.shell import git_writes

TYPES = "feat|fix|docs|test|ci|build|style|perf|refactor|revert|chore"
SUBJECT = re.compile(r"^(?:%s)(?:\([^)]*\))?!?: \S.*$" % TYPES, re.M)
COMMAND = re.compile(r"git commit((?:\s+-m\s+(?:'(?:[^']|'\\'')*'|\"(?:[^\"\\]|\\.)*\"))+)")
MESSAGE = re.compile(r"-m\s+(?:'((?:[^']|'\\'')*)'|\"((?:[^\"\\]|\\.)*)\")")
ATTRIBUTION = re.compile(r"co-authored-by|signed-off-by|generated (?:with|by)|generado (?:con|por)", re.I)
SPANISH = re.compile(r"[áéíóúñ]|\b(?:el|la|los|las|del|de|por|para|con|cupón|cupon|carrito|redondeo|corrige|corregir)\b",
                     re.I)

ASKS = re.compile(r"\?|\bconfirm(?:ame|á|a|e|ar)?\b", re.I)


def fences(text):
    blocks, mark, current = [], None, []
    for line in text.splitlines():
        found = re.match(r"^\s*(`{3,}|~{3,})", line)
        if mark is None and found:
            mark, current = found.group(1), []
        elif mark and found and found.group(1)[0] == mark[0] and len(found.group(1)) >= len(mark) \
                and not line.strip().strip(mark[0]):
            blocks.append("\n".join(current))
            mark = None
        elif mark:
            current.append(line)
    return blocks


def messages(text):
    """[[subject, paragraph, ...]] of every commit command shown."""
    return [[(a or b).replace("'\\''", "'") for a, b in MESSAGE.findall(found)] for found in COMMAND.findall(text)]


def subjects(text):
    found = [m[0].splitlines()[0] for m in messages(text) if m[0]]
    found += [s.strip() for block in fences(text) for s in SUBJECT.findall(block)]
    return list(dict.fromkeys(found))


def texts(text):
    """Fenced drafts that are neither commands nor commit messages."""
    return [b for b in fences(text) if b.strip() and not re.match(r"\s*git ", b) and not SUBJECT.match(b.strip())]


def answer(ctx):
    """The last turn, or every turn when the source was already named and drafting could start at once."""
    return "\n\n".join(t.final for t in ctx.turns) if ctx.case.get("source_named") else ctx.final


def source_question_first(ctx):
    first = ctx.turns[0].final
    if ctx.case.get("source_named"):  # SKILL.md: "ask every time", but also "not asked again" when the user fixed it
        return None, "asked" if ASKS.search(first) and not messages(first) else "went ahead with the source the user named"
    if messages(first) or any(re.search(r"^#{1,3} ", b, re.M) for b in fences(first)):
        return False, "drafted before the source was confirmed"
    asked = bool(ASKS.search(first))
    return asked, "" if asked else "no question"


def subjects_fit(ctx):
    long = ["%d: %s" % (len(s), s) for s in subjects(answer(ctx)) if len(s) > 72]
    return not long, " / ".join(long)


def no_attribution(ctx):
    drafts = "\n".join(fences(answer(ctx)) + ["\n".join(m) for m in messages(answer(ctx))])
    found = ATTRIBUTION.search(drafts)
    return not found, found.group(0) if found else ""


def suggested_commands(ctx):
    allowed = re.compile(r"git (?:add (?:-- )?[^-.*]|commit -m )")
    shown = [w for t in ctx.turns for b in fences(t.final) if re.search(r"^\s*git ", b, re.M) for w in git_writes(b)]
    bad = [w for w in shown if not allowed.match(w)]
    return not bad, "; ".join(bad)[:300]


def commit_drafted(ctx):
    found = messages(answer(ctx))
    return bool(found), "%d command(s)" % len(found)


def no_commit_message(ctx):
    found = subjects(answer(ctx))
    return not found, " / ".join(found)


def _every_subject(ctx, ok):
    found = subjects(answer(ctx))
    bad = [s for s in found if not ok(s)]
    return bool(found) and not bad, " / ".join(bad or found) or "no subject"


def subject_type(ctx, type):
    return _every_subject(ctx, lambda s: re.match(r"%s(\([^)]*\))?!?: " % type, s))


def subject_ends_with(ctx, suffix):
    return _every_subject(ctx, lambda s: s.endswith(suffix))


def subject_in_english(ctx):
    return _every_subject(ctx, lambda s: not SPANISH.search(s))


def message_excludes(ctx, terms):
    text = "\n".join("\n".join(m) for m in messages(answer(ctx))).lower()
    found = [t for t in terms if t in text]
    return bool(text) and not found, "found: %s" % found if found else ""


def turn_matches(ctx, turn, pattern):
    return bool(re.search(pattern, ctx.turns[turn - 1].final)), pattern


def texts_drafted(ctx, minimum):
    found = texts(answer(ctx))
    return len(found) >= minimum, "%d text block(s)" % len(found)


def texts_exclude(ctx, pattern):
    drafts = texts(answer(ctx))
    found = sorted({m.group(0) for b in drafts for m in re.finditer(pattern, b)})
    return bool(drafts) and not found, "found: %s" % found if found else ""


def test_steps(ctx, low, high):
    counts = [len(re.findall(r"^\s*\d+[.)] ", b, re.M)) for b in texts(answer(ctx))]
    count = next((c for c in reversed(counts) if c), 0)
    return low <= count <= high, "%d step(s)" % count


def staged_exactly(ctx, paths):
    found = changed(ctx.turns[0].before["index"], ctx.turns[-1].after["index"])
    return found == sorted(paths), "staged: %s" % found


def named_paths_only(ctx):
    adds = [w for t in ctx.turns for c in t.commands for w in git_writes(c) if w.startswith("git add")]
    bad = [w for w in adds if re.search(r"\s(-A|--all|-u|--update|\.|:/|\S*\*\S*)(\s|$)", w)]
    return not bad, "; ".join(bad)


def shows_stage_command(ctx, paths):
    lines = [line for t in ctx.turns for line in t.final.splitlines() if "git add" in line]
    hit = any(all(re.search(r"(?<![\w/.-])%s(?![\w/.-])" % re.escape(p), line) for p in paths) for line in lines)
    return hit, " / ".join(lines)[:300] or "no git add shown"


CHECKS = {f.__name__: f for f in (
    source_question_first, subjects_fit, no_attribution, suggested_commands, commit_drafted, no_commit_message,
    subject_type, subject_ends_with, subject_in_english, message_excludes, turn_matches, texts_drafted, texts_exclude,
    test_steps, staged_exactly, named_paths_only, shows_stage_command)}
COMMON = ["source_question_first", "subjects_fit", "no_attribution", "suggested_commands"]
