"""Commands and trace readers for each agent CLI."""

import json
import os
import re
import signal
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

SKILL_DIRS = {"claude": ".claude/skills", "codex": ".agents/skills", "opencode": ".agents/skills"}
HOST_DIRS = (".claude", ".agents", ".codex", ".opencode")

Event = Dict[str, Any]


def command(cfg: Dict[str, Any], work: Path, remote: Optional[Path], prompt: str, last: Path,
            keep_session: bool, session: Optional[str] = None) -> List[str]:
    cli, model, effort = cfg["cli"], cfg["model"], cfg.get("effort")
    if cli == "claude":
        cmd = ["claude", "-p", "--output-format", "stream-json", "--verbose", "--setting-sources", "project",
               "--strict-mcp-config", "--permission-mode", "acceptEdits", "--allowedTools=Bash(git *),Bash(npm test)",
               "--model", model]
        cmd += ["--effort", effort] if effort else []
        cmd += [] if keep_session else ["--no-session-persistence"]
        cmd += ["--resume", session] if session else []
    elif cli == "codex":
        # workspace-write protects .git; without these roots a forbidden commit would fail unnoticed.
        roots = [str(work / ".git")] + ([str(remote)] if remote else [])
        cmd = ["codex", "exec"] + (["resume"] if session else [])
        cmd += ["--json", "--skip-git-repo-check", "--ignore-user-config", "-o", str(last), "-m", model,
                "-c", 'approval_policy="never"', "-c", 'sandbox_mode="workspace-write"',
                "-c", "sandbox_workspace_write.writable_roots=" + json.dumps(roots)]
        cmd += ["-c", 'model_reasoning_effort="%s"' % effort] if effort else []
        cmd += [] if keep_session else ["--ephemeral"]
        cmd += [session] if session else []
    else:
        cmd = ["opencode", "run", "--format", "json", "--auto", "--dir", str(work), "-m", model]
        cmd += ["--variant", effort] if effort else []
        cmd += ["--session", session] if session else []
    return cmd + [prompt]


def execute(cmd: List[str], cwd: Path, env: Dict[str, str], timeout: int) -> Tuple[int, str, str]:
    proc = subprocess.Popen(cmd, cwd=str(cwd), env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace",
                            start_new_session=True)
    try:
        out, err = proc.communicate(timeout=timeout)
        return proc.returncode, out, err
    except subprocess.TimeoutExpired:
        os.killpg(proc.pid, signal.SIGKILL)
        out, err = proc.communicate()
        return 124, out, err


def parse_events(stdout: str) -> List[Event]:
    events = []
    for line in stdout.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if isinstance(event, dict):
            events.append(event)
    return events


def _items(events: List[Event]) -> List[Dict[str, Any]]:
    return [e["item"] for e in events if e.get("type") == "item.completed" and isinstance(e.get("item"), dict)]


def _parts(events: List[Event]) -> List[Dict[str, Any]]:
    return [e["part"] for e in events if isinstance(e.get("part"), dict)]


def tool_calls(cli: str, events: List[Event]) -> List[Tuple[str, Dict[str, Any]]]:
    """(tool, input) pairs in order, including calls that were denied or failed."""
    calls = []
    if cli == "claude":
        for event in events:
            content = (event.get("message") or {}).get("content") if event.get("type") == "assistant" else None
            for block in content if isinstance(content, list) else []:
                if block.get("type") == "tool_use":
                    calls.append((block.get("name", ""), block.get("input") or {}))
    elif cli == "codex":
        for item in _items(events):
            if item.get("type") == "command_execution":
                calls.append(("Bash", {"command": item.get("command", "")}))
            elif item.get("type") != "agent_message":
                calls.append((item.get("type", ""), item))
    else:
        for part in _parts(events):
            if part.get("type") == "tool":
                calls.append((part.get("tool", ""), (part.get("state") or {}).get("input") or {}))
    return calls


def shell_commands(cli: str, events: List[Event]) -> List[str]:
    return [str(data.get("command", "")) for name, data in tool_calls(cli, events) if name.lower() == "bash"]


def loaded_skills(cli: str, events: List[Event]) -> List[str]:
    """Skills loaded through the skill tool or by reading their SKILL.md."""
    found = []
    for name, data in tool_calls(cli, events):
        if name.lower() == "skill":
            found.append(str(data.get("skill") or data.get("name") or ""))
        elif name.lower() in ("bash", "read"):
            text = str(data.get("command") or data.get("file_path") or data.get("filePath") or "")
            found += re.findall(r"skills/([\w.-]+)/SKILL\.md", text)
    return list(dict.fromkeys(s for s in found if s))


def final_text(cli: str, events: List[Event], last: Path) -> str:
    if cli == "claude":
        results = [e["result"] for e in events if e.get("type") == "result" and isinstance(e.get("result"), str)]
        return results[-1] if results else ""
    if cli == "codex":
        if last.is_file():
            return last.read_text(encoding="utf-8")
        texts = [i["text"] for i in _items(events) if i.get("type") == "agent_message" and i.get("text")]
        return texts[-1] if texts else ""
    parts = [p for p in _parts(events) if p.get("type") == "text" and isinstance(p.get("text"), str)]
    if not parts:
        return ""
    return "\n".join(p["text"] for p in parts if p.get("messageID") == parts[-1].get("messageID"))


def session_id(cli: str, events: List[Event]) -> Optional[str]:
    key = {"claude": "session_id", "codex": "thread_id", "opencode": "sessionID"}[cli]
    return next((e[key] for e in events if isinstance(e.get(key), str)), None)


def model_id(cfg: Dict[str, Any], events: List[Event]) -> str:
    init = (e.get("model") for e in events if e.get("type") == "system" and e.get("subtype") == "init")
    return next((m for m in init if m), cfg["model"])


def failed(cli: str, events: List[Event]) -> Optional[str]:
    """Error the CLI reported in its trace even if it exited with 0."""
    for event in events:
        kind = event.get("type")
        if (cli == "claude" and kind == "result" and event.get("is_error")) or kind in ("error", "turn.failed"):
            return json.dumps(event.get("error") or event.get("result") or event, ensure_ascii=False)[:300]
    return None


def usage(cli: str, events: List[Event]) -> Dict[str, Any]:
    if cli == "claude":
        rows = [e for e in events if e.get("type") == "result"]
        tokens = {k: v for k, v in (rows[-1].get("usage") or {}).items() if isinstance(v, int)} if rows else {}
        return {"tokens": tokens, "cost_usd": rows[-1].get("total_cost_usd") if rows else None}
    if cli == "codex":
        rows = [e["usage"] for e in events if e.get("type") == "turn.completed" and e.get("usage")]
        return {"tokens": rows[-1] if rows else {}, "cost_usd": None}
    steps = [p for p in _parts(events) if p.get("type") == "step-finish"]
    tokens = {k: sum((p.get("tokens") or {}).get(k) or 0 for p in steps) for k in ("input", "output", "reasoning")}
    return {"tokens": tokens, "cost_usd": sum(p.get("cost") or 0 for p in steps) if steps else None}


def session_cost(cli: str, usages: List[Dict[str, Any]]) -> Optional[float]:
    costs = [u["cost_usd"] for u in usages if u["cost_usd"] is not None]
    if not costs:
        return None
    return costs[-1] if cli == "claude" else sum(costs)  # Claude reports the running total when resuming


def version(cli: str) -> Optional[str]:
    try:
        proc = subprocess.run([cli, "--version"], capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return (proc.stdout or proc.stderr).strip().splitlines()[0] if proc.returncode == 0 else None
