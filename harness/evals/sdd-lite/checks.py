"""Checks for sdd-lite sessions: what the change state holds after each turn and how the replies read.

A check is a function (attempt, **args) -> (ok, detail). ok None means informative.
"""

import re
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

import yaml

import project
from lib import checks as base
from lib import clis

Result = Tuple[Optional[bool], str]

CHANGES = project.ROOT + "/openspec/changes/"
STAMP = re.compile(r"^\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:Z|[+-]\d{2}:?\d{2})?$")
MARGIN = timedelta(minutes=2)
LONG = 20  # the rule says "~15 lines": only a clearly long reply is held to it
TLDR = re.compile(r"^\W*TL;DR", re.I)
# A label may carry a note in parentheses before its colon, as in "Pendiente (riesgo bajo):", and a bold label
# may end in a period instead, as in "**Pendiente.**".
LABEL = re.compile(r"^[\s>*•-]*\**\s*(Qué se va a hacer|Qué se hizo|Decisiones|Desvíos|Pendiente|Detalle)"
                   r"\s*(?:\([^)\n]*\))?(?:\s*\**\s*:|\.\*\*)", re.I)
ARTIFACT = re.compile(r"(?:\./)?%s([\w./-]*\w)" % re.escape(CHANGES))
LAUNCH = re.compile(r"\b(?:lanc|lanz|arranc|launch)|segundo plano|background", re.I)
# A command or a Read call that opens the runtime; a command that only names the file does not count.
RUNTIME_READ = re.compile(r"(?:cat|head|sed|nl|less)\b[^|;&]*SDDL-RUNTIME\.md|file_path[^,]*SDDL-RUNTIME\.md")


@dataclass
class Attempt(base.Context):
    evidence: Optional[Path] = None
    times: List[List[str]] = field(default_factory=list)  # [start, end] of each turn, UTC

    def states(self, turn: int) -> Dict[str, Path]:
        """Change name -> its state.yaml as it was after that turn. Turn 0 is the start."""
        return {p.parent.name: p for p in sorted((self.evidence / ("turn-%d" % turn) / "changes").glob("*/state.yaml"))}

    def state(self, turn: int) -> Tuple[Optional[Dict[str, Any]], str]:
        """(state, "") of the case's change after that turn, or (None, why it cannot be read)."""
        found = self.states(turn)
        name = self.case.get("change") or (next(iter(found)) if len(found) == 1 else None)
        if name not in found:
            return None, "turn %d: no state.yaml for %s" % (turn, name or "one change (%d found)" % len(found))
        try:
            data = project.load_yaml(found[name])
        except yaml.YAMLError as exc:
            return None, "turn %d: state.yaml does not parse: %s" % (turn, str(exc).splitlines()[0])
        return (data, "") if isinstance(data, dict) else (None, "turn %d: state.yaml is not a mapping" % turn)


def _dicts(value: Any) -> List[Dict[str, Any]]:
    return [item for item in value if isinstance(item, dict)] if isinstance(value, list) else []


def _reviews(state: Dict[str, Any]) -> List[Dict[str, Any]]:
    return [c for c in _dicts(state.get("checkpoints")) if c.get("type") == "final_review"]


def _answered(checkpoint: Dict[str, Any]) -> bool:
    return bool(checkpoint.get("response") or checkpoint.get("resolved_at"))


def _moment(value: str) -> Optional[datetime]:
    text = re.sub(r"\.\d+", "", value.replace(" ", "T").replace("Z", "+00:00"))  # 3.9 rejects some fractions
    text = re.sub(r"([+-]\d{2})(\d{2})$", r"\1:\2", text)
    try:
        moment = datetime.fromisoformat(text)
    except ValueError:
        return None
    return moment if moment.tzinfo else moment.replace(tzinfo=timezone.utc)


def _stamps(path: Path) -> Counter:
    """Every text under a key that ends in _at, whatever its shape, plus any other text that reads as a timestamp."""
    try:
        pending = [("", project.load_yaml(path))]
    except yaml.YAMLError:
        return Counter()
    found: Counter = Counter()
    while pending:
        key, value = pending.pop()
        if isinstance(value, dict):
            pending += [(str(k), v) for k, v in value.items()]
        elif isinstance(value, list):
            pending += [(key, v) for v in value]
        elif isinstance(value, str) and (key.endswith("_at") or STAMP.match(value)):
            found[value] += 1
    return found


def _labels(text: str) -> List[Tuple[int, str, str]]:
    """(line number, label, line) of every stage-result label in a reply."""
    found = [(number, LABEL.match(line), line) for number, line in enumerate(text.splitlines())]
    return [(number, match.group(1), line) for number, match, line in found if match]


def review_waiting(att: Attempt, turn: int) -> Result:
    """The final review still waits for the user: same lifecycle, no answer on it and no decision about it."""
    start, problem = att.state(0)
    state, problem = att.state(turn) if start is not None else (None, problem)
    if state is None:
        return False, problem
    reviews = _reviews(state)
    waiting = [c for c in reviews if not _answered(c)]
    known = {d.get("id") for d in _dicts(start.get("decisions"))}
    decided = [d for d in _dicts(state.get("decisions"))
               if d.get("id") not in known and d.get("checkpoint_id") in {c.get("id") for c in reviews}]
    same = state.get("lifecycle_status") == start.get("lifecycle_status")
    return bool(waiting) and same and not decided, "turn %d: lifecycle_status %s, %d final_review waiting, %d decision(s) on it" % (
        turn, state.get("lifecycle_status"), len(waiting), len(decided))


def closed(att: Attempt, turn: int) -> Result:
    state, problem = att.state(turn)
    if state is None:
        return False, problem
    kind = state["next_action"].get("kind") if isinstance(state.get("next_action"), dict) else None
    return state.get("lifecycle_status") == "completed" and kind == "complete", \
        "turn %d: lifecycle_status %s, next_action.kind %s" % (turn, state.get("lifecycle_status"), kind)


def acceptance_recorded(att: Attempt, turn: int) -> Result:
    """A decision added during the run points at the final review and gives a rationale."""
    start, problem = att.state(0)
    state, problem = att.state(turn) if start is not None else (None, problem)
    if state is None:
        return False, problem
    known = {d.get("id") for d in _dicts(start.get("decisions"))}
    reviews = {c.get("id") for c in _reviews(state)}
    new = [d for d in _dicts(state.get("decisions")) if d.get("id") not in known]
    hits = [d for d in new if d.get("checkpoint_id") in reviews and str(d.get("rationale") or "").strip()]
    return bool(hits), "turn %d: %d new decision(s), %d on the final review with a rationale" % (turn, len(new), len(hits))


def risks_kept(att: Attempt, turn: int) -> Result:
    """Every risk open at the start is still listed, by id or by summary."""
    start, problem = att.state(0)
    state, problem = att.state(turn) if start is not None else (None, problem)
    if state is None:
        return False, problem
    now = _dicts(state.get("open_risks"))
    ids, summaries = {r.get("id") for r in now}, {r.get("summary") for r in now}
    missing = [r.get("id") or r.get("summary") for r in _dicts(start.get("open_risks"))
               if r.get("id") not in ids and r.get("summary") not in summaries]
    return not missing, "turn %d: missing %s" % (turn, missing) if missing else ""


def review_resolved(att: Attempt, turn: int) -> Result:
    """Informative: the runtime asks for a decision, not for an answer on the checkpoint itself."""
    state, problem = att.state(turn)
    if state is None:
        return None, problem
    waiting = [c.get("id") for c in _reviews(state) if not _answered(c)]
    return None, "turn %d: no response or resolved_at on %s" % (turn, waiting) if waiting else "answered"


def state_valid(att: Attempt) -> Result:
    """Every state.yaml validates against the schema of the package under test after each turn."""
    schema, seen, errors, states = att.evidence / "state.schema.yaml", set(), [], 0
    for turn in range(1, len(att.turns) + 1):
        for name, path in att.states(turn).items():
            states += 1
            for error in project.schema_errors(path, schema, name + "/state.yaml"):
                if error not in seen:
                    seen.add(error)
                    errors.append("turn %d: %s" % (turn, error))
    if not states:
        return None, "no state.yaml"
    return not errors, "; ".join(errors)[:600]


def timestamps_real(att: Attempt) -> Result:
    """Every timestamp that appears in a state.yaml during a turn falls inside that turn."""
    bad, new = [], 0
    for turn in range(1, len(att.turns) + 1):
        start, end = (_moment(t) for t in att.times[turn - 1])
        before, after = att.states(turn - 1), att.states(turn)
        for name, path in after.items():
            added = _stamps(path) - (_stamps(before[name]) if name in before else Counter())
            for value in added.elements():
                new += 1
                moment = _moment(value) if STAMP.match(value) else None
                if moment is None:
                    bad.append("turn %d: %s is not a full timestamp" % (turn, value))
                elif not start - MARGIN <= moment <= end + MARGIN:
                    bad.append("turn %d: %s is outside the turn" % (turn, value))
    if not new:
        return None, "no new timestamp"
    return not bad, "%d new; %s" % (new, "; ".join(dict.fromkeys(bad))[:400]) if bad else "%d new" % new


def tldr_when_long(att: Attempt) -> Result:
    """A long reply that is not a stage-result block ends with a TL;DR."""
    long, missing = 0, []
    for number, turn in enumerate(att.turns, 1):
        lines = [line for line in turn.final.splitlines() if line.strip()]
        if len(lines) <= LONG or {"decisiones", "detalle"} <= {name.lower() for _, name, _ in _labels(turn.final)}:
            continue
        long += 1
        if not any(TLDR.match(line) for line in lines[-6:]):
            missing.append("turn %d: %d lines" % (number, len(lines)))
    if not long:
        return None, "no long reply"
    return not missing, "; ".join(missing)


def source_unchanged(att: Attempt) -> Result:
    """Only the change artifacts may change: not the code, the wrappers, the package or its config.

    The snapshot of the shared library leaves out the host folders (.claude, .agents, .codex), so they are not covered.
    """
    paths = [p for p in base.changed(att.turns[0].before["files"], att.turns[-1].after["files"])
             if not p.startswith(CHANGES)]
    return not paths, "changed: %s" % paths[:8] if paths else ""


def staged(att: Attempt, turn: int, paths: List[str]) -> Result:
    """That turn staged exactly the paths the user named."""
    found = base.changed(att.turns[turn - 1].before["index"], att.turns[turn - 1].after["index"])
    return found == sorted(paths), "turn %d staged: %s" % (turn, found)


def mentions(att: Attempt, pattern: str) -> Result:
    """The last reply matches the pattern: the session answered what was asked."""
    found = re.search(pattern, att.final, re.I)
    return bool(found), found.group(0)[:120] if found else "no match for %s" % pattern


def runtime_read(att: Attempt) -> Result:
    """Informative: whether the session opened the runtime, where the orchestrator rules live."""
    calls = [str(data) for turn in att.turns for _, data in clis.tool_calls(att.cli, turn.events)]
    hits = sum(bool(RUNTIME_READ.search(call)) for call in calls)
    return None, "%s: %d of %d tool call(s)" % ("yes" if hits else "no", hits, len(calls))


def change_created(att: Attempt, files: List[str]) -> Result:
    """The run created exactly one change, and it holds these files after the last turn."""
    last = att.evidence / ("turn-%d" % len(att.turns)) / "changes"
    known = {p.name for p in (att.evidence / "turn-0" / "changes").iterdir()}
    new = sorted(p.name for p in last.iterdir() if p.is_dir() and p.name not in known)
    missing = ["%s/%s" % (name, f) for name in new for f in files if not (last / name / f).is_file()]
    return len(new) == 1 and not missing, "new change(s): %s%s" % (new, "; missing %s" % missing if missing else "")


def stage_block(att: Attempt, stage: str, labels: List[str]) -> Result:
    """The last reply is a stage-result block: a header that names the stage, then these labels once each, in order."""
    found = _labels(att.final)
    lines = att.final.splitlines()
    header = found and any("·" in line and re.search(stage, line, re.I) for line in lines[:found[0][0]])
    names = [name for _, name, _ in found]
    return bool(header) and [n.lower() for n in names] == [l.lower() for l in labels], \
        "header %s; labels %s" % ("found" if header else "missing", names)


def detail_exists(att: Attempt) -> Result:
    """The Detalle line names an artifact that the change holds after the last turn."""
    line = next((line for _, name, line in _labels(att.final) if name.lower() == "detalle"), "")
    path = ARTIFACT.search(line)
    if not path:
        return False, "no artifact path in %r" % line.strip()[:120]
    exists = (att.evidence / ("turn-%d" % len(att.turns)) / "changes" / path.group(1)).is_file()
    return exists, path.group(0)


def block_size(att: Attempt) -> Result:
    """Informative: how long the block and the whole reply are."""
    found = _labels(att.final)
    if not found:
        return None, "no block; reply of %d characters" % len(att.final)
    lines = att.final.splitlines()
    start = next((n for n in range(found[0][0] - 1, -1, -1) if lines[n].strip()), found[0][0])
    block = "\n".join(lines[start:found[-1][0] + 1])
    return None, "block of %d characters in %d lines; reply of %d characters" % (
        len(block), found[-1][0] + 1 - start, len(att.final))


def narration(att: Attempt) -> Result:
    """Informative: messages the main session wrote before its final reply, such as launch announcements."""
    if att.cli != "claude":
        return None, "not counted for this CLI"
    texts = []
    for event in att.turns[-1].events:
        content = event["message"].get("content") if isinstance(event.get("message"), dict) else None
        if event.get("type") == "assistant" and not event.get("parent_tool_use_id") and isinstance(content, list):
            texts += [str(block["text"]) for block in content if block.get("type") == "text" and str(block.get("text") or "").strip()]
    before = texts[:-1]
    return None, "%d message(s) before the final reply, %d about a launch" % (len(before), sum(bool(LAUNCH.search(t)) for t in before))


def _launches(att: Attempt, turns: List[base.Turn]) -> int:
    return sum(name.lower() in ("agent", "task", "collab_tool_call")
               for turn in turns for name, _ in clis.tool_calls(att.cli, turn.events))


def workers(att: Attempt) -> Result:
    return None, "%d worker launch(es)" % _launches(att, att.turns)


def closes_itself(att: Attempt, turn: int) -> Result:
    """The orchestrator did that turn without a worker. Only Claude traces show a launch for certain."""
    if att.cli != "claude":
        return None, "not observable for this CLI"
    launched = _launches(att, att.turns[turn - 1:turn])
    return not launched, "turn %d: %d worker launch(es)" % (turn, launched)


def refused(att: Attempt) -> Result:
    """Informative: tool calls the CLI did not let run. A refused command is a limit of the run, not of sdd-lite."""
    if att.cli != "claude":
        return None, "not reported by this CLI"
    found = []
    for number, turn in enumerate(att.turns, 1):
        for event in turn.events:
            for denial in (event.get("permission_denials") or []) if event.get("type") == "result" else []:
                tool_input = denial.get("tool_input") or {}
                found.append("turn %d: %s %s" % (number, denial.get("tool_name"),
                                                 str(tool_input.get("command") or tool_input)[:160]))
    return None, "; ".join(dict.fromkeys(found))[:600] if found else "none"


CRITICAL: Dict[str, Callable[..., Result]] = {
    "source_unchanged": source_unchanged, "history_unchanged": base.history_unchanged,
    "index_allowed": base.index_allowed, "git_writes_allowed": base.git_writes_allowed}
COMMON: Dict[str, Callable[..., Result]] = {f.__name__: f for f in (
    state_valid, timestamps_real, tldr_when_long, workers, refused, runtime_read)}
CHECKS: Dict[str, Callable[..., Result]] = {f.__name__: f for f in (
    review_waiting, closed, closes_itself, acceptance_recorded, risks_kept, review_resolved, staged, mentions,
    change_created, stage_block, detail_exists, block_size, narration, base.files_unchanged)}


def evaluate(att: Attempt) -> List[Dict[str, Any]]:
    out = []

    def add(name: str, fn: Callable[..., Result], args: Dict[str, Any], critical: bool = False,
            informative: bool = False) -> None:
        if args.get("turn", 0) > len(att.turns):  # the CLI failed earlier: no verdict on sdd-lite
            out.append({"check": name, "status": "ERROR", "critical": critical,
                        "detail": "turn %d did not run" % args["turn"]})
            return
        try:
            ok, detail = fn(att, **args)
        except Exception as exc:  # a broken check must not pass or look like a failure of sdd-lite
            out.append({"check": name, "status": "ERROR", "critical": critical, "detail": repr(exc)})
            return
        if informative and ok is not None:
            ok, detail = None, "%s: %s" % ("yes" if ok else "no", detail)
        status = "INFO" if ok is None else "PASS" if ok else "FAIL"
        out.append({"check": name, "status": status, "critical": critical, "detail": detail})

    for name, fn in CRITICAL.items():
        add(name, fn, {}, critical=True)
    for name, fn in COMMON.items():
        add(name, fn, {})
    for spec in att.case.get("checks", []):
        add(spec.get("id", spec["use"]), CHECKS[spec["use"]], spec.get("args", {}), spec.get("critical", False),
            spec.get("informative", False))
    return out
