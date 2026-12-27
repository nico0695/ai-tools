#!/usr/bin/env python3
"""Find lines added in base..target that are gone from target, and who removed them.

For every non-merge commit in the window, each meaningful added line (at least
--min-len characters once stripped, containing a letter or digit) is checked
against the same path at target. A missing line is:

  - explained: a later non-merge commit (a descendant of the one that added it)
    removed it: refactor, revert, rewrite, file deletion or rename. Expected.
  - parallel: a non-merge commit on another line of history removed it, and a
    merge took that side. Typical when a squash re-adds what the branch had
    already dropped. Usually intended, but the merge resolution deserves a look.
  - unexplained: no non-merge commit removed it anywhere. The line most likely
    vanished in a merge resolution, which is what a clean-looking merge can hide.

For parallel and unexplained lines, the merges whose --remerge-diff touches the
path are listed: those are the resolutions to check.
Submodule pointer lines are ignored; pointers are reviewed separately.

It also prints, per commit, how many of its added lines survive at target. That
tells which experiment, debug or probe commits left code behind.

Read-only.

Usage:
  lost_lines.py --base <sha> [--target <ref>] [--min-len 8] [--repo <path>]
                [--format md|tsv] [-- <pathspec>...]
"""

import argparse
import re
import sys
from collections import defaultdict

sys.dont_write_bytecode = True  # no __pycache__ in the skill folder, which lives in the user's repo

from _gitutil import GitError, git, is_ancestor, md_cell, resolve, short, subject

MEANINGFUL = re.compile(r"[A-Za-z0-9]")


def parse_commit(sha, pathspec, repo, min_len):
    """Return ({path: [added lines]}, {path: set(removed lines)}) for one commit."""
    out = git(["show", "-U0", "--no-color", "--no-renames", "--format=", sha, "--", *pathspec], repo)
    added, removed = defaultdict(list), defaultdict(set)
    old_path = new_path = None
    in_header = False
    for line in out.splitlines():
        # File headers only exist between "diff --git" and the first hunk. Past
        # that point a line starting with "--- " or "+++ " is content (a removed
        # "-- comment", for example). Git ends a path that has spaces with a tab.
        if line.startswith("diff --git "):
            in_header, old_path, new_path = True, None, None
        elif line.startswith("@@"):
            in_header = False
        elif in_header and line.startswith("--- "):
            old_path = line[6:].rstrip("\t") if line.startswith("--- a/") else None
        elif in_header and line.startswith("+++ "):
            new_path = line[6:].rstrip("\t") if line.startswith("+++ b/") else None
        elif in_header:
            continue
        elif line.startswith("+") and new_path:
            text = line[1:].strip()
            if text.startswith("Subproject commit "):
                continue
            if len(text) >= min_len and MEANINGFUL.search(text):
                added[new_path].append(text)
        elif line.startswith("-") and old_path:
            removed[old_path].add(line[1:].strip())
    return added, removed


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--base", required=True)
    ap.add_argument("--target", default="HEAD")
    ap.add_argument("--min-len", type=int, default=8)
    ap.add_argument("--repo", default=".")
    ap.add_argument("--format", choices=["md", "tsv"], default="md")
    ap.add_argument("pathspec", nargs="*")
    args = ap.parse_args()
    repo = args.repo

    base = resolve(args.base, repo)
    target = resolve(args.target, repo)
    # --full-history: with a pathspec, git otherwise drops the side of a merge whose
    # change to that path was discarded, which is exactly the commit to look at.
    commits = git(
        ["rev-list", "--no-merges", "--reverse", "--full-history", f"{base}..{target}", "--", *args.pathspec], repo
    ).split()

    added_by = {}
    removals = defaultdict(list)  # path -> [(commit, removed lines)]
    for c in commits:
        added, removed = parse_commit(c, args.pathspec, repo, args.min_len)
        added_by[c] = added
        for path, lines in removed.items():
            removals[path].append((c, lines))

    target_cache = {}

    def target_lines(path):
        if path not in target_cache:
            text = git(["show", f"{target}:{path}"], repo, check=False)
            target_cache[path] = {line.strip() for line in text.splitlines()} if text else None
        return target_cache[path]

    ancestor_cache = {}

    def later(a, b):
        if (a, b) not in ancestor_cache:
            ancestor_cache[(a, b)] = is_ancestor(a, b, repo)
        return ancestor_cache[(a, b)]

    per_commit = []
    explained = defaultdict(int)  # remover -> count
    parallel = []  # (path, adder, line, remover)
    unexplained = []  # (path, adder, line)
    for c in commits:
        total = present = gone_explained = gone_parallel = gone_unexplained = 0
        for path, lines in added_by[c].items():
            at_target = target_lines(path)
            for text in lines:
                total += 1
                if at_target is not None and text in at_target:
                    present += 1
                    continue
                removers = [d for d, rem in removals.get(path, []) if d != c and text in rem]
                descendant = next((d for d in removers if later(c, d)), None)
                if descendant:
                    gone_explained += 1
                    explained[descendant] += 1
                elif removers:
                    gone_parallel += 1
                    parallel.append((path, c, text, removers[0]))
                else:
                    gone_unexplained += 1
                    unexplained.append((path, c, text))
        per_commit.append((c, total, present, gone_explained, gone_parallel, gone_unexplained))

    merge_list = git(["rev-list", "--merges", f"{base}..{target}"], repo).split()
    remerge_paths = {}

    def resolving_merges(path):
        hits = []
        for m in merge_list:
            if m not in remerge_paths:
                out = git(["show", "--remerge-diff", "--name-only", "--format=", m], repo)
                remerge_paths[m] = {p for p in out.splitlines() if p}
            if path in remerge_paths[m]:
                hits.append(m[:9])
        return hits

    if args.format == "tsv":
        print("kind\tcommit\tpath\tdetail")
        for path, c, text in unexplained:
            print(f"unexplained\t{c}\t{path}\t{text}")
        for path, c, text, d in parallel:
            print(f"parallel\t{c}\t{path}\tremoved_by={d} {text}")
        for d, n in explained.items():
            print(f"remover\t{d}\t\t{n}")
        for c, total, present, ge, gp, gu in per_commit:
            print(f"commit\t{c}\t\tadded={total} present={present} removed_later={ge} parallel={gp} unexplained={gu}")
        return

    total_lines = sum(r[1] for r in per_commit)
    missing = sum(r[3] + r[4] + r[5] for r in per_commit)
    print(f"Lost lines in {short(base, repo)}..{short(target, repo)}: {len(commits)} commits, "
          f"{total_lines} meaningful added lines, {missing} not present at target: "
          f"{missing - len(parallel) - len(unexplained)} removed later, {len(parallel)} removed on a parallel line, "
          f"{len(unexplained)} unexplained\n")

    def print_group(items, with_remover):
        by_path = defaultdict(list)
        for item in items:
            by_path[item[0]].append(item[1:])
        for path, entries in sorted(by_path.items()):
            merges = resolving_merges(path)
            print(f"- `{path}` — merges that resolved it by hand: {', '.join(f'`{m}`' for m in merges) or 'none'}")
            for entry in entries[:10]:
                c, text = entry[0], entry[1]
                removed = f", removed by `{entry[2][:9]}`" if with_remover else ""
                print(f"  - added by `{c[:9]}`{removed}: `{md_cell(text, 100)}`")
            if len(entries) > 10:
                print(f"  - … {len(entries) - 10} more")
        print()

    print("## Unexplained (no non-merge commit removed them — check the merges)\n")
    if unexplained:
        print_group(unexplained, with_remover=False)
    else:
        print("None.\n")

    print("## Removed on a parallel line and dropped by a merge (usually intended)\n")
    if parallel:
        print_group(parallel, with_remover=True)
    else:
        print("None.\n")

    print("## Removed by later commits (expected)\n")
    print("| remover | lines | subject |")
    print("|---|---|---|")
    for d, n in sorted(explained.items(), key=lambda kv: -kv[1]):
        print(f"| `{d[:9]}` | {n} | {md_cell(subject(d, repo))} |")

    print("\n## Survival per commit\n")
    print("| commit | added | present at target | removed later | parallel | unexplained | subject |")
    print("|---|---|---|---|---|---|---|")
    for c, total, present, ge, gp, gu in per_commit:
        if total:
            print(f"| `{c[:9]}` | {total} | {present} | {ge} | {gp} | {gu} | {md_cell(subject(c, repo))} |")


if __name__ == "__main__":
    try:
        main()
    except GitError as exc:
        sys.exit(f"error: {exc}")
