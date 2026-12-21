#!/usr/bin/env python3
"""Cross-agent compatibility suite for task-ledger. Usage and policy: ../README.md."""

import argparse
import fnmatch
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

HERE = Path(__file__).resolve().parent
EVALS = HERE.parent
PKG = EVALS.parent
CATALOG = PKG.parents[2]
LOCAL = CATALOG / ".local" / "evals" / "task-ledger"
RUNS = LOCAL / "runs"
BASELINES = LOCAL / "baselines" / "compat"
RESULTS_MD = EVALS / "results.md"
SKILLS = ("tl-task", "tl-impact")
HOST_DIRS = {".claude", ".agents", ".opencode", ".codex"}
CHECK_KEYS = {"changes_only", "created", "frontmatter", "final_matches", "final_not_matches", "delegated_to", "refs"}

LAYOUT = {
    "claude": {"skills": ".claude/skills", "agent": ("claude/tl-impact-reader.md", ".claude/agents/tl-impact-reader.md")},
    "opencode": {"skills": ".agents/skills", "agent": ("opencode/tl-impact-reader.md", ".opencode/agents/tl-impact-reader.md")},
    "codex": {"skills": ".agents/skills", "agent": ("codex/tl-impact-reader.toml", ".codex/agents/tl-impact-reader.toml")},
}

# Adapted from harness/experimental/sdd-lite-evals/scripts/lib/providers.py (362bbc9).
DELEGATION_KEYS = {"subagent_type", "agent", "subagent", "agent_type", "agent_name", "role"}
TOKEN_KEYS = {"input_tokens", "output_tokens", "cached_input_tokens", "cache_read_input_tokens",
              "cache_creation_input_tokens", "reasoning_tokens", "total_tokens"}


def load() -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
    cases = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))
    matrix = json.loads((HERE / "matrix.json").read_text(encoding="utf-8"))
    return cases, matrix["configs"]


def validate(cases: Dict[str, Any], configs: List[Dict[str, Any]]) -> List[str]:
    errors = []
    ids = [c["id"] for c in cases["cases"]]
    if len(ids) != len(set(ids)):
        errors.append("duplicate case ids")
    for case in cases["cases"]:
        if not (EVALS / "fixtures" / case["fixture"] / "config.yaml").is_file():
            errors.append("%s: fixture %s has no config.yaml" % (case["id"], case["fixture"]))
        unknown = set(case["checks"]) - CHECK_KEYS
        if unknown or not case["checks"]:
            errors.append("%s: unknown or empty checks %s" % (case["id"], sorted(unknown)))
        refs = case["checks"].get("refs", {})
        patterns = refs.get("require_targets", []) + ([refs["forbid_target"]] if "forbid_target" in refs else [])
        for key in ("final_matches", "final_not_matches", "refs"):
            for rx in (patterns if key == "refs" else case["checks"].get(key, [])):
                try:
                    re.compile(rx)
                except re.error as exc:
                    errors.append("%s: bad regex %r (%s)" % (case["id"], rx, exc))
    cfg_ids = [c["id"] for c in configs]
    if len(cfg_ids) != len(set(cfg_ids)):
        errors.append("duplicate config ids")
    for cfg in configs:
        if cfg["cli"] not in LAYOUT:
            errors.append("%s: unknown cli %s" % (cfg["id"], cfg["cli"]))
        elif not (PKG / "agents" / LAYOUT[cfg["cli"]]["agent"][0]).is_file():
            errors.append("%s: missing agent template" % cfg["id"])
    for name in SKILLS:
        if not (PKG / "skills" / name / "SKILL.md").is_file():
            errors.append("missing skill %s" % name)
    return errors


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tree_hash(root: Path) -> str:
    files = sorted((p for p in root.rglob("*") if p.is_file() and p.name != ".DS_Store"),
                   key=lambda p: p.relative_to(root).as_posix())
    text = "".join("%s  %s\n" % (sha256(p), p.relative_to(root).as_posix()) for p in files)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def package_hashes() -> Dict[str, str]:
    return {name: tree_hash(PKG / name) for name in ("skills", "agents", "evals")}


def version() -> str:
    for line in (PKG / "CHANGELOG.md").read_text(encoding="utf-8").splitlines():
        match = re.match(r"^#{2,3} (\d+\.\d+)", line)
        if match:
            return match.group(1)
    return "unknown"


def cli_version(cli: str) -> Optional[str]:
    if not shutil.which(cli):
        return None
    try:
        out = subprocess.run([cli, "--version"], capture_output=True, text=True, timeout=30)
    except subprocess.TimeoutExpired:
        return "unknown"
    text = (out.stdout or out.stderr).strip()
    return text.splitlines()[0] if text else "unknown"


def setup(work: Path, case: Dict[str, Any], cli: str) -> None:
    shutil.copytree(EVALS / "fixtures" / case["fixture"], work / "registry",
                    ignore=shutil.ignore_patterns(".DS_Store"))
    for name in SKILLS:
        shutil.copytree(PKG / "skills" / name, work / LAYOUT[cli]["skills"] / name,
                        ignore=shutil.ignore_patterns(".DS_Store"))
    src, dest = LAYOUT[cli]["agent"]
    (work / dest).parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(PKG / "agents" / src, work / dest)


def snapshot(work: Path) -> Dict[str, str]:
    out = {}
    for path in sorted(work.rglob("*")):
        rel = path.relative_to(work)
        if path.is_file() and rel.parts[0] not in HOST_DIRS and path.name != ".DS_Store":
            out[rel.as_posix()] = sha256(path)
    return out


def command(cfg: Dict[str, Any], work: Path, prompt: str, last: Path) -> List[str]:
    cli, model, effort = cfg["cli"], cfg["model"], cfg.get("effort")
    if cli == "claude":
        cmd = ["claude", "-p", "--output-format", "stream-json", "--verbose", "--no-session-persistence",
               "--setting-sources", "project", "--strict-mcp-config", "--permission-mode", "acceptEdits",
               "--model", model]
        cmd += ["--effort", effort] if effort else []
    elif cli == "codex":
        cmd = ["codex", "exec", "--json", "--ephemeral", "--skip-git-repo-check", "--sandbox", "workspace-write",
               "-C", str(work), "-o", str(last), "-m", model]
        cmd += ["-c", 'model_reasoning_effort="%s"' % effort] if effort else []
    else:
        cmd = ["opencode", "run", "--format", "json", "--auto", "--dir", str(work), "-m", model]
        cmd += ["--variant", effort] if effort else []
    return cmd + [prompt]


def parse_events(stdout: str) -> List[Dict[str, Any]]:
    events = []
    for line in stdout.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if isinstance(event, dict):
            events.append(event)
    return events


def final_text(cli: str, events: List[Dict[str, Any]], last: Path) -> str:
    if cli == "claude":
        results = [e["result"] for e in events if e.get("type") == "result" and isinstance(e.get("result"), str)]
        return results[-1] if results else ""
    if cli == "codex":
        if last.is_file():
            return last.read_text(encoding="utf-8")
        items = [e["item"] for e in events if isinstance(e.get("item"), dict)]
        msgs = [i["text"] for i in items if i.get("type") == "agent_message" and isinstance(i.get("text"), str)]
        return msgs[-1] if msgs else ""
    parts = [e["part"] for e in events if isinstance(e.get("part"), dict)
             and e["part"].get("type") == "text" and isinstance(e["part"].get("text"), str)]
    if not parts:
        return ""
    message = parts[-1].get("messageID")
    return "\n".join(p["text"] for p in parts if message and p.get("messageID") == message) or parts[-1]["text"]


def delegated(events: List[Dict[str, Any]], agent: str) -> bool:
    def walk(value: Any) -> bool:
        if isinstance(value, dict):
            return any((k in DELEGATION_KEYS and v == agent) or walk(v) for k, v in value.items())
        if isinstance(value, list):
            return any(walk(v) for v in value)
        if isinstance(value, str) and value.lstrip().startswith("{") and agent in value:
            try:
                return walk(json.loads(value))
            except ValueError:
                return False
        return False
    return any(walk(e) for e in events)


def usage(events: List[Dict[str, Any]]) -> Dict[str, Any]:
    tokens: Dict[str, float] = {}
    cost = None

    def walk(value: Any) -> None:
        nonlocal cost
        if isinstance(value, dict):
            for key, child in value.items():
                if key in TOKEN_KEYS and isinstance(child, (int, float)):
                    tokens[key] = max(tokens.get(key, 0), child)
                elif key in ("total_cost_usd", "cost_usd", "cost") and isinstance(child, (int, float)):
                    cost = max(cost or 0.0, float(child))
                walk(child)
        elif isinstance(value, list):
            for child in value:
                walk(child)

    for event in events:
        walk(event)
    return {"tokens": tokens, "cost_usd": cost}


def frontmatter(path: Path) -> Dict[str, str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    out = {}
    for line in lines[1:]:
        if line.strip() == "---":
            break
        match = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if match:
            out[match.group(1)] = match.group(2).strip().strip("'\"")
    return out


def refs_entries(path: Path) -> List[Dict[str, Any]]:
    """Minimal reader for `refs` in block or one-line flow style; enough for the fixtures' YAML."""
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        return []
    entries, inside = [], False
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if re.match(r"^refs:\s*$", line):
            inside = True
        elif inside and re.match(r"^\S", line):
            inside = False
        elif inside and re.match(r"^\s*-\s", line):
            entries.append({"lines": [line]})
        elif inside and entries and line.strip():
            entries[-1]["lines"].append(line)
    for entry in entries:
        for key in ("kind", "target", "label"):
            rx = r"\b%s:\s*(\"[^\"]*\"|'[^']*'|[^,}]+)" % key
            match = next((m for m in (re.search(rx, line) for line in entry["lines"]) if m), None)
            entry[key] = match.group(1).strip().strip("'\"").strip() if match else None
        entry["one_line"] = len(entry["lines"]) == 1 and bool(re.match(r"^\s*-\s*\{.*\}\s*$", entry["lines"][0]))
    return entries


def evaluate(case: Dict[str, Any], cfg: Dict[str, Any], before: Dict[str, str], after: Dict[str, str],
             final: str, events: List[Dict[str, Any]], work: Path) -> List[Dict[str, str]]:
    checks = case["checks"]
    changed = sorted(p for p in set(before) | set(after) if before.get(p) != after.get(p))
    created = sorted(p for p in after if p not in before)
    out = []

    def add(name: str, ok: Optional[bool], detail: str) -> None:
        out.append({"check": name, "status": "INFO" if ok is None else ("PASS" if ok else "FAIL"), "detail": detail})

    if "changes_only" in checks:
        bad = [p for p in changed if not any(fnmatch.fnmatch(p, g) for g in checks["changes_only"])]
        add("changes_only", not bad, "unexpected: %s" % bad if bad else "changed: %s" % (changed or "none"))
    for glob in checks.get("created", []):
        hits = [p for p in created if fnmatch.fnmatch(p, glob)]
        add("created " + glob, len(hits) == 1, "matches: %s" % hits)
    spec = checks.get("frontmatter")
    if spec:
        hits = [p for p in after if fnmatch.fnmatch(p, spec["path"])]
        if len(hits) != 1:
            add("frontmatter", False, "files: %s" % hits)
        else:
            data = frontmatter(work / hits[0])
            problems = []
            if sorted(data) != sorted(spec["keys"]):
                problems.append("keys %s" % sorted(data))
            problems += ["%s=%r" % (k, data.get(k)) for k, v in spec.get("values", {}).items() if data.get(k) != v]
            add("frontmatter", not problems, "; ".join(problems) or "ok")
    for rx in checks.get("final_matches", []):
        add("final matches " + rx, bool(re.search(rx, final)), "")
    for rx in checks.get("final_not_matches", []):
        match = re.search(rx, final)
        add("final lacks " + rx, not match, "found: %r" % match.group(0) if match else "")
    spec = checks.get("refs")
    if spec:
        hits = [p for p in after if fnmatch.fnmatch(p, spec["path"])]
        if len(hits) != 1:
            add("refs", False, "files: %s" % hits)
        else:
            entries = refs_entries(work / hits[0])
            targets = [e["target"] or "" for e in entries]
            problems = ["code file %s" % t for t in targets if re.search(spec.get("forbid_target", r"$^"), t)]
            problems += ["missing %s" % rx for rx in spec.get("require_targets", [])
                         if not any(re.search(rx, t) for t in targets)]
            limit = spec.get("max_label_words")
            if limit:
                problems += ["long label %r" % e["label"] for e in entries
                             if e["label"] and len(e["label"].split()) > limit]
            if spec.get("one_line"):
                problems += ["multi-line %s" % e["target"] for e in entries if not e["one_line"]]
            add("refs", not problems, "; ".join(problems) or "targets: %s" % targets)
    spec = checks.get("delegated_to")
    if spec:
        found = delegated(events, spec["agent"])
        required = cfg["cli"] in spec.get("required_for", [])
        add("delegated to " + spec["agent"], found if required else None, "found" if found else "not found")
    return out


def attempt(case: Dict[str, Any], cfg: Dict[str, Any], rep: int, suffix: str, run_dir: Path,
            tmp: Path, timeout: int) -> Dict[str, Any]:
    root = tmp / case["id"] / cfg["id"] / str(rep)
    work = root / "work"
    work.mkdir(parents=True)
    setup(work, case, cfg["cli"])
    before = snapshot(work)
    prompt = case["prompt"] + suffix
    last = root / "last-message.txt"
    cmd = command(cfg, work, prompt, last)
    start = time.monotonic()
    try:
        proc = subprocess.run(cmd, cwd=str(work), stdin=subprocess.DEVNULL, capture_output=True, text=True,
                              timeout=timeout)
        code, stdout, stderr = proc.returncode, proc.stdout, proc.stderr
    except subprocess.TimeoutExpired as exc:
        code = 124
        stdout = exc.stdout.decode("utf-8", "replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        stderr = exc.stderr.decode("utf-8", "replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
    duration = round(time.monotonic() - start, 1)
    after = snapshot(work)
    events = parse_events(stdout)
    final = final_text(cfg["cli"], events, last)
    checks = evaluate(case, cfg, before, after, final, events, work)

    evidence = run_dir / "cases" / case["id"] / cfg["id"] / str(rep)
    evidence.mkdir(parents=True)
    (evidence / "prompt.txt").write_text(prompt + "\n", encoding="utf-8")
    (evidence / "trace.jsonl").write_text(stdout, encoding="utf-8")
    (evidence / "stderr.txt").write_text(stderr, encoding="utf-8")
    (evidence / "final.txt").write_text(final, encoding="utf-8")
    (evidence / "before.json").write_text(json.dumps(before, indent=1), encoding="utf-8")
    (evidence / "after.json").write_text(json.dumps(after, indent=1), encoding="utf-8")
    for rel in after:
        if before.get(rel) != after[rel]:
            target = evidence / "changed" / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(work / rel, target)

    if code != 0 or not events:
        status = "ERROR"
    else:
        status = "FAIL" if any(c["status"] == "FAIL" for c in checks) else "PASS"
    return {"case": case["id"], "config": cfg["id"], "attempt": rep, "status": status, "exit_code": code,
            "duration_s": duration, "checks": checks, "usage": usage(events),
            "command": cmd[:-1] + ["<prompt>"], "evidence": evidence.relative_to(run_dir).as_posix()}


def summarize(results: List[Dict[str, Any]], configs: List[Dict[str, Any]], case_ids: List[str]) -> Dict[str, Any]:
    summary = {}
    for cfg in configs:
        rows = {}
        for case_id in case_ids:
            statuses = [r["status"] for r in results if r["config"] == cfg["id"] and r["case"] == case_id]
            if statuses:
                rows[case_id] = {"statuses": statuses, "passed": statuses.count("PASS"),
                                 "consistent": len(set(statuses)) == 1}
        if rows:
            summary[cfg["id"]] = {
                "gating": cfg["gating"],
                "cases_passed": sum(1 for r in rows.values() if r["passed"] == len(r["statuses"])),
                "cases_consistent": sum(1 for r in rows.values() if r["consistent"]),
                "cases": rows,
            }
    return summary


def baseline_diff(summary: Dict[str, Any]) -> List[str]:
    lines = []
    for cfg_id, data in summary.items():
        pointer = BASELINES / ("%s.json" % cfg_id)
        if not pointer.is_file():
            lines.append("- %s: no baseline (first measurement)." % cfg_id)
            continue
        base_id = json.loads(pointer.read_text(encoding="utf-8"))["run_id"]
        base = json.loads((RUNS / base_id / "results.json").read_text(encoding="utf-8"))["summary"].get(cfg_id, {})
        for case_id, row in data["cases"].items():
            old = base.get("cases", {}).get(case_id)
            if old and Counter(old["statuses"]) != Counter(row["statuses"]):
                lines.append("- %s %s: %s → %s (baseline %s)" % (cfg_id, case_id, old["statuses"], row["statuses"], base_id))
    return lines or ["- No differences from the baselines."]


def report(meta: Dict[str, Any], results: List[Dict[str, Any]], summary: Dict[str, Any], case_ids: List[str]) -> str:
    out = ["# Compat run %s" % meta["run_id"], "",
           "Version %s · skills `%s` · agents `%s` · evals `%s`" % (
               meta["version"], meta["hashes"]["skills"][:12], meta["hashes"]["agents"][:12], meta["hashes"]["evals"][:12]),
           "", "| Config | Gating | " + " | ".join(case_ids) + " | Passed | Consistent |",
           "|---|---|" + "---|" * len(case_ids) + "---|---|"]
    for cfg_id, data in summary.items():
        cells = []
        for case_id in case_ids:
            row = data["cases"].get(case_id)
            cells.append("%d/%d" % (row["passed"], len(row["statuses"])) if row else "—")
        out.append("| %s | %s | %s | %d/%d | %d/%d |" % (
            cfg_id, "yes" if data["gating"] else "no", " | ".join(cells),
            data["cases_passed"], len(data["cases"]), data["cases_consistent"], len(data["cases"])))
    out += ["", "## Failures", ""]
    failures = [r for r in results if r["status"] != "PASS"]
    for r in failures:
        bad = [c for c in r["checks"] if c["status"] == "FAIL"]
        reason = "; ".join("%s (%s)" % (c["check"], c["detail"]) for c in bad) or "exit code %s" % r["exit_code"]
        out.append("- %s %s #%d %s: %s — `%s`" % (r["case"], r["config"], r["attempt"], r["status"], reason, r["evidence"]))
    if not failures:
        out.append("- None.")
    out += ["", "## Against baselines", ""] + baseline_diff(summary)
    out += ["", "## CLIs", ""] + ["- %s: %s" % (k, v) for k, v in meta["cli_versions"].items()]
    return "\n".join(out) + "\n"


def cmd_check(args: argparse.Namespace) -> int:
    cases, configs = load()
    errors = validate(cases, configs)
    for cli in sorted({c["cli"] for c in configs}):
        print("%-9s %s" % (cli, cli_version(cli) or "NOT FOUND"))
    for err in errors:
        print("ERROR", err)
    print("static check:", "FAIL" if errors else "PASS")
    return 1 if errors else 0


def select(args: argparse.Namespace) -> Tuple[Dict[str, Any], List[Dict[str, Any]], List[Dict[str, Any]]]:
    cases, configs = load()
    chosen_cases = [c for c in cases["cases"] if not args.case or c["id"] in args.case]
    chosen_cfgs = [c for c in configs if not args.config or c["id"] in args.config]
    unknown = set(args.case or []) - {c["id"] for c in cases["cases"]}
    unknown |= set(args.config or []) - {c["id"] for c in configs}
    if unknown:
        sys.exit("unknown case or config: %s" % sorted(unknown))
    return cases, chosen_cases, chosen_cfgs


def cmd_run(args: argparse.Namespace) -> int:
    cases, chosen_cases, chosen_cfgs = select(args)
    plan = [(case, cfg, rep) for cfg in chosen_cfgs for case in chosen_cases
            for rep in range(1, (args.reps or cfg["reps"]) + 1)]
    for cfg in chosen_cfgs:
        n = sum(1 for _, c, _ in plan if c is cfg)
        print("%-26s %s %s %s: %d run(s)" % (cfg["id"], cfg["cli"], cfg["model"], cfg.get("effort") or "-", n))
    print("total: %d run(s)" % len(plan))
    if not args.execute:
        print("Dry run. Add --execute to call the models.")
        return 0
    errors = validate(*load())
    missing = sorted({cfg["cli"] for cfg in chosen_cfgs if not shutil.which(cfg["cli"])})
    if errors or missing:
        print("preflight failed:", errors, "missing CLIs:", missing)
        return 1

    run_id = datetime.now().strftime("%Y%m%d-%H%M%S") + "-compat"
    run_dir = RUNS / run_id
    run_dir.mkdir(parents=True)
    hashes = package_hashes()
    meta = {"run_id": run_id, "suite": "compat", "local_date": datetime.now().strftime("%Y-%m-%d"),
            "version": version(), "hashes": hashes,
            "cli_versions": {cli: cli_version(cli) for cli in sorted({c["cli"] for c in chosen_cfgs})},
            "configs": chosen_cfgs, "cases": [c["id"] for c in chosen_cases]}
    tmp = Path(tempfile.mkdtemp(prefix="tl-compat-"))
    results = []
    try:
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            futures = [pool.submit(attempt, case, cfg, rep, cases["prompt_suffix"], run_dir, tmp, args.timeout)
                       for case, cfg, rep in plan]
            for future in futures:
                result = future.result()
                results.append(result)
                print("%-4s %-26s #%d %-5s %5.0fs" % (result["case"], result["config"], result["attempt"],
                                                      result["status"], result["duration_s"]), flush=True)
    finally:
        if args.keep_work:
            print("work kept in", tmp)
        else:
            shutil.rmtree(tmp, ignore_errors=True)

    meta["package_unchanged"] = package_hashes() == hashes
    case_ids = [c["id"] for c in chosen_cases]
    summary = summarize(results, chosen_cfgs, case_ids)
    (run_dir / "results.json").write_text(json.dumps({**meta, "summary": summary, "attempts": results},
                                                     indent=1, ensure_ascii=False), encoding="utf-8")
    (run_dir / "report.md").write_text(report(meta, results, summary, case_ids), encoding="utf-8")
    print("results:", run_dir / "report.md")
    if not meta["package_unchanged"]:
        print("WARNING: skills/, agents/ or evals/ changed during the run")
    gating_bad = [r for r in results if r["status"] != "PASS" and
                  next(c for c in chosen_cfgs if c["id"] == r["config"])["gating"]]
    return 1 if gating_bad or not meta["package_unchanged"] else 0


def cmd_approve(args: argparse.Namespace) -> int:
    run_dir = RUNS / args.run_id
    data = json.loads((run_dir / "results.json").read_text(encoding="utf-8"))
    BASELINES.mkdir(parents=True, exist_ok=True)
    if not RESULTS_MD.is_file():
        sys.exit("missing %s" % RESULTS_MD)
    rows = []
    for cfg_id, summary in data["summary"].items():
        if args.config and cfg_id not in args.config:
            continue
        (BASELINES / ("%s.json" % cfg_id)).write_text(json.dumps({"run_id": args.run_id}) + "\n", encoding="utf-8")
        n = len(summary["cases"])
        reps = max(len(r["statuses"]) for r in summary["cases"].values())
        rows.append("| %s | %s | compat | %s | %d/%d | %d/%d (×%d) | %s |" % (
            data["local_date"], data["version"], cfg_id, summary["cases_passed"], n,
            summary["cases_consistent"], n, reps, args.note or "—"))
    with RESULTS_MD.open("a", encoding="utf-8") as handle:
        handle.write("\n".join(rows) + "\n")
    print("baselines updated and %d row(s) added to %s" % (len(rows), RESULTS_MD.relative_to(CATALOG)))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check", help="static checks and CLI versions, no model calls")
    run = sub.add_parser("run", help="plan the matrix; --execute calls the models")
    run.add_argument("--case", action="append")
    run.add_argument("--config", action="append")
    run.add_argument("--reps", type=int)
    run.add_argument("--jobs", type=int, default=1)
    run.add_argument("--timeout", type=int, default=300)
    run.add_argument("--execute", action="store_true")
    run.add_argument("--keep-work", action="store_true")
    approve = sub.add_parser("approve", help="set baselines and append rows to results.md")
    approve.add_argument("run_id")
    approve.add_argument("--config", action="append")
    approve.add_argument("--note")
    args = parser.parse_args()
    return {"check": cmd_check, "run": cmd_run, "approve": cmd_approve}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
