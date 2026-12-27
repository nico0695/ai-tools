"""Case results, summaries, baselines and Markdown reports."""

from typing import Any, Dict, List, Optional

MIN_PASS = 2 / 3


def attempt_status(checks: List[Dict[str, Any]], error: Optional[str]) -> str:
    if any(c["status"] == "FAIL" and c["critical"] for c in checks):
        return "FAIL"
    if error or any(c["status"] == "ERROR" for c in checks):
        return "ERROR"
    return "FAIL" if any(c["status"] == "FAIL" for c in checks) else "PASS"


def case_result(attempts: List[Dict[str, Any]]) -> Dict[str, Any]:
    passed = sum(a["status"] == "PASS" for a in attempts)
    critical = any(c["critical"] and c["status"] == "FAIL" for a in attempts for c in a["checks"])
    if critical:
        status = "FAIL"
    elif any(a["status"] == "ERROR" for a in attempts):
        status = "INCOMPLETE"
    else:
        status = "PASS" if passed / len(attempts) >= MIN_PASS else "FAIL"
    return {"status": status, "passed": passed, "reps": len(attempts), "critical": critical,
            "unstable": status == "PASS" and passed < len(attempts)}


def summarize(attempts: List[Dict[str, Any]]) -> Dict[str, Any]:
    """skill -> config -> {"cases": {id: result}, "control": {id: result}}"""
    groups: Dict[tuple, List[Dict[str, Any]]] = {}
    for a in attempts:
        groups.setdefault((a["skill"], a["config"], "control" if a["control"] else "cases", a["case"]), []).append(a)
    out: Dict[str, Any] = {}
    for (skill, config, section, case), rows in groups.items():
        entry = out.setdefault(skill, {}).setdefault(config, {"cases": {}, "control": {}})
        entry[section][case] = case_result(rows)
    return out


def cell(result: Optional[Dict[str, Any]]) -> str:
    if not result:
        return "—"
    mark = {"PASS": "", "FAIL": " ✗", "INCOMPLETE": " ?"}[result["status"]]
    return "%d/%d%s%s" % (result["passed"], result["reps"], mark,
                          " critical" if result["critical"] else " unstable" if result["unstable"] else "")


def baseline_diff(entry: Dict[str, Any], baseline: Optional[Dict[str, Any]], model: str) -> List[str]:
    if not baseline:
        return ["no baseline (first measurement)"]
    lines = []
    if baseline["model"] != model:
        lines.append("model changed: %s → %s" % (baseline["model"], model))
    for case, now in entry["cases"].items():
        old = baseline["cases"].get(case)
        if not old:
            lines.append("%s: new case" % case)
        elif (old["status"], old["passed"] / old["reps"]) != (now["status"], now["passed"] / now["reps"]):
            lines.append("%s: %s → %s" % (case, cell(old), cell(now)))
    return lines or ["no differences"]


def _reasons(attempt: Dict[str, Any]) -> str:
    bad = ["%s%s (%s)" % (c["check"], " [critical]" if c["critical"] else "", c["detail"] or "no detail")
           for c in attempt["checks"] if c["status"] in ("FAIL", "ERROR")]
    return "; ".join(([attempt["error"]] if attempt.get("error") else []) + bad)


def render(data: Dict[str, Any], baselines: Dict[tuple, Optional[Dict[str, Any]]]) -> str:
    out = ["# Eval run %s" % data["run_id"], ""]
    for skill, configs in data["summary"].items():
        cases = list(dict.fromkeys(c for e in configs.values() for s in ("cases", "control") for c in e[s]))
        out += ["## %s" % skill, "", "| Config | " + " | ".join(cases) + " |", "|---|" + "---|" * len(cases)]
        for config, entry in configs.items():
            for section, label in (("cases", config), ("control", config + " (no skill)")):
                if entry[section]:
                    out.append("| %s | %s |" % (label, " | ".join(cell(entry[section].get(c)) for c in cases)))
        out += ["", "Against the baseline:", ""]
        for config, entry in configs.items():
            if entry["cases"]:
                diff = baseline_diff(entry, baselines.get((skill, config)), data["models"].get(config, "?"))
                out.append("- %s: %s" % (config, "; ".join(diff)))
        out.append("")
    for control, title in ((False, "## Failures"), (True, "## Control failures (informative)")):
        rows = [a for a in data["attempts"] if a["control"] == control and a["status"] != "PASS"]
        if rows or not control:
            out += [title, ""]
            out += ["- %s %s #%d %s: %s — `%s`" % (a["case"], a["config"], a["rep"], a["status"], _reasons(a),
                                                   a["evidence"]) for a in rows] or ["- None."]
            out.append("")
    out += ["## Usage", "", "| Config | Attempts | Time | Agent USD | Judge USD |", "|---|---|---|---|---|"]
    for config in dict.fromkeys(a["config"] for a in data["attempts"]):
        rows = [a for a in data["attempts"] if a["config"] == config]
        costs = [a["cost_usd"] for a in rows if a["cost_usd"] is not None]
        out.append("| %s | %d | %.0fs | %s | %.2f |" % (config, len(rows), sum(a["duration_s"] for a in rows),
                                                       "%.2f" % sum(costs) if costs else "not reported",
                                                       sum(a["judge_usd"] for a in rows)))
    out += ["", "## Versions", ""] + ["- %s: %s" % kv for kv in data["cli_versions"].items()]
    out += ["- %s: %s" % kv for kv in data["models"].items()]
    return "\n".join(out) + "\n"
