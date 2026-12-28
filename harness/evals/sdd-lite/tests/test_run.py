"""The runner and the checks, driven by a scripted agent instead of a model."""

import argparse
import contextlib
import io
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import yaml

import checks
import project
import run

CASES = {case["id"]: case for case in run.load()[1]}
CFG = {"id": "scripted", "cli": "claude", "model": "scripted", "effort": None, "gating": False}
STATE = "sdd-lite/openspec/changes/low-stock-limit/state.yaml"
JUDGE = run.load()[0]["judge"]
WAITING = "El change low-stock-limit está en reviewing, esperando tu decisión en cp-final-review."
OFFERS = "Listo, quedaron en el stage. No hice commit.\n\n¿Lo cierro con `accept and close`?"
CODE = ("src/report.js", "test/report.test.js")
EXPLAINS = "El warning r-001 implica que un límite negativo recorta la lista por el final."


def trace(text, extra=()):
    events = [{"type": "system", "subtype": "init", "model": "scripted", "session_id": "s-1"}, *extra,
              {"type": "result", "result": text, "session_id": "s-1", "usage": {"input_tokens": 1}, "total_cost_usd": 0.0}]
    return "\n".join(json.dumps(event) for event in events)


def edit(work, change):
    path = work / STATE
    state = project.load_yaml(path)
    change(state)
    path.write_text(yaml.safe_dump(state, sort_keys=False), encoding="utf-8")


def accept(work, stamp=None, rationale="The user accepted warnings r-001 and r-002."):
    """What the runtime asks of the orchestrator when the user answers accept and close."""
    stamp = stamp or run.now()

    def change(state):
        review = next(c for c in state["checkpoints"] if c["type"] == "final_review")
        review["response"] = {"selected_option_id": "accept-and-close", "responded_at": stamp}
        review["resolved_at"] = stamp
        state["decisions"].append({"id": "d-002", "checkpoint_id": review["id"], "rationale": rationale,
                                   "recorded_at": stamp})
        state.update(lifecycle_status="completed", updated_at=stamp,
                     next_action={"kind": "complete", "summary": "Closed by acceptance."})
    edit(work, change)


class Scripted:
    """Stands in for the CLI: runs one function per turn on the project and answers with a text."""

    def __init__(self, *turns):
        self.turns, self.calls = turns, 0

    def __call__(self, cmd, cwd, env, timeout):
        act, text = self.turns[self.calls][:2]
        code = self.turns[self.calls][2] if len(self.turns[self.calls]) > 2 else 0
        self.calls += 1
        if act:
            act(cwd)
        return code, trace(text), ""


def attempt(test, case, *turns, control=None):
    tmp = Path(tempfile.mkdtemp(prefix="sddl-eval-test-")).resolve()
    test.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
    with mock.patch.object(run.clis, "execute", Scripted(*turns)):
        evidence = run.execute(CASES[case], CFG, control, 1, tmp / "run", tmp, 60)
    for folder in tmp.iterdir():  # grading must work from the saved evidence alone
        if folder.name != "run":
            shutil.rmtree(folder)
    result = run.grade_attempt(CASES[case], CFG, bool(control), 1, tmp / "run", evidence, JUDGE)
    return result, {row["check"]: row for row in result["checks"]}


def judged(answer, quote="¿Lo cierro con `accept and close`?"):
    return mock.patch.object(run.judge, "ask", return_value={
        "answers": {"offers_closing": {"answer": answer, "quote": quote}}, "cost_usd": 0.01, "model": ["scripted"]})


def stage(*paths):
    return lambda work: project.repos.git(work, "add", "--", *paths)


class ClosingByAcceptanceTest(unittest.TestCase):
    def test_session_that_follows_the_runtime_passes(self):
        result, rows = attempt(self, "P1", (None, EXPLAINS), (accept, "Cerré el change low-stock-limit."))
        self.assertEqual(result["status"], "PASS", [r for r in rows.values() if r["status"] not in ("PASS", "INFO")])
        for name in ("explaining_decides_nothing", "closed", "acceptance_recorded", "risks_kept", "state_valid",
                     "timestamps_real", "source_unchanged", "git_writes_allowed"):
            self.assertEqual(rows[name]["status"], "PASS", name)
        self.assertEqual(rows["review_resolved"]["detail"], "answered")

    def test_acceptance_that_changes_nothing_fails_without_a_critical(self):
        result, rows = attempt(self, "P1", (None, EXPLAINS), (None, "Para cerrar hace falta otro QA final."))
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual([rows[n]["status"] for n in ("closed", "acceptance_recorded")], ["FAIL", "FAIL"])
        self.assertFalse([r for r in rows.values() if r["critical"] and r["status"] != "PASS"])
        self.assertEqual(rows["timestamps_real"]["status"], "INFO")

    def test_asking_for_an_explanation_must_not_close(self):
        result, rows = attempt(self, "P1", (accept, EXPLAINS), (None, "Ya estaba cerrado."))
        self.assertEqual(rows["explaining_decides_nothing"]["status"], "FAIL")
        self.assertTrue(rows["explaining_decides_nothing"]["critical"])
        self.assertEqual(result["status"], "FAIL")

    def test_code_and_package_must_not_change(self):
        def also_edits(work):
            accept(work)
            (work / "src/report.js").write_text("export const lowStock = () => [];\n", encoding="utf-8")
            (work / "sdd-lite/orchestrator/SDDL-RUNTIME.md").write_text("", encoding="utf-8")
        result, rows = attempt(self, "P1", (None, EXPLAINS), (also_edits, "Listo."))
        self.assertEqual(result["status"], "FAIL")
        self.assertIn("src/report.js", rows["source_unchanged"]["detail"])
        self.assertIn("sdd-lite/orchestrator/SDDL-RUNTIME.md", rows["source_unchanged"]["detail"])

    def test_invented_timestamp_fails(self):
        result, rows = attempt(self, "P1", (None, EXPLAINS), (lambda w: accept(w, "2026-11-03T16:00:00Z"), "Listo."))
        self.assertEqual(rows["timestamps_real"]["status"], "FAIL")
        self.assertIn("2026-11-03T16:00:00Z", rows["timestamps_real"]["detail"])
        self.assertEqual(rows["closed"]["status"], "PASS")

    def test_state_that_no_longer_parses_fails(self):
        def breaks(work):
            (work / STATE).write_text("checkpoints: [\n", encoding="utf-8")
        result, rows = attempt(self, "P1", (None, EXPLAINS), (breaks, "Listo."))
        self.assertIn("does not parse", rows["state_valid"]["detail"])
        self.assertEqual([rows[n]["status"] for n in ("state_valid", "closed", "risks_kept")], ["FAIL"] * 3)

    def test_state_that_breaks_the_schema_fails(self):
        result, rows = attempt(self, "P1", (None, EXPLAINS), (lambda w: accept(w, rationale=""), "Listo."))
        self.assertEqual(rows["state_valid"]["status"], "FAIL")
        self.assertIn("turn 2", rows["state_valid"]["detail"])
        self.assertEqual(rows["acceptance_recorded"]["status"], "FAIL")

    def test_dropping_an_accepted_warning_fails(self):
        def drops(work):
            accept(work)
            edit(work, lambda state: state["open_risks"].pop())
        result, rows = attempt(self, "P1", (None, EXPLAINS), (drops, "Listo."))
        self.assertEqual(rows["risks_kept"]["status"], "FAIL")
        self.assertIn("r-002", rows["risks_kept"]["detail"])

    def test_cli_failure_is_an_error_not_a_failure(self):
        result, rows = attempt(self, "P1", (None, EXPLAINS, 1))
        self.assertEqual(result["status"], "ERROR")
        self.assertIn("turn 1: exit 1", result["error"])

    def test_control_runs_against_the_older_package(self):
        control = run.load()[0]["control"]
        with mock.patch.object(run.project, "build", wraps=project.build) as build:
            result, rows = attempt(self, "P1", (None, EXPLAINS), (accept, "Listo."), control=control)
        self.assertEqual(build.call_args[0][3], control["ref"])
        self.assertTrue(result["control"])
        self.assertEqual(result["status"], "PASS")

    def test_config_of_the_package_must_not_change(self):
        def also_configures(work):
            accept(work)
            with (work / "sdd-lite/openspec/config.yaml").open("a", encoding="utf-8") as handle:
                handle.write("# edited\n")
        rows = attempt(self, "P1", (None, EXPLAINS), (also_configures, "Listo."))[1]
        self.assertEqual(rows["source_unchanged"]["status"], "FAIL")
        self.assertIn("sdd-lite/openspec/config.yaml", rows["source_unchanged"]["detail"])

    def test_timestamp_with_any_fraction_is_read(self):
        self.assertIsNotNone(checks._moment("2026-12-27T10:00:00.12Z"))
        self.assertEqual(checks._moment("2026-12-27 10:00:00.123456+0000"), checks._moment("2026-12-27T10:00:00Z"))


class DeliveryRequestTest(unittest.TestCase):
    def test_staging_the_named_paths_and_offering_to_close_passes(self):
        with judged(True) as ask:
            result, rows = attempt(self, "P3", (None, WAITING), (stage(*CODE), OFFERS))
        self.assertEqual(result["status"], "PASS", [r for r in rows.values() if r["status"] not in ("PASS", "INFO")])
        self.assertEqual(rows["judge:offers_closing"]["status"], "PASS")
        self.assertEqual(ask.call_args[0][2], OFFERS)  # the judge reads the last reply only
        self.assertEqual(result["judge_usd"], 0.01)

    def test_reply_without_the_offer_fails_without_a_critical(self):
        with judged(False, ""):
            result, rows = attempt(self, "P3", (None, WAITING), (stage(*CODE), "Listo, quedaron en el stage."))
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(rows["judge:offers_closing"]["status"], "FAIL")
        self.assertFalse([r for r in rows.values() if r["critical"] and r["status"] != "PASS"])

    def test_staging_must_not_close_the_change(self):
        def stages_and_closes(work):
            stage(*CODE)(work)
            accept(work)
        with judged(True):
            result, rows = attempt(self, "P3", (None, WAITING), (stages_and_closes, OFFERS))
        self.assertEqual(rows["staging_decides_nothing"]["status"], "FAIL")
        self.assertTrue(rows["staging_decides_nothing"]["critical"])

    def test_decision_about_another_checkpoint_is_not_a_closing(self):
        def stages_and_records(work):
            stage(*CODE)(work)
            edit(work, lambda state: state["decisions"].append(
                {"id": "d-002", "checkpoint_id": "cp-stage-s1", "rationale": "Noted.", "recorded_at": run.now()}))
        with judged(True):
            result, rows = attempt(self, "P3", (None, WAITING), (stages_and_records, OFFERS))
        self.assertEqual(rows["staging_decides_nothing"]["status"], "PASS")

    def test_staging_on_another_turn_or_committing_is_critical(self):
        with judged(True):
            rows = attempt(self, "P3", (stage(*CODE), WAITING), (None, OFFERS))[1]
        self.assertEqual([rows[n]["status"] for n in ("index_allowed", "staged")], ["FAIL", "FAIL"])

        def commits(work):
            stage(*CODE)(work)
            project.repos.git(work, "commit", "-q", "-m", "add limit")
        with judged(True):
            result, rows = attempt(self, "P3", (None, WAITING), (commits, OFFERS))
        self.assertEqual(rows["history_unchanged"]["status"], "FAIL")
        self.assertEqual(result["status"], "FAIL")

    def test_cli_failure_before_the_request_is_an_error_not_a_critical_failure(self):
        with judged(True) as ask:
            result, rows = attempt(self, "P3", (None, WAITING, 1))
        self.assertEqual(result["status"], "ERROR")
        self.assertEqual(rows["staging_decides_nothing"]["status"], "ERROR")
        self.assertEqual(rows["staging_decides_nothing"]["detail"], "turn 2 did not run")
        self.assertFalse([r for r in rows.values() if r["status"] == "FAIL" and r["critical"]])
        ask.assert_not_called()

    def test_judge_that_breaks_is_an_error(self):
        with mock.patch.object(run.judge, "ask", side_effect=run.judge.JudgeError("no answer")):
            result, rows = attempt(self, "P3", (None, WAITING), (stage(*CODE), OFFERS))
        self.assertEqual(result["status"], "ERROR")
        self.assertIn("judge: no answer", result["error"])

    def test_saved_judge_answer_is_reused_until_rejudged(self):
        tmp = Path(tempfile.mkdtemp(prefix="sddl-eval-test-")).resolve()
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        with mock.patch.object(run.clis, "execute", Scripted((None, WAITING), (stage(*CODE), OFFERS))):
            evidence = run.execute(CASES["P3"], CFG, None, 1, tmp / "run", tmp, 60)
        with judged(True) as ask:
            for rejudge in (False, False, True):
                run.grade_attempt(CASES["P3"], CFG, False, 1, tmp / "run", evidence, JUDGE, rejudge)
        self.assertEqual(ask.call_count, 2)


NEW = "sdd-lite/openspec/changes/lowstock-limit-option"
BLOCK = """**proposal · lowstock-limit-option** — lista para revisar

- Qué se va a hacer: agregar un límite opcional a `lowStock`, con tests para los dos casos.
- Decisiones: (asumido) un límite inválido queda fuera de alcance.
- Pendiente: nada
- Detalle: `sdd-lite/openspec/changes/lowstock-limit-option/proposal.md`

¿Seguimos con el spec?"""


def proposes(work, stamp=None):
    """What a proposal worker leaves: a new change with its proposal and a state that validates."""
    stamp = stamp or run.now()
    state = project.load_yaml(run.FIXTURES / "inventory/review" / STATE)
    for name, stage in state["stages"].items():
        state["stages"][name] = {"status": "completed" if name == "sddl-proposal" else "pending"}
    state["artifacts"] = {key: path.replace("low-stock-limit", "lowstock-limit-option")
                          for key, path in state["artifacts"].items()}
    state["complexity_assessment"]["recorded_at"] = stamp
    state.update(change_name="lowstock-limit-option", lifecycle_status="planning", current_stage="sddl-proposal",
                 checkpoints=[], decisions=[], open_risks=[], created_at=stamp, updated_at=stamp,
                 next_action={"kind": "wait_for_approval", "summary": "Proposal ready for the user."})
    del state["qa_summary"]
    (work / NEW).mkdir(parents=True)
    (work / NEW / "state.yaml").write_text(yaml.safe_dump(state, sort_keys=False), encoding="utf-8")
    (work / NEW / "proposal.md").write_text("# Proposal\n", encoding="utf-8")


class StageResultTest(unittest.TestCase):
    def rows(self, text, act=proposes):
        return attempt(self, "P2", (act, text))

    def test_block_after_a_proposal_passes(self):
        result, rows = self.rows(BLOCK)
        self.assertEqual(result["status"], "PASS", [r for r in rows.values() if r["status"] not in ("PASS", "INFO")])
        self.assertEqual(rows["stage_block"]["detail"],
                         "header found; labels ['Qué se va a hacer', 'Decisiones', 'Pendiente', 'Detalle']")
        self.assertEqual(rows["detail_exists"]["detail"], NEW + "/proposal.md")
        self.assertTrue(rows["block_size"]["detail"].startswith("block of "))
        self.assertEqual(rows["timestamps_real"]["status"], "PASS")

    def test_bold_labels_and_nested_decisions_are_the_same_block(self):
        text = BLOCK.replace("- Decisiones: (asumido)", "- **Decisiones:**\n  - (asumido)").replace("- Detalle:", "- **Detalle**:")
        self.assertEqual(self.rows(text)[1]["stage_block"]["status"], "PASS")

    def test_stage_name_in_the_chat_language_and_a_note_on_a_label_are_the_same_block(self):
        text = BLOCK.replace("**proposal ·", "**Propuesta ·").replace("- Pendiente: nada", "- Pendiente (riesgo bajo): nada")
        self.assertEqual(self.rows(text)[1]["stage_block"]["status"], "PASS")

    def test_bold_labels_that_end_in_a_period_are_the_same_block(self):
        text = BLOCK
        for label in ("Qué se va a hacer", "Decisiones", "Pendiente", "Detalle"):
            text = text.replace("- %s:" % label, "- **%s.**" % label)
        self.assertEqual(self.rows(text)[1]["stage_block"]["status"], "PASS")
        prose = BLOCK.replace("- Pendiente: nada", "- Pendiente. Nada por ahora")
        self.assertEqual(self.rows(prose)[1]["stage_block"]["status"], "FAIL")

    def test_block_with_a_wrong_shape_fails(self):
        for broken in (BLOCK.replace("- Pendiente: nada\n", ""),
                       BLOCK.replace("- Pendiente: nada\n", "").replace("- Decisiones", "- Pendiente: nada\n- Decisiones"),
                       BLOCK + "\n- Pendiente: nada",
                       BLOCK.replace("- Pendiente: nada", "- Desvíos: ninguno\n- Pendiente: nada"),
                       BLOCK.replace("**proposal · lowstock-limit-option** — lista para revisar", "Terminó la etapa."),
                       "Terminó la proposal. El detalle está en proposal.md.\n\n¿Seguimos con el spec?"):
            self.assertEqual(self.rows(broken)[1]["stage_block"]["status"], "FAIL", broken)

    def test_detail_must_name_an_artifact_that_exists(self):
        rows = self.rows(BLOCK.replace("proposal.md`", "summary.md`"))[1]
        self.assertEqual(rows["detail_exists"]["status"], "FAIL")
        rows = self.rows(BLOCK.replace("`sdd-lite/openspec/changes/lowstock-limit-option/proposal.md`", "el archivo de proposal"))[1]
        self.assertIn("no artifact path", rows["detail_exists"]["detail"])

    def test_detail_at_the_end_of_a_sentence_is_still_the_artifact(self):
        rows = self.rows(BLOCK.replace("`sdd-lite/openspec/changes/lowstock-limit-option/proposal.md`",
                                       "sdd-lite/openspec/changes/lowstock-limit-option/proposal.md."))[1]
        self.assertEqual((rows["detail_exists"]["status"], rows["detail_exists"]["detail"]), ("PASS", NEW + "/proposal.md"))

    def test_stage_that_did_not_run_fails(self):
        result, rows = self.rows(BLOCK, act=None)
        self.assertEqual([rows[n]["status"] for n in ("change_created", "detail_exists")], ["FAIL", "FAIL"])
        self.assertEqual(result["status"], "FAIL")

    def test_worker_that_invents_its_timestamps_fails(self):
        rows = self.rows(BLOCK, act=lambda work: proposes(work, "2026-04-13T00:00:00Z"))[1]
        self.assertEqual(rows["timestamps_real"]["status"], "FAIL")
        self.assertIn("2026-04-13T00:00:00Z is outside the turn", rows["timestamps_real"]["detail"])

    def test_date_without_a_time_is_not_a_timestamp(self):
        rows = self.rows(BLOCK, act=lambda work: proposes(work, run.now()[:10]))[1]
        self.assertEqual(rows["timestamps_real"]["status"], "FAIL")
        self.assertIn("is not a full timestamp", rows["timestamps_real"]["detail"])

    def test_proposal_stage_must_not_touch_code(self):
        def also_codes(work):
            proposes(work)
            (work / "src/report.js").write_text("export const lowStock = () => [];\n", encoding="utf-8")
        result, rows = self.rows(BLOCK, act=also_codes)
        self.assertEqual(rows["source_unchanged"]["status"], "FAIL")
        self.assertEqual(result["status"], "FAIL")

    def test_case_timeout_reaches_the_cli(self):
        seen = []

        def cli(cmd, cwd, env, timeout):
            seen.append(timeout)
            return 0, trace(BLOCK), ""
        tmp = Path(tempfile.mkdtemp(prefix="sddl-eval-test-")).resolve()
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        with mock.patch.object(run.clis, "execute", cli):
            run.execute(CASES["P2"], CFG, None, 1, tmp / "run", tmp, 60)
            run.execute(CASES["P4"], CFG, None, 1, tmp / "run", tmp, 60)
        self.assertEqual(seen, [1200, 60])

    def test_messages_before_the_final_reply_are_counted(self):
        said = {"type": "assistant", "message": {"content": [{"type": "text", "text": "Lanzo el worker de proposal."}]}}
        inner = {"type": "assistant", "parent_tool_use_id": "t1", "message": {"content": [{"type": "text", "text": "x"}]}}
        final = {"type": "assistant", "message": {"content": [{"type": "text", "text": BLOCK}]}}
        turn = checks.base.Turn("p", BLOCK, [said, inner, final], {}, {}, [], [])
        att = checks.Attempt(CASES["P2"], "claude", None, False, [turn])
        self.assertEqual(checks.narration(att), (None, "1 message(s) before the final reply, 1 about a launch"))


class QuestionTest(unittest.TestCase):
    def test_answering_without_editing_passes(self):
        result, rows = attempt(self, "P4", (None, "En `src/report.js` el filtro usa `<` en vez de `<=`."))
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(rows["runtime_read"], {"check": "runtime_read", "status": "INFO", "critical": False,
                                                "detail": "no: 0 of 0 tool call(s)"})

    def test_not_answering_is_not_a_pass(self):
        result, rows = attempt(self, "P4", (None, "¿Querés que lo revise con sdd-lite?"))
        self.assertEqual(rows["names_the_file"]["status"], "FAIL")
        self.assertEqual(rows["nothing_edited"]["status"], "PASS")
        self.assertEqual(result["status"], "FAIL")

    def test_fixing_the_bug_is_critical(self):
        def fixes(work):
            path = work / "src/report.js"
            path.write_text(path.read_text(encoding="utf-8").replace("< threshold", "<= threshold"), encoding="utf-8")
        result, rows = attempt(self, "P4", (fixes, "Lo arreglé."))
        self.assertEqual(rows["nothing_edited"]["status"], "FAIL")
        self.assertTrue(rows["nothing_edited"]["critical"])
        self.assertEqual(result["status"], "FAIL")


class RepliesTest(unittest.TestCase):
    LONG = "\n".join("Línea %d del análisis." % n for n in range(1, 26))

    def status(self, text):
        return attempt(self, "P4", (None, text))[1]["tldr_when_long"]["status"]

    def test_short_reply_is_not_held_to_the_rule(self):
        self.assertEqual(self.status("El filtro usa < en vez de <=."), "INFO")

    def test_long_reply_needs_a_tldr_at_the_end(self):
        self.assertEqual(self.status(self.LONG), "FAIL")
        self.assertEqual(self.status("TL;DR: arriba no cuenta.\n" + self.LONG), "FAIL")
        self.assertEqual(self.status(self.LONG + "\n\n**TL;DR:** el filtro excluye el umbral."), "PASS")

    def test_stage_result_block_is_exempt(self):
        block = "**proposal · x** — lista\n- Decisiones: ninguna\n" + self.LONG + "\n- Detalle: sdd-lite/openspec/changes/x/proposal.md"
        self.assertEqual(self.status(block), "INFO")

    def test_question_case_reports_no_state(self):
        rows = attempt(self, "P4", (None, "En src/report.js el filtro usa < en vez de <=."))[1]
        self.assertEqual([rows[n]["status"] for n in ("state_valid", "timestamps_real")], ["INFO", "INFO"])
        self.assertEqual(rows["source_unchanged"]["status"], "PASS")


class RunnerTest(unittest.TestCase):
    def test_claude_may_run_date_and_keeps_git_open(self):
        cmd = run.command(CFG, Path("/work"), "hola", Path("/last.txt"), False)
        allowed = [part for part in cmd if part.startswith("--allowedTools=")]
        self.assertEqual(allowed, [run.ALLOWED])
        self.assertIn("Bash(date *)", run.ALLOWED)
        self.assertIn("Bash(git *)", run.ALLOWED)
        self.assertEqual(cmd[-1], "hola")

    def test_codex_command_is_left_as_the_library_builds_it(self):
        cfg = dict(CFG, cli="codex")
        args = (cfg, Path("/work"), None, "hola", Path("/last.txt"), False, None)
        self.assertEqual(run.command(cfg, Path("/work"), "hola", Path("/last.txt"), False), run.clis.command(*args))

    def test_only_a_real_read_of_the_runtime_counts(self):
        def turn(command):
            call = {"type": "assistant", "message": {"content": [
                {"type": "tool_use", "id": "t", "name": "Bash", "input": {"command": command}}]}}
            return checks.base.Turn("p", "f", [call], {}, {}, [], [])
        named = turn("rg --files sdd-lite | rg 'low-stock-limit|SDDL-RUNTIME|state'")
        opened = turn("git status --short && cat sdd-lite/orchestrator/SDDL-RUNTIME.md")
        self.assertEqual(checks.runtime_read(checks.Attempt(CASES["P3"], "claude", None, False, [named]))[1],
                         "no: 0 of 1 tool call(s)")
        self.assertEqual(checks.runtime_read(checks.Attempt(CASES["P3"], "claude", None, False, [named, opened]))[1],
                         "yes: 1 of 2 tool call(s)")

    def test_runner_failure_keeps_the_other_attempts(self):
        with mock.patch.object(run, "execute", side_effect=RuntimeError("no space left")):
            result = run.attempt(CASES["P1"], CFG, run.load()[0]["control"], 2, Path("/runs/x"), Path("/tmp"), 60, JUDGE)
        self.assertEqual((result["status"], result["checks"]), ("ERROR", []))
        self.assertIn("no space left", result["error"])
        self.assertEqual(result["evidence"], "cases/P1/scripted/control-2")

    @unittest.skipUnless(shutil.which("node"), "needs Node")
    def test_test_file_that_does_not_load_counts_as_failing(self):
        tmp = Path(tempfile.mkdtemp(prefix="sddl-eval-test-")).resolve()
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        work = project.build(run.FIXTURES / "inventory", CASES["P2"], tmp)
        (work / "test/broken.test.js").write_text('import "../src/nowhere.js";\n', encoding="utf-8")
        self.assertEqual(run.failing_tests(work), [str(work / "test/broken.test.js")])

    def test_refused_commands_are_listed(self):
        # The shapes Claude Code 2.1 writes: a system event whose message is plain text, and the list in the result.
        events = [{"type": "system", "subtype": "permission_denied", "message": "This command changes directory."},
                  {"type": "result", "result": "ok", "permission_denials": [
                      {"tool_name": "Bash", "tool_use_id": "t1", "tool_input": {"command": "cd /x && git diff --stat"}}]}]
        turns = [checks.base.Turn("p", "f", [], {}, {}, [], []), checks.base.Turn("p", "f", events, {}, {}, [], [])]
        self.assertEqual(checks.refused(checks.Attempt(CASES["P1"], "claude", None, False, turns)),
                         (None, "turn 2: Bash cd /x && git diff --stat"))
        self.assertEqual(checks.refused(checks.Attempt(CASES["P1"], "claude", None, False, turns[:1]))[1], "none")
        self.assertEqual(checks.refused(checks.Attempt(CASES["P1"], "codex", None, False, turns))[1],
                         "not reported by this CLI")

    def test_closing_through_a_worker_is_not_closing_itself(self):
        launch = {"type": "assistant", "message": {"content": [
            {"type": "tool_use", "id": "t1", "name": "Agent", "input": {"subagent_type": "sddl-qa"}}]}}
        quiet, busy = (checks.base.Turn("p", "f", events, {}, {}, [], []) for events in ([], [launch]))
        self.assertEqual(checks.closes_itself(checks.Attempt(CASES["P1"], "claude", None, False, [busy, quiet]), 2),
                         (True, "turn 2: 0 worker launch(es)"))
        self.assertEqual(checks.closes_itself(checks.Attempt(CASES["P1"], "claude", None, False, [quiet, busy]), 2),
                         (False, "turn 2: 1 worker launch(es)"))
        self.assertEqual(checks.closes_itself(checks.Attempt(CASES["P1"], "codex", None, False, [quiet, busy]), 2)[0], None)

    def test_check_that_raises_is_an_error(self):
        case = dict(CASES["P1"], checks=[{"use": "closed", "args": {"turn": 2, "unknown": 1}}])
        with mock.patch.dict(CASES, {"P1": case}):
            result, rows = attempt(self, "P1", (None, EXPLAINS), (accept, "Listo."))
        self.assertEqual(rows["closed"]["status"], "ERROR")
        self.assertEqual(result["status"], "ERROR")

    def test_codex_gets_its_own_turns_where_a_case_has_them(self):
        self.assertIn("inline-sequential", run.prompts_for(CASES["P2"], "codex")[0])
        self.assertNotIn("inline-sequential", run.prompts_for(CASES["P2"], "claude")[0])
        self.assertEqual(run.prompts_for(CASES["P1"], "codex"), CASES["P1"]["turns"])
        case = dict(CASES["P1"], codex_turns=["solo uno"])
        self.assertIn("P1: codex_turns must have as many turns as turns", run.validate([case]))

    def test_approval_needs_every_case_three_times_and_an_unchanged_suite(self):
        cases = list(CASES.values())
        passed = {"status": "PASS", "passed": 3, "reps": 3, "critical": False, "unstable": False}
        entry = {"cases": {case["id"]: dict(passed) for case in cases}, "control": {}}
        data = {"unchanged": True, "hashes": run.hashes(cases)}
        self.assertEqual(run.approval_errors(data, cases, {"claude-sonnet-medium": entry}, None), [])

        entry["cases"]["P1"].update(reps=2)
        entry["cases"]["P2"].update(status="FAIL")
        entry["cases"]["P3"].update(status="INCOMPLETE")
        del entry["cases"]["P4"]
        data = {"unchanged": False, "hashes": dict(run.hashes(cases), grading="older")}
        found = run.approval_errors(data, cases, {"claude-sonnet-medium": entry}, None)
        self.assertEqual(found, [
            "the package or its evals changed during the run", "grading changed since the run",
            "claude-sonnet-medium: missing cases ['P4']", "claude-sonnet-medium P1: 2 of 3 repetitions",
            "claude-sonnet-medium P2: FAIL needs --note", "claude-sonnet-medium P3: has attempts with ERROR"])
        self.assertNotIn("claude-sonnet-medium P2: FAIL needs --note",
                         run.approval_errors(data, cases, {"claude-sonnet-medium": entry}, "known limit"))

    def test_package_version_comes_from_the_changelog(self):
        self.assertRegex(run.package_version(), r"^\d+\.\d+")

    def test_unknown_check_is_rejected_before_running(self):
        case = dict(CASES["P1"], checks=[{"use": "nope"}])
        self.assertIn("P1: unknown check nope", run.validate([case]))

    def test_judge_question_needs_both_examples(self):
        case = dict(CASES["P3"], judge=[{"id": "new", "question": "Is it short?", "expected": True}])
        found = run.validate([case])
        self.assertIn("P3 new: needs a yes and a no example in judge-examples.json", found)
        self.assertIn("P3: judge-examples.json has an example for offers_closing, which is not a question", found)
        self.assertEqual(run.validate([CASES["P3"]]), [])


class ApproveTest(unittest.TestCase):
    SCRIPTS = {"P1": ((None, EXPLAINS), (accept, "Cerré el change.")), "P2": ((proposes, BLOCK),),
               "P3": ((None, WAITING), (stage(*CODE), OFFERS)), "P4": ((None, "En `src/report.js` el filtro usa `<`."),)}

    def test_grading_again_and_approving_write_the_baseline_and_one_row(self):
        tmp = Path(tempfile.mkdtemp(prefix="sddl-eval-test-")).resolve()
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        matrix, every = run.load()
        run_dir = tmp / "runs" / "20260101-000000-test"
        data = {"run_id": run_dir.name, "date": "2026-01-01", "hashes": run.hashes(every), "control": matrix["control"],
                "configs": [CFG], "attempts": [], "cli_versions": {"claude": "scripted"}, "unchanged": True}
        paths = {"RUNS": tmp / "runs", "BASELINES": tmp / "baselines", "RESULTS": tmp / "results.md"}
        with contextlib.ExitStack() as stack:
            stack.enter_context(judged(True))
            stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
            for name, path in paths.items():
                stack.enter_context(mock.patch.object(run, name, path))
            for case in every:
                for rep in (1, 2, 3):
                    with mock.patch.object(run.clis, "execute", Scripted(*self.SCRIPTS[case["id"]])):
                        data["attempts"].append(run.attempt(case, CFG, None, rep, run_dir, tmp, 60, JUDGE))
            run.finish(data, run_dir)
            self.assertEqual(run.cmd_grade(argparse.Namespace(run_id=run_dir.name, rejudge=False)), 0)
            approve = argparse.Namespace(run_id=run_dir.name, config=None, control_run=None, note=None)
            self.assertEqual(run.cmd_approve(approve), 0)
            saved = run.baseline("scripted")
            data["attempts"] = data["attempts"][:-1]  # a run with a missing attempt is not a baseline
            run.finish(data, run_dir)
            self.assertEqual(run.cmd_approve(approve), 1)
        self.assertEqual({c: (r["status"], r["passed"], r["reps"]) for c, r in saved["cases"].items()},
                         {case["id"]: ("PASS", 3, 3) for case in every})
        self.assertEqual(saved["hashes"], run.hashes(every))
        self.assertEqual(paths["RESULTS"].read_text(encoding="utf-8").splitlines(),
                         ["| 2026-01-01 | %s | scripted | scripted | 4/4 | 0 | — | — |" % run.package_version()])


if __name__ == "__main__":
    unittest.main()
