# Lenses

How to brief the three reviewers and what each one does. Launch all three at once in a `full`
run. If you cannot launch subagents, run them yourself one after another, following the same
lists.

## Contents

- [Choosing the agent](#choosing-the-agent)
- [Prompt template](#prompt-template)
- [L1 · Integration mechanics](#l1--integration-mechanics)
- [L2 · Semantics and contracts](#l2--semantics-and-contracts)
- [L3 · Hygiene and dependencies](#l3--hygiene-and-dependencies)
- [Finding format](#finding-format)

## Choosing the agent

Use a read-only review agent if the environment has one: tools limited to reading, searching and
running shell commands, with no edit tools. Otherwise, use a general-purpose agent and keep the
git rules in its prompt. The rules matter more than the agent type: a reviewer that runs
`git fetch` "to be sure" already broke the run.

## Prompt template

Every prompt is self-contained: the reviewer sees none of this conversation. Fill in the
placeholders and keep the sections in this order.

```text
You are reviewer <L1|L2|L3> (<lens name>) in an integration review of a delivery.
Write your report in <output language>. Keep evidence verbatim (code, paths, SHAs, commit messages).

## Context
- Repository: <absolute path>
- Target (what will be delivered): <ref> @ <sha>
- Window: <base sha>..<target sha> (<how it was requested>)
- Release ref: <ref> @ <sha>  | Pending merges into it: <branches>
- Out of scope (do not report on them): <branches/patterns>, <excluded paths>
- Decided at the gate (treat as intended): <deltas, branches>
- Already known (verified by the orchestrator; do not re-report): <list or "nothing">
- Script outputs to start from: <out>/work/<files>

## Rules
- Git is read-only. Allowed: log, show (incl. --remerge-diff, --cc), diff, rev-list, merge-base,
  cherry, range-diff, blame, grep, ls-tree, cat-file, for-each-ref, rev-parse, name-rev,
  count-objects, merge-tree (classic 3-argument form). Forbidden: fetch, pull, checkout, switch,
  worktree, stash, reset, merge, rebase, cherry-pick, commit, tag, merge-tree --write-tree, gc,
  submodule update, anything that moves refs or touches the working tree. Same in submodules.
- Do not modify files in the repository. Temporary files only under <tmp dir>/<lens>/.
- Review the integration, not the design of each feature.
- You own only these topics: <owned topics>. If you notice something owned by another lens, add
  one line under "Handed off" instead of investigating it.

## Tasks
<the task list of this lens, below>

## Output
For each finding: id (<L1|L2|L3>-NN), severity (blocker | review | info), title, evidence
(sha, file:line at target, command), fact or inference, failure scenario, suggested action.
Then "Verified OK": what you checked that holds up. Then "Handed off", if any.
No long diff dumps: quote the lines that matter.
```

## L1 · Integration mechanics

Owns: merges, squashes, lost lines, merge-induced duplicates, pending merges.

1. **Merges.** Start from `work/remerge.md`.
   - For each merge marked `resolved` or `edited`, read `git show --remerge-diff <sha>`. Decide
     whether the resolution keeps the intent of both sides. Name what was dropped and whether a
     commit on either side had already dropped it.
   - For clean merges whose parents both changed the same file, open those files at `target`.
     Look for logic that ended up twice, or two versions of the same thing that both survived.
2. **Squashes.** Start from `work/squash-sources.md`.
   - `exact`: OK only when the "after source" column is `—` or says "content in target". An exact
     match says where the content came from, not that the whole branch got in.
   - **After source.** When that column lists commits and files that differ, the squash may have
     been taken from a stale branch. Read those commits (`git log <source>..<branch>`) and compare
     the files with `target`. Report what was left behind, or name the later squash, merge or
     gate decision that accounts for it. This applies to `partial` matches too.
   - `partial`: explain each differing file. The usual cause is another commit on the chain
     touching the same file, or the squash including something its branch never had. Report
     unexplained differences.
   - `none`: confirm it is a direct commit, or find the source by hand. A squash also lands here
     when the chain changed every one of its files again, so check the branches that touch those
     files before calling it direct.
   - Never pair a squash with its source by title. Branch tips go stale and messages are wrong
     more often than expected.
3. **Lost lines.** Start from `work/lost-lines.md`.
   - Each `unexplained` line is a candidate loss. Check the listed merges with `--remerge-diff`.
   - For `parallel` lines, confirm that the merge chose the side that had already removed them on
     purpose.
4. **Duplicates introduced in the window.** Compare `target` with `base` in the changed code
   files. Look for:
   - blocks of 4 or more normalized lines repeated in the same file;
   - repeated imports;
   - a function or method defined twice in the same scope;
   - the same event or listener registered twice;
   - duplicate object keys or switch cases.

   Keep only what is new relative to `base`. In docs, look only for sections or headings
   duplicated by a merge.
5. **Pending merges.** Start from `work/pending.md`.
   - A branch that already contains the release merges cleanly and keeps its resolutions: say
     so, and warn that re-squashing it would force redoing them.
   - For diverged branches, list the expected conflicts and whether `target` already holds a
     resolution for them.

## L2 · Semantics and contracts

Owns: interactions between source branches, contract and behavior changes, commits whose content
does not match the title. In practice, this is where the findings that block a delivery come
from, so give it the time it needs.

1. **Hotspots by source branch.** Group the window's commits by origin: the squash map gives the
   source of each squash, and the merge parents give the merged branches. Count a whole branch
   history as one origin. Hotspots are the files touched by two or more origins, not the files
   with the most commits.

   For each hotspot, read the combined result at `target` and look for breakage without a
   textual conflict:
   - an identifier, method or event that one branch renamed or removed and another still uses;
   - changed signatures whose callers are still on the old one;
   - initialization order, or two handlers for the same key, gesture or event;
   - flags and config keys with different meanings on each side.

   Use `git log -L` and `git blame` to attribute each part.
2. **Removed contracts.** Extract the identifier-like string literals and names that the window
   removed (`git diff -U0 <base> <target>`, lines starting with `-`): message types, event names,
   routes, config keys, CLI flags, environment variables. For each one, check whether it still
   exists anywhere at `target` (`git grep -F <literal> <target>`). If something stopped emitting
   or accepting it, consumers outside the repo (clients, other services) break with no
   compile error. Report what replaced it and who has to adapt.
3. **Changed defaults and semantics.** Look for changes to fallback values, `0`/`null`/empty
   handling, comparisons (`>` vs `>=`) and protocol interpretation. Describe the old and the new
   behavior, and give a concrete scenario where the difference shows.
4. **Content that does not match the title.** For each commit (each squash counts as one),
   compare the areas it touches with what its subject says. A commit titled for one subsystem
   that changes another is where unannounced behavior changes hide. Read those diffs in full.
5. **For each hotspot or interaction reviewed,** say in one line whether it is safe and why.
   That line is the evidence behind "Verified OK".

## L3 · Hygiene and dependencies

Owns: leftovers, submodules, config/build/CI, versions and dependencies, project rules.

1. **Leftovers** in the lines added in `base..target`. Check runtime code; in tests, flag only
   noise.
   - debugger statements;
   - new console or print logging where the project uses a logger;
   - new TODO, FIXME, XXX or HACK;
   - focused or skipped tests (`.only`, `.skip`, `xit`, `fit`, `xdescribe`);
   - diagnostic tags (`[DIAG]`, `PROBE`, `TEMP`, `DEBUG` and the like);
   - hardcoded test flags or hosts;
   - commented-out code.

   Then take the experiment commits (subjects like test/try/probe/debug/wip/instrument) and
   check, in the survival table of `work/lost-lines.md`, how much of each survives at `target`.
   For what survives, decide whether it is an intended keep or a leftover.
2. **Submodules.**
   - Compare the gitlinks at `base` and at `target` (`git ls-tree <ref> -- <path>`) and check
     changes to `.gitmodules`.
   - For each moved pointer:
     - does the commit exist locally (`git -C <sub> cat-file -t <sha>`)?
     - which remote branches contain it (`git -C <sub> for-each-ref --contains <sha> refs/remotes`)?
     - how recent is the submodule's last fetch?
     - does the working tree match (`git submodule status`)?
   - A pointer to a commit that only exists on a feature branch of the submodule can be orphaned
     by a squash or a rebase over there: report it as `review`, saying what would confirm it.
3. **Config, build and CI.**
   - Changed manifests, lockfiles, CI pipelines, and build, test or bundler configs: what changed
     and whether the rest of the project agrees.
   - New dependencies.
   - Version numbers that changed, and whether they agree across the places that declare one.
4. **Project rules.** Read the instructions file (`CLAUDE.md`, `AGENTS.md` or similar). Check
   the added lines against the rules that can be checked mechanically: forbidden globals, where
   platform-specific code goes, module style. `info`, unless there is real risk.

## Finding format

What persists in `findings.md`, after verification:

```markdown
**L2-01 · <severity label> · <one-line title>** *(verified)*
- Evidence: `<sha>` — `<path>:<line>` at target; `<command>`
- Fact / inference: <which, and what the inference rests on>
- Failure scenario: <concrete inputs → wrong result>
- Action: <what to do or confirm before delivering>
```

Keep the lens prefix in the id. It tells the reader which owner the finding came from, and lets a
re-run refer to it.
