#!/usr/bin/env python3
"""Wait until a review session finishes or needs attention, then print one JSON line and exit.

Asks Orca about the terminal every --interval seconds. First match:

  closed       the terminal no longer exists
  needs_user   the session is waiting for a permission or a decision
  done         the report has a verdict and the terminal has been quiet for --done-quiet
  stalled      the report has no verdict and the terminal has been quiet for --stalled-quiet
  timeout      --max-minutes went by

It ends with "error" after three failed queries in a row.

Output: {"result", "verdict", "elapsed_seconds"}. "verdict" is null when the report has none. It can
also have "invalid_verdict", the text of a verdict line whose value is not one of the four in the
contract, and "error", the reason of the last failed query.

It is meant to run in the background. If your environment does not notify you when a background
process ends, run it in the foreground with a short --max-minutes, and run it again on "timeout".

Read-only. The exit code is 0 for any result, and 2 for a usage error.
"""

import argparse
import json
import re
import subprocess
import time
from pathlib import Path

VERDICTS = ("pass", "pass_with_warnings", "fail", "unavailable")
# Optional list marker, then "verdict:", with Markdown emphasis allowed around the word and the value.
VERDICT_LINE = re.compile(r"^\s*(?:[-*+]\s+)?[*_`]*verdict[*_`]*\s*:(.*)$", re.IGNORECASE)
MAX_FAILURES = 3
QUERY_TIMEOUT = 30


class QueryError(Exception):
    pass


def read_verdict(report):
    """Return (verdict, invalid): the first valid verdict, or the first line with another value."""
    try:
        text = Path(report).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None, None
    invalid = None
    for line in text.splitlines():
        match = VERDICT_LINE.match(line)
        if not match:
            continue
        # The value has to be alone: an unfilled "pass | fail" is not a verdict.
        value = match.group(1).strip(" \t*_`.").lower()
        if value in VERDICTS:
            return value, None
        invalid = invalid or line.strip()
    return None, invalid


def query(orca, handle):
    """Return (what the terminal waits for, time of its last output), or None if it no longer exists."""
    command = [orca, "terminal", "show", "--terminal", handle, "--json"]
    try:
        # Orca exits with 1 for a missing terminal and explains it in stdout, so the code is not checked.
        proc = subprocess.run(command, capture_output=True, text=True, timeout=QUERY_TIMEOUT)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise QueryError(str(exc)) from exc
    try:
        response = json.loads(proc.stdout)
        if response["ok"]:
            terminal = response["result"]["terminal"]
            return terminal["agentWait"], terminal["lastOutputAt"] / 1000
        code = response["error"]["code"]
    except (ValueError, KeyError, TypeError) as exc:
        detail = proc.stderr.strip() or proc.stdout.strip() or f"exit code {proc.returncode}"
        raise QueryError(f"unexpected response: {detail[:200]}") from exc
    if code == "terminal_handle_stale":
        return None
    raise QueryError(str(code))


def watch(args, clock=time.monotonic, now=time.time, sleep=time.sleep):
    start = clock()
    failures = 0
    while True:
        error = result = None
        try:
            terminal = query(args.orca, args.terminal)
            failures = 0
        except QueryError as exc:
            failures += 1
            error = str(exc)
        verdict, invalid = read_verdict(args.report)

        if error:
            if failures >= MAX_FAILURES:
                result = "error"
        elif terminal is None:
            result = "closed"
        elif terminal[0] is not None:
            result = "needs_user"
        else:
            quiet = now() - terminal[1]
            if verdict and quiet >= args.done_quiet:
                result = "done"
            elif not verdict and quiet >= args.stalled_quiet:
                result = "stalled"

        elapsed = clock() - start
        remaining = args.max_minutes * 60 - elapsed
        if not result and remaining <= 0:
            result = "timeout"
        if result:
            output = {"result": result, "verdict": verdict, "elapsed_seconds": round(elapsed)}
            if invalid:
                output["invalid_verdict"] = invalid
            if error:
                output["error"] = error
            return output
        sleep(min(args.interval, remaining))


def positive(text):
    value = float(text)
    if not 0 <= value < float("inf"):
        raise argparse.ArgumentTypeError("must be zero or more")
    return value


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--orca", required=True, help="Orca binary")
    ap.add_argument("--terminal", required=True, help="terminal handle")
    ap.add_argument("--report", required=True, help="path where the session writes its report")
    ap.add_argument("--interval", type=positive, default=15, metavar="SECONDS", help="default: 15")
    ap.add_argument("--done-quiet", type=positive, default=15, metavar="SECONDS", help="default: 15")
    ap.add_argument("--stalled-quiet", type=positive, default=60, metavar="SECONDS", help="default: 60")
    ap.add_argument("--max-minutes", type=positive, default=60, metavar="MINUTES", help="default: 60")
    print(json.dumps(watch(ap.parse_args()), ensure_ascii=False))


if __name__ == "__main__":
    main()
