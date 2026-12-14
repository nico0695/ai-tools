# task-ledger

0.2 in development, based on the 0.1 MVP ([CHANGELOG.md](./CHANGELOG.md)).

Start here: [USER-GUIDE.md](./USER-GUIDE.md) (Spanish quick guide: [USER_GUIDE_ES.md](./USER_GUIDE_ES.md)).

`task-ledger` turns a bug, feature, task or research request into a clear task file that can be completed and resumed
without the original conversation. The local registry is the source of truth for formalization; it is not an
execution board.

## What It Is

Two skills:

- **`tl-task`** (main): initializes the registry, captures, searches context, formalizes, updates, closes,
  reopens, lists and exports tasks. It also handles tags, checklists, hierarchies, dependencies,
  registry checks and optional Markdown backlog intake and promotion.
- **`tl-impact`** (optional): read-only analysis of one task: flows, shared contracts, side effects, and
  technical risks. Separates evidence, hypotheses, and unverified points. Analysis leaves files intact. In the same conversation,
  `tl-task` handles explicit saves and confirmed ledger edits. Project code stays read-only.

No orchestrator, stage engine, wrapper, or tracker integration.

## Core Rules

- One canonical registry per project, shared by all its worktrees. No pointer file, no second registry.
- `tasks/<id>-<slug>/task.md` is the only required file per task. ID and path never change.
- The contract lives only in `skills/tl-task/references/task-contract.md`.
- States: `draft`, `ready`, `closed`. `ready` follows per-type rules and is never set while a decision that
  changes behavior, scope, or acceptance is pending.
- Never invent data and never write empty sections. `type`, `severity`, and `complexity` have no default.
- Lists and inverse links are derived from task files; there is no index.
- Close only on explicit request. No tests, reviews, PRs, or tracker changes are executed.
- Git is local, read-only, and used only when it helps; no `fetch`. Trackers are read only on request.
- Package files, keys, headings, and templates are in English; free text stays in the user's language.

## Organizing work

Capture still needs only `id`, `status`, `updated_at`, a title and a description. New types are
`task`, `feature`, `bug` and `research`. Ideas can be captured untyped. Existing `idea` files remain
readable without migration and require confirmed reclassification for renewed formalization.

Use Scope for boundaries, Checklist for internal steps and `parent` on a child for a separate
deliverable. Tags group tasks across branches. Ask “Show the tree under TL-001” or “Check the
task-ledger registry” for read-only views. A closed task can carry an optional `closure_reason`.
Each task retains its own state and acceptance criteria.

## Package Layout

```text
harness/stable/task-ledger/
  README.md
  USER-GUIDE.md
  USER_GUIDE_ES.md
  CHANGELOG.md
  skills/
    tl-task/
      SKILL.md
      references/
        task-contract.md   # task.md keys, body, states, ready rules, refs, validation, closure, history
        registry.md        # location, resolution, init, config.yaml, invalid files, check
        search.md          # search, duplicates, filters, views, Git use
        relations.md       # hierarchy, links, traversal, cycles
        breakdown.md       # decomposition, reuse, checklist promotion
        backlog.md         # optional intake and promotion
        export.md          # Markdown export formats and guidance
      assets/
        task.md            # minimal capture template
    tl-impact/
      SKILL.md
```

## Registry Layout

In the consuming project, `tl-task init` creates `config.yaml` and `tasks/`. Backlog files are added
on request.

```text
<project_root>/.local/task-ledger/   # or <repo_root>/.local/task-ledger/ for a standalone clone
  config.yaml
  backlog/         # optional, created when saving a backlog list here
    backlog.md     # general list, with named lists alongside it
  tasks/
    TL-001-login-fails-on-safari/
      task.md      # required
      history.md   # only when a material change would lose information
      impact.md    # only when the user asked to keep a tl-impact analysis
      drafts/      # only when the user asked to keep a draft
```

The location can be chosen at `init`; the internal layout is fixed. `.local/` is not ignored by Git
automatically and `init` never edits `.gitignore`.

## File Ownership

| File | Written by | Purpose |
|---|---|---|
| `config.yaml` | `tl-task` (`init`, export preference updated on request) | repo reference and optional project settings |
| `backlog/*.md` or an explicit Markdown path | `tl-task`, on request | reviewed requests and links to registered tasks |
| `task.md` | `tl-task` | current task text and metadata |
| `history.md` | `tl-task` | material changes that would otherwise be lost |
| `impact.md` | `tl-task`, on request | saved `tl-impact` analysis |
| `drafts/` | `tl-task`, on request | saved drafts, such as an export text |

`tl-impact` owns no file.

## What It Does Not Do

- sync with or write to external trackers; export is manual text
- generate seeds, handoffs, or formats for other harnesses (point them at a `task.md` instead)
- run tests or reviews, or open or merge PRs
- semantic search or automatic consolidation of duplicates
- track `priority` or map fields to trackers
