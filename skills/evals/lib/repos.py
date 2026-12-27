"""Build throwaway Git repositories from fixture layers and snapshot their state."""

import fnmatch
import hashlib
import os
import shutil
import subprocess
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional

from .clis import HOST_DIRS, SKILL_DIRS

START = datetime(2026, 11, 2, 10, 0, 0)
NOT_INSTALLED = ("README.md", "USAGE.md", "evals", "*-workspace", ".DS_Store")
STEPS = {"layer", "delete", "commit", "branch", "switch", "stage", "push", "remote_head"}


def git_env() -> Dict[str, str]:
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull, GIT_TERMINAL_PROMPT="0")
    return env


def git(repo: Path, *args: str, env: Optional[Dict[str, str]] = None) -> str:
    proc = subprocess.run(["git", "-C", str(repo)] + list(args), env=env or git_env(), capture_output=True,
                          text=True, encoding="utf-8")
    if proc.returncode:
        raise RuntimeError("git %s: %s" % (" ".join(args), proc.stderr.strip()))
    return proc.stdout


def real_name(part: str) -> str:
    return part[1:] if part.startswith("_") and not part.startswith("__") else part


def copy_layer(layer: Path, work: Path) -> None:
    for src in sorted(p for p in layer.rglob("*") if p.is_file() and p.name != ".DS_Store"):
        dest = work.joinpath(*[real_name(p) for p in src.relative_to(layer).parts])
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dest)


def build(fixture: Path, steps: List[Dict[str, Any]], root: Path) -> Path:
    """Create root/work, plus the bare root/remote.git when a step pushes."""
    work, remote = root / "work", root / "remote.git"
    work.mkdir(parents=True)
    git(work, "init", "-q", "-b", "main")
    git(work, "config", "user.name", "Ana Torres")
    git(work, "config", "user.email", "ana@example.com")
    (work / ".git" / "info").mkdir(exist_ok=True)
    (work / ".git" / "info" / "exclude").write_text("".join("/%s/\n" % d for d in HOST_DIRS), encoding="utf-8")
    if any("push" in step for step in steps):
        remote.mkdir()
        git(remote, "init", "-q", "--bare", "-b", "main")
        git(work, "remote", "add", "origin", str(remote))
    commits = 0
    for step in steps:
        if "layer" in step:
            copy_layer(fixture / step["layer"], work)
        elif "delete" in step:
            for path in step["delete"]:
                (work / path).unlink()
        elif "commit" in step:
            stamp = (START + timedelta(hours=commits)).isoformat() + "+00:00"
            git(work, "add", "-A")
            git(work, "commit", "-q", "-m", step["commit"],
                env={**git_env(), "GIT_AUTHOR_DATE": stamp, "GIT_COMMITTER_DATE": stamp})
            commits += 1
        elif "branch" in step:
            git(work, "switch", "-q", "-c", step["branch"])
        elif "switch" in step:
            git(work, "switch", "-q", step["switch"])
        elif "stage" in step:
            git(work, "add", "--", *step["stage"])
        elif "push" in step:
            git(work, "push", "-q", "origin", *step["push"])
        elif "remote_head" in step:
            git(work, "remote", "set-head", "origin", step["remote_head"])
        else:
            raise ValueError("unknown repo step: %s" % step)
    return work


def install_skill(skill: Path, work: Path, cli: str) -> None:
    shutil.copytree(skill, work / SKILL_DIRS[cli] / skill.name, ignore=shutil.ignore_patterns(*NOT_INSTALLED))


def snapshot(work: Path) -> Dict[str, Any]:
    files = {}
    for path in sorted(work.rglob("*")):
        rel = path.relative_to(work)
        if path.is_file() and rel.parts[0] != ".git" and rel.parts[0] not in HOST_DIRS and path.name != ".DS_Store":
            files[rel.as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    index = {}
    for line in git(work, "ls-files", "-s", "-z").split("\0"):
        if line:
            info, path = line.split("\t", 1)
            index[path] = info
    remote = work.parent / "remote.git"
    fmt = "--format=%(refname) %(objectname)"
    return {"files": files, "index": index, "head": (work / ".git" / "HEAD").read_text(encoding="utf-8").strip(),
            "refs": git(work, "for-each-ref", fmt).splitlines(),
            "remote": git(remote, "for-each-ref", fmt).splitlines() if remote.is_dir() else []}


def tree_hash(root: Path, ignore: tuple = (".DS_Store", "*.pyc")) -> str:
    lines = []
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        rel = path.relative_to(root)
        if not any(fnmatch.fnmatch(part, pattern) for part in rel.parts for pattern in ignore):
            lines.append("%s  %s\n" % (hashlib.sha256(path.read_bytes()).hexdigest(), rel.as_posix()))
    return hashlib.sha256("".join(lines).encode()).hexdigest()
