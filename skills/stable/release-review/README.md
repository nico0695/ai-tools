# release-review

Verifies that the ref about to be delivered integrates the changes of a window correctly. The
window can be a release or any set of merges. It looks for lost, duplicated or silently broken code,
test leftovers, moved submodule pointers and contract changes. It ends with a verdict, verified
findings and a changelog. Git is read-only throughout.

The work is resolving what the user means by "this release" into a concrete range, comparing
squashes with their branches by content, giving each risk to exactly one reviewer, and only writing
down what survives a direct re-check.

The failure it exists to prevent is a merge or squash that looks clean but still breaks the
delivery. Some examples:

- a squash taken from a stale branch;
- a conflict resolution that keeps two versions of the same function;
- a commit titled for one subsystem that changes another;
- a refactor that stops emitting a message an external client still listens for.

None of those raise a conflict.

## Table of Contents

- [When it triggers](#when-it-triggers)
- [The flow](#the-flow)
- [Inputs](#inputs)
- [The three lenses](#the-three-lenses)
- [The scripts](#the-scripts)
- [Verification](#verification)
- [Outputs](#outputs)
- [Language](#language)
- [Files](#files)
- [Why it is shaped this way](#why-it-is-shaped-this-way)
- [What it does not do](#what-it-does-not-do)

## When it triggers

It starts on an explicit invocation, or on a request to review the merges of a release or a window,
or to validate a release or integration branch before delivering it.

It suggests itself once, without starting, when the user is preparing a delivery from several
merged branches without asking for a review. It never starts on its own: a full run launches three
reviewers.

## The flow

```mermaid
flowchart TD
    A[Request] --> B[Prepare: resolve inputs, fetch age, environment, checks]
    B --> C[Run the 4 scripts into work/ and take branch inventory]
    C --> D[Gate: show what was resolved, ask only what is missing]
    D --> E{depth}
    E -->|full| F[L1 + L2 + L3 in parallel, static checks meanwhile]
    E -->|quick| G[Interpret scripts, leftover and submodule checks, static checks]
    F --> H[Verify every blocker/review finding directly]
    G --> H
    H --> I[Write README, summary, findings, changelog]
```

There is exactly one gate. If the request already answers its questions, or nobody can answer
(a non-interactive run), the run continues with the stated or default answers. They are recorded as
assumptions.

## Inputs

All of them have a default or are inferred. Asking is the last resort.

| Input | Default / resolution |
|---|---|
| `target` | current branch |
| `window` | time (`since=<date>`), range, previous release, or divergence point; all resolve to `base..target` |
| `release_ref` | the release-like branch `target` builds on |
| `pending` | what `target` has that `release_ref` lacks, grouped by merged branch |
| `out_of_scope`, `exclude_paths` | empty; unclassifiable branches go to the gate |
| `checks` | discovered from the manifest and the instructions file; anything that writes, builds or deploys is dropped |
| `depth` | `full` |
| `lang` | explicit, else the user's language, else asked |
| `out` | the user's; else the repo's documented working folder; else `.local/reviews/` |

**Fetch:** if the last fetch is older than 24 hours, the user is asked to run it. The skill never
fetches.

**Checks:** they run in the working tree only when it represents `target`. Otherwise `target` is
extracted with `git archive` into a temporary directory.

## The three lenses

Each topic has exactly one owner. Without that, one finding comes back three times and the reader
stops trusting the count.

| Lens | Owns |
|---|---|
| L1 · Integration mechanics | remerge of every merge, squash equivalence, lost lines, merge-induced duplicates, preview of pending merges |
| L2 · Semantics and contracts | files changed by several source branches, removed literals (messages, events, routes, keys), changed defaults, commits whose content does not match their title |
| L3 · Hygiene and dependencies | leftovers and surviving experiment commits, submodule pointers, config/build/CI, versions and dependencies, project rules |

`quick` runs no reviewers. It covers L1 and the mechanical part of L3, and says plainly that it did
not cover L2. If reviewers cannot be launched (for example, because the skill runs inside a
subagent), the three lenses run in sequence.

## The scripts

They are Python 3, standard library only. Every git call goes through an allowlist that refuses
anything able to write refs, objects or the working tree. They write no bytecode cache either: an
installed skill lives inside the user's repo.

| Script | Output |
|---|---|
| `remerge_table.py` | each merge: clean, resolved or edited, according to `--remerge-diff`; files changed by both parents |
| `squash_sources.py` | each squash on the chain paired by content with the earliest branch commit holding the same files. For a merge it lists the commits it carries; a partial match comes with the share of added lines in common. For every source, the commits that follow it on its own branch and `target` lacks, and how many of their files still differ |
| `lost_lines.py` | added lines missing at `target`, sorted into three groups: removed later (expected), removed on a parallel line and dropped by a merge (check the resolution), unexplained (possible loss); also, how much of each commit survives |
| `pending_preview.py` | each pending branch: already merged, contains the release (clean, keeps its resolutions), or diverged with the expected conflicts (content, added on both sides, removed on one side and changed on the other), via the classic `git merge-tree` |

**Known limit:** `squash_sources.py` needs at least one file of the squash to be identical in a
branch commit. A squash whose files were all changed again on the chain comes out as `none`, like a
direct commit, and the reviewer has to find its source by hand.

## Verification

Before writing, the orchestrator re-checks every `blocker` and `review` finding, and every squash
mapping a reviewer corrected, with a direct `git` command or by reading the code at `target`. What
does not hold up is downgraded or dropped. Duplicates are merged under their owner.

## Outputs

| File | Holds |
|---|---|
| `README.md` | front-matter (`target`, `base`, `release_ref`, `lang`, `depth`), resolved scope, gate decisions, next step, log |
| `summary.md` | verdict, points to resolve, pending-merge guidance, smoke tests, static checks, assumptions |
| `findings.md` | findings by severity, "Verified OK" per lens, out of scope |
| `changelog.md` | by area, one line per change with ticket and platforms or components, ⚠️ on contract and behavior changes, pending merges as a footnote |
| `work/` | raw script output |

**Folder name:** `zz-merge-<YYYY-MM-DD>-release-<version>`, where the date is the end of the
window. With no version, the target branch slug replaces it.

**Re-running the same delivery:** a `rN-<sha7>/` subfolder with the same four files.

## Language

The skill files and the reviewer prompts are in English. The documents use a single language, the
changelog included. It is resolved as: explicit, then the user's language, then asked once.
Reviewers write directly in that language. Evidence, file names and the severity keys (`blocker`,
`review`, `info`) are never translated; the documents show the translated labels.

## Files

```
release-review/
├── SKILL.md                 inputs · prepare · gate · review · verify · close
├── references/
│   ├── lenses.md            reviewer prompt template, task lists, finding format
│   └── outputs.md           file templates, changelog rules, severity labels
└── scripts/
    ├── _gitutil.py          read-only git wrapper (allowlist)
    ├── remerge_table.py
    ├── squash_sources.py
    ├── lost_lines.py
    └── pending_preview.py
```

## Why it is shaped this way

It was distilled from a manual review of a release assembled from squashes, merges and release
syncs. Each rule answers something that happened in that review.

- **Squashes are paired by content.** Pairing by title got 3 of 11 wrong: a commit message did not
  match its content, and a branch tip had gone stale.
- **An exact match is not the end of the check.** A squash taken from a stale branch matches an old
  commit exactly while the newer ones stay out. So the map also counts what follows each source on
  its branch, and `exact` is only OK when nothing does.
- **The semantic lens is the core.** The findings that conditioned the delivery all came from
  semantics and hygiene: a removed message type, a default changed inside an unrelated commit, and
  a submodule pointer to an unmerged commit. The mechanical checks mostly confirmed that nothing
  was wrong.
- **Each topic has one owner.** In the manual run, the same submodule pointer was reported three
  times.
- **Hotspots are counted by source branch,** not by commit, because a long branch history inflates
  commit counts.
- **The scripts are bundled.** Every reviewer had been writing its own throwaway scripts, which
  were then lost.
- **Outputs are four files.** The manual run produced eleven files that repeated each other.
- **Findings are verified before persisting.** Reviewers are good at spotting suspicious patterns
  and less good at confirming them. One false `blocker` discredits the whole summary.
- **Git is read-only.** The review usually runs in the middle of a delivery. That rules out fetch,
  checkout, worktrees and `merge-tree --write-tree`; their read-only alternatives are a fetch-age
  check, `git archive` and classic `merge-tree`.

## What it does not do

- It does not review feature design or code quality. For a risky hotspot it suggests a code-review
  skill, if one is available.
- It does not merge, fetch, check out, build or deploy.
- It does not fix what it finds.
- It does not draft commit messages or PR descriptions.
- It does not sync documentation.
