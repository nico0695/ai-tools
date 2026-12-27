"""Shared read-only git helpers for the release-review scripts.

Every git call goes through `git()`, which refuses any subcommand that can write
refs, objects or the working tree. The scripts are meant to be safe to run on a
repository the user has asked us not to modify.
"""

import subprocess

READ_ONLY_SUBCOMMANDS = {
    "cat-file",
    "cherry",
    "count-objects",
    "diff",
    "diff-tree",
    "for-each-ref",
    "log",
    "ls-tree",
    "merge-base",
    "merge-tree",
    "name-rev",
    "rev-list",
    "rev-parse",
    "show",
    "version",
}


class GitError(RuntimeError):
    pass


def _run(args, repo):
    """Every git call of these scripts goes through here."""
    sub = args[0]
    if sub not in READ_ONLY_SUBCOMMANDS:
        raise GitError(f"refusing git subcommand that is not read-only: {sub}")
    if sub == "merge-tree":
        # Only the classic form is read-only. With two arguments, or with
        # --write-tree, git runs a real merge and writes its objects.
        positional = [a for a in args[1:] if not a.startswith("-")]
        if "--write-tree" in args or len(positional) != 3:
            raise GitError("refusing `git merge-tree` outside its classic three-argument form: it writes objects")
    if any(a == "--output" or a.startswith("--output=") for a in args):
        raise GitError("refusing `--output`: it writes a file")

    return subprocess.run(
        ["git", "-c", "core.quotepath=off", "-C", repo, *args],
        capture_output=True,
        text=True,
        errors="replace",
    )


def git(args, repo=".", check=True):
    """Run a read-only git command and return its stdout as text."""
    proc = _run(args, repo)
    if check and proc.returncode != 0:
        raise GitError(f"git {' '.join(args)} failed: {proc.stderr.strip()}")
    return proc.stdout


def short(sha, repo="."):
    return git(["rev-parse", "--short", sha], repo).strip()


def resolve(ref, repo="."):
    return git(["rev-parse", "--verify", f"{ref}^{{commit}}"], repo).strip()


def subject(sha, repo="."):
    return git(["log", "-1", "--format=%s", sha], repo).strip()


def changed_files(a, b, repo="."):
    """Paths that differ between two commits (renames not followed)."""
    out = git(["diff", "--name-only", "--no-renames", "-z", a, b], repo)
    return [p for p in out.split("\0") if p]


def is_ancestor(a, b, repo="."):
    return _run(["merge-base", "--is-ancestor", a, b], repo).returncode == 0


def md_cell(text, limit=80):
    """Make a string safe for a Markdown table cell."""
    text = text.replace("|", "\\|").replace("\n", " ")
    return text if len(text) <= limit else text[: limit - 1] + "…"
