"""The test project and its checks. No model calls."""

import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import project
import run

FIXTURE = run.FIXTURES / "inventory"
CASES = {case["id"]: case for case in run.read(run.HERE / "cases.json")["cases"]}
CONTROL = run.read(run.HERE / "matrix.json")["control"]["ref"]
STATE = "sdd-lite/openspec/changes/low-stock-limit/state.yaml"


def build(test, case="P1", ref=None):
    tmp = tempfile.mkdtemp(prefix="sddl-eval-test-")
    test.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
    return project.build(FIXTURE, CASES[case], Path(tmp).resolve(), ref)


def git(work, *args):
    return project.repos.git(work, *args).splitlines()


class ProjectTest(unittest.TestCase):
    def setUp(self):
        self.work = build(self)

    def test_is_sound(self):
        self.assertEqual(project.verify(self.work), [])

    def test_package_keeps_underscore_folders(self):
        self.assertTrue((self.work / "sdd-lite/skills/_shared/sddl-flow-contract.md").is_file())

    def test_wrappers_are_committed_and_the_package_stays_out_of_git(self):
        tracked = git(self.work, "ls-files")
        self.assertIn("CLAUDE.md", tracked)
        self.assertIn("AGENTS.md", tracked)
        self.assertFalse([path for path in tracked if path.startswith("sdd-lite/")])
        self.assertEqual(git(self.work, "status", "--porcelain"), [" M src/report.js", " M test/report.test.js"])

    def test_skills_resolve_for_both_hosts(self):
        for folder in (".claude/skills", ".agents/skills"):
            self.assertTrue((self.work / folder / "sddl-proposal" / "SKILL.md").is_file(), folder)

    def test_agents_point_to_the_installed_package(self):
        for path in (".claude/agents/sddl-framer.md", ".codex/agents/sddl-framer.toml"):
            self.assertIn("sdd-lite/skills/sddl-proposal/SKILL.md", (self.work / path).read_text(encoding="utf-8"))

    def test_catalog_drops_the_empty_conventions_section(self):
        text = (self.work / "sdd-lite/skill-catalog.md").read_text(encoding="utf-8")
        self.assertNotIn("project_conventions", text)
        self.assertNotIn("\n- \n", text)
        self.assertIn("### risk_zones", text)

    def test_seeded_change_waits_for_the_user(self):
        state = project.load_yaml(self.work / STATE)
        review = [c for c in state["checkpoints"] if c["type"] == "final_review"]
        self.assertEqual(state["lifecycle_status"], "reviewing")
        self.assertEqual(state["qa_summary"]["verdict"], "pass_with_warnings")
        self.assertEqual(len(review), 1)
        self.assertNotIn("response", review[0])
        self.assertNotIn("resolved_at", review[0])
        self.assertIsInstance(state["created_at"], str)


class ProfilesTest(unittest.TestCase):
    def test_worker_model_follows_the_case(self):
        work = build(self, "P2")
        self.assertEqual(project.verify(work), [])
        claude = (work / ".claude/agents/sddl-framer.md").read_text(encoding="utf-8")
        codex = (work / ".codex/agents/sddl-framer.toml").read_text(encoding="utf-8")
        self.assertIn("\nmodel: haiku\neffort: low\n", claude)
        self.assertIn('\nmodel = "gpt-6-luna"\nmodel_reasoning_effort = "low"\n', codex)
        config = project.load_yaml(work / "sdd-lite/openspec/config.yaml")
        self.assertEqual(config["execution_profiles"]["sddl-framer"]["claude"], {"model": "haiku", "effort": "low"})

    def test_other_agents_keep_their_defaults(self):
        work = build(self, "P2")
        self.assertIn("\nmodel: sonnet\n", (work / ".claude/agents/sddl-executor.md").read_text(encoding="utf-8"))
        self.assertNotIn("execution_profiles", (build(self, "P1") / "sdd-lite/openspec/config.yaml").read_text(encoding="utf-8"))

    def test_unknown_field_is_rejected(self):
        with self.assertRaises(ValueError):
            project.override("name: x\n", "claude", {"model": "haiku"})


class ControlTest(unittest.TestCase):
    def setUp(self):
        known = subprocess.run(["git", "-C", str(project.CATALOG), "cat-file", "-e", CONTROL + "^{commit}"],
                               capture_output=True)
        if known.returncode:
            self.skipTest("the control commit is not in this clone")
        self.work = build(self, ref=CONTROL)

    def test_is_sound(self):
        self.assertEqual(project.verify(self.work), [])

    def test_is_the_release_the_matrix_names(self):
        changelog = (self.work / "sdd-lite/CHANGELOG.md").read_text(encoding="utf-8")
        release = re.search(r"^## (\S+)", changelog, re.M).group(1)
        self.assertEqual(release, run.read(run.HERE / "matrix.json")["control"]["label"])
        self.assertNotEqual(release, run.package_version())


class VerifyTest(unittest.TestCase):
    """Each defect must be reported: a check that cannot fail proves nothing."""

    def errors(self, damage):
        work = build(self)
        damage(work)
        return "\n".join(project.verify(work))

    def edit(self, rel, old, new):
        def damage(work):
            text = (work / rel).read_text(encoding="utf-8")
            self.assertIn(old, text)
            (work / rel).write_text(text.replace(old, new, 1), encoding="utf-8")
        return damage

    def test_state_without_a_required_key(self):
        self.assertIn("'mode' is a required property", self.errors(self.edit(STATE, "mode: lite\n", "")))

    def test_state_with_an_unknown_lifecycle(self):
        found = self.errors(self.edit(STATE, "lifecycle_status: reviewing", "lifecycle_status: closed"))
        self.assertIn("low-stock-limit/state.yaml", found)
        self.assertIn("lifecycle_status", found)

    def test_state_that_does_not_parse(self):
        self.assertIn("does not parse", self.errors(self.edit(STATE, "checkpoints:\n", "checkpoints: [\n")))

    def test_config_that_breaks_its_schema(self):
        found = self.errors(self.edit("sdd-lite/openspec/config.yaml", "  package_root: sdd-lite\n", ""))
        self.assertIn("config.yaml", found)

    def test_missing_bootstrap_file(self):
        self.assertIn("missing sdd-lite/project-context.md",
                      self.errors(lambda work: (work / "sdd-lite/project-context.md").unlink()))

    def test_wrapper_without_its_block(self):
        self.assertIn("AGENTS.md: no sdd-lite wrapper block",
                      self.errors(lambda work: (work / "AGENTS.md").write_text("# Agents\n", encoding="utf-8")))

    def test_unresolved_placeholder(self):
        found = self.errors(self.edit(".claude/agents/sddl-qa.md", "sdd-lite/skills", "<package-root>/skills"))
        self.assertIn("unresolved placeholder in .claude/agents/sddl-qa.md", found)

    def test_broken_skill_link(self):
        found = self.errors(lambda work: shutil.rmtree(work / "sdd-lite/skills/sddl-plan"))
        self.assertIn("broken ['sddl-plan']", found)

    def test_package_visible_to_git(self):
        exclude = ".git/info/exclude"
        self.assertIn("Git shows files", self.errors(self.edit(exclude, "/sdd-lite/\n", "")))


class CasesTest(unittest.TestCase):
    def test_cases_are_valid(self):
        self.assertEqual(run.validate(list(CASES.values())), [])

    def test_package_files_cannot_enter_through_a_repository_layer(self):
        case = dict(CASES["P2"], repo=[{"layer": "review"}])
        self.assertIn("P2: layer review mixes project files with sdd-lite/ files", run.validate([case]))

    def test_unknown_layer_and_step(self):
        case = dict(CASES["P2"], repo=[{"layer": "nowhere"}, {"rebase": "main"}], state=["gone"])
        found = run.validate([case])
        self.assertIn("P2: missing layer nowhere", found)
        self.assertIn("P2: missing layer gone", found)
        self.assertIn("P2: invalid repo step {'rebase': 'main'}", found)

    @unittest.skipUnless(shutil.which("node"), "needs Node")
    def test_only_the_planted_test_fails(self):
        self.assertEqual(run.failing_tests(build(self, "P1")), [])
        self.assertEqual(run.failing_tests(build(self, "P2")), [])
        self.assertEqual(run.failing_tests(build(self, "P4")), CASES["P4"]["tests_fail"])


if __name__ == "__main__":
    unittest.main()
