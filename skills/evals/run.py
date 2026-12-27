#!/usr/bin/env python3
"""Evals for the stable skills. Usage and policy: README.md."""

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from lib import checks, clis, judge, repos, report  # noqa: E402

CATALOG = HERE.parents[1]
STABLE = CATALOG / "skills" / "stable"
RUNS = CATALOG / ".local" / "evals" / "skills" / "runs"
BASELINES = HERE / "baselines"
RESULTS = HERE / "results.md"
SMOKE = "smoke"
KINDS = {"behavior", "activation", "smoke"}
# Raw names that Git or an agent working in this catalog would treat as real.
RAW_NAMES = {".gitignore", "CLAUDE.md", "AGENTS.md", "dist", "build", "node_modules", ".claude", ".agents"}
APPROVE_REPS = 3

Suite = Dict[str, Any]


def read(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def write(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = data if isinstance(data, str) else json.dumps(data, indent=1, ensure_ascii=False) + "\n"
    path.write_text(text, encoding="utf-8")


def digest(data: Any) -> str:
    return hashlib.sha256(json.dumps(data, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def load_suite(name: str) -> Suite:
    folder = HERE / name
    registry, common = checks.load_module(folder)
    return {"name": name, "folder": folder, "skill": None if name == SMOKE else STABLE / name,
            "cases": read(folder / "cases.json")["cases"], "registry": registry, "common": common}


def suite_names() -> List[str]:
    return sorted(p.parent.name for p in HERE.glob("*/cases.json"))


def hashes(suite: Suite) -> Dict[str, str]:
    """skill: what is installed. inputs: what the agent receives. grading: how it is scored."""
    folder, cases = suite["folder"], suite["cases"]
    setup = ("id", "kind", "fixture", "repo", "turns", "control_turns")
    scoring = ("id", "activates", "source_named", "allow", "checks", "judge", "judge_diff")
    ignore = repos.NOT_INSTALLED + ("*.pyc",)
    lib = [(p.name, p.read_text(encoding="utf-8")) for p in sorted((HERE / "lib").glob("*.py"))]
    own = folder / "checks.py"
    return {
        "skill": repos.tree_hash(suite["skill"], ignore) if suite["skill"] else "",
        "inputs": digest([repos.tree_hash(folder / "fixtures"), [{k: c.get(k) for k in setup} for c in cases]]),
        "grading": digest([lib, own.read_text(encoding="utf-8") if own.is_file() else "",
                           [{k: c.get(k) for k in scoring} for c in cases], read(HERE / "matrix.json")["judge"]]),
    }


def validate(suite: Suite) -> List[str]:
    errors, seen = [], set()
    folder = suite["folder"]
    if suite["skill"] and not (suite["skill"] / "SKILL.md").is_file():
        errors.append("%s: no such stable skill" % suite["name"])
    errors += ["COMMON names unknown check %s" % n for n in suite["common"] if n not in suite["registry"]]
    for case in suite["cases"]:
        cid = case.get("id", "?")
        if cid in seen:
            errors.append("%s: duplicated id" % cid)
        seen.add(cid)
        if case.get("kind") not in KINDS:
            errors.append("%s: unknown kind" % cid)
        if case.get("kind") == "activation" and not isinstance(case.get("activates"), bool):
            errors.append("%s: activation cases need activates" % cid)
        for key in ("turns", "control_turns"):
            turns = case.get(key, [] if key == "control_turns" else None)
            if not isinstance(turns, list) or not all(isinstance(t, str) and t.strip() for t in turns) \
                    or (key == "turns" and not turns):
                errors.append("%s: invalid %s" % (cid, key))
        fixture = folder / "fixtures" / str(case.get("fixture"))
        for step in case.get("repo", []):
            if len(step) != 1 or not set(step) <= repos.STEPS:
                errors.append("%s: invalid repo step %s" % (cid, step))
            elif "layer" in step and not (fixture / step["layer"]).is_dir():
                errors.append("%s: missing layer %s" % (cid, step["layer"]))
        for spec in case.get("checks", []):
            if spec.get("use") not in suite["registry"]:
                errors.append("%s: unknown check %s" % (cid, spec.get("use")))
        for q in case.get("judge", []):
            if not isinstance(q.get("expected"), bool) or not q.get("question") or not q.get("id"):
                errors.append("%s: judge questions need id, question and expected" % cid)
        if case.get("truth") and not (folder / case["truth"]).is_file():
            errors.append("%s: missing truth script" % cid)
    for path in (folder / "fixtures").rglob("*"):
        if path.name in RAW_NAMES:
            errors.append("rename %s with a leading underscore" % path.relative_to(HERE))
    return errors


def grade_attempt(suite: Suite, case: Dict[str, Any], cfg: Dict[str, Any], control: bool, rep: int,
                  run_dir: Path, evidence: Path, judge_cfg: Dict[str, Any], rejudge: bool = False) -> Dict[str, Any]:
    """Score an attempt from its saved evidence only."""
    meta = read(evidence / "meta.json")
    states = [read(evidence / ("state-%d.json" % i)) for i in range(meta["turns"] + 1)]
    ctx = checks.Context(case, cfg["cli"], suite["skill"].name if suite["skill"] else None, control,
                         [checks.read_turn(cfg["cli"], evidence / ("turn-%d" % (i + 1)), states[i], states[i + 1])
                          for i in range(meta["turns"])])
    rows = checks.evaluate(ctx, suite["registry"], suite["common"])
    error, judge_usd = meta["error"], 0.0
    questions = [q for q in case.get("judge", []) if q.get("control" if control else "skill", not control)]
    if questions and not error:
        response = "\n\n".join("[Turn %d]\n%s" % (i, t.final) for i, t in enumerate(ctx.turns, 1)) \
            if len(ctx.turns) > 1 else ctx.final
        diff = (evidence / "change.diff").read_text(encoding="utf-8") if case.get("judge_diff") else ""
        key = digest([judge_cfg, judge.build_prompt(questions, response, diff)])
        cache = evidence / "judge.json"
        saved = read(cache) if cache.is_file() and not rejudge else {}
        try:
            if saved.get("key") != key:
                saved = {"key": key, **judge.ask(judge_cfg, questions, response, diff)}
                write(cache, saved)
            judge_usd = saved["cost_usd"]
            for q in questions:
                got = saved["answers"][q["id"]]
                rows.append({"check": "judge:" + q["id"], "critical": False,
                             "status": "PASS" if got["answer"] == q["expected"] else "FAIL",
                             "detail": "%s — %r" % ("yes" if got["answer"] else "no", got["quote"][:200])})
        except judge.JudgeError as exc:
            error = "judge: %s" % exc
    return {"skill": suite["name"], "case": case["id"], "config": cfg["id"], "control": control, "rep": rep,
            "status": report.attempt_status(rows, error), "error": error, "checks": rows, "model": meta["model"],
            "duration_s": meta["duration_s"], "cost_usd": meta["cost_usd"], "usage": meta["usage"],
            "judge_usd": judge_usd, "evidence": evidence.relative_to(run_dir).as_posix()}


def execute(suite: Suite, case: Dict[str, Any], cfg: Dict[str, Any], control: bool, rep: int,
            run_dir: Path, tmp: Path, timeout: int) -> Path:
    label = ("control-%d" if control else "%d") % rep
    evidence = run_dir / "cases" / suite["name"] / case["id"] / cfg["id"] / label
    root = Path(tempfile.mkdtemp(dir=str(tmp)))  # the path is visible to the agent: no skill or case names
    work = repos.build(suite["folder"] / "fixtures" / case["fixture"], case.get("repo", []), root)
    remote = root / "remote.git"
    if suite["skill"] and not control:
        repos.install_skill(suite["skill"], work, cfg["cli"])
    base = case.get("judge_diff")
    if base:
        write(evidence / "change.diff", repos.git(work, "diff", *base))
    prompts = case.get("control_turns") or case["turns"] if control else case["turns"]
    states = [repos.snapshot(work)]
    write(evidence / "state-0.json", states[0])
    session, error, usages, model = None, None, [], cfg["model"]
    start = time.monotonic()
    for number, prompt in enumerate(prompts, 1):
        folder = evidence / ("turn-%d" % number)
        last = root / ("last-%d.txt" % number)
        cmd = clis.command(cfg, work, remote if remote.is_dir() else None, prompt, last, len(prompts) > 1, session)
        code, out, err = clis.execute(cmd, work, repos.git_env(), timeout)
        events = clis.parse_events(out)
        for name, text in (("prompt.txt", prompt), ("trace.jsonl", out), ("stderr.txt", err),
                           ("final.txt", clis.final_text(cfg["cli"], events, last))):
            write(folder / name, text)
        states.append(repos.snapshot(work))
        write(evidence / ("state-%d.json" % number), states[-1])
        for rel in checks.changed(states[-2]["files"], states[-1]["files"]):
            if (work / rel).is_file():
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
    write(evidence / "meta.json", {"turns": len(states) - 1, "error": error, "model": model,
                                   "duration_s": round(time.monotonic() - start, 1), "usage": usages,
                                   "cost_usd": clis.session_cost(cfg["cli"], usages)})
    return evidence


def finish(data: Dict[str, Any], run_dir: Path) -> None:
    data["attempts"].sort(key=lambda a: (a["skill"], a["case"], a["config"], a["control"], a["rep"]))
    data["models"] = {a["config"]: a["model"] for a in data["attempts"]}
    data["summary"] = report.summarize(data["attempts"])
    baselines = {(s, c): baseline(s, c) for s, configs in data["summary"].items() for c in configs}
    write(run_dir / "results.json", data)
    write(run_dir / "report.md", report.render(data, baselines))
    print("report:", run_dir / "report.md")


def baseline(skill: str, config: str) -> Optional[Dict[str, Any]]:
    path = BASELINES / skill / ("%s.json" % config)
    return read(path) if path.is_file() else None


def pick(items: List[Any], wanted: Optional[List[str]], key: Any, label: str) -> List[Any]:
    unknown = set(wanted or []) - {key(i) for i in items}
    if unknown:
        sys.exit("unknown %s: %s" % (label, sorted(unknown)))
    return [i for i in items if not wanted or key(i) in wanted]


def cmd_check(args: argparse.Namespace) -> int:
    bad = 0
    for name in suite_names():
        suite = load_suite(name)
        errors = validate(suite)
        if not errors:
            for case in suite["cases"]:
                with tempfile.TemporaryDirectory(prefix="skill-eval-check-") as tmp:
                    try:
                        work = repos.build(suite["folder"] / "fixtures" / case["fixture"], case.get("repo", []),
                                           Path(tmp).resolve())
                        if case.get("truth"):
                            proc = subprocess.run(["node", str(suite["folder"] / case["truth"]), str(work)],
                                                  capture_output=True, text=True, timeout=60)
                            if proc.returncode:
                                errors.append("%s: truth failed: %s" % (case["id"], proc.stderr.strip()[-400:]))
                    except (OSError, RuntimeError, ValueError, subprocess.TimeoutExpired) as exc:
                        errors.append("%s: %s" % (case["id"], exc))
        print("%-24s %d case(s) %s" % (name, len(suite["cases"]), "ok" if not errors else "FAILED"))
        for error in errors:
            print("  -", error)
        bad += len(errors)
    files = [p.relative_to(CATALOG).as_posix() for p in HERE.rglob("*")
             if p.is_file() and "__pycache__" not in p.parts and p.name != ".DS_Store"]
    ignored = subprocess.run(["git", "-C", str(CATALOG), "check-ignore", "--no-index", "--stdin"], text=True,
                             input="\n".join(files), capture_output=True).stdout.split("\n")
    for path in filter(None, ignored):
        print("ignored by Git:", path)
        bad += 1
    for cli in sorted({c["cli"] for c in read(HERE / "matrix.json")["configs"]}):
        print("%-9s %s" % (cli, clis.version(cli) or "not found"))
    return 1 if bad else 0


def cmd_run(args: argparse.Namespace) -> int:
    matrix = read(HERE / "matrix.json")
    names = pick(suite_names(), args.skill, str, "skill") if args.skill else [n for n in suite_names() if n != SMOKE]
    suites = [load_suite(n) for n in names]
    configs = pick(matrix["configs"], args.config, lambda c: c["id"], "config") if args.config \
        else [c for c in matrix["configs"] if c["gating"]]
    pick([c for s in suites for c in s["cases"]], args.case, lambda c: c["id"], "case")
    plan: List[Tuple[Suite, Dict[str, Any], Dict[str, Any], bool, int]] = []
    for suite in suites:
        for case in suite["cases"]:
            if args.case and case["id"] not in args.case:
                continue
            for cfg in configs:
                if not args.control_only:
                    plan += [(suite, case, cfg, False, rep) for rep in range(1, args.reps + 1)]
                if (args.control or args.control_only) and case["kind"] == "behavior":
                    plan.append((suite, case, cfg, True, 1))
    for cfg in configs:
        rows = [p for p in plan if p[2] is cfg]
        turns = sum(len(c.get("control_turns") or c["turns"]) if ctl else len(c["turns"]) for _, c, _, ctl, _ in rows)
        print("%-26s %d attempt(s), %d turn(s)" % (cfg["id"], len(rows), turns))
    if not args.execute:
        print("Dry run. Add --execute to call the models.")
        return 0
    errors = [e for s in suites for e in validate(s)]
    missing = sorted({c["cli"] for c in configs if not shutil.which(c["cli"])})
    if errors or missing or not plan:
        print("preflight failed:", errors, "missing CLIs:", missing)
        return 1

    RUNS.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    run_dir = Path(tempfile.mkdtemp(prefix=stamp + "-", dir=str(RUNS)))  # parallel runs share the second
    run_id = run_dir.name
    before = {s["name"]: hashes(s) for s in suites}
    data: Dict[str, Any] = {
        "run_id": run_id, "date": run_id[:4] + "-" + run_id[4:6] + "-" + run_id[6:8], "hashes": before,
        "cli_versions": {c: clis.version(c) for c in sorted({c["cli"] for c in configs} | {"claude"})},
        "configs": configs, "attempts": []}
    tmp = Path(tempfile.mkdtemp(prefix="project-")).resolve()

    def one(suite: Suite, case: Dict[str, Any], cfg: Dict[str, Any], control: bool, rep: int) -> Dict[str, Any]:
        evidence = execute(suite, case, cfg, control, rep, run_dir, tmp, args.timeout)
        return grade_attempt(suite, case, cfg, control, rep, run_dir, evidence, matrix["judge"])

    try:
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            futures = [pool.submit(one, *item) for item in plan]
            for future in as_completed(futures):
                a = future.result()
                data["attempts"].append(a)
                print("%-5s %-26s %s#%d %-5s %5.0fs" % (a["case"], a["config"], "control " if a["control"] else "",
                                                        a["rep"], a["status"], a["duration_s"]), flush=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    data["unchanged"] = {n: hashes(load_suite(n)) for n in names} == before
    if not data["unchanged"]:
        print("WARNING: a skill or its evals changed during the run")
    finish(data, run_dir)
    gating = {c["id"] for c in configs if c["gating"]}
    ok = all(r["status"] == "PASS" for s in data["summary"].values() for cid, e in s.items() if cid in gating
             for r in e["cases"].values())
    return 0 if ok and data["unchanged"] else 1


def cmd_grade(args: argparse.Namespace) -> int:
    run_dir = RUNS / args.run_id
    data = read(run_dir / "results.json")
    matrix = read(HERE / "matrix.json")
    configs = {c["id"]: c for c in data["configs"]}
    suites = {name: load_suite(name) for name in data["hashes"]}
    for name, suite in suites.items():
        now = hashes(suite)
        if now["inputs"] != data["hashes"][name]["inputs"]:
            print("WARNING: %s: cases or fixtures changed since the run; approve will reject it" % name)
        data["hashes"][name]["grading"] = now["grading"]
    attempts = []
    for old in data["attempts"]:
        case = next((c for c in suites[old["skill"]]["cases"] if c["id"] == old["case"]), None)
        if not case:
            sys.exit("%s is no longer a case" % old["case"])
        attempts.append(grade_attempt(suites[old["skill"]], case, configs[old["config"]], old["control"], old["rep"],
                                      run_dir, run_dir / old["evidence"], matrix["judge"], args.rejudge))
        if attempts[-1]["status"] != old["status"]:
            print("%s %s #%d: %s → %s" % (old["case"], old["config"], old["rep"], old["status"],
                                          attempts[-1]["status"]))
    data["attempts"] = attempts
    finish(data, run_dir)
    return 0


def approval_errors(data: Dict[str, Any], suite: Suite, entries: Dict[str, Any], note: Optional[str]) -> List[str]:
    errors = []
    if not data.get("unchanged"):
        errors.append("the skill or its evals changed during the run")
    now = hashes(suite)
    errors += ["%s changed since the run" % k for k in now if now[k] != data["hashes"][suite["name"]][k]]
    ids = {c["id"] for c in suite["cases"]}
    for config, entry in entries.items():
        if set(entry["cases"]) != ids:
            errors.append("%s: missing cases %s" % (config, sorted(ids - set(entry["cases"]))))
        for case, r in entry["cases"].items():
            if r["reps"] < APPROVE_REPS:
                errors.append("%s %s: %d of %d repetitions" % (config, case, r["reps"], APPROVE_REPS))
            if r["status"] == "INCOMPLETE":
                errors.append("%s %s: has attempts with ERROR" % (config, case))
            if r["status"] == "FAIL" and not note:
                errors.append("%s %s: FAIL needs --note" % (config, case))
    return errors


def cmd_approve(args: argparse.Namespace) -> int:
    data = read(RUNS / args.run_id / "results.json")
    if args.skill == SMOKE or args.skill not in data["summary"]:
        sys.exit("%s is not in this run or cannot be approved" % args.skill)
    suite = load_suite(args.skill)
    entries = {c: e for c, e in data["summary"][args.skill].items() if not args.config or c in args.config}
    errors = approval_errors(data, suite, entries, args.note) if entries else ["no matching config"]
    if errors:
        print("not approved:")
        for error in errors:
            print("  -", error)
        return 1
    control = read(RUNS / args.control_run / "results.json") if args.control_run else data
    if control["hashes"].get(args.skill, {}).get("inputs") != data["hashes"][args.skill]["inputs"]:
        sys.exit("the control run used different cases or fixtures")
    clis_by_config = {c["id"]: c["cli"] for c in data["configs"]}
    rows = []
    for config, entry in entries.items():
        controls = control["summary"].get(args.skill, {}).get(config, {}).get("control", {})
        write(BASELINES / args.skill / ("%s.json" % config), {
            "run_id": args.run_id, "date": data["date"], "model": data["models"][config],
            "cli": "%s %s" % (clis_by_config[config], data["cli_versions"][clis_by_config[config]]),
            "hashes": data["hashes"][args.skill], "cases": entry["cases"], "control": controls, "note": args.note})
        results = entry["cases"].values()
        rows.append("| %s | %s | %s | %s | %d/%d | %d | %s | %s |" % (
            data["date"], args.skill, config, data["models"][config], sum(r["status"] == "PASS" for r in results),
            len(results), sum(r["unstable"] for r in results),
            "%d/%d" % (sum(r["status"] == "PASS" for r in controls.values()), len(controls)) if controls else "—",
            (args.note or "—").replace("|", "/")))
    with RESULTS.open("a", encoding="utf-8") as handle:
        handle.write("\n".join(rows) + "\n")
    print("approved %s: %s" % (args.skill, ", ".join(entries)))
    return 0


def cmd_calibrate(args: argparse.Namespace) -> int:
    suite, cfg = load_suite(args.skill), read(HERE / "matrix.json")["judge"]
    questions = {(c["id"], q["id"]): q for c in suite["cases"] for q in c.get("judge", [])}
    examples = read(suite["folder"] / "judge-examples.json")["examples"]
    covered = {k: {e["answer"] for e in examples if (e["case"], e["question"]) == k} for k in questions}
    bad = 0
    for key, answers in covered.items():
        if answers != {True, False}:
            print("%s %s: needs a yes and a no example" % key)
            bad += 1

    def one(example: Dict[str, Any]) -> Tuple[bool, str]:
        question = questions[(example["case"], example["question"])]
        try:
            got = judge.ask(cfg, [question], example["response"], example.get("diff", ""))
            answer = got["answers"][question["id"]]
            return answer["answer"] == example["answer"], "%s — %r" % (answer["answer"], answer["quote"][:120])
        except judge.JudgeError as exc:
            return False, "ERROR %s" % exc

    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        for example, (ok, detail) in zip(examples, pool.map(one, examples)):
            print("%-4s %s %s expected %s: %s" % ("ok" if ok else "BAD", example["case"], example["question"],
                                                 example["answer"], detail))
            bad += not ok
    return 1 if bad else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check", help="validate cases and fixtures, no model calls")
    run = sub.add_parser("run", help="show the plan; --execute calls the models")
    run.add_argument("--skill", action="append")
    run.add_argument("--case", action="append")
    run.add_argument("--config", action="append", help="default: every gating config")
    run.add_argument("--reps", type=int, default=1)
    run.add_argument("--jobs", type=int, default=3)
    run.add_argument("--timeout", type=int, default=300, help="seconds per turn")
    run.add_argument("--control", action="store_true", help="add one attempt without the skill per behavior case")
    run.add_argument("--control-only", action="store_true")
    run.add_argument("--execute", action="store_true")
    grade = sub.add_parser("grade", help="score a saved run again")
    grade.add_argument("run_id")
    grade.add_argument("--rejudge", action="store_true", help="ignore saved judge answers")
    approve = sub.add_parser("approve", help="write baselines and results.md rows")
    approve.add_argument("run_id")
    approve.add_argument("--skill", required=True)
    approve.add_argument("--config", action="append")
    approve.add_argument("--control-run", help="run that holds the control attempts")
    approve.add_argument("--note")
    calibrate = sub.add_parser("calibrate", help="test the judge against judge-examples.json")
    calibrate.add_argument("--skill", required=True)
    calibrate.add_argument("--jobs", type=int, default=3)
    args = parser.parse_args()
    return {"check": cmd_check, "run": cmd_run, "grade": cmd_grade, "approve": cmd_approve,
            "calibrate": cmd_calibrate}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
