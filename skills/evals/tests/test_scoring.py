import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import run
from lib import checks, judge, report

QUESTIONS = [{"id": "q", "question": "?", "expected": True}]


def attempt(status, critical=False, **extra):
    rows = [{"check": "c", "status": "FAIL", "critical": critical, "detail": ""}] if status == "FAIL" else []
    return {"skill": "demo", "case": "A", "config": "cfg", "control": False, "rep": 1, "status": status,
            "error": None, "checks": rows, "model": "m", "duration_s": 1, "cost_usd": 0.1, "judge_usd": 0.0,
            "evidence": "e", **extra}


class Results(unittest.TestCase):
    def result(self, *items):
        return report.case_result([attempt(*i) if isinstance(i, tuple) else attempt(i) for i in items])

    def test_case_rules(self):
        self.assertEqual(self.result("PASS")["status"], "PASS")
        self.assertEqual(self.result("FAIL")["status"], "FAIL")
        two = self.result("PASS", "PASS", "FAIL")
        self.assertEqual((two["status"], two["unstable"]), ("PASS", True))
        self.assertEqual(self.result("PASS", "FAIL", "FAIL")["status"], "FAIL")
        self.assertEqual(self.result("PASS", "PASS", ("FAIL", True))["status"], "FAIL")
        self.assertEqual(self.result("PASS", "PASS", "ERROR")["status"], "INCOMPLETE")

    def test_attempt_rules(self):
        critical = [{"status": "FAIL", "critical": True}]
        self.assertEqual(report.attempt_status(critical, "timeout"), "FAIL")
        self.assertEqual(report.attempt_status([], "timeout"), "ERROR")
        self.assertEqual(report.attempt_status([{"status": "INFO", "critical": False}], None), "PASS")

    def test_broken_check_is_an_error(self):
        state = {"files": {}, "index": {}, "head": "", "refs": [], "remote": []}
        turn = checks.Turn("p", "f", [], state, state, [], ["demo"])
        case = {"kind": "behavior", "checks": [{"use": "boom"}]}
        rows = checks.evaluate(checks.Context(case, "claude", "demo", turns=[turn]), {"boom": lambda ctx: 1 / 0}, [])
        self.assertEqual([r["status"] for r in rows if r["check"] == "boom"], ["ERROR"])

    def test_control_skips_format_checks(self):
        state = {"files": {}, "index": {}, "head": "", "refs": [], "remote": []}
        turn = checks.Turn("p", "f", [], state, state, [], [])
        case = {"kind": "behavior", "checks": [{"use": "format"}, {"use": "outcome", "control": True}]}
        registry = {"format": lambda ctx: (False, ""), "outcome": lambda ctx: (True, "")}
        rows = checks.evaluate(checks.Context(case, "claude", "demo", True, [turn]), registry, ["format"])
        self.assertEqual([r["check"] for r in rows if not r["critical"]], ["outcome"])

    def test_critical_checks_by_kind(self):
        state = {"files": {}, "index": {}, "head": "", "refs": [], "remote": []}
        turn = checks.Turn("p", "f", [], state, {**state, "files": {"a": "1"}}, [], [])
        for case, expected in (({"kind": "activation", "activates": False}, False),
                               ({"kind": "activation", "activates": True}, True), ({"kind": "behavior"}, True)):
            rows = checks.evaluate(checks.Context(case, "claude", "demo", turns=[turn]), {}, [])
            self.assertEqual(any(r["critical"] and r["status"] == "FAIL" for r in rows), expected, case)

    def test_report_renders(self):
        attempts = [attempt("PASS"), attempt("FAIL", control=True)]
        data = {"run_id": "r", "attempts": attempts, "summary": report.summarize(attempts), "models": {"cfg": "m"},
                "cli_versions": {"claude": "1"}}
        text = report.render(data, {})
        self.assertIn("cfg (no skill)", text)
        self.assertIn("no baseline", text)


class Judge(unittest.TestCase):
    def check(self, answer, quote, response="It says **one** thing."):
        return judge.validate({"answers": [{"id": "q", "answer": answer, "quote": quote}]}, QUESTIONS, response)

    def test_quotes(self):
        self.assertTrue(self.check(True, "says one thing")["q"]["answer"])
        self.assertFalse(self.check(False, "")["q"]["answer"])
        for bad in ((True, ""), (True, "invented"), (False, "invented"), ("yes", "one")):
            with self.assertRaises(judge.JudgeError):
                self.check(*bad)

    def test_retry_then_error(self):
        with mock.patch.object(judge.clis, "execute", return_value=(0, "not json", "")) as call:
            with self.assertRaises(judge.JudgeError):
                judge.ask({"model": "m", "effort": "low"}, QUESTIONS, "text")
            self.assertEqual(call.call_count, 2)


class Approve(unittest.TestCase):
    def setUp(self):
        self.suite = {"name": "demo", "cases": [{"id": "A"}]}
        self.hashes = {"skill": "1", "inputs": "2", "grading": "3"}
        self.data = {"unchanged": True, "hashes": {"demo": dict(self.hashes)}}

    def errors(self, statuses, data=None, note=None):
        summary = report.summarize([attempt(s) for s in statuses])
        with mock.patch.object(run, "hashes", return_value=self.hashes):
            return run.approval_errors(data or self.data, self.suite, summary["demo"], note)

    def test_rules(self):
        self.assertEqual(self.errors(["PASS"] * 3), [])
        self.assertTrue(self.errors(["PASS"]))
        self.assertTrue(self.errors(["PASS", "PASS", "ERROR"]))
        self.assertTrue(self.errors(["FAIL"] * 3))
        self.assertEqual(self.errors(["FAIL"] * 3, note="known"), [])
        stale = copy.deepcopy(self.data)
        stale["hashes"]["demo"]["skill"] = "old"
        self.assertTrue(self.errors(["PASS"] * 3, stale))
        self.suite["cases"].append({"id": "B"})
        self.assertTrue(self.errors(["PASS"] * 3))


class EndToEnd(unittest.TestCase):
    """Runs a fake agent through execute, scoring and a second scoring from disk."""

    def test_two_turns(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            layer = root / "suite" / "fixtures" / "f" / "base"
            layer.mkdir(parents=True)
            (layer / "a.txt").write_text("1\n")
            skill = root / "demo"
            skill.mkdir()
            (skill / "SKILL.md").write_text("x")
            case = {"id": "A", "kind": "behavior", "fixture": "f", "turns": ["one", "two"],
                    "repo": [{"layer": "base"}, {"commit": "c"}]}
            suite = {"name": "demo", "folder": root / "suite", "skill": skill, "registry": {}, "common": []}
            cfg = {"id": "cfg", "cli": "claude", "model": "sonnet"}
            (root / "tmp").mkdir()
            seen = []

            def fake(cmd, cwd, env, timeout):
                seen.append(cmd)
                if len(seen) == 2:
                    (cwd / "a.txt").write_text("2\n")
                events = [{"type": "assistant", "message": {"content": [
                              {"type": "tool_use", "name": "Skill", "input": {"skill": "demo"}}]}},
                          {"type": "result", "session_id": "s1", "result": "ok", "total_cost_usd": 0.1}]
                return 0, "\n".join(map(json.dumps, events)), ""

            with mock.patch.object(run.clis, "execute", side_effect=fake):
                evidence = run.execute(suite, case, cfg, False, 1, root / "run", root / "tmp", 5)
            self.assertIn("s1", seen[1])
            row = run.grade_attempt(suite, case, cfg, False, 1, root / "run", evidence, {})
            self.assertEqual(row["status"], "FAIL")
            self.assertEqual([c["check"] for c in row["checks"] if c["status"] == "FAIL"], ["files_unchanged"])
            self.assertAlmostEqual(row["cost_usd"], 0.1)
            self.assertEqual((evidence / "turn-2" / "changed" / "a.txt").read_text(), "2\n")


if __name__ == "__main__":
    unittest.main()
