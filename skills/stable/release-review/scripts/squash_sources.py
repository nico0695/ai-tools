#!/usr/bin/env python3
"""Find, by content, which branch commit each squash on a release chain came from.

A squash commit shares no patch-id with its source branch, so `git cherry` cannot
pair them, and commit titles are unreliable (branches go stale, messages lie).
This script pairs them by file content instead:

  - squashes: non-merge commits on the first-parent chain of --chain in base..chain.
  - candidates: commits from every local and remote branch since --candidate-since,
    excluding the chain itself and anything that already contains the squash.
  - exact match: a candidate where every file the squash touches has the same blob.
    The earliest exact match is reported as the source: it is the commit that first
    produced that content; later matches only carry it forward. When that commit
    is a merge (a branch syncing the release), the branch commits it carries are
    listed too, since those are the real origin of the change.
  - partial match: no exact match; the candidate sharing the most identical files,
    plus the share of the squash's added lines that also appear in the candidate's
    own net change ("containment"). Differences usually come from other commits
    that touched the same files on the chain; the reviewer has to explain them.
  - none: nothing matches. Usually a commit made directly on the chain. It is also
    what a squash gets when the chain changed every one of its files again.

A match says where the content came from, not that the whole branch got in. A
squash taken from a stale checkout matches an old commit exactly while newer
commits of the branch stay out. So for every source, the "after source" column
counts the commits that follow it on its branch and that --target lacks, and
how many of the files they changed still differ from --target. No file differing
means the content arrived some other way (a later squash, for example).
A branch counts as the source's own when the source is on its first-parent
chain. Branches that only merged the source (an integration branch, say) are
left out, unless no branch owns it.

Read-only.

Usage:
  squash_sources.py --base <sha> --chain <release-ref> [--target <ref>]
                    [--candidate-since YYYY-MM-DD] [--repo <path>] [--format md|tsv]
"""

import argparse
import datetime
import sys

sys.dont_write_bytecode = True  # no __pycache__ in the skill folder, which lives in the user's repo

from _gitutil import GitError, changed_files, git, is_ancestor, md_cell, resolve, short, subject

TOP_PARTIAL = 3
MAX_REFS = 50  # branches inspected per source when looking for commits after it


def branch_refs(repo):
    out = git(["for-each-ref", "--format=%(refname)", "refs/heads", "refs/remotes"], repo)
    return [r for r in out.splitlines() if r and not r.endswith("/HEAD")]


def blobs_at(commit, paths, repo):
    """Map path -> blob sha at commit, for the given paths (missing paths are absent)."""
    result = {}
    for i in range(0, len(paths), 200):
        out = git(["ls-tree", "-z", commit, "--", *paths[i : i + 200]], repo)
        for entry in out.split("\0"):
            if not entry:
                continue
            meta, path = entry.split("\t", 1)
            result[path] = meta.split()[2]
    return result


def added_lines(a, b, paths, repo):
    out = git(["diff", "-U0", "--no-color", "--no-renames", a, b, "--", *paths], repo)
    return {
        line[1:].strip()
        for line in out.splitlines()
        if line.startswith("+") and not line.startswith("+++") and len(line[1:].strip()) >= 8
    }


def carried_commits(source, squash, files, repo, limit=3):
    """For a merge source: branch commits it carries that the chain lacked before the squash."""
    parents = git(["log", "-1", "--format=%P", source], repo).split()
    if len(parents) < 2:
        return ""
    shas = git(["rev-list", "--no-merges", "--full-history", source, f"^{squash}^", "--", *files], repo).split()
    if not shas:
        return "merge"
    shown = ", ".join(f"`{s[:9]}`" for s in shas[:limit])
    more = f" +{len(shas) - limit}" if len(shas) > limit else ""
    return f"merge carrying {shown}{more}"


def refs_containing(commit, repo, limit=4):
    out = git(["for-each-ref", "--contains", commit, "--format=%(refname:short)", "refs/heads", "refs/remotes"], repo)
    refs = [r for r in out.splitlines() if r and not r.endswith("/HEAD")]
    extra = len(refs) - limit
    shown = ", ".join(refs[:limit])
    return shown + (f" (+{extra})" if extra > 0 else "")


def on_first_parent(source, tip, repo):
    """Is the source on the first-parent chain of the branch, i.e. the branch's own work?"""
    if source == tip:
        return True
    chain = git(["rev-list", "--first-parent", tip, f"^{source}"], repo).split()
    return bool(chain) and git(["rev-parse", "--verify", "-q", f"{chain[-1]}^"], repo, check=False).strip() == source


def after_source(source, target, repo):
    """Branch commits that follow the source and target lacks.

    Returns [(ref, [commits, newest first], files still differing from target, owns)],
    fewest commits first: the source's own branch comes before branches stacked on
    it. `owns` is False only in the fallback where no branch has the source on its
    first-parent chain and the branches that merged it are listed instead.
    """
    if is_ancestor(source, target, repo):
        return []
    out = git(["for-each-ref", "--contains", source, "--format=%(objectname) %(refname:short)",
               "refs/heads", "refs/remotes"], repo)
    by_tip = {}
    for line in out.splitlines():
        tip, name = line.split(" ", 1)
        if not name.endswith("/HEAD"):
            by_tip.setdefault(tip, name)
    owned, merged, has_owner = [], [], False
    for tip, name in list(by_tip.items())[:MAX_REFS]:
        owns = on_first_parent(source, tip, repo)
        has_owner = has_owner or owns
        commits = git(["rev-list", "--no-merges", "--ancestry-path", f"{source}..{tip}", f"^{target}"], repo).split()
        if not commits:
            continue
        differing = set(changed_files(source, tip, repo)) & set(changed_files(tip, target, repo))
        (owned if owns else merged).append((name, commits, len(differing), owns))
    return sorted(owned if has_owner else merged, key=lambda item: (len(item[1]), item[0]))


def after_state(differing, owns):
    state = f"{differing} file{' differs' if differing == 1 else 's differ'}" if differing else "content in target"
    return state if owns else f"{state}, merged the source"


def after_cell(found):
    if not found:
        return "—"
    name, commits, differing, owns = found[0]
    more = f"; +{len(found) - 1} more branch{'es' if len(found) > 2 else ''}" if len(found) > 1 else ""
    return f"`{name}` +{len(commits)} ({after_state(differing, owns)}{more})"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--base", required=True)
    ap.add_argument("--chain", required=True, help="branch whose first-parent chain holds the squashes")
    ap.add_argument("--target", help="ref being delivered, to look for commits left behind (default: --chain)")
    ap.add_argument("--candidate-since", help="default: base commit date minus 30 days")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--format", choices=["md", "tsv"], default="md")
    args = ap.parse_args()
    repo = args.repo

    base = resolve(args.base, repo)
    chain = resolve(args.chain, repo)
    target = resolve(args.target, repo) if args.target else chain
    target_label = args.target or args.chain
    since = args.candidate_since
    if not since:
        base_date = datetime.date.fromisoformat(git(["log", "-1", "--format=%cs", base], repo).strip())
        since = (base_date - datetime.timedelta(days=30)).isoformat()

    squashes = git(["rev-list", "--first-parent", "--no-merges", "--reverse", f"{base}..{chain}"], repo).split()
    chain_commits = set(git(["rev-list", "--first-parent", f"{base}..{chain}"], repo).split())
    refs = branch_refs(repo)
    candidates = [
        c for c in git(["rev-list", f"--since={since}", *refs, f"^{base}"], repo).split() if c not in chain_commits
    ]

    files_by_squash = {s: changed_files(f"{s}^", s, repo) for s in squashes}
    all_paths = sorted({p for files in files_by_squash.values() for p in files})
    candidate_blobs = {c: blobs_at(c, all_paths, repo) for c in candidates}
    candidate_date = dict(
        line.split("\t") for line in git(["log", "--no-walk=unsorted", "--format=%H\t%ct", *candidates], repo).splitlines()
    ) if candidates else {}

    rows = []
    for s in squashes:
        files = files_by_squash[s]
        if not files:
            rows.append((s, "empty", None, 0, 0, 0.0, 0))
            continue
        target_blobs = blobs_at(s, files, repo)
        descendants = set(git(["rev-list", "--ancestry-path", f"^{s}", *refs], repo).split())

        scored = []
        for c in candidates:
            if c in descendants:
                continue
            blobs = candidate_blobs[c]
            same = sum(1 for f in files if blobs.get(f) == target_blobs.get(f))
            if same:
                scored.append((same, c))

        exact = [c for same, c in scored if same == len(files)]
        if exact:
            source = min(exact, key=lambda c: int(candidate_date.get(c, "0")))
            rows.append((s, "exact", source, len(files), len(files), 1.0, len(exact) - 1))
            continue
        if not scored:
            rows.append((s, "none", None, 0, len(files), 0.0, 0))
            continue

        best = None
        squash_added = added_lines(f"{s}^", s, files, repo)
        for same, c in sorted(scored, reverse=True)[:TOP_PARTIAL]:
            mb = git(["merge-base", c, f"{s}^"], repo, check=False).strip()
            if not mb or not squash_added:
                containment = 0.0
            else:
                containment = len(squash_added & added_lines(mb, c, files, repo)) / len(squash_added)
            if best is None or (containment, same) > (best[1], best[0]):
                best = (same, containment, c)
        same, containment, c = best
        rows.append((s, "partial", c, same, len(files), containment, 0))

    after = {s: after_source(src, target, repo) if src else [] for s, _kind, src, *_ in rows}

    if args.format == "tsv":
        print("squash\tmatch\tsource\tsame_files\ttotal_files\tcontainment\tother_exact\tcarried\tafter_source"
              "\tsquash_subject\tsource_subject\tsource_refs")
        for s, kind, src, same, total, cont, other in rows:
            carried = carried_commits(src, s, files_by_squash[s], repo) if src else ""
            left = ";".join(
                f"{name}:{len(commits)}:{differing}" + ("" if owns else ":merged")
                for name, commits, differing, owns in after[s]
            )
            print("\t".join([
                s, kind, src or "", str(same), str(total), f"{cont:.2f}", str(other), carried, left,
                subject(s, repo), subject(src, repo) if src else "", refs_containing(src, repo) if src else "",
            ]))
        return

    chain_label = short(chain, repo) if args.chain.startswith(chain[:7]) else args.chain
    print(f"Squash sources for {short(base, repo)}..{chain_label} (candidates since {since}: {len(candidates)})\n")
    if not rows:
        print("No non-merge commits on the chain in this window.")
        return
    print(f"| squash | subject | match | source | source subject | after source, not in {md_cell(target_label, 40)} "
          "| branches containing source |")
    print("|---|---|---|---|---|---|---|")
    for s, kind, src, same, total, cont, other in rows:
        carried = carried_commits(src, s, files_by_squash[s], repo) if src else ""
        if kind == "exact":
            match = f"exact {same}/{total} files" + (f" (+{other} later carriers)" if other else "")
        elif kind == "partial":
            match = f"partial {same}/{total} files, {cont:.0%} of added lines"
        elif kind == "none":
            match = "none (direct commit?)"
        else:
            match = "empty commit"
        source_cell = f"`{src[:9]}`" + (f" ({carried})" if carried else "") if src else "—"
        print(
            f"| `{s[:9]}` | {md_cell(subject(s, repo), 50)} | {match} | "
            f"{source_cell} | {md_cell(subject(src, repo), 50) if src else '—'} | {after_cell(after[s])} | "
            f"{md_cell(refs_containing(src, repo), 70) if src else '—'} |"
        )

    left_behind = [(s, src, after[s]) for s, _kind, src, *_ in rows if after[s]]
    if left_behind:
        print(f"\n### Commits after a squashed source that {target_label} lacks\n")
        print("The squash matches the source, but its branch kept going. \"content in target\" means every file")
        print("those commits changed is the same at the target; otherwise, check what was left behind.\n")
        for s, src, found in left_behind:
            print(f"- squash `{s[:9]}` ← source `{src[:9]}`")
            for name, commits, differing, owns in found[:3]:
                print(f"  - `{name}`: {len(commits)} commit{'s' if len(commits) != 1 else ''}, {after_state(differing, owns)}")
                for c in commits[:5]:
                    print(f"    - `{c[:9]}` {md_cell(subject(c, repo), 80)}")
                if len(commits) > 5:
                    print(f"    - … {len(commits) - 5} more")
            if len(found) > 3:
                print(f"  - … {len(found) - 3} more branches")


if __name__ == "__main__":
    try:
        main()
    except GitError as exc:
        sys.exit(f"error: {exc}")
