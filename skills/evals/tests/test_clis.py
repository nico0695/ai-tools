import json
import tempfile
import unittest
from pathlib import Path

from lib import clis

CLAUDE = [
    {"type": "system", "subtype": "init", "session_id": "s1", "model": "claude-x"},
    {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Skill", "input": {"skill": "demo"}}]}},
    {"type": "assistant", "message": {"content": [
        {"type": "tool_use", "name": "Bash", "input": {"command": "git status"}}]}},
    {"type": "result", "result": "done", "is_error": False, "total_cost_usd": 0.1, "usage": {"input_tokens": 3}},
]
CODEX = [
    {"type": "thread.started", "thread_id": "t1"},
    {"type": "item.started", "item": {"type": "command_execution", "command": "git status"}},
    {"type": "item.completed", "item": {"type": "command_execution",
                                        "command": "/bin/zsh -lc 'cat .agents/skills/demo/SKILL.md'"}},
    {"type": "item.completed", "item": {"type": "agent_message", "text": "done"}},
    {"type": "turn.completed", "usage": {"input_tokens": 3}},
]
OPENCODE = [
    {"type": "tool_use", "sessionID": "o1", "part": {"type": "tool", "tool": "skill",
                                                     "state": {"input": {"name": "demo"}}}},
    {"type": "tool_use", "sessionID": "o1", "part": {"type": "tool", "tool": "bash",
                                                     "state": {"input": {"command": "git status"}}}},
    {"type": "text", "sessionID": "o1", "part": {"type": "text", "messageID": "m1", "text": "thinking"}},
    {"type": "text", "sessionID": "o1", "part": {"type": "text", "messageID": "m2", "text": "done"}},
    {"type": "step_finish", "sessionID": "o1", "part": {"type": "step-finish", "cost": 0.5, "tokens": {"input": 3}}},
]
NONE = Path("/nonexistent")


class Traces(unittest.TestCase):
    def test_each_cli(self):
        for cli, events, session in (("claude", CLAUDE, "s1"), ("codex", CODEX, "t1"), ("opencode", OPENCODE, "o1")):
            with self.subTest(cli):
                self.assertEqual(clis.final_text(cli, events, NONE), "done")
                self.assertEqual(clis.session_id(cli, events), session)
                self.assertEqual(clis.loaded_skills(cli, events), ["demo"])
                self.assertEqual(len(clis.shell_commands(cli, events)), 1)
                self.assertIsNone(clis.failed(cli, events))
        self.assertEqual(clis.usage("claude", CLAUDE)["cost_usd"], 0.1)
        self.assertEqual(clis.usage("opencode", OPENCODE)["cost_usd"], 0.5)
        self.assertEqual(clis.model_id({"model": "sonnet"}, CLAUDE), "claude-x")

    def test_session_cost(self):
        rows = [{"cost_usd": 0.1}, {"cost_usd": 0.3}]
        self.assertEqual(clis.session_cost("claude", rows), 0.3)
        self.assertAlmostEqual(clis.session_cost("opencode", rows), 0.4)
        self.assertIsNone(clis.session_cost("codex", [{"cost_usd": None}]))

    def test_reported_failure(self):
        self.assertIn("limit", clis.failed("claude", [{"type": "result", "is_error": True, "result": "limit"}]))
        self.assertIn("boom", clis.failed("codex", [{"type": "turn.failed", "error": {"message": "boom"}}]))

    def test_codex_command(self):
        cfg = {"cli": "codex", "model": "m", "effort": "medium"}
        first = clis.command(cfg, Path("/w"), Path("/r"), "hi", Path("/last"), True)
        again = clis.command(cfg, Path("/w"), Path("/r"), "hi", Path("/last"), True, "t1")
        self.assertIn('sandbox_workspace_write.writable_roots=["/w/.git", "/r"]', first)
        self.assertNotIn("--ephemeral", first)
        self.assertEqual(again[:3], ["codex", "exec", "resume"])
        self.assertEqual(again[-2:], ["t1", "hi"])
        self.assertIn("--ephemeral", clis.command(cfg, Path("/w"), None, "hi", Path("/last"), False))

    def test_timeout_keeps_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, out, _ = clis.execute(["sh", "-c", "echo started; sleep 30"], Path(tmp), {"PATH": "/bin:/usr/bin"}, 1)
        self.assertEqual((code, out), (124, "started\n"))

    def test_bad_lines_are_skipped(self):
        self.assertEqual(clis.parse_events("noise\n" + json.dumps({"a": 1}) + "\n[1]"), [{"a": 1}])


if __name__ == "__main__":
    unittest.main()
