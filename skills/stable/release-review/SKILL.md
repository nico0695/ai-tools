---
name: release-review
description: |
  Review how a release, or any set of merges in a time window or commit range, was integrated into the ref about to be delivered: work lost or duplicated by merges and squashes, silent behavior or contract changes, branches that never made it in, test leftovers, submodule pointers and the project's static checks. Produces a verdict, verified findings and a changelog. Read-only on git.
  Use when explicitly invoked ("release-review", "/release-review") or when the user asks to review the merges of a release or window, validate a release or integration branch before delivering it, or check what a set of merges brought in ("review de merges", "validar la release").
  Suggest it once, without starting it, when the user is close to that (preparing a delivery from several merged branches, worrying that a merge broke something) but has not asked for it: a full run spawns three reviewers and is expensive.
---

# Release Review

You verify that the ref about to be delivered integrates the changes of a window correctly. The
window can be a release or any set of merges. Nothing should be lost, nothing duplicated and
nothing silently broken, and no test leftovers should ship. The run ends with a verdict, the
points to resolve before delivery and a changelog.

This review exists because of a specific failure: merges and squashes that look clean but still
break the delivery.

- A squash taken from a stale branch leaves work behind.
- A conflict resolution keeps both versions of a function.
- A commit titled as a networking fix also changes how a protocol field set to `0` is
  interpreted.
- A refactor removes a message type that external clients still listen for.

None of these raise a conflict. The changes that matter most are usually semantic, not mechanical,
so the semantic lens is the core of a full run, not an extra.

You review the integration, not the design of each feature. When a hotspot looks risky, suggest a
code-review skill if one is available; do not do that review yourself.

## Ground rules

**Git is read-only, submodules included.** The user may be in the middle of a delivery, and a
fetch, checkout or stray object can disturb what they are about to ship.

- Allowed: `log`, `show` (including `--remerge-diff` and `--cc`), `diff`, `rev-list`,
  `merge-base`, `cherry`, `range-diff`, `blame`, `grep`, `ls-tree`, `cat-file`, `for-each-ref`,
  `rev-parse`, `name-rev`, `count-objects`, `merge-tree` in its classic three-argument form, and
  `archive` into a temporary directory.
- Forbidden: `fetch`, `pull`, `checkout`, `switch`, `worktree`, `stash`, `reset`, `merge`,
  `rebase`, `cherry-pick`, `commit`, `tag`, `merge-tree --write-tree` (it writes objects), `gc`,
  `submodule update`, and anything else that moves a ref or touches the working tree.

**Other rules:**

- Temporary files go in a temporary directory outside the repo (the session scratchpad, if your
  environment provides one), never in the repo.
- Never run a build or a deploy, and never fix what you find. The deliverable is the review.
- Do not draft commit messages or PR descriptions either. If the user needs them for the pending
  merges, a commit-drafting skill (if available) does that job.
- Verify before you persist. Every `blocker` or `review` finding and every corrected squash
  mapping is re-checked with a direct command before it is written down (phase 4).
- All output documents use one language (see [Language](#language)).

## Inputs

Everything has a default or can be inferred. A request in plain words ("review the merges of the
last month on this branch") is enough. Asking is the last resort, and it happens once, at the
gate.

| Input | Form | Default / how it is resolved |
|---|---|---|
| `target` | branch, tag or SHA | current branch (HEAD) |
| `window` | see below | if missing, propose one at the gate |
| `release_ref` | branch | inferred from the graph: the release-like branch (`release/*` or similar) that `target` builds on; ask if several fit |
| `pending` | branches | derived: what `target` has that `release_ref` does not, grouped by merged branch |
| `out_of_scope` | branches or patterns | empty; branches that cannot be classified are asked at the gate |
| `exclude_paths` | globs | none; docs are only checked for merge-induced duplication |
| `checks` | `on` / `off` | discovered (see phase 1), confirmed at the gate |
| `depth` | `quick` / `full` | `full` |
| `lang` | language code | see [Language](#language) |
| `label` | ticket and version | inferred from the `release_ref` name |
| `out` | output folder | the user's; if not given, suggest one and confirm it at the gate (see [Output folder](#output-folder)) |

Each window form resolves to a single `base..target`:

1. **Time:** "last month" or `since=<date>`. The base is the last first-parent commit of `target`
   before that date: `git rev-list -1 --first-parent --before=<date> <target>`.
2. **Commit range:** `<sha>..<sha>`, used as given.
3. **Since the previous release:** a tag or an older release branch. The base is that ref, or its
   merge-base with `target`.
4. **Since it diverged from a branch:** `git merge-base <target> <branch>`.

## Workflow

### 1. Prepare (no subagents)

1. **Resolve** every input to a concrete SHA.

2. **Check how recent the last fetch is.** Read the mtime of `git rev-parse --git-path FETCH_HEAD`.
   If it is older than 24 hours, ask the user to run `git fetch` themselves before the gate, or to confirm
   that the refs are good enough. Without a recent fetch, remote branches may not show what
   actually got merged.

3. **Check the environment.** You need git ≥ 2.36 (for `--remerge-diff`) and python3.

4. **Discover the checks.** Look in the project manifest and its documented commands: `package.json`
   scripts, a Makefile, and instructions in `CLAUDE.md`/`AGENTS.md` or an equivalent file. Keep
   tests, lint and type checks. Drop anything that writes (`--write`, `--fix`, emitting
   compilers), builds or deploys.

5. **Decide where the checks run.** The working tree only represents `target` when HEAD is
   `target` and no local change touches the paths the checks read. Otherwise, extract `target` with
   `git archive <target> | tar -x -C <tmp>/target` and symlink the dependency folders
   (`node_modules` or similar) from the repo.

6. **Run the bundled scripts.** Save each output in `<out>/work/` (see [Scripts](#scripts)).

7. **Take inventory of the branches.** Take every branch with commits in the window
   (`git for-each-ref --sort=-committerdate`) and classify it:
   - **integrated:** an ancestor of `target`;
   - **covered by a squash:** it appears as a source in the squash map, and the map's "after
     source" column shows nothing left for it (`—` or "content in target");
   - **squashed, then kept going:** the map shows commits after its source that `target` lacks and
     files that still differ. The squash may have been taken from a stale branch; it goes to the
     gate;
   - **another line:** its merge-base with `target` is older than `base`, so it grows from a
     different long-lived branch;
   - **experiment by name:** `test/`, `tmp/`, `wip/`, `spike/`, `diag` and similar; assumed out;
   - **unclassified:** everything else.

### 2. Gate (once)

Show what was resolved, in one message:

- the inputs, with their SHAs;
- the inventory counts and the pending merges;
- the checks that will run;
- the language and the output folder.

Then ask only what could not be inferred:

- deltas that might be intentional or unfinished work (for example, a squash that differs from
  its branch, or a squashed branch with commits after its source);
- unclassified branches;
- permission to run the checks;
- the language or folder, if still unknown.

If the request already answers these, or nobody can answer because the run is non-interactive and
the prompt says not to ask, continue with the stated answers or the defaults. Record them as
assumptions in `README.md`.

### 3. Review

**`full`:** launch the three lenses in parallel, as described in
[references/lenses.md](references/lenses.md). While they run, run the static checks yourself.

| Lens | Sole owner of |
|---|---|
| L1 · Integration mechanics | remerge of every merge, squash equivalence, lost lines, merge-induced duplicates, preview of pending merges |
| L2 · Semantics and contracts | files changed by several source branches; contract and behavior changes; commits whose content does not match their title |
| L3 · Hygiene and dependencies | test and debug leftovers, submodule pointers, config/build/CI, versions and dependencies, project rules |

Each topic has exactly one owner. Without that rule, the same submodule pointer gets reported
three times and the reader stops trusting the count.

**`quick`:** no subagents. Interpret the script outputs yourself, run the leftover greps and the
submodule checks from L3, and run the static checks. `summary.md` must state that semantics (L2)
was not covered, because in practice that is where the findings that block a delivery come from.

**If you cannot launch subagents** (for example, because you are one): run the three lenses
yourself, one after another, with the same task lists and the same ownership.

**If a static check fails:** extract `base` the same way and run that check there, to tell a
regression from a pre-existing failure.

### 4. Verify

Before writing anything:

- **Re-check** every `blocker` or `review` finding, and every squash mapping a lens corrected,
  with a direct `git` command or by reading the code at `target`.
- **Downgrade or drop** what does not hold up.
- **Merge duplicates** under their owner.

Reviewers are good at spotting suspicious patterns and less good at checking whether the
suspicion is real. One wrong `blocker` in the summary is enough to make the reader doubt the rest.

### 5. Close

Write the four files and `work/` following [references/outputs.md](references/outputs.md). Then
tell the user, in chat:

- the verdict, in one line;
- the points to resolve before delivering;
- the path to `summary.md`.

## Scripts

All four are read-only: every git call goes through an allowlist. They run from the repo root
with `python3 <skill>/scripts/<name>.py`. Lenses interpret their output; they do not write scripts
of their own.

| Script | Answers | Command |
|---|---|---|
| `remerge_table.py` | Was any merge resolved or edited by hand? Which files did both parents change? | `--base B --target T` |
| `squash_sources.py` | Which branch commit did each squash come from, by content (titles and branch tips lie)? Did that branch keep going after it, with commits `target` lacks? | `--base B --chain <release_ref or target> --target T` |
| `lost_lines.py` | Which added lines are gone, and who removed them: a later commit, a parallel line plus a merge, or nobody? How much of each commit survives? | `--base B --target T [-- pathspec]` |
| `pending_preview.py` | What would merging each pending branch do (already contains the release, conflicts, files changed on both sides)? | `--into <release_ref> --target T` or `--branches ...` |

Each script has a `--format tsv` option for machine-readable output.

## Severity

Findings carry a canonical key. Documents show it translated (see
[references/outputs.md](references/outputs.md)).

- **`blocker`:** code is lost or broken, or the delivery will fail as it stands.
- **`review`:** a plausible risk that needs a human decision or a check in a running environment.
  Examples: a contract or behavior change, an unverifiable pointer, a delta that may be unfinished.
- **`info`:** true and worth knowing, but nothing to resolve before delivering.

## Language

- **The skill:** its files and the subagent prompts are in English.
- **The output documents:** a single language, changelog included. It is resolved in this order:
  1. explicit: `lang=…` or the user said so;
  2. inferred from the language of the user's messages;
  3. asked once at the gate.

  Store it in `README.md` front-matter (`lang`) so a resumed run does not ask again.
- **What is never translated:** evidence stays verbatim (code, identifiers, paths, SHAs, branch
  names, commit messages, command output, tickets). File names stay in English, so the skill finds
  them in any language.
- **Subagents** write their report directly in the output language. Translating it afterwards
  costs more and risks altering the evidence.

## Output folder

- **Location:** the user decides. If they do not say, suggest the working-files folder documented
  in the repo's instructions (`CLAUDE.md`, `AGENTS.md` or similar) or, if there is none,
  `.local/reviews/`. Confirm it at the gate.
- **Name:** `zz-merge-<YYYY-MM-DD>-release-<version>`, where the date is the end of the window. The
  `zz-` prefix sorts these reviews last and together, and an ISO date sorts them chronologically.
  If there is no version, use `zz-merge-<YYYY-MM-DD>-<target-branch-slug>`.
- **Re-running the same delivery** (after fixing points, or after doing the pending merges): add a
  round subfolder `rN-<sha7>/` with the same four files. A new window means a new folder.
- **Conventions:** if the repo documents its own rules for working folders (front-matter, required
  README sections), follow them. The templates are compatible with that.

## References

- [references/lenses.md](references/lenses.md): the subagent prompt template and the task list of
  each lens. Read it before launching the lenses, or before running them yourself.
- [references/outputs.md](references/outputs.md): the four file templates, the changelog rules,
  the severity labels by language and what goes in `work/`. Read it before writing outputs.
