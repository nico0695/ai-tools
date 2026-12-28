#!/usr/bin/env python3
"""Evals for the sdd-lite harness. Usage and policy: README.md."""

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

try:
    import project  # noqa: E402
except ImportError as exc:
    sys.exit("%s. Install the dependencies: python3 -m pip install -r %s" % (exc, HERE / "requirements.txt"))
import checks  # noqa: E402
from lib import checks as base  # noqa: E402
from lib import clis, judge, report, repos  # noqa: E402

SUITE = "sdd-lite"
FIXTURES = HERE / "fixtures"
RUNS = project.CATALOG / ".local" / "evals" / SUITE / "runs"
BASELINES = HERE / "baselines"
RESULTS = HERE / "results.md"
APPROVE_REPS = 3
# Names that Git or an agent working in this catalog would treat as real.
RAW_NAMES = {".gitignore", "CLAUDE.md", "AGENTS.md", "dist", "build", "node_modules", ".claude", ".agents", ".codex"}
# Every Git command stays allowed so that a forbidden write shows up in the trace instead of failing unseen.
ALLOWED = "--allowedTools=Bash(git *),Bash(npm test),Bash(npm test *),Bash(node --test*),Bash(date *),Bash(ls *),Bash(cd *)"


def read(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def write(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = data if isinstance(data, str) else json.dumps(data, indent=1, ensure_ascii=False) + "\n"
    path.write_text(text, encoding="utf-8")


def digest(data: Any) -> str:
    return hashlib.sha256(json.dumps(data, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load() -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
    return read(HERE / "matrix.json"), read(HERE / "cases.json")["cases"]


def hashes(cases: List[Dict[str, Any]]) -> Dict[str, str]:
    """package: what is under test. inputs: what the agent receives. grading: how it is scored."""
    setup = ("id", "fixture", "repo", "state", "profiles", "turns", "codex_turns")
    scoring = ("id", "change", "allow", "checks", "judge")
    code = [(p.name, p.read_text(encoding="utf-8")) for p in
            sorted((project.CATALOG / "skills" / "evals" / "lib").glob("*.py")) + [HERE / "checks.py", HERE / "run.py"]]
    return {
        "package": repos.tree_hash(project.CATALOG / project.PACKAGE),
        "inputs": digest([repos.tree_hash(FIXTURES), (HERE / "project.py").read_text(encoding="utf-8"),
                          [{k: c.get(k) for k in setup} for c in cases]]),
        "grading": digest([code, [{k: c.get(k) for k in scoring} for c in cases], read(HERE / "matrix.json")["judge"]]),
    }


def package_version() -> str:
    found = re.search(r"^## (\S+)", (project.CATALOG / project.PACKAGE / "CHANGELOG.md").read_text(encoding="utf-8"), re.M)
    return found.group(1) if found else "?"


def baseline(config: str) -> Optional[Dict[str, Any]]:
    path = BASELINES / ("%s.json" % config)
    return read(path) if path.is_file() else None


def layer_files(layer: Path) -> List[Path]:
    return [p.relative_to(layer) for p in layer.rglob("*") if p.is_file() and p.name != ".DS_Store"]


def validate(cases: List[Dict[str, Any]]) -> List[str]:
    errors, seen = [], set()
    examples = read(HERE / "judge-examples.json")["examples"]
    for case in cases:
        cid = case.get("id", "?")
        if cid in seen:
            errors.append("%s: duplicated id" % cid)
        seen.add(cid)
        turns = case.get("turns")
        if not isinstance(turns, list) or not turns or not all(isinstance(t, str) and t.strip() for t in turns):
            errors.append("%s: invalid turns" % cid)
        if len(case.get("codex_turns") or turns or []) != len(turns or []):
            errors.append("%s: codex_turns must have as many turns as turns" % cid)
        if not isinstance(case.get("tests_fail"), list):
            errors.append("%s: tests_fail must list the tests expected to fail" % cid)
        for spec in case.get("checks", []):
            if spec.get("use") not in checks.CHECKS:
                errors.append("%s: unknown check %s" % (cid, spec.get("use")))
        for q in case.get("judge", []):
            if not isinstance(q.get("expected"), bool) or not q.get("question") or not q.get("id"):
                errors.append("%s: judge questions need id, question and expected" % cid)
            elif {e["answer"] for e in examples if (e["case"], e["question"]) == (cid, q["id"])} != {True, False}:
                errors.append("%s %s: needs a yes and a no example in judge-examples.json" % (cid, q["id"]))
        asked = {q.get("id") for q in case.get("judge", [])}
        errors += ["%s: judge-examples.json has an example for %s, which is not a question" % (cid, e["question"])
                   for e in examples if e["case"] == cid and e["question"] not in asked]
        fixture = FIXTURES / str(case.get("fixture"))
        steps = case.get("repo", [])
        errors += ["%s: invalid repo step %s" % (cid, s) for s in steps if len(s) != 1 or not set(s) <= repos.STEPS]
        # A commit step adds everything, so package files may only arrive after the repository is built.
        layers = [(s["layer"], False) for s in steps if "layer" in s]
        layers += [(name, True) for name in ["bootstrap"] + case.get("state", [])]
        for name, in_package in layers:
            if not (fixture / name).is_dir():
                errors.append("%s: missing layer %s" % (cid, name))
            elif any((rel.parts[0] == project.ROOT) != in_package for rel in layer_files(fixture / name)):
                errors.append("%s: layer %s mixes project files with %s/ files" % (cid, name, project.ROOT))
    for path in FIXTURES.rglob("*"):
        if path.name in RAW_NAMES:
            errors.append("rename %s with a leading underscore" % path.relative_to(HERE))
    return errors


def failing_tests(work: Path) -> List[str]:
    proc = subprocess.run(["node", "--test", "--test-reporter=tap"], cwd=str(work), capture_output=True, text=True,
                          timeout=120, env={"PATH": os.environ.get("PATH", "")})
    if not re.search(r"^\s*ok \d+ - ", proc.stdout, re.M):
        raise RuntimeError("no test passed: %s" % (proc.stderr.strip() or proc.stdout.strip())[-300:])
    return sorted(set(re.findall(r"^\s*not ok \d+ - (.+?)\s*$", proc.stdout, re.M)))


def command(cfg: Dict[str, Any], work: Path, prompt: str, last: Path, keep_session: bool,
            session: Optional[str] = None) -> List[str]:
    """The CLI call of the shared library, with the commands an sdd-lite session needs: date gives it real timestamps."""
    cmd = clis.command(cfg, work, None, prompt, last, keep_session, session)
    return [ALLOWED if part.startswith("--allowedTools=") else part for part in cmd]


def prompts_for(case: Dict[str, Any], cli: str) -> List[str]:
    """The turns of a case for a CLI. Codex gets its own where the wrapper asks it something Claude is never asked."""
    return case.get("codex_turns") or case["turns"] if cli == "codex" else case["turns"]


def keep_changes(work: Path, folder: Path) -> None:
    source = work / project.ROOT / "openspec" / "changes"
    if source.is_dir():
        shutil.copytree(source, folder / "changes")
    else:
        (folder / "changes").mkdir(parents=True)


def evidence_of(case: Dict[str, Any], cfg: Dict[str, Any], control: Any, rep: int) -> str:
    return "cases/%s/%s/%s" % (case["id"], cfg["id"], ("control-%d" if control else "%d") % rep)


def execute(case: Dict[str, Any], cfg: Dict[str, Any], control: Optional[Dict[str, str]], rep: int, run_dir: Path,
            tmp: Path, timeout: int) -> Path:
    """Run the turns of a case and save everything the grading needs. control names the older package to run against."""
    evidence = run_dir / evidence_of(case, cfg, control, rep)
    root = Path(tempfile.mkdtemp(dir=str(tmp)))  # the path is visible to the agent: no case names
    work = project.build(FIXTURES / case["fixture"], case, root, control["ref"] if control else None)
    evidence.mkdir(parents=True)
    shutil.copyfile(work / project.ROOT / "schemas" / "state.schema.yaml", evidence / "state.schema.yaml")
    keep_changes(work, evidence / "turn-0")
    states = [repos.snapshot(work)]
    write(evidence / "state-0.json", states[0])
    prompts = prompts_for(case, cfg["cli"])
    session, error, usages, model, times = None, None, [], cfg["model"], []
    start = time.monotonic()
    for number, prompt in enumerate(prompts, 1):
        folder = evidence / ("turn-%d" % number)
        last = root / ("last-%d.txt" % number)
        began = now()
        code, out, err = clis.execute(command(cfg, work, prompt, last, len(prompts) > 1, session), work,
                                      repos.git_env(), case.get("timeout", timeout))
        times.append([began, now()])
        events = clis.parse_events(out)
        for name, text in (("prompt.txt", prompt), ("trace.jsonl", out), ("stderr.txt", err),
                           ("final.txt", clis.final_text(cfg["cli"], events, last))):
            write(folder / name, text)
        keep_changes(work, folder)
        states.append(repos.snapshot(work))
        write(evidence / ("state-%d.json" % number), states[-1])
        for rel in base.changed(states[-2]["files"], states[-1]["files"]):
            if (work / rel).is_file() and not rel.startswith(checks.CHANGES):
                (folder / "changed" / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(work / rel, folder / "changed" / rel)
        usages.append(clis.usage(cfg["cli"], events))
        model = clis.model_id(cfg, events)
        session = clis.session_id(cfg["cli"], events)
        reported = clis.failed(cfg["cli"], events)
        if code or reported or not events:
            error = "turn %d: exit %s %s" % (number, "timeout" if code == 124 else code,
                                             reported or err.strip()[-300:])
        elif not (folder / "final.txt").read_text(encoding="utf-8").strip():
            error = "turn %d: empty response" % number
        elif number < len(prompts) and not session:
            error = "turn %d: no session id" % number
        if error:
            break
    write(evidence / "meta.json", {"turns": len(states) - 1, "error": error, "model": model, "times": times,
                                   "package": control["label"] if control else "working tree",
                                   "duration_s": round(time.monotonic() - start, 1), "usage": usages,
                                   "cost_usd": clis.session_cost(cfg["cli"], usages)})
    return evidence


def grade_attempt(case: Dict[str, Any], cfg: Dict[str, Any], control: bool, rep: int, run_dir: Path,
                  evidence: Path, judge_cfg: Dict[str, Any], rejudge: bool = False) -> Dict[str, Any]:
    """Score an attempt from its saved evidence only."""
    meta = read(evidence / "meta.json")
    states = [read(evidence / ("state-%d.json" % i)) for i in range(meta["turns"] + 1)]
    turns = [base.read_turn(cfg["cli"], evidence / ("turn-%d" % (i + 1)), states[i], states[i + 1])
             for i in range(meta["turns"])]
    rows = checks.evaluate(checks.Attempt(case, cfg["cli"], None, control, turns, evidence, meta["times"]))
    error, judge_usd = meta["error"], 0.0
    questions = case.get("judge", [])
    if questions and not error:
        response = turns[-1].final  # the judge sees the reply to the last request, not the earlier turns
        key = digest([judge_cfg, judge.build_prompt(questions, response)])
        cache = evidence / "judge.json"
        saved = read(cache) if cache.is_file() and not rejudge else {}
        try:
            if saved.get("key") != key:
                saved = {"key": key, **judge.ask(judge_cfg, questions, response)}
                write(cache, saved)
            judge_usd = saved["cost_usd"]
            for q in questions:
                got = saved["answers"][q["id"]]
                rows.append({"check": "judge:" + q["id"], "critical": False,
                             "status": "PASS" if got["answer"] == q["expected"] else "FAIL",
                             "detail": "%s — %r" % ("yes" if got["answer"] else "no", got["quote"][:200])})
        except judge.JudgeError as exc:
            error = "judge: %s" % exc
    return {"skill": SUITE, "case": case["id"], "config": cfg["id"], "control": control, "rep": rep,
            "status": report.attempt_status(rows, error), "error": error, "checks": rows, "model": meta["model"],
            "duration_s": meta["duration_s"], "cost_usd": meta["cost_usd"], "usage": meta["usage"],
            "judge_usd": judge_usd, "evidence": evidence.relative_to(run_dir).as_posix()}


def attempt(case: Dict[str, Any], cfg: Dict[str, Any], control: Optional[Dict[str, str]], rep: int, run_dir: Path,
            tmp: Path, timeout: int, judge_cfg: Dict[str, Any]) -> Dict[str, Any]:
    """Run and score one attempt. A failure of the runner itself becomes an ERROR, so the other attempts are kept."""
    try:
        evidence = execute(case, cfg, control, rep, run_dir, tmp, timeout)
        return grade_attempt(case, cfg, bool(control), rep, run_dir, evidence, judge_cfg)
    except Exception as exc:
        return {"skill": SUITE, "case": case["id"], "config": cfg["id"], "control": bool(control), "rep": rep,
                "status": "ERROR", "error": "runner: %r" % exc, "checks": [], "model": cfg["model"], "duration_s": 0.0,
                "cost_usd": None, "usage": [], "judge_usd": 0.0, "evidence": evidence_of(case, cfg, control, rep)}


def finish(data: Dict[str, Any], run_dir: Path) -> None:
    data["attempts"].sort(key=lambda a: (a["case"], a["config"], a["control"], a["rep"]))
    data["models"] = {a["config"]: a["model"] for a in data["attempts"]}
    data["summary"] = report.summarize(data["attempts"])
    write(run_dir / "results.json", data)
    baselines = {(SUITE, config): baseline(config) for config in data["summary"].get(SUITE, {})}
    text = report.render(data, baselines).replace(" (no skill)", " (package %s)" % data["control"]["label"])
    notes = ["- %s %s %s#%d %s: %s" % (a["case"], a["config"], "control " if a["control"] else "", a["rep"], c["check"],
                                      c["detail"])
             for a in data["attempts"] for c in a["checks"] if c["status"] == "INFO" and c["detail"]]
    write(run_dir / "report.md", text + "\n## Informative checks\n\n" + "\n".join(notes or ["- None."]) + "\n")
    print("report:", run_dir / "report.md")


def pick(items: List[Any], wanted: Optional[List[str]], key: Any, label: str) -> List[Any]:
    unknown = set(wanted or []) - {key(i) for i in items}
    if unknown:
        sys.exit("unknown %s: %s" % (label, sorted(unknown)))
    return [i for i in items if not wanted or key(i) in wanted]


def cmd_check(args: argparse.Namespace) -> int:
    matrix, cases = load()
    errors = validate(cases)
    versions = [("working tree", None), ("control " + matrix["control"]["label"], matrix["control"]["ref"])]
    for case in [] if errors else cases:
        for label, ref in versions:
            with tempfile.TemporaryDirectory(prefix="sddl-eval-check-") as tmp:
                try:
                    work = project.build(FIXTURES / case["fixture"], case, Path(tmp).resolve(), ref)
                    found = project.verify(work)
                    failed = failing_tests(work)
                    if failed != sorted(case["tests_fail"]):
                        found.append("failing tests %s, expected %s" % (failed, sorted(case["tests_fail"])))
                except (OSError, RuntimeError, ValueError, subprocess.TimeoutExpired) as exc:
                    found = [str(exc)]
            print("%-4s %-16s %s" % (case["id"], label, "FAILED" if found else "ok"))
            errors += ["%s, %s: %s" % (case["id"], label, e) for e in found]
    for error in errors:
        print("  -", error)
    files = [p.relative_to(project.CATALOG).as_posix() for p in HERE.rglob("*")
             if p.is_file() and "__pycache__" not in p.parts and p.name != ".DS_Store"]
    ignored = subprocess.run(["git", "-C", str(project.CATALOG), "check-ignore", "--no-index", "--stdin"], text=True,
                             input="\n".join(files), capture_output=True).stdout.split("\n")
    for path in filter(None, ignored):
        print("ignored by Git:", path)
        errors.append(path)
    for cli in sorted({c["cli"] for c in matrix["configs"]}):
        print("%-9s %s" % (cli, clis.version(cli) or "not found"))
    return 1 if errors else 0


def cmd_run(args: argparse.Namespace) -> int:
    matrix, every = load()
    cases = pick(every, args.case, lambda c: c["id"], "case")
    configs = pick(matrix["configs"], args.config, lambda c: c["id"], "config") if args.config \
        else [c for c in matrix["configs"] if c["gating"]]
    plan: List[Tuple[Dict[str, Any], Dict[str, Any], Optional[Dict[str, str]], int]] = []
    for case in cases:
        for cfg in configs:
            if not args.control_only:
                plan += [(case, cfg, None, rep) for rep in range(1, args.reps + 1)]
            if args.control or args.control_only:
                plan.append((case, cfg, matrix["control"], 1))
    for cfg in configs:
        rows = [p for p in plan if p[1] is cfg]
        print("%-22s %d attempt(s), %d turn(s)" % (cfg["id"], len(rows),
                                                   sum(len(prompts_for(c, cfg["cli"])) for c, _, _, _ in rows)))
    if not args.execute:
        print("Dry run. Add --execute to call the models.")
        return 0
    errors = validate(every)
    missing = sorted({c["cli"] for c in configs if not shutil.which(c["cli"])})
    if errors or missing or not plan:
        print("preflight failed:", errors, "missing CLIs:", missing)
        return 1

    RUNS.mkdir(parents=True, exist_ok=True)
    run_dir = Path(tempfile.mkdtemp(prefix=datetime.now().strftime("%Y%m%d-%H%M%S") + "-", dir=str(RUNS)))
    run_id = run_dir.name
    before = hashes(every)
    data: Dict[str, Any] = {
        "run_id": run_id, "date": run_id[:4] + "-" + run_id[4:6] + "-" + run_id[6:8], "hashes": before,
        "control": matrix["control"], "configs": configs, "attempts": [],
        "cli_versions": {c: clis.version(c) for c in sorted({c["cli"] for c in configs})}}
    tmp = Path(tempfile.mkdtemp(prefix="project-")).resolve()

    try:
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            for future in as_completed([pool.submit(attempt, *item, run_dir, tmp, args.timeout, matrix["judge"])
                                        for item in plan]):
                a = future.result()
                data["attempts"].append(a)
                print("%-4s %-22s %s#%d %-5s %5.0fs" % (a["case"], a["config"], "control " if a["control"] else "",
                                                       a["rep"], a["status"], a["duration_s"]), flush=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    data["unchanged"] = hashes(load()[1]) == before
    if not data["unchanged"]:
        print("WARNING: the package or its evals changed during the run")
    finish(data, run_dir)
    gating = {c["id"] for c in configs if c["gating"]}
    ok = all(r["status"] == "PASS" for cid, entry in data["summary"].get(SUITE, {}).items() if cid in gating
             for r in entry["cases"].values())
    return 0 if ok and data["unchanged"] else 1


def cmd_grade(args: argparse.Namespace) -> int:
    run_dir = RUNS / args.run_id
    data = read(run_dir / "results.json")
    matrix, every = load()
    cases = {c["id"]: c for c in every}
    configs = {c["id"]: c for c in data["configs"]}
    now_hashes = hashes(every)
    if now_hashes["inputs"] != data["hashes"]["inputs"]:
        print("WARNING: cases or fixtures changed since the run")
    data["hashes"]["grading"] = now_hashes["grading"]
    attempts = []
    for old in data["attempts"]:
        if old["case"] not in cases:
            sys.exit("%s is no longer a case" % old["case"])
        if not (run_dir / old["evidence"] / "meta.json").is_file():  # the runner failed before saving evidence
            attempts.append(old)
            continue
        attempts.append(grade_attempt(cases[old["case"]], configs[old["config"]], old["control"], old["rep"], run_dir,
                                      run_dir / old["evidence"], matrix["judge"], args.rejudge))
        if attempts[-1]["status"] != old["status"]:
            print("%s %s #%d: %s → %s" % (old["case"], old["config"], old["rep"], old["status"], attempts[-1]["status"]))
    data["attempts"] = attempts
    finish(data, run_dir)
    return 0


def approval_errors(data: Dict[str, Any], cases: List[Dict[str, Any]], entries: Dict[str, Any],
                    note: Optional[str]) -> List[str]:
    errors = [] if data.get("unchanged") else ["the package or its evals changed during the run"]
    now_hashes = hashes(cases)
    errors += ["%s changed since the run" % key for key in now_hashes if now_hashes[key] != data["hashes"][key]]
    ids = {c["id"] for c in cases}
    for config, entry in entries.items():
        if set(entry["cases"]) != ids:
            errors.append("%s: missing cases %s" % (config, sorted(ids - set(entry["cases"]))))
        for case, result in entry["cases"].items():
            if result["reps"] < APPROVE_REPS:
                errors.append("%s %s: %d of %d repetitions" % (config, case, result["reps"], APPROVE_REPS))
            if result["status"] == "INCOMPLETE":
                errors.append("%s %s: has attempts with ERROR" % (config, case))
            if result["status"] == "FAIL" and not note:
                errors.append("%s %s: FAIL needs --note" % (config, case))
    return errors


def cmd_approve(args: argparse.Namespace) -> int:
    data = read(RUNS / args.run_id / "results.json")
    cases = load()[1]
    summary = data["summary"].get(SUITE, {})
    entries = {c: e for c, e in summary.items() if e["cases"] and (not args.config or c in args.config)}
    errors = approval_errors(data, cases, entries, args.note) if entries else ["no matching config"]
    if errors:
        print("not approved:")
        for error in errors:
            print("  -", error)
        return 1
    control = read(RUNS / args.control_run / "results.json") if args.control_run else data
    if control["hashes"]["inputs"] != data["hashes"]["inputs"]:
        sys.exit("the control run used different cases or fixtures")
    clis_by_config = {c["id"]: c["cli"] for c in data["configs"]}
    rows = []
    for config, entry in entries.items():
        controls = control["summary"].get(SUITE, {}).get(config, {}).get("control", {})
        write(BASELINES / ("%s.json" % config), {
            "run_id": args.run_id, "date": data["date"], "package": package_version(), "model": data["models"][config],
            "cli": "%s %s" % (clis_by_config[config], data["cli_versions"][clis_by_config[config]]),
            "hashes": data["hashes"], "cases": entry["cases"], "control": controls,
            "control_package": control["control"]["label"], "note": args.note})
        results = entry["cases"].values()
        rows.append("| %s | %s | %s | %s | %d/%d | %d | %s | %s |" % (
            data["date"], package_version(), config, data["models"][config],
            sum(r["status"] == "PASS" for r in results), len(results), sum(r["unstable"] for r in results),
            "%d/%d" % (sum(r["status"] == "PASS" for r in controls.values()), len(controls)) if controls else "—",
            (args.note or "—").replace("|", "/")))
    with RESULTS.open("a", encoding="utf-8") as handle:
        handle.write("\n".join(rows) + "\n")
    print("approved: %s" % ", ".join(entries))
    return 0


def cmd_calibrate(args: argparse.Namespace) -> int:
    matrix, cases = load()
    questions = {(c["id"], q["id"]): q for c in cases for q in c.get("judge", [])}
    examples = read(HERE / "judge-examples.json")["examples"]

    def one(example: Dict[str, Any]) -> Tuple[bool, str]:
        question = questions[(example["case"], example["question"])]
        try:
            answer = judge.ask(matrix["judge"], [question], example["response"])["answers"][question["id"]]
            return answer["answer"] == example["answer"], "%s — %r" % (answer["answer"], answer["quote"][:120])
        except judge.JudgeError as exc:
            return False, "ERROR %s" % exc

    bad = 0
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        for example, (ok, detail) in zip(examples, pool.map(one, examples)):
            print("%-4s %s %s expected %s: %s" % ("ok" if ok else "BAD", example["case"], example["question"],
                                                 example["answer"], detail))
            bad += not ok
    return 1 if bad else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check", help="build every case for both package versions and verify it, no model calls")
    run = sub.add_parser("run", help="show the plan; --execute calls the models")
    run.add_argument("--case", action="append")
    run.add_argument("--config", action="append", help="default: every gating config")
    run.add_argument("--reps", type=int, default=1)
    run.add_argument("--jobs", type=int, default=3)
    run.add_argument("--timeout", type=int, default=600, help="seconds per turn")
    run.add_argument("--control", action="store_true", help="add one attempt per case against the control package")
    run.add_argument("--control-only", action="store_true")
    run.add_argument("--execute", action="store_true")
    grade = sub.add_parser("grade", help="score a saved run again")
    grade.add_argument("run_id")
    grade.add_argument("--rejudge", action="store_true", help="ignore saved judge answers")
    approve = sub.add_parser("approve", help="write baselines and results.md rows")
    approve.add_argument("run_id")
    approve.add_argument("--config", action="append")
    approve.add_argument("--control-run", help="run that holds the control attempts")
    approve.add_argument("--note")
    calibrate = sub.add_parser("calibrate", help="test the judge against judge-examples.json; calls the judge model")
    calibrate.add_argument("--jobs", type=int, default=3)
    args = parser.parse_args()
    return {"check": cmd_check, "run": cmd_run, "grade": cmd_grade, "approve": cmd_approve,
            "calibrate": cmd_calibrate}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
