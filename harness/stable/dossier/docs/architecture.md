# Dossier architecture

[Overview](../README.md) · [Flow](./flow.md) · [User guide](../USER-GUIDE.md)

## Two skills

[dossier](../skills/dossier/SKILL.md) sets up the workspace, opens, saves, resumes and closes units, and loads
the reference it needs for each job. It owns all writes. [dossier-search](../skills/dossier-search/SKILL.md)
answers questions about what was saved. It is read-only by a rule of the skill, not by a technical barrier.

Both run `status.mjs` and share the data. `dossier-search` also reads files of `dossier`, so the two are
installed side by side. The installer copies only the two skill folders.

## Data and configuration

The data is outside the repository, so every clone and worktree reaches the same files.

| Location | What it holds |
|---|---|
| `<base>/<id>/workspace/` | The data of one project. `<base>` is `~/Workspaces` unless you chose another folder |
| `workspace.yaml`, in the data folder | The identity of the project, common to every clone, its preferences and its connections to other tools |
| `PROJECT.md`, in the data folder | Optional context of the project |
| `<main checkout>/.local/workspace/checkout.yaml` | Where the data of this clone is, and its mode. A worktree can have its own, for a separate destination |
| `<main checkout>/.local/workspace/data` | In shared mode, a convenience link to the data. In local mode, the data folder itself |
| `config.yaml`, in `~/.config/dossier/` or in `$DOSSIER_HOME` | Preferences of the computer: another base folder, workspaces outside it |

**Shared mode** is the default. **Local mode** keeps the data inside the clone, and it is used only if you ask.
The formats of these files are in [setup.md](../skills/dossier/references/setup.md#files).

## Categories and units

```text
<data>/
├── workspace.yaml
├── PROJECT.md
├── analyses/APP-120-slow-catalog-load/
├── reviews/APP-120/
├── releases/7.0/
└── backlog/image-loading.md
```

| Category | What goes there |
|---|---|
| `analyses/` | Understand or decide something |
| `reviews/` | Review code |
| `releases/` | Prepare a version |
| `backlog/` | Ideas that do not come out of a unit, one file per area. They are not units |

A unit is a folder with a `README.md`. Its frontmatter has the state and the dates, and it may have the ticket,
branch, current documents, related units and tags. Its body says what the state of the work is, what comes next,
which files matter and what happened. Some units have subunits, such as the stages of an analysis or the PRs of
a review. There is no index: the agent finds units by searching these files.

## What the scripts do

[status.mjs](../skills/dossier/scripts/status.mjs) needs Node.js 20 or later, has no dependencies and only reads. Dossier also needs Git: the project has to be a
Git repository.
It prints JSON with the `state` of the clone (`ready`, `partial`, `blocked` or `not-initialized`), the project,
the checkout, the data folder, the configuration and the problems found. With `--known` it also lists the
workspaces it can find in the base folder and in the configuration.

[new-file.mjs](../skills/dossier/scripts/new-file.mjs) is the only script that writes. It takes an absolute path, and
the content on standard input, and creates that file only if nothing is there. It prints JSON with `created`, `exists`
or `error`, and ends with 0, 2 or 1. It creates no folders, and it does not replace, delete or edit. Every new document
of a unit or of `backlog/` is created with it: see *New documents* in [structure.md](../skills/dossier/references/structure.md#new-documents).

Everything else is left to the agent, following the skills: finding units, choosing names, proposing changes,
asking, editing the files, and creating the folders and the files of the setup. There is no lock between sessions.

## Where the rules live

| Question | File |
|---|---|
| When does Dossier act, what may it write, and how is a unit opened, continued and closed? | [SKILL.md](../skills/dossier/SKILL.md) |
| How is a clone connected, checked and reconfigured? | [setup.md](../skills/dossier/references/setup.md) |
| How is a unit named, what do its states mean and how are units linked? | [structure.md](../skills/dossier/references/structure.md) |
| How does an analysis go, and how is a delivered document replaced? | [analysis.md](../skills/dossier/references/analysis.md) |
| How are review rounds, findings and the waiting list kept? | [reviews.md](../skills/dossier/references/reviews.md) |
| What goes into a handoff, a delivery, a release and its changelog? | [outputs.md](../skills/dossier/references/outputs.md) |
| How are saved files searched without missing any? | [search.md](../skills/dossier/references/search.md) |
| How does a question get answered? | [dossier-search](../skills/dossier-search/SKILL.md) |

## Other tools

None is required. Review skills review, writing skills write and implementation tools implement. Dossier keeps
their results. It can mention an sdd-lite change and consult task-ledger tasks, and never writes their files.
