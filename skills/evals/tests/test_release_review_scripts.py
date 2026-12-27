"""The scripts bundled with release-review, run on a repository built for the purpose.

The repository holds the situations the scripts exist to tell apart:

- feature/a   squashed from a stale checkout: its second commit never got in
- feature/b   squashed whole; one of its files has a space in its name
- feature/e   squashed after the chain changed the same file
- feature/f   squashed with a line the branch later replaced; merged with a conflict
- feature/g   squashed twice, so the first squash is stale but nothing is missing
- feature/c   merged with a conflict resolved by dropping its change
- feature/d   branched from the release candidate and merged with an extra edit
- feature/h   removes a file the release changed; never merged
"""

import hashlib
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

from lib.repos import git_env

SCRIPTS = Path(__file__).resolve().parents[2] / "stable" / "release-review" / "scripts"
APP = "".join(f"const {name} = {value};\n" for name, value in [
    ("a", 1), ("b", 2), ("c", 3), ("d", 4), ("mode", '"base"'), ("f", 6), ("g", 7), ("h", 8), ("retries", 3),
    ("j", 10)])
UTIL = "export function base() {\n  return 1;\n}\n\n\n\n\n// end of util\n"


class Repo:
    def __init__(self, root: Path):
        self.root = root
        self.clock = datetime(2026, 1, 1, 10, 0)
        root.mkdir(parents=True)
        self.git("init", "-q", "-b", "main", ".")

    def git(self, *args: str, check: bool = True) -> str:
        stamp = self.clock.strftime("%Y-%m-%dT%H:%M:%S+00:00")
        env = {**git_env(), "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com", "GIT_COMMITTER_NAME": "t",
               "GIT_COMMITTER_EMAIL": "t@example.com", "GIT_AUTHOR_DATE": stamp, "GIT_COMMITTER_DATE": stamp}
        proc = subprocess.run(["git", "-C", str(self.root), *args], env=env, capture_output=True, text=True)
        if check and proc.returncode:
            raise AssertionError(f"git {' '.join(args)}: {proc.stderr}")
        return proc.stdout

    def write(self, name: str, text: str) -> None:
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def edit(self, name: str, old: str, new: str) -> None:
        text = (self.root / name).read_text()
        assert old in text, (name, old)
        self.write(name, text.replace(old, new))

    def commit(self, message: str) -> None:
        self.clock += timedelta(minutes=7)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)

    def branch(self, name: str, start: str) -> None:
        self.git("switch", "-q", "-c", name, start)

    def squash(self, ref: str, message: str, take: str = "", path: str = "") -> None:
        self.git("merge", "-q", "--squash", ref, check=not take)
        if take:
            self.git("checkout", "-q", f"--{take}", path)
        self.commit(message)

    def merge(self, ref: str, take: str = "", path: str = "") -> None:
        self.git("merge", "-q", "--no-ff", "--no-commit", ref, check=False)
        if take:
            self.git("checkout", "-q", f"--{take}", path)
        self.commit(f"Merge branch '{ref}'")


def build(root: Path) -> Repo:
    r = Repo(root)
    r.write("app.js", APP)
    r.write("util.js", UTIL)
    r.write("proto.js", 'export const MSG_PING = "ping";\nexport const MSG_PONG = "pong";\n')
    r.write("docs/my notes.md", "# Notes\n\nfirst note line\n")
    r.write("q.sql", "-- old header comment\nselect 1;\n")
    r.commit("chore: base")
    r.git("tag", "base")
    r.git("branch", "release/1.0")

    r.branch("feature/a", "base")
    r.write("a.js", 'export function alphaOne() { return "a1"; }\n')
    r.commit("feat(a): alpha one")
    r.write("a.js", 'export function alphaOne() { return "a1"; }\nexport function alphaTwo() { return "a2"; }\n')
    r.commit("feat(a): alpha two")
    r.git("switch", "-q", "release/1.0")
    r.squash("feature/a~1", "feat: alpha")

    r.branch("feature/b", "base")
    r.edit("proto.js", '"pong"', '"pong-v2"')
    r.commit("feat(b): pong v2")
    r.edit("docs/my notes.md", "first note line\n", "first note line\nsecond note line added by b\n")
    r.commit("docs(b): notes")
    r.git("switch", "-q", "release/1.0")
    r.squash("feature/b", "feat: proto pong v2")

    r.edit("app.js", "retries = 3", "retries = 5")
    r.commit("fix: networking retry")

    r.branch("feature/e", "base")
    r.edit("app.js", "const b = 2;", "const b = 22; // tuned by e")
    r.commit("feat(e): tune b")
    r.git("switch", "-q", "release/1.0")
    r.squash("feature/e", "feat: tune b")

    r.branch("feature/f", "base")
    r.edit("util.js", "}\n\n\n", '}\n\nexport const LEGACY_X = "x-value";\n')
    r.commit("feat(f): add X")
    r.git("switch", "-q", "release/1.0")
    r.squash("feature/f", "feat: f helper")
    r.git("switch", "-q", "feature/f")
    r.edit("util.js", 'export const LEGACY_X = "x-value";', 'export const MODERN_Y = "y-value";')
    r.commit("refactor(f): replace X with Y")

    r.branch("feature/g", "base")
    r.write("g.js", "export const gOne = 1;\n")
    r.commit("feat(g): one")
    r.git("switch", "-q", "release/1.0")
    r.squash("feature/g", "feat: g first half")
    r.git("switch", "-q", "feature/g")
    r.write("g.js", "export const gOne = 1;\nexport const gTwo = 2;\n")
    r.commit("feat(g): two")
    r.git("switch", "-q", "release/1.0")
    r.squash("feature/g", "feat: g second half", take="theirs", path="g.js")

    # A removed line that starts with "-- " reads as "--- " in a diff, like a file header.
    r.edit("q.sql", "select 1;\n", "select legacy_column from t;\nselect 1;\n")
    r.commit("feat: legacy query")
    r.write("q.sql", "select 1;\n")
    r.commit("chore: drop legacy query")

    r.edit("app.js", 'mode = "base"', 'mode = "release-mode"')
    r.commit("feat: release mode")

    r.branch("feature/c", "base")
    r.edit("app.js", 'mode = "base"', 'mode = "c-mode-from-feature"')
    r.write("c.js", 'export const cHelper = () => "c";\n')
    r.commit("feat(c): c mode")

    r.branch("feature/h", "base")
    r.git("rm", "-q", "proto.js")
    r.commit("refactor(h): drop proto")

    r.branch("rc/1.0", "release/1.0")
    r.merge("feature/c", take="ours", path="app.js")
    r.merge("feature/f", take="theirs", path="util.js")

    r.branch("feature/d", "rc/1.0")
    r.write("d.js", 'export const dFeature = true;\nconsole.log("[DIAG] probe d one");\nconsole.log("[DIAG] probe d two");\n')
    r.commit("wip: probe d")
    r.edit("d.js", 'console.log("[DIAG] probe d two");\n', "")
    r.commit("chore(d): drop a probe")
    r.git("switch", "-q", "rc/1.0")
    r.write("rc.txt", "direct on rc\n")
    r.commit("chore: rc marker")
    r.git("merge", "-q", "--no-ff", "--no-commit", "feature/d")
    r.edit("app.js", "const j = 10;", "const j = 11; // slipped in the merge")
    r.commit("Merge branch 'feature/d'")
    return r


def state(repo: Path) -> str:
    """Everything a script could have disturbed: git's files, the refs and the working tree."""
    digest = hashlib.sha256()
    for path in sorted(p for p in repo.rglob("*") if p.is_file()):
        digest.update(str(path.relative_to(repo)).encode() + b"\0" + path.read_bytes())
    return digest.hexdigest()


class ReleaseReviewScripts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        version = subprocess.run(["git", "version"], capture_output=True, text=True).stdout.split()[2].split(".")
        if (int(version[0]), int(version[1])) < (2, 36):
            raise unittest.SkipTest("--remerge-diff needs git 2.36 or later")
        cls.dir = tempfile.TemporaryDirectory()
        cls.repo = build(Path(cls.dir.name).resolve() / "repo").root

    @classmethod
    def tearDownClass(cls):
        cls.dir.cleanup()

    def run_script(self, name: str, *args: str, code: int = 0) -> str:
        proc = subprocess.run([sys.executable, str(SCRIPTS / name), "--repo", str(self.repo), *args], env=git_env(),
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, code, proc.stderr)
        return proc.stdout

    def rows(self, name: str, *args: str):
        lines = self.run_script(name, "--format", "tsv", *args).splitlines()
        header = lines[0].split("\t")
        return [dict(zip(header, line.split("\t"))) for line in lines[1:]]

    def lost(self, *args: str):
        rows = self.rows("lost_lines.py", "--base", "base", "--target", "rc/1.0", *args)
        return {kind: [(r["path"], r["detail"]) for r in rows if r["kind"] == kind] for kind in ("unexplained", "parallel")}

    def test_remerge_table(self):
        rows = {r["subject"]: r for r in self.rows("remerge_table.py", "--base", "base", "--target", "rc/1.0")}
        self.assertEqual({s: r["verdict"] for s, r in rows.items()},
                         {"Merge branch 'feature/c'": "resolved", "Merge branch 'feature/f'": "resolved",
                          "Merge branch 'feature/d'": "edited"})
        self.assertEqual(rows["Merge branch 'feature/c'"]["conflict_files"], "app.js")
        self.assertEqual(rows["Merge branch 'feature/d'"]["remerge_files"], "app.js")

    def test_lost_lines(self):
        lost = self.lost()
        # The line the merge of feature/c dropped is the only one nobody removed on purpose. Neither the
        # file with a space in its name nor the line removed next to a "-- comment" belongs here.
        self.assertEqual(lost["unexplained"], [("app.js", 'const mode = "c-mode-from-feature";')])
        self.assertEqual([path for path, _ in lost["parallel"]], ["util.js"])
        self.assertIn("LEGACY_X", lost["parallel"][0][1])

    def test_lost_lines_with_a_pathspec_keeps_the_discarded_side(self):
        self.assertEqual(self.lost("--", "app.js")["unexplained"], [("app.js", 'const mode = "c-mode-from-feature";')])

    def test_squash_sources(self):
        args = ("squash_sources.py", "--base", "base", "--chain", "release/1.0")
        rows = {r["squash_subject"]: r for r in self.rows(*args, "--target", "rc/1.0")}
        self.assertEqual({s: r["match"] for s, r in rows.items()},
                         {"feat: alpha": "exact", "feat: proto pong v2": "exact", "fix: networking retry": "none",
                          "feat: tune b": "none", "feat: f helper": "exact", "feat: g first half": "exact",
                          "feat: g second half": "exact", "feat: legacy query": "none",
                          "chore: drop legacy query": "none", "feat: release mode": "none"})
        self.assertEqual(rows["feat: alpha"]["source_subject"], "feat(a): alpha one")
        # Stale squash: one commit of the branch stayed out and its file differs from the target.
        self.assertEqual(rows["feat: alpha"]["after_source"], "feature/a:1:1")
        # Squashed twice: the branch kept going after the first source, but nothing is missing.
        self.assertEqual(rows["feat: g first half"]["after_source"], "feature/g:1:0")
        # The branch kept going and the target merged it. Branches that merged a source are not listed.
        for subject in ("feat: proto pong v2", "feat: f helper", "feat: g second half"):
            self.assertEqual(rows[subject]["after_source"], "", subject)
        # Against the release alone, that same branch still has a commit the release lacks.
        rows = {r["squash_subject"]: r for r in self.rows(*args)}
        self.assertEqual(rows["feat: f helper"]["after_source"], "feature/f:1:1")
        self.assertIn("`feature/a` +1 (1 file differs)", self.run_script(*args, "--target", "rc/1.0"))

    def test_pending_preview(self):
        rows = {r["branch"]: r for r in self.rows("pending_preview.py", "--into", "release/1.0", "--target", "rc/1.0")}
        self.assertEqual({b: (r["relation"], r["conflict_files"]) for b, r in rows.items()},
                         {"feature/d": ("contains_into", ""), "feature/f": ("diverged", "util.js"),
                          "feature/c": ("diverged", "app.js"), "rc/1.0": ("contains_into", "")})
        rows = {r["branch"]: r for r in self.rows("pending_preview.py", "--into", "release/1.0", "--branches",
                                                  "feature/a", "feature/e", "feature/h", "base")}
        self.assertEqual({b: (r["relation"], r["both_sides_files"], r["conflict_files"]) for b, r in rows.items()},
                         {"feature/a": ("diverged", "", "a.js"), "feature/e": ("diverged", "app.js", ""),
                          "feature/h": ("diverged", "", "proto.js"), "base": ("merged", "", "")})
        text = self.run_script("pending_preview.py", "--into", "release/1.0", "--branches", "feature/a", "feature/h")
        self.assertIn("`a.js` — conflict (added on both sides)", text)
        self.assertIn("`proto.js` — conflict (removed in the branch, changed on the other side)", text)

    def test_scripts_change_nothing(self):
        before, files = state(self.repo), sorted(p.name for p in SCRIPTS.iterdir())
        self.run_script("remerge_table.py", "--base", "base", "--target", "rc/1.0")
        self.run_script("lost_lines.py", "--base", "base", "--target", "rc/1.0")
        self.run_script("squash_sources.py", "--base", "base", "--chain", "release/1.0", "--target", "rc/1.0")
        self.run_script("pending_preview.py", "--into", "release/1.0", "--target", "rc/1.0")
        self.assertEqual(state(self.repo), before)
        self.assertEqual(sorted(p.name for p in SCRIPTS.iterdir()), files, "a script left a file in the skill folder")

    def test_unknown_ref_is_an_error(self):
        self.run_script("remerge_table.py", "--base", "nope", code=1)

    def test_git_wrapper_refuses_writes(self):
        code = ("import sys, _gitutil as g\n"
                "for args in (['commit', '-m', 'x'], ['merge-tree', 'release/1.0', 'feature/a'],\n"
                "             ['merge-tree', '--write-tree', 'base', 'release/1.0', 'feature/a'],\n"
                "             ['log', '--output=out.txt', '-1'], ['diff', '--output', 'out.txt', 'base', 'rc/1.0']):\n"
                "    try:\n"
                "        g.git(args, sys.argv[1])\n"
                "        print('ran', args)\n"
                "    except g.GitError:\n"
                "        pass\n"
                "print(g.is_ancestor('base', 'rc/1.0', sys.argv[1]), g.is_ancestor('rc/1.0', 'base', sys.argv[1]))\n")
        before = state(self.repo)
        proc = subprocess.run([sys.executable, "-B", "-c", code, str(self.repo)], cwd=SCRIPTS, env=git_env(),
                              capture_output=True, text=True)
        self.assertEqual(proc.stdout.strip(), "True False", proc.stderr)
        self.assertEqual(state(self.repo), before)


if __name__ == "__main__":
    unittest.main()
