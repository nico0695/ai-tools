# Installer

> How `install.sh` / `install.cmd` is built and what happens when it runs.

## Table of Contents

- [Overview](#overview)
- [How It Works](#how-it-works)
- [Main Flow](#main-flow)
- [Unit States](#unit-states)
- [Data](#data)
- [Interfaces](#interfaces)
- [Configuration](#configuration)
- [Errors and Edge Cases](#errors-and-edge-cases)
- [Limitations](#limitations)
- [Summary](#summary)

## Overview

The installer copies content from this repo into a project or into the user's home folder, for one
or more agents (`claude`, `agents`, `cursor`, `continue`, `opencode`). It installs skills from
`skills/stable/` and `skills/experimental/`, and the harnesses in `harness/stable/` (`sdd-lite`,
`task-ledger`, `dossier`) into a consumer project, not into this catalog. Of the harnesses, only
`dossier` can also be installed user-wide.

It is plain JavaScript (ESM) for Node >= 20, with no dependencies and no build step, so the same code
runs on macOS, Linux and Windows. `install.sh` and `install.cmd` are one-line launchers for
`scripts/installer/cli.js`.

It is built to host more installers (agents are still planned): an installer only declares
**what** to install and **where**; the core handles everything else.

## How It Works

| Piece | Responsibility |
|---|---|
| `cli.js` | Checks Node >= 20, then runs `main.js` |
| `main.js` | Parses flags, prints `--help`, picks the installer and the action |
| `core/flow.js` | Runs install, `--uninstall`, `--list` and `--status` |
| `core/plan.js` | Decides the state of each unit |
| `core/fsops.js` | Filtered copy, content comparison, move with backup and restore |
| `core/manifest.js` | Reads and writes the per-destination `manifest.json` |
| `core/context.js` | Scope, project root, canonical paths, destination id, data folder |
| `core/providers.js` | Agent folders per scope and their detection |
| `ui/prompt.js` | Arrow-key `select` / `multiselect` / `confirm` |
| `ui/output.js` | Colors and messages |
| `installers/*.js` | One module per installer, listed in `installers/index.js` |

The core never imports an installer, and `ui/` knows nothing about skills. Only `ui/prompt.js` reads
the keyboard; its API has the shape of `@clack/prompts`, so it can be swapped for that library.

```mermaid
flowchart LR
  cli[cli.js] --> main[main.js]
  main --> installers
  main --> flow[core/flow.js]
  installers --> core[core/*]
  flow --> core
  flow --> prompt[ui/prompt.js]
  core --> output[ui/output.js]
```

## Main Flow

An install run first picks Skills or Harness (interactive, unless a flag already implies one),
then answers the remaining questions: the scope (project or user), the items and the agents. For
harnesses the items come first: the scope is the project, and it is asked only when `dossier` is the
only one chosen.
A flag answers a question in advance; whatever is missing is asked in a menu. Then it builds a plan
with the state of every unit (one item for one agent) and prints it before touching anything.

```mermaid
flowchart TD
  A[Scope, items, agents] --> B[Plan: state per unit]
  B --> C{All up to date?}
  C -->|yes| D[Register copies, exit 0]
  C -->|no| E{Approved?}
  E -->|no| F[Cancelled, exit 0]
  E -->|yes| G[Install units, save manifest]
  G --> H{Anything installed?}
  H -->|no, and some skipped or failed| I[Summary, exit 1]
  H -->|otherwise| J[Summary, exit 0]
```

Each `kind: 'dir'` unit (skills, and the `sddl-init` copy) is installed the same way. The new
copy is built next to the destination first, so the destination is only replaced by a rename, and
it is verified against the catalog afterwards. A `sync-dir` unit (the sdd-lite package) updates
catalog children in place, leaves `preserve` names (`openspec/`, bootstrap files), and deletes
orphans.

```mermaid
flowchart TD
  A[Copy catalog to .name.ai-tools-tmp] --> B{Destination exists?}
  B -->|yes| C[Move it to backup/]
  B -->|no| D[Rename tmp to destination]
  C --> D
  D --> E{Equal to catalog?}
  E -->|yes| F[Record in manifest]
  E -->|no| G[Remove it, restore backup, report error]
```

A failed unit is restored and the run continues with the next one; there is no rollback of the whole
run.

## Unit States

The state comes from comparing the destination with the catalog (file names, sizes and bytes) and
from the manifest. Excluded files are ignored on both sides.

| State | Mark | When | What the run does |
|---|---|---|---|
| `new` | | nothing at the destination | installs |
| `up to date` | `=` | identical to the catalog | nothing; registers it if it wasn't |
| `update` | `*` | registered and different | replaces it, with backup |
| `unmanaged` | `~` | exists, not registered, different (also any symlink) | skips it, unless you choose Overwrite or pass `--force` |
| `missing` | `!` | registered but gone from disk | installs it again |

`sdd-lite` and `task-ledger` are the exception (`existing: 'update'`): a different copy that is not registered shows as
`update` and is replaced, with backup.

`dossier` follows the table, and its two skills go together: if one of them is `unmanaged` for an agent, neither is
installed for that agent, and the run says which folder it is. To go from a copy made by hand to an installed one, delete the
copy or use `--force`. An identical copy is registered without copying anything.

## Data

Everything the installer remembers lives in one folder per destination:

```
~/.config/ai-tools/                 # or $AI_TOOLS_HOME
  targets/
    user/                           # user scope
      manifest.json
      backup/
    app-3f9a1c2b/                   # project scope: <folder name>-<first 8 hex of sha1(path)>
      manifest.json
      backup/.claude/skills/...     # same relative path as in the project
```

- `manifest.json` stores the destination (`scope`, `base`) and one entry per installed unit:
  `installer`, `item`, `provider`, `kind` and `path` relative to `base`. No dates or hashes.
- `backup/` holds only what the last run that replaced something moved away. Uninstall makes no
  backup.
- Folders are created only when something is written; `--list` and `--status` write nothing.

## Interfaces

An installer is an object that follows the contract in `types.d.ts`:

```js
/** @type {import('../types.js').Installer} */
export default {
  id: 'skills',
  label: 'Skills',
  scopes: ['project', 'user'],
  providers: ['claude', 'agents', 'cursor', 'continue', 'opencode'],
  groups: [{ id: 'stable', default: true }, { id: 'experimental', note: '...' }],
  items: () => [/* { id, description, group } */],
  units: (item, ctx) => [/* { item, provider, kind: 'dir', src, dest, exclude } */],
};
```

- `items()` feeds the menu and `--list`; `groups` adds dividers and marks the default selection.
  An item with `default: true` is what a non-interactive run installs when nothing was selected
  (used by the harness installer for `sdd-lite`).
- `scopes` in an item narrows those of its installer. Items that do not admit the scope of the run are
  not offered, and naming one is an error. An item that declares more than one is warned about when it
  already exists in the other scope.
- `existing` is what happens with a different copy that is not registered: `'unmanaged'` (default) skips it, `'update'`
  replaces it. An item can override the one of its installer. The folders of an item for one agent are skipped together.
- `defaultScope` is assumed when no flag gives a scope. A menu asks for it only if every selected item
  admits another. Without it, the scope is asked before the items, and `-y` needs a flag.
- `nextSteps(ctx, items)` gets the items installed or updated in this run. It is called again with `{ upToDate: true }` and
  the ones that did not change: only `dossier` says something there.
- `units()` says which folder each item writes for each selected agent; the core derives states,
  plan, `--status` and `--uninstall` from it.
- `kind: 'dir'` replaces a folder. `kind: 'sync-dir'` updates a folder in place and keeps
  `preserve` names (used by sdd-lite for `openspec/` and bootstrap files). A new installer is
  added to `installers/index.js`.

The skills installer lists folders with a `SKILL.md` (stable first; an experimental skill with the
same name as a stable one is not offered) and installs each one to `<agent folder>/skills/<name>`,
without `evals/`, `*-workspace`, `README.md`, `USAGE.md` and `.DS_Store`.

The harness installer has three items:

- `sdd-lite` (default): copies `harness/stable/sdd-lite` to `./sdd-lite/` (`sync-dir`) and
  `sddl-init` to `<agent>/skills/sddl-init`. After install, run `sddl-init` in the agent.
- `task-ledger`: copies only `tl-task` and `tl-impact` to `<agent>/skills/`; the package itself
  is not copied, and the registry the skills create (`.local/task-ledger/`) is never touched.
  After install, ask the agent to run `tl-task init`.
- `dossier`: copies only `dossier` and `dossier-search` to `<agent>/skills/`, in the project or in the
  user folder. It does not ask about the data and does not create or change any. After install, ask the
  agent to run `dossier init` in each clone.

Select them with `--items a,b` or `--all`; the menu preselects the three. A run with `-y` (or without a
terminal) and no selection installs only `sdd-lite`, so `./install.sh harness --project PATH -y`
keeps its meaning. Harnesses cannot be uninstalled by this tool, and are not offered when the
destination is this catalog repo.

### Harness scope

`sdd-lite` and `task-ledger` are project-only. `dossier` goes to the project by default, and to the user
folder in any of these ways:

- `./install.sh harness --user`
- `./install.sh --items dossier --user`
- in the harness menu, choosing only `dossier` and then the user scope.

| Command | Result |
|---|---|
| `harness --user`, also with `-y` or `--all` | Only `dossier` |
| `--items sdd-lite --user`, alone or with others | Error, nothing is installed |
| `harness` with no `--user` or `--project` | The current project. The scope is asked only if `dossier` is the only one chosen, and never with `-y` |
| `--user` without an installer name | Goes straight to the skills menu |
| `--list --user` | Skills and `dossier` |
| From this catalog repo | `harness` alone is an error, also in a menu. `harness --user` and `--items dossier --user` work |

If `dossier` is already in the other scope, the run shows where that copy is and goes on: with both, the
agent may see two versions. A user install looks in the current project and in the ones where this tool
installed something. It does not look in other folders, a folder that cannot be read counts as not found, and the other copy is
not removed: the warning says where it is, and does not say which one to delete. The warning does not compare agents: `claude` in one scope and `agents` in the other is also two scopes.

## Configuration

| Variable | Effect |
|---|---|
| `AI_TOOLS_HOME` | Data folder instead of `~/.config/ai-tools` |
| `NO_COLOR` | Disables colors (also off when the output is not a terminal) |

## Errors and Edge Cases

| Condition | Result |
|---|---|
| No terminal, or `-y`, and a question has no flag | Error naming the flag to use (agents, harness items and harness scope fall back to the default instead) |
| No terminal and no `-y` at the confirmation | Error: `add -y to confirm` |
| `unmanaged` units with `-y` | Skipped; with `--force` they are overwritten. In `dossier`, with the other skill of that agent |
| `manifest.json` unreadable | Renamed to `manifest.json.broken`, the run continues with an empty one (`--status` only warns) |
| Move blocked (`EPERM` / `EBUSY`, common on Windows) | Retried up to 5 times, 200 ms apart |
| Destination on another disk (`EXDEV`) | Copy, then delete, instead of rename |
| Nothing selected in a menu | Message, exit 0 |
| `sdd-lite` or `task-ledger` with `--user` | Error: `sdd-lite cannot be installed with --user (use --project PATH)` |
| `dossier` already in the other scope | Warning with the folders of that copy; the run goes on |
| Run interrupted | A leftover `.name.ai-tools-tmp` is removed the next time that unit is installed; a registered destination left only in `backup/` shows as `missing` |

Exit codes: `0` success, cancelled or nothing to do; `1` error, nothing installed because units
were skipped or failed, or `dossier` incomplete; `130` Ctrl-C in a menu.

## Limitations

- A `dir` update replaces the whole folder. Files added by hand inside an installed skill go to
  `backup/` and are lost on the next run that replaces something in that destination. A `sync-dir`
  update does not replace `preserve` paths.
- If one of the folders of an item cannot be written, the others stay installed and the exit code is still `0`. In `dossier`,
  whose two skills only work together, the run says it is incomplete and ends with `1`: fix the problem and run it again. Before that,
  save what you need from `backup/`: the next run that replaces something deletes it.
- Only the last run's backup is kept, and nothing cleans up destinations whose folder no longer
  exists (`--status` lists them).
- Windows support (`install.cmd`, retries, case-insensitive paths) is designed but not yet tested on
  Windows. The `EXDEV` fallback has not been tested either.
- `--skills` and `--experimental` are skill-only and `--items` is harness-only; using them with
  the other installer is an error. `--items` without an installer name implies `harness`.
- Harnesses cannot be uninstalled by this tool or installed into this catalog repo, and only `dossier`
  can be installed user-wide.

## Summary

The installer is a small Node core plus one module per installer. A run asks what flags did not
answer, shows a plan with one state per unit, and writes destinations (`dir` by verified rename,
`sync-dir` in place), keeping the last run's backup. Its only memory is
`targets/<id>/manifest.json`, so a destination that was not recorded is never removed and is only
overwritten when you say so, except by `sdd-lite` and `task-ledger`.
