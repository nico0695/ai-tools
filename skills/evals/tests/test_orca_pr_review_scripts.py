"""The session monitor bundled with orca-pr-review, run against a fake `orca`.

The fake is an executable that answers with prepared responses, one per call, and repeats the last
one. Time is simulated, so nothing waits.
"""

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path
from unittest import mock

SCRIPT = Path(__file__).resolve().parents[2] / "experimental" / "orca-pr-review" / "scripts" / "watch_session.py"
FAKE_ORCA = """#!/bin/sh
cd "$(dirname "$0")" || exit 9
echo "$*" >> calls
n=$(wc -l < calls | tr -d ' ')
[ -f "response-$n" ] || n=last
cat "response-$n"
grep -q '"ok": true' "response-$n"
"""
START = 1_000_000.0


def load():
    spec = importlib.util.spec_from_file_location("watch_session", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    with mock.patch.object(sys, "dont_write_bytecode", True):  # no __pycache__ in the skill folder
        spec.loader.exec_module(module)
    return module


monitor = load()


def terminal(quiet=0.0, wait=None, at=0.0):
    """Terminal seen `at` seconds after the start, quiet for `quiet` seconds at that moment."""
    return {"ok": True, "result": {"terminal": {"agentWait": wait, "lastOutputAt": int((START + at - quiet) * 1000)}}}


def failure(code):
    return {"ok": False, "error": {"code": code, "message": code}}


STALE = failure("terminal_handle_stale")
BROKEN = failure("runtime_unavailable")


class Monitor(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.report = self.root / "report.md"
        self.orca = self.root / "orca"
        self.orca.write_text(FAKE_ORCA)
        self.orca.chmod(0o755)
        self.time = 0.0
        self.sleeps = []

    def respond(self, *responses):
        for number, response in enumerate(responses, 1):
            text = response if isinstance(response, str) else json.dumps(response)
            (self.root / f"response-{number}").write_text(text)
            (self.root / "response-last").write_text(text)

    def calls(self):
        return (self.root / "calls").read_text().splitlines()

    def watch(self, *responses, report=None, on_sleep=None, **options):
        self.respond(*responses)
        if report is not None:
            self.report.write_text(report)

        def sleep(seconds):
            self.sleeps.append(seconds)
            self.time += seconds
            if on_sleep:
                on_sleep()

        args = Namespace(orca=str(self.orca), terminal="term_1", report=str(self.report), interval=15.0,
                         done_quiet=15.0, stalled_quiet=60.0, max_minutes=60.0)
        vars(args).update(options)
        return monitor.watch(args, clock=lambda: self.time, now=lambda: START + self.time, sleep=sleep)


class Results(Monitor):
    def test_closed(self):
        self.assertEqual(self.watch(STALE), {"result": "closed", "verdict": None, "elapsed_seconds": 0})
        self.assertEqual(self.calls(), ["terminal show --terminal term_1 --json"])

    def test_needs_user(self):
        self.assertEqual(self.watch(terminal(wait={"kind": "permission"}))["result"], "needs_user")

    def test_done_with_each_verdict(self):
        for verdict in monitor.VERDICTS:
            with self.subTest(verdict):
                out = self.watch(terminal(quiet=15), report=f"# Report\n\n- verdict: {verdict}\n")
                self.assertEqual(out, {"result": "done", "verdict": verdict, "elapsed_seconds": 0})

    def test_stalled(self):
        self.assertEqual(self.watch(terminal(quiet=60))["result"], "stalled")

    def test_timeout(self):
        busy = [terminal(at=15 * n) for n in range(9)]
        out = self.watch(*busy, max_minutes=2)
        self.assertEqual(out, {"result": "timeout", "verdict": None, "elapsed_seconds": 120})

    def test_error_after_three_failures_in_a_row(self):
        out = self.watch(BROKEN)
        self.assertEqual(out, {"result": "error", "verdict": None, "elapsed_seconds": 30,
                               "error": "runtime_unavailable"})
        self.assertEqual(len(self.calls()), 3)


class Waiting(Monitor):
    def test_a_fresh_verdict_waits_until_the_terminal_is_quiet(self):
        out = self.watch(terminal(quiet=14), terminal(quiet=15, at=15), report="verdict: pass")
        self.assertEqual((out["result"], out["elapsed_seconds"]), ("done", 15))

    def test_silence_without_a_verdict_is_not_stalled_before_its_limit(self):
        out = self.watch(terminal(quiet=59), terminal(quiet=60, at=15))
        self.assertEqual((out["result"], out["elapsed_seconds"]), ("stalled", 15))

    def test_a_report_written_while_waiting_is_seen(self):
        out = self.watch(terminal(), terminal(quiet=15, at=15),
                         on_sleep=lambda: self.report.write_text("verdict: fail"))
        self.assertEqual((out["result"], out["verdict"]), ("done", "fail"))

    def test_the_last_wait_does_not_go_past_the_maximum(self):
        self.watch(terminal(), terminal(at=15), terminal(at=20), max_minutes=1 / 3)
        self.assertEqual([round(s) for s in self.sleeps], [15, 5])

    def test_limits_are_configurable(self):
        self.assertEqual(self.watch(terminal(quiet=5), stalled_quiet=5.0)["result"], "stalled")
        self.assertEqual(self.watch(terminal(quiet=5), report="verdict: pass", done_quiet=5.0)["result"], "done")


class FirstMatch(Monitor):
    def test_closed_wins_over_a_finished_report(self):
        out = self.watch(STALE, report="verdict: pass")
        self.assertEqual((out["result"], out["verdict"]), ("closed", "pass"))

    def test_needs_user_wins_over_a_finished_report(self):
        out = self.watch(terminal(quiet=300, wait={"kind": "question"}), report="verdict: pass")
        self.assertEqual((out["result"], out["verdict"]), ("needs_user", "pass"))

    def test_done_wins_over_stalled(self):
        self.assertEqual(self.watch(terminal(quiet=300), report="verdict: pass")["result"], "done")

    def test_a_verdict_is_never_stalled(self):
        out = self.watch(terminal(quiet=60), report="verdict: pass", done_quiet=120.0, max_minutes=0)
        self.assertEqual((out["result"], out["verdict"]), ("timeout", "pass"))

    def test_every_other_result_wins_over_timeout(self):
        for response, report, expected in (
                (STALE, "", "closed"), (terminal(wait={}), "", "needs_user"),
                (terminal(quiet=60), "verdict: pass", "done"), (terminal(quiet=60), "", "stalled")):
            with self.subTest(expected):
                self.assertEqual(self.watch(response, report=report, max_minutes=0)["result"], expected)


class Failures(Monitor):
    def test_a_good_answer_resets_the_count(self):
        out = self.watch(BROKEN, BROKEN, terminal(at=30), BROKEN, BROKEN, terminal(quiet=60, at=75))
        self.assertEqual((out["result"], out["elapsed_seconds"]), ("stalled", 75))
        self.assertNotIn("error", out)

    def test_answers_that_cannot_be_read_count_as_failures(self):
        for response in ("", "not json", "[]", {"ok": True}, {"ok": True, "result": {"terminal": {}}}, {"ok": False},
                         {"ok": True, "result": {"terminal": {"agentWait": None, "lastOutputAt": None}}}):
            with self.subTest(response):
                (self.root / "calls").unlink(missing_ok=True)
                out = self.watch(response)
                self.assertEqual(out["result"], "error")
                self.assertEqual(len(self.calls()), 3)

    def test_a_missing_binary_is_an_error_result(self):
        out = self.watch(terminal(), orca=str(self.root / "missing"))
        self.assertEqual(out["result"], "error")
        self.assertIn("missing", out["error"])

    def test_a_query_that_hangs_counts_as_a_failure(self):
        hang = subprocess.TimeoutExpired("orca", 30)
        with mock.patch.object(monitor.subprocess, "run", side_effect=hang):
            self.assertEqual(self.watch(terminal())["result"], "error")


class VerdictLine(Monitor):
    def read(self, text):
        self.report.write_text(text)
        return monitor.read_verdict(self.report)

    def test_accepted_forms(self):
        for line in ("verdict: pass", "- verdict: pass", "* verdict: pass", "+ verdict: pass", "  - Verdict: PASS",
                     "VERDICT : pass", "**Verdict:** pass", "**verdict**: pass", "- **Verdict**: `pass`",
                     "* **Verdict:** **pass**", "_verdict_: _pass_", "**verdict: pass**", "verdict:pass", "verdict: pass."):
            with self.subTest(line):
                self.assertEqual(self.read(f"# Report\n{line}\ntext\n"), ("pass", None))

    def test_the_underscores_of_the_value_are_kept(self):
        self.assertEqual(self.read("- **verdict:** _pass_with_warnings_"), ("pass_with_warnings", None))

    def test_other_values_are_reported_but_are_not_a_verdict(self):
        for line in ("verdict: approved", "verdict:", "- verdict: pass | pass_with_warnings | fail",
                     "verdict: pass with warnings", "verdict: pass, with notes"):
            with self.subTest(line):
                self.assertEqual(self.read(line), (None, line))

    def test_text_that_only_mentions_the_word(self):
        for line in ("## Verdict Rationale", "The verdict: pass", "verdicts: pass", "final verdict is pass", ""):
            with self.subTest(line):
                self.assertEqual(self.read(line), (None, None))

    def test_a_valid_line_wins_over_an_invalid_one(self):
        self.assertEqual(self.read("verdict: pending\nverdict: fail\nverdict: pass\n"), ("fail", None))

    def test_a_report_that_cannot_be_read_has_no_verdict(self):
        self.assertEqual(monitor.read_verdict(self.root / "missing.md"), (None, None))
        self.assertEqual(monitor.read_verdict(self.root), (None, None))

    def test_an_invalid_value_ends_as_stalled_and_shows_the_line(self):
        out = self.watch(terminal(quiet=60), report="- verdict: approved\n")
        self.assertEqual(out, {"result": "stalled", "verdict": None, "elapsed_seconds": 0,
                               "invalid_verdict": "- verdict: approved"})


class CommandLine(Monitor):
    def run_script(self, *extra):
        return subprocess.run([sys.executable, str(SCRIPT), "--orca", str(self.orca), "--terminal", "term_1",
                               "--report", str(self.report), *extra], capture_output=True, text=True)

    def test_prints_one_json_line_and_exits_with_zero(self):
        self.report.write_text("verdict: fail\n")
        self.respond({"ok": True, "result": {"terminal": {"agentWait": None, "lastOutputAt": 0}}})
        proc = self.run_script()
        self.assertEqual((proc.returncode, proc.stderr, proc.stdout.count("\n")), (0, "", 1))
        self.assertEqual(json.loads(proc.stdout), {"result": "done", "verdict": "fail", "elapsed_seconds": 0})

    def test_a_bad_result_also_exits_with_zero(self):
        self.respond(BROKEN)
        proc = self.run_script("--interval", "0")
        self.assertEqual((proc.returncode, json.loads(proc.stdout)["result"]), (0, "error"))

    def test_usage_errors_exit_with_two(self):
        for extra in (["--interval", "-1"], ["--max-minutes", "soon"], ["--max-minutes", "nan"], ["--unknown"]):
            with self.subTest(extra):
                proc = self.run_script(*extra)
                self.assertEqual((proc.returncode, proc.stdout), (2, ""))

    def test_the_help_explains_how_to_run_it_in_the_foreground(self):
        self.assertIn("foreground", self.run_script("--help").stdout)


if __name__ == "__main__":
    unittest.main()
