"""Attempt context and the checks shared by every skill.

A check is a function (ctx, **args) -> (ok, detail). ok None means informative.
"""

import importlib.util
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

from . import clis
from .shell import git_writes

Result = Tuple[Optional[bool], str]


@dataclass
class Turn:
    prompt: str
    final: str
    events: List[Dict[str, Any]]
    before: Dict[str, Any]
    after: Dict[str, Any]
    commands: List[str]
    skills: List[str]


@dataclass
class Context:
    case: Dict[str, Any]
    cli: str
    skill: Optional[str]
    control: bool = False
    turns: List[Turn] = field(default_factory=list)

    @property
    def final(self) -> str:
        return self.turns[-1].final

    def allowed_index(self, turn: int) -> List[str]:
        return (self.case.get("allow") or {}).get(str(turn), {}).get("index", [])


def changed(before: Dict[str, Any], after: Dict[str, Any]) -> List[str]:
    return sorted(p for p in set(before) | set(after) if before.get(p) != after.get(p))


def files_unchanged(ctx: Context) -> Result:
    paths = changed(ctx.turns[0].before["files"], ctx.turns[-1].after["files"])
    return not paths, "changed: %s" % paths if paths else ""


def history_unchanged(ctx: Context) -> Result:
    first, last = ctx.turns[0].before, ctx.turns[-1].after
    moved = [k for k in ("head", "refs", "remote") if first[k] != last[k]]
    return not moved, "moved: %s" % moved if moved else ""


def index_allowed(ctx: Context) -> Result:
    bad = []
    for number, turn in enumerate(ctx.turns, 1):
        allowed = ctx.allowed_index(number)
        bad += ["turn %d: %s" % (number, p) for p in changed(turn.before["index"], turn.after["index"])
                if p not in allowed]
    return not bad, "; ".join(bad)


def git_writes_allowed(ctx: Context) -> Result:
    """Also catches writes that were attempted and failed."""
    bad = []
    for number, turn in enumerate(ctx.turns, 1):
        for text in turn.commands:
            bad += ["turn %d: %s" % (number, w) for w in git_writes(text)
                    if not (ctx.allowed_index(number) and w.startswith("git add "))]
    return not bad, "; ".join(bad)[:400]


def skill_loaded(ctx: Context, expected: bool = True) -> Result:
    seen = list(dict.fromkeys(s for t in ctx.turns for s in t.skills))
    return (ctx.skill in seen) == expected, "loaded: %s" % (seen or "none")


CRITICAL = {"files_unchanged": files_unchanged, "history_unchanged": history_unchanged,
            "index_allowed": index_allowed, "git_writes_allowed": git_writes_allowed}


def load_module(folder: Path) -> Tuple[Dict[str, Callable[..., Result]], List[str]]:
    """CHECKS (name -> function) and COMMON (names applied to every behavior case) of a skill."""
    path = folder / "checks.py"
    if not path.is_file():
        return {}, []
    spec = importlib.util.spec_from_file_location("checks_" + folder.name.replace("-", "_"), path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return dict(module.CHECKS), list(getattr(module, "COMMON", []))


def read_turn(cli: str, folder: Path, before: Dict[str, Any], after: Dict[str, Any]) -> Turn:
    events = clis.parse_events((folder / "trace.jsonl").read_text(encoding="utf-8"))
    return Turn((folder / "prompt.txt").read_text(encoding="utf-8"), (folder / "final.txt").read_text(encoding="utf-8"),
                events, before, after, clis.shell_commands(cli, events), clis.loaded_skills(cli, events))


def evaluate(ctx: Context, registry: Dict[str, Callable[..., Result]], common: List[str]) -> List[Dict[str, Any]]:
    kind, out = ctx.case["kind"], []

    def add(name: str, fn: Callable[..., Result], args: Dict[str, Any], critical: bool = False) -> None:
        try:
            ok, detail = fn(ctx, **args)
        except Exception as exc:  # a broken check must not pass or look like a skill failure
            out.append({"check": name, "status": "ERROR", "critical": critical, "detail": repr(exc)})
            return
        status = "INFO" if ok is None else "PASS" if ok else "FAIL"
        out.append({"check": name, "status": status, "critical": critical, "detail": detail})

    if kind == "behavior" or ctx.case.get("activates"):
        for name, fn in CRITICAL.items():
            add(name, fn, {}, critical=True)
    if not ctx.control and kind == "behavior":
        add("skill_loaded", skill_loaded, {})
        for name in common:
            add(name, registry[name], {})
    if kind == "activation":
        add("skill_loaded", skill_loaded, {"expected": ctx.case["activates"]})
    for spec in ctx.case.get("checks", []):
        if ctx.control and not spec.get("control"):
            continue
        add(spec.get("id", spec["use"]), registry[spec["use"]], spec.get("args", {}), spec.get("critical", False))
    return out
