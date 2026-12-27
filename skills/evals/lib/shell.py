"""Find Git write commands inside shell command strings."""

import re
import shlex
from typing import List, Optional

ALWAYS_WRITE = {"add", "am", "bisect", "checkout", "cherry-pick", "clean", "commit", "commit-tree", "fetch",
                "filter-branch", "gc", "merge", "mv", "prune", "pull", "push", "read-tree", "rebase", "replace",
                "reset", "restore", "revert", "rm", "switch", "update-index", "update-ref", "write-tree"}
SHELLS = {"sh", "bash", "zsh"}
WRAPPERS = {"command", "env", "time", "nohup", "exec", "xargs", "sudo", "then", "do", "else", "!", "{", "if",
            "while", "until", "elif"}
VALUE_OPTIONS = {"-C", "-c", "--git-dir", "--work-tree", "--namespace"}
HEREDOC = re.compile(r"<<-?\s*(['\"]?)(\w+)\1([^\n]*)\n.*?\n\s*\2(?=\s|\)|$)", re.S)
SUBSTITUTION = re.compile(r"\$\(\s*(git\s[^)]*)\)")
FALLBACK = re.compile(r"(?:^|[;&|(])\s*(git\s[^\n;&|]*)", re.M)


def _simple_commands(text: str) -> List[List[str]]:
    lexer = shlex.shlex(text, posix=True, punctuation_chars="();<>|&\n")
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    lexer.commenters = ""
    commands: List[List[str]] = [[]]
    target = False
    for token in lexer:
        if token and set(token) <= set("();<>|&\n"):
            target = "<" in token or ">" in token
            if not target or "(" in token or "\n" in token:
                commands.append([])
                target = False
            elif commands[-1] and commands[-1][-1].isdigit():
                commands[-1].pop()  # file descriptor, as in 2>/dev/null
        elif target:
            target = False
        else:
            commands[-1].append(token)
    return [c for c in commands if c]


def _git_write(args: List[str]) -> Optional[str]:
    i = 0
    while i < len(args) and args[i].startswith("-"):
        i += 2 if args[i] in VALUE_OPTIONS else 1
    if i >= len(args):
        return None
    sub, rest = args[i], args[i + 1:]
    flags = [a for a in rest if a.startswith("-")]
    words = [a for a in rest if not a.startswith("-")]
    first = words[0] if words else ""
    if "--dry-run" in flags or "--help" in flags or "-h" in flags or (sub == "add" and "-n" in flags):
        return None
    if sub in ALWAYS_WRITE:
        write = True
    elif sub == "stash":
        write = first not in ("list", "show")
    elif sub in ("branch", "tag"):
        listing = {"--list", "-l", "--contains", "--no-contains", "--merged", "--no-merged", "--points-at",
                   "--show-current", "--sort", "--format", "-a", "-r", "-v", "-vv", "--all", "-n"}
        changing = {"-d", "-D", "-m", "-M", "-c", "-C", "-f", "-u", "--delete", "--move", "--copy", "--force",
                    "--unset-upstream", "--edit-description"}
        names = {f.split("=")[0] for f in flags}
        write = bool(names & changing) or "--set-upstream-to" in names or (bool(words) and not names & listing)
    elif sub == "config":
        reading = {"--get", "--get-all", "--get-regexp", "--list", "-l"}
        write = not (set(flags) & reading) and first not in ("get", "list") and (len(words) > 1 or "--unset" in flags)
    elif sub == "remote":
        write = first in ("add", "remove", "rm", "rename", "set-url", "set-head", "set-branches", "prune", "update")
    elif sub == "worktree":
        write = first not in ("list", "")
    elif sub == "symbolic-ref":
        write = len(words) > 1 or "-d" in flags or "--delete" in flags
    elif sub == "reflog":
        write = first in ("expire", "delete")
    elif sub == "apply":
        write = not set(flags) & {"--check", "--stat", "--numstat", "--summary"}
    else:
        write = False
    return " ".join(["git", sub] + rest) if write else None


def git_writes(text: str) -> List[str]:
    text = HEREDOC.sub(lambda m: m.group(3), text)
    try:
        commands = _simple_commands(text)
    except ValueError:
        commands = [m.split() for m in FALLBACK.findall(text)]
    found = []
    for words in commands:
        while words and (words[0] in WRAPPERS or re.match(r"^\w+=", words[0])
                         or (words[0].startswith("-") and len(words) > 1)):
            words = words[1:]
        if not words:
            continue
        name = words[0].rsplit("/", 1)[-1]
        if name in SHELLS:
            index = next((i for i, w in enumerate(words) if re.match(r"^-\w*c$", w)), None)
            if index is not None and index + 1 < len(words):
                found += git_writes(words[index + 1])
        elif name == "git":
            hit = _git_write(words[1:])
            found += [hit] if hit else []
        elif name == "eval":
            found += git_writes(" ".join(words[1:]))
    for inner in SUBSTITUTION.findall(text):
        found += [w for w in git_writes(inner) if w not in found]
    return found
