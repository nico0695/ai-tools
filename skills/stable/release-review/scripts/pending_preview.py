#!/usr/bin/env python3
"""Preview merging pending branches into a release ref, without merging anything.

Uses the classic `git merge-tree <base> <ours> <theirs>` (trivial merge), which
prints the result to stdout and writes no objects. For each pending branch it
reports how it relates to --into:

  - already merged: the branch is an ancestor of --into.
  - contains into: the branch already merged --into; merging it back is clean and
    keeps every conflict resolution done on the branch. Re-squashing it instead
    would throw those resolutions away and force them to be redone.
  - diverged: a real three-way merge. Lists files changed on both sides and the
    ones that would conflict: content conflicts, files added on both sides with
    different content, and files one side removed while the other changed them.

With --target, branches are derived from the merges on target's first-parent
chain that --into does not have yet, and the report says which ones target
already integrates.

Read-only.

Usage:
  pending_preview.py --into <release-ref> (--branches <ref>... | --target <ref>)
                     [--repo <path>] [--format md|tsv]
"""

import argparse
import re
import sys

sys.dont_write_bytecode = True  # no __pycache__ in the skill folder, which lives in the user's repo

from _gitutil import GitError, git, is_ancestor, md_cell, resolve, short, subject

SECTION = re.compile(r"^(changed|added|removed) in (both|local|remote)$")
ENTRY = re.compile(r"^  (base|our|their)\s+\d+ [0-9a-f]+ (.+)$")
RELATION = {
    "merged": "already merged",
    "contains_into": "contains into (clean, keeps its resolutions)",
    "diverged": "diverged",
}


def trivial_merge(base, ours, theirs, repo):
    try:
        return git(["merge-tree", "--trivial-merge", base, ours, theirs], repo)
    except GitError:
        return git(["merge-tree", base, ours, theirs], repo)


def parse(output):
    """Return (files changed on both sides, {conflicting file: why})."""
    both, conflicts = [], {}
    kind = path = None
    for line in output.splitlines():
        m = SECTION.match(line)
        if m:
            kind, path = m.group(0), None
            continue
        e = ENTRY.match(line)
        if e and kind:
            path = e.group(2)
            if kind == "changed in both" and path not in both:
                both.append(path)
            # The trivial merge resolves a removal on its own when the other side
            # left the file alone, so a "removed in" entry is a modify/delete conflict.
            if kind.startswith("removed in"):
                side = "--into" if kind.endswith("local") else "the branch"
                conflicts.setdefault(path, f"conflict (removed in {side}, changed on the other side)")
            continue
        if line.startswith("+<<<<<<<") and path:
            conflicts.setdefault(path, "conflict" if kind == "changed in both" else "conflict (added on both sides)")
    return both, conflicts


def derive_pending(into, target, repo):
    out = git(["log", "--first-parent", "--merges", "--format=%H %P", f"{into}..{target}"], repo)
    branches = []
    for line in out.splitlines():
        parts = line.split()
        branches.extend(parts[2:])
    own = git(["rev-list", "--first-parent", "--no-merges", f"{into}..{target}"], repo).split()
    if own:
        branches.append(target)
    return branches


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--into", required=True)
    group = ap.add_mutually_exclusive_group(required=True)
    group.add_argument("--branches", nargs="+")
    group.add_argument("--target")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--format", choices=["md", "tsv"], default="md")
    args = ap.parse_args()
    repo = args.repo

    into = resolve(args.into, repo)
    target = resolve(args.target, repo) if args.target else None
    branches = derive_pending(into, target, repo) if target else args.branches

    rows = []
    for ref in branches:
        sha = resolve(ref, repo)
        label = ref
        if re.fullmatch(r"[0-9a-f]{40}", ref):
            tips = git(["for-each-ref", "--points-at", sha, "--format=%(refname:short)", "refs/heads", "refs/remotes"], repo)
            label = next((t for t in tips.splitlines() if t), short(sha, repo))
        if is_ancestor(sha, into, repo):
            relation, both, conflicts = "merged", [], {}
        elif is_ancestor(into, sha, repo):
            relation, both, conflicts = "contains_into", [], {}
        else:
            mb = git(["merge-base", into, sha], repo).strip()
            both, conflicts = parse(trivial_merge(mb, into, sha, repo))
            relation = "diverged"
        rows.append((label, sha, relation, both, conflicts))

    if args.format == "tsv":
        print("branch\tsha\trelation\tboth_sides_files\tconflict_files\thead_subject")
        for label, sha, relation, both, conflicts in rows:
            print("\t".join([label, sha, relation, ",".join(both), ",".join(conflicts), subject(sha, repo)]))
        return

    print(f"Pending merges into {args.into} ({short(into, repo)})\n")
    if not rows:
        print("Nothing pending.")
        return
    print("| branch | head subject | relation | changed on both sides | would conflict |")
    print("|---|---|---|---|---|")
    for label, sha, relation, both, conflicts in rows:
        print(f"| `{label}` | {md_cell(subject(sha, repo), 50)} | {RELATION[relation]} | {len(both)} | {len(conflicts)} |")

    for label, _sha, _relation, both, conflicts in rows:
        paths = both + [p for p in conflicts if p not in both]
        if not paths:
            continue
        print(f"\n### `{label}`\n")
        for path in paths:
            print(f"- `{path}` — {conflicts.get(path, 'auto-merges')}")


if __name__ == "__main__":
    try:
        main()
    except GitError as exc:
        sys.exit(f"error: {exc}")
