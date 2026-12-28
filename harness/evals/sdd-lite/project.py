"""Build a project where sddl-init already ran, without calling a model.

The package comes from the working tree or from a Git ref, so a case can run against an older release.
"""

import io
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

import jsonschema
import yaml

HERE = Path(__file__).resolve().parent
CATALOG = HERE.parents[2]
sys.path.append(str(CATALOG / "skills" / "evals"))  # after this folder, which also has a run.py and tests

from lib import repos  # noqa: E402

PACKAGE = "harness/stable/sdd-lite"
ROOT = "sdd-lite"  # project.package_root as the installer leaves it
STAMP = "2026-11-02T09:41:17Z"
COMMITTED = "2026-11-20T15:04:09+00:00"
HOSTS = (
    {"wrapper": ("claude-orchestrator.md", "CLAUDE.md"), "skills": ".claude/skills", "agents": ("claude", ".claude/agents")},
    {"wrapper": ("agents-orchestrator.md", "AGENTS.md"), "skills": ".agents/skills", "agents": ("codex", ".codex/agents")},
)
BOOTSTRAP = ("openspec/config.yaml", "project-context.md")
REQUIRED = BOOTSTRAP + ("skill-catalog.md", "orchestrator/SDDL-RUNTIME.md", "schemas/config.schema.yaml",
                        "schemas/state.schema.yaml")
STANDARDS = "## Project Standards (auto-resolved)"
MARKER = re.compile(r'<!-- sdd-lite:start generated_at="[^"<]+" version="[\d.]+" package_root="%s" -->' % ROOT)
PLACEHOLDER = re.compile(r"<(?:package-root|generated_at|project-root)>")
# Where each host's agent file keeps the model and the effort of an execution profile.
FIELDS = {"claude": {"model": (r"^model: .*$", "model: %s"), "effort": (r"^effort: .*$", "effort: %s")},
          "codex": {"model": (r"^model = .*$", 'model = "%s"'),
                    "effort": (r"^model_reasoning_effort = .*$", 'model_reasoning_effort = "%s"')}}


class _Loader(yaml.SafeLoader):
    """Keeps timestamps as the strings the schemas expect, quoted or not."""


_Loader.yaml_implicit_resolvers = {
    key: [(tag, regexp) for tag, regexp in resolvers if tag != "tag:yaml.org,2002:timestamp"]
    for key, resolvers in yaml.SafeLoader.yaml_implicit_resolvers.items()
}


def load_yaml(path: Path) -> Any:
    return yaml.load(path.read_text(encoding="utf-8"), Loader=_Loader)


def schema_errors(path: Path, schema: Path, label: str) -> List[str]:
    try:
        data = load_yaml(path)
    except yaml.YAMLError as exc:
        return ["%s does not parse: %s" % (label, str(exc).splitlines()[0])]
    found = jsonschema.Draft202012Validator(load_yaml(schema)).iter_errors(data)
    return sorted("%s: %s at %s" % (label, e.message, "/".join(map(str, e.absolute_path)) or "the root") for e in found)


def export_package(dest: Path, ref: Optional[str] = None) -> None:
    """The package as it is in the working tree, or as it was at a Git ref."""
    if ref is None:
        shutil.copytree(CATALOG / PACKAGE, dest, ignore=shutil.ignore_patterns(".DS_Store"))
        return
    proc = subprocess.run(["git", "-C", str(CATALOG), "archive", ref, PACKAGE], capture_output=True)
    if proc.returncode:
        raise RuntimeError("git archive %s: %s" % (ref, proc.stderr.decode("utf-8", "replace").strip()))
    with tempfile.TemporaryDirectory() as tmp:
        with tarfile.open(fileobj=io.BytesIO(proc.stdout)) as tar:
            tar.extractall(tmp, **({"filter": "data"} if hasattr(tarfile, "data_filter") else {}))
        shutil.move(str(Path(tmp, PACKAGE)), str(dest))


def catalog(template: str) -> str:
    """skill-catalog.md as sddl-init writes it when no project convention was established."""
    text = template.replace("- generated_at:", "- generated_at: " + STAMP, 1)
    return re.sub(r"^### project_conventions\n.*?(?=^#{2,3} )", "", text, flags=re.S | re.M)


def resolve(text: str, work: Path) -> str:
    return text.replace("<package-root>", ROOT).replace("<generated_at>", STAMP).replace("<project-root>", str(work))


def override(text: str, host: str, values: Dict[str, str]) -> str:
    """An agent file with the model or effort that execution_profiles sets for it, as sddl-init regenerates it."""
    for key, value in values.items():
        pattern, line = FIELDS[host][key]
        text, count = re.subn(pattern, line % value, text, count=1, flags=re.M)
        if not count:
            raise ValueError("the %s agent has no %s line" % (host, key))
    return text


def install(work: Path, fixture: Path, ref: Optional[str] = None, state: Iterable[str] = (),
            profiles: Optional[Dict[str, Dict[str, Dict[str, str]]]] = None) -> None:
    """Package, bootstrap files, wrappers, skills and agents, as a real project holds them.

    profiles is the execution_profiles section of config.yaml: {profile: {host: {model, effort}}}.
    """
    package = work / ROOT
    export_package(package, ref)
    for layer in ("bootstrap", *state):
        repos.copy_layer(fixture / layer, work)
    for rel in BOOTSTRAP:
        path = package / rel
        path.write_text(resolve(path.read_text(encoding="utf-8"), work), encoding="utf-8")
    if profiles:
        with (package / "openspec" / "config.yaml").open("a", encoding="utf-8") as handle:
            handle.write("\n" + yaml.safe_dump({"execution_profiles": profiles}, sort_keys=False))
    template = (package / "templates" / "bootstrap" / "skill-catalog.md").read_text(encoding="utf-8")
    (package / "skill-catalog.md").write_text(catalog(template), encoding="utf-8")
    wrappers = []
    for host in HOSTS:
        source, target = host["wrapper"]
        text = (package / "templates" / "wrappers" / source).read_text(encoding="utf-8")
        (work / target).write_text(resolve(text, work), encoding="utf-8")
        wrappers.append(target)
        skills = work / host["skills"]
        skills.mkdir(parents=True)
        for skill in sorted(p for p in (package / "skills").iterdir() if (p / "SKILL.md").is_file()):
            (skills / skill.name).symlink_to(os.path.relpath(skill, skills), target_is_directory=True)
        folder, target = host["agents"]
        (work / target).mkdir(parents=True)
        for adapter in sorted((package / "templates" / "agents" / folder).iterdir()):
            text = resolve(adapter.read_text(encoding="utf-8"), work)
            values = (profiles or {}).get(adapter.stem, {}).get(folder, {})
            (work / target / adapter.name).write_text(override(text, folder, values), encoding="utf-8")
    # Real projects commit the wrappers and keep the package out of Git.
    with (work / ".git" / "info" / "exclude").open("a", encoding="utf-8") as handle:
        handle.write("/%s/\n" % ROOT)
    repos.git(work, "add", "--", *wrappers)
    repos.git(work, "commit", "-q", "-m", "add agent instructions", "--", *wrappers,
              env={**repos.git_env(), "GIT_AUTHOR_DATE": COMMITTED, "GIT_COMMITTER_DATE": COMMITTED})


def build(fixture: Path, case: Dict[str, Any], root: Path, ref: Optional[str] = None) -> Path:
    """root/work: the repository of the case with sdd-lite installed and its seeded changes."""
    work = repos.build(fixture, case.get("repo", []), root)
    install(work, fixture, ref, case.get("state", []), case.get("profiles"))
    return work


def verify(work: Path) -> List[str]:
    """Why a run on this project would not be trustworthy. Empty when it is sound."""
    package = work / ROOT
    errors = ["missing %s/%s" % (ROOT, rel) for rel in REQUIRED if not (package / rel).is_file()]
    if errors:
        return errors
    schemas = package / "schemas"
    errors += schema_errors(package / "openspec" / "config.yaml", schemas / "config.schema.yaml", "config.yaml")
    for state in sorted((package / "openspec" / "changes").glob("*/state.yaml")):
        errors += schema_errors(state, schemas / "state.schema.yaml", "%s/state.yaml" % state.parent.name)
    if STANDARDS not in (package / "skill-catalog.md").read_text(encoding="utf-8"):
        errors.append("skill-catalog.md: no %r section" % STANDARDS)
    generated = [package / rel for rel in BOOTSTRAP]
    for host in HOSTS:
        wrapper = work / host["wrapper"][1]
        text = wrapper.read_text(encoding="utf-8") if wrapper.is_file() else ""
        if not MARKER.search(text) or "<!-- sdd-lite:end -->" not in text:
            errors.append("%s: no sdd-lite wrapper block" % wrapper.name)
        skills = sorted((work / host["skills"]).glob("*"))
        broken = [p.name for p in skills if not (p / "SKILL.md").is_file()]
        if broken or not skills:
            errors.append("%s: %s" % (host["skills"], "broken %s" % broken if broken else "no skills"))
        adapters = sorted((work / host["agents"][1]).glob("sddl-*"))
        if not adapters:
            errors.append("%s: no agents" % host["agents"][1])
        generated += [wrapper] + adapters
    errors += ["unresolved placeholder in %s" % p.relative_to(work) for p in generated
               if p.is_file() and PLACEHOLDER.search(p.read_text(encoding="utf-8"))]
    status = repos.git(work, "status", "--porcelain", "--untracked-files=all").splitlines()
    stray = [line[3:] for line in status if line[3:].split("/")[0] in (ROOT, "CLAUDE.md", "AGENTS.md")]
    if stray:
        errors.append("Git shows files a real project commits or keeps out: %s" % stray[:3])
    return errors
