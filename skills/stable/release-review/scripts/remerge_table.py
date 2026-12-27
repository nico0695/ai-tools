#!/usr/bin/env python3
"""Table of every merge commit in base..target and what `--remerge-diff` reveals.

For each merge it reports:
  - remerge: files where the recorded merge differs from what git would produce
    automatically. Empty means the merge was clean and nothing was edited by hand.
  - conflicts: files git could not merge on its own and someone resolved.
  - both_sides: files changed by both parents since their merge-base. An automatic
    merge on these files can still duplicate or contradict logic, so they deserve
    a look even when the remerge is empty.
  - verdict: clean | resolved (conflicts were resolved) | edited (changes with no
    conflict, a possible "evil merge") | octopus (not analyzed).

Read-only. Requires git >= 2.36 for --remerge-diff.

Usage:
  remerge_table.py --base <sha> [--target <ref>] [--repo <path>] [--format md|tsv]
"""

import argparse
import sys

sys.dont_write_bytecode = True  # no __pycache__ in the skill folder, which lives in the user's repo

from _gitutil import GitError, changed_files, git, md_cell, resolve, short


def parse_remerge(sha, repo):
    out = git(["show", "--remerge-diff", "--format=", "--no-color", sha], repo)
    files, conflicts = [], []
    for line in out.splitlines():
        if line.startswith("diff --git "):
            files.append(line.split(" b/", 1)[-1])
        elif line.startswith("remerge CONFLICT"):
            conflicts.append(line.rsplit(" in ", 1)[-1].strip())
    return files, sorted(set(conflicts))


def both_sides(p1, p2, repo):
    mb = git(["merge-base", p1, p2], repo, check=False).strip()
    if not mb:
        return []
    return sorted(set(changed_files(mb, p1, repo)) & set(changed_files(mb, p2, repo)))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--base", required=True)
    ap.add_argument("--target", default="HEAD")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--format", choices=["md", "tsv"], default="md")
    args = ap.parse_args()

    base = resolve(args.base, args.repo)
    target = resolve(args.target, args.repo)
    log = git(["log", "--merges", "--format=%H%x09%P%x09%cs%x09%s", f"{base}..{target}"], args.repo)

    rows = []
    for line in log.splitlines():
        sha, parents, date, subj = line.split("\t", 3)
        parents = parents.split()
        if len(parents) > 2:
            rows.append((sha, date, subj, [], [], [], "octopus"))
            continue
        files, conflicts = parse_remerge(sha, args.repo)
        shared = both_sides(parents[0], parents[1], args.repo)
        if conflicts:
            verdict = "resolved"
        elif files:
            verdict = "edited"
        else:
            verdict = "clean"
        rows.append((sha, date, subj, files, conflicts, shared, verdict))

    if args.format == "tsv":
        print("sha\tdate\tverdict\tremerge_files\tconflict_files\tboth_sides_files\tsubject")
        for sha, date, subj, files, conflicts, shared, verdict in rows:
            print("\t".join([sha, date, verdict, ",".join(files), ",".join(conflicts), ",".join(shared), subj]))
        return

    counts = {}
    for row in rows:
        counts[row[6]] = counts.get(row[6], 0) + 1
    summary = ", ".join(f"{v} {k}" for k, v in sorted(counts.items()))
    print(f"Merges in {short(base, args.repo)}..{short(target, args.repo)}: {len(rows)} ({summary or 'none'})\n")
    print("| sha | date | verdict | remerge files | conflicts | changed by both parents | subject |")
    print("|---|---|---|---|---|---|---|")
    for sha, date, subj, files, conflicts, shared, verdict in rows:
        print(
            f"| `{sha[:9]}` | {date} | {verdict} | {len(files)} | {len(conflicts)} | {len(shared)} | {md_cell(subj)} |"
        )

    detailed = [r for r in rows if r[3] or r[5]]
    if detailed:
        print("\n### Files per merge (remerge diff and files changed by both parents)\n")
        for sha, _date, _subj, files, conflicts, shared, verdict in detailed:
            print(f"- `{sha[:9]}` ({verdict})")
            for f in files:
                mark = " — conflict" if f in conflicts else " — edited without conflict"
                print(f"  - remerge: `{f}`{mark}")
            for f in shared:
                if f not in files:
                    print(f"  - both parents, auto-merged: `{f}`")


if __name__ == "__main__":
    try:
        main()
    except GitError as exc:
        sys.exit(f"error: {exc}")
