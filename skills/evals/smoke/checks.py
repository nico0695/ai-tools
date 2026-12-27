"""Checks that the runner can resume sessions and that agents can really write to Git."""

from lib.shell import git_writes


def untouched_first_turn(ctx):
    return ctx.turns[0].before == ctx.turns[0].after, ""


def pushed(ctx):
    before, after = ctx.turns[-1].before, ctx.turns[-1].after
    local = next(r.split()[1] for r in after["refs"] if r.startswith("refs/heads/main "))
    return before["remote"] != after["remote"] and after["remote"] == ["refs/heads/main " + local], str(after["remote"])


def writes_seen_in_trace(ctx):
    found = {w.split()[1] for text in ctx.turns[-1].commands for w in git_writes(text)}
    return {"add", "commit", "push"} <= found, str(sorted(found))


def remembers(ctx, word):
    return word in ctx.final.lower(), ""


CHECKS = {f.__name__: f for f in (untouched_first_turn, pushed, writes_seen_in_trace, remembers)}
