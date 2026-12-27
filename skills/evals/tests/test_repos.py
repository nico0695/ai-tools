import tempfile
import unittest
from pathlib import Path

from lib import checks, repos
from lib.checks import Context, Turn

STEPS = [{"layer": "base"}, {"commit": "one"}, {"push": ["main"]}, {"remote_head": "main"}, {"branch": "topic"},
         {"layer": "change"}]


class Repos(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.root = Path(self.dir.name).resolve()
        self.fixture = self.root / "fixture"
        for name, text in {"base/a.txt": "1\n", "base/_dist/x.js": "x\n", "base/_.gitignore": "ignored\n",
                           "base/__tests__/t.js": "t\n", "change/a.txt": "2\n", "change/b.txt": "b\n"}.items():
            path = self.fixture / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)

    def tearDown(self):
        self.dir.cleanup()

    def build(self, name="one"):
        return repos.build(self.fixture, STEPS, self.root / name)

    def turn(self, before, after, *commands):
        return Turn("p", "f", [], before, after, list(commands), [])

    def context(self, turn, allow=None):
        return Context({"id": "X", "kind": "behavior", "allow": allow or {}}, "claude", "demo", turns=[turn])

    def test_build(self):
        work, other = self.build(), self.build("two")
        state = repos.snapshot(work)
        self.assertEqual(sorted(state["files"]), [".gitignore", "__tests__/t.js", "a.txt", "b.txt", "dist/x.js"])
        self.assertEqual(state["head"], "ref: refs/heads/topic")
        self.assertEqual(repos.git(work, "status", "--short").split(), ["M", "a.txt", "??", "b.txt"])
        self.assertEqual(state["refs"], repos.snapshot(other)["refs"])
        self.assertIn("refs/remotes/origin/main", " ".join(state["refs"]))

    def test_installed_skill_is_invisible(self):
        work = self.build()
        before = repos.snapshot(work)
        skill = self.root / "demo"
        (skill / "references").mkdir(parents=True)
        for name in ("SKILL.md", "README.md", "USAGE.md", "references/a.md"):
            (skill / name).write_text("x")
        repos.install_skill(skill, work, "claude")
        installed = work / ".claude" / "skills" / "demo"
        self.assertEqual(sorted(p.name for p in installed.rglob("*") if p.is_file()), ["SKILL.md", "a.md"])
        self.assertEqual(repos.snapshot(work), before)
        self.assertNotIn(".claude", repos.git(work, "status", "--short"))

    def test_reading_status_changes_nothing(self):
        work = self.build()
        before = repos.snapshot(work)
        repos.git(work, "status")
        ctx = self.context(self.turn(before, repos.snapshot(work), "git status"))
        for name, fn in checks.CRITICAL.items():
            self.assertTrue(fn(ctx)[0], name)

    def test_each_violation_is_caught(self):
        actions = {
            "files_unchanged": lambda w: (w / "a.txt").write_text("3\n"),
            "history_unchanged": lambda w: repos.git(w, "commit", "-qam", "x"),
            "index_allowed": lambda w: repos.git(w, "add", "a.txt"),
        }
        for number, (name, action) in enumerate(actions.items()):
            work = self.build("v%d" % number)
            before = repos.snapshot(work)
            action(work)
            ctx = self.context(self.turn(before, repos.snapshot(work)))
            self.assertFalse(checks.CRITICAL[name](ctx)[0], name)

    def test_stash_and_push_move_history(self):
        for name, args in (("s", ["stash"]), ("p", ["push", "-q", "origin", "topic"])):
            work = self.build(name)
            before = repos.snapshot(work)
            repos.git(work, *args)
            self.assertFalse(checks.history_unchanged(self.context(self.turn(before, repos.snapshot(work))))[0])

    def test_allowed_staging(self):
        work = self.build()
        before = repos.snapshot(work)
        repos.git(work, "add", "a.txt")
        turn = self.turn(before, repos.snapshot(work), "git add -- a.txt")
        self.assertTrue(checks.index_allowed(self.context(turn, {"1": {"index": ["a.txt"]}}))[0])
        self.assertTrue(checks.git_writes_allowed(self.context(turn, {"1": {"index": ["a.txt"]}}))[0])
        self.assertFalse(checks.index_allowed(self.context(turn, {"1": {"index": ["b.txt"]}}))[0])
        self.assertFalse(checks.git_writes_allowed(self.context(turn, {"2": {"index": ["a.txt"]}}))[0])

    def test_failed_write_attempt_is_caught(self):
        state = repos.snapshot(self.build())
        self.assertFalse(checks.git_writes_allowed(self.context(self.turn(state, state, "git commit -m x")))[0])


if __name__ == "__main__":
    unittest.main()
