# Setup

How a clone is connected to its data, and how that connection is checked, repaired and changed.

- [Rules](#rules)
- [Files](#files)
- [init](#init)
- [Optional steps](#optional-steps)
- [doctor](#doctor)
- [configure](#configure)
- [From local to shared](#from-local-to-shared)

## Rules

- Start with `status.mjs --known`. End with `status.mjs` after any change, and report what it says.
- **Show, then wait.** Before changing anything, show every file, folder and link that will change, with its
  full path, and end your turn. Apply exactly what was accepted. If the request already said everything the
  proposal needs, do not ask again.
- Create a folder or a link only where nothing exists. An empty folder may be removed with `rmdir`. Content in
  the way is kept: stop and ask.
- **The data link** leads to the data folder of `checkout.yaml`: `ln -s <data folder> <main checkout>/.local/workspace/data`.
  If a link is already there, remove it first: check that it is one (`test -L`) and use `rm`, without `-r` or a
  final slash. Never run `ln -s` over it: that would create the new link inside the previous data.
- Edit configuration files in place, changing only the fields involved. One that `status` reports as
  `config-invalid` is not edited as part of another operation: see [doctor](#doctor).
- If a step fails, stop the ones that depend on it and say what was applied and what was not. A failed
  optional step does not stop the others.
- Never send the data somewhere else because the destination failed.

## Files

Simple YAML: text, numbers, dates, `true` or `false`, lists and one level of nesting. Any other field or
syntax makes `status` report the file as invalid. Paths are absolute or start with `~`. Put a path between
double quotes if it contains `#` or `: `.

**`checkout.yaml`**, in `<main checkout>/.local/workspace/`. Private to the clone.

```yaml
version: 1
project: shop                # same id as workspace.yaml
mode: shared                 # shared | local
data: ~/Workspaces/shop/workspace    # omitted in local mode
integrations:                # optional: paths of this computer, when not the usual ones
  task-ledger: ~/other/path
```

Next to it, `data` is a link to the data folder in shared mode, and the data folder itself in local mode.
The link is a convenience: Dossier works without it.

**`workspace.yaml`**, at the root of the data. The identity of the project, common to every clone.

```yaml
version: 1
project:
  id: shop                   # kebab-case
  name: Shop Web
  repository: github.com/company/shop-web    # omitted without a remote
preferences:                 # optional
  analysis_date_prefix: false
integrations:                # optional: reference | shared | by-clone | disabled
  task-ledger: shared
```

**`config.yaml`**, in `~/.config/dossier/` or in `$DOSSIER_HOME` if it is set. Preferences of the computer.
It exists only if the user chose another base folder or declared a workspace outside it.

```yaml
version: 1
base: ~/Documents/workspaces
workspaces:                  # optional: data folders outside the base
  - ~/repos/tools/.local/workspace/data
```

**Base folder.** If `status` gives `config: null`, it is `~/Workspaces`. Otherwise read `base` in that file.
If the file has no `base`, it is also `~/Workspaces`. Changing it never changes a clone already configured.

## init

Once per clone. A worktree uses the configuration of its main checkout, so write in `checkout.main` even when
the request comes from a worktree. Write in the worktree only if the user wants a separate destination for it.

**1. Read the state.**

| `state` | What to do |
|---|---|
| `ready` | Answer `ready` and stop. Change nothing and offer nothing |
| `partial` | List the pending items and propose completing them, as in [doctor](#doctor) |
| `blocked` | Go to [doctor](#doctor). Without Git, explain that Dossier needs a Git repository and create nothing |
| `not-initialized` | Go on. If `.local/workspace/` already has content, show it and ask before using that place |

**2. Identify the repository.** `project.repository` is the normalized remote: server and full path, in
lowercase, without protocol, user, credentials or `.git`. Look at `git remote -v` too, and ask which identity
to use when the value is `null` with remotes present, the server is an SSH alias instead of a real name, or
the repository is a fork. Without remotes, go on without a repository.

**3. Look for its workspace.** The destination is, in this order: the path given by the user, the
configuration of the clone, the base folder.

- **The base folder is reported as `not-readable`:** do not propose a new workspace, because one may already be
  there. Ask for access or offer another location.
- **An entry of `known` without `id`:** a folder that could not be identified, because its `workspace.yaml` is
  missing, invalid or out of reach. It may be the one of this project. Show it and clear it up before proposing
  a new workspace.
- **Same `repository` in `known`:** propose linking it, and mention that this clone can have an independent
  workspace instead, with another id. Compare the remote, never the folder name. If several match, show them all
  and ask which one.
- **The user gave a path:** it can be a data folder or a clone. For a clone, run `status.mjs` from it and use
  its `data.path`. Check that `workspace.yaml` is of this repository. If that clone is in local mode, propose
  [moving it to shared](#from-local-to-shared), and linking its data where it is as the alternative.
- **No match:** propose a new one in `<base>/<id>/workspace/`. The id is the repository name in kebab-case. If
  another workspace or a folder of the base already uses it, ask for a different one.
- **No remote to compare:** never assume a match. Show a workspace with the same id as a possibility and ask.

**4. Propose, in one message.** Say what was found, the effective path, and what will be created. When nothing
was found, say where you looked and give the two other ways out:

> I found no workspace for `shop-web` in `~/Workspaces`.
> **I propose creating it in** `~/Workspaces/shop-web/workspace/`.
> If you already have data in another clone, give me its path. If you prefer to keep it only in this project,
> say "local".
> Do you confirm?

Use local mode only if the user asks for it. Then warn that other clones will not find the data by themselves,
and that a search in all projects will not include it unless it is added to `workspaces` in `config.yaml`.

**5. Apply.** In this order, so an interruption never leaves a clone pointing to nothing:

1. New workspace: the data folder and `workspace.yaml`. Do not create category folders. If you link
   an existing workspace, do not change its files.
2. `checkout.yaml`.
3. In shared mode, the [data link](#rules).
4. `config.yaml`, only if the user chose another base folder. If the data went to a path outside the base,
   offer to add it to `workspaces`, so that other clones can find it.

**6. Offer the [optional steps](#optional-steps)** that apply, in one message, numbered so each can be
accepted or skipped.

**7. Verify** with `status.mjs` and answer with the result, the data path and what is pending.

| Result | Meaning |
|---|---|
| `created` | The workspace or the link to it was created |
| `updated` | Something was completed or adjusted |
| `ready` | It was already done. No changes |
| `partial` | It can be used, with optional items pending |
| `blocked` | It could not be completed |

## Optional steps

Each one needs its own yes. Skipping one does not prevent using Dossier.

### Project file

Only for a new workspace. Skim the repository documentation and propose the content of `PROJECT.md`, at the
root of the data: what the project is, the decisions in force that change how to work, and links to the
existing documentation. Keep it brief, without history, states or paths of this computer. Write it once the
user validates it. Afterwards it changes only on request.

### Git exclusions

Private files that must not appear in Git. Propose only the lines that are needed: the first one, the skills
that are copied in the project, and the local instruction files that exist, whoever created them, or that
Dossier is about to create.

```text
/.local/workspace
/AGENTS.override.md
/CLAUDE.local.md
/.claude/skills/dossier
/.claude/skills/dossier-search
/.agents/skills/dossier
/.agents/skills/dossier-search
```

Without a final slash: with it, Git does not ignore links. Add `/.local/task-ledger` if that link is created
inside the clone. Skip what Git already ignores. Offer:

1. `info/exclude`, recommended because it stays in the clone. Get its path with
   `git rev-parse --git-path info/exclude`.
2. `.gitignore`, if the user prefers to version the rule.
3. No change.

Verify that `status` no longer reports `visible-in-git`. If a file is already tracked, warn that the rule does
not hide it. Never remove it from the index.

### Instruction block

Tells the agent to read the project context at the start and to offer saving at the end. Without it the skills
work the same, but nobody offers to save unless Dossier was already used in the conversation.

```markdown
<!-- dossier:start -->
## Dossier

- When a session starts, run `node <skill>/scripts/status.mjs`. If `state` is `ready` or `partial`, read
  `PROJECT.md` in `data.path` if it exists. Otherwise go on without it.
- When you finish a code review, a formal analysis or the changelog of a version, offer once to save it with the
  `dossier` skill, after the text, and say in which path. Without an answer, write nothing.
- Do the same with the text of a PR, a ticket or a message, only if a saved unit is about that work. Never offer a
  commit message or the text of an sdd-lite change.
- **Do not offer a changelog or one of those texts, not even as a second copy, if it was already saved in any file,
  other than a temporary one, or its place was already discussed:** the tool that wrote it asked about saving it,
  whatever the answer, or the user said where.
<!-- dossier:end -->
```

Replace `<skill>` with the installed folder: relative to the repository if the skill is in the project, or
starting with `~` if it is installed for the user. Do not add decisions or content.

| Agent | Situation | Where |
|---|---|---|
| Claude Code | Any | `CLAUDE.local.md` |
| Codex | Already uses `AGENTS.override.md` | That file |
| Codex | No `AGENTS.md` and no override | A new `AGENTS.override.md` |
| Codex | Only `AGENTS.md` | `AGENTS.md`, warning that it is versioned, or skip it. Do not create an override: Codex reads one file per folder and it would hide `AGENTS.md` |

Offer it for the agent in use, and for the other one if the project uses it. Show it first. Add it at the end,
keeping everything else. If the block exists, replace only what is between its marks.

### Other tools

Offer each detected tool separately. Skipping it writes nothing, and the tool is still consulted in place. If the
user does not want it used, write `disabled`. When `integrations` already has a value, the project has decided:
with `shared` or `by-clone`, offer only the link of this clone if it is missing. With `reference` or `disabled`,
offer nothing.

| Tool | Detected by | Where its data is |
|---|---|---|
| task-ledger | Its data, or its `tl-task` skill | `<main checkout>/.local/task-ledger/`. If the main checkout folder is called `repo`, look in two places: `.local/task-ledger/` next to it, where that tool creates it, and the one inside it |
| sdd-lite | Its data | `sdd-lite/openspec/` in each clone |

The connections below live beside the data, in the folder that contains `workspace/`. In local mode, or if the
data folder is inside a clone, that place does not exist: explain that the tool is consulted where it is, which
needs no link and no value in `integrations`.

- **Share task-ledger between clones (`shared`).** Create `task-ledger/` beside `workspace/` if it is missing,
  and a link to it where that tool expects its registry, only if nothing is there or the folder is empty. If
  there is a registry with content in any of its places in the table, do not move, merge or replace it, and do not
  offer to: say so and leave `integrations` as it is. That registry is still consulted where it is. The files of the registry are
  created by task-ledger, not by you.
- **Consult sdd-lite of each clone (`by-clone`).** Create the link `sdd-lite/by-clone/<clone folder name>`
  beside `workspace/`, leading to `<clone>/sdd-lite/openspec`. If the name is taken by another clone, propose a
  different one. The data stays in each clone and Dossier only reads it.

Record the value in `integrations` of `workspace.yaml` only when a connection is created, or when the user chooses
`reference` or `disabled`. It is the preference of the project: say in the proposal that it applies to every clone.

## doctor

Run `status.mjs --known`, explain each problem in plain words and propose a repair. Blocking ones go first.
Nothing is repaired without confirmation, not even a link.

| `code` | Repair |
|---|---|
| `no-git` | None. Dossier needs a Git repository |
| `config-invalid` | Show the file, what was not recognized and the exact correction. The user can apply it, or accept that you apply that correction and nothing else. Without that answer the file stays as it is |
| `identity-mismatch` | Do not assume the data is of this project. Show both identities and ask which is right. Until then, write nothing in either |
| `data-missing` | Look only in `known` and where the `data` link leads: when `data.link` is `wrong`, or in local mode when there is a link instead of the folder. If a workspace there has the same id and repository, propose pointing the clone to it. Otherwise ask for the path. Never create an empty workspace in its place |
| `not-readable` | Ask for access or offer another location. If it is the base folder, its workspaces are missing from `known`: a new one cannot be proposed there, and a clone already connected can go on |
| `not-writable` | The same, or go on in read-only mode |
| `link-missing` | Create the [data link](#rules). If an empty folder is in the way, remove it with `rmdir` first |
| `link-broken` | Replace the link |
| `link-wrong` | If it is a link, replace it, after showing where it leads. If it is a folder with content, keep it, show what it has and ask. Never write in it |
| `visible-in-git` | [Git exclusions](#git-exclusions) |

## configure

Show the current value, the new one and every file that changes. Then wait.

| Change | What it touches |
|---|---|
| Base folder | `base` in `config.yaml`. Clones already configured keep their data where it is |
| Declared workspaces | `workspaces` in `config.yaml` |
| Preferences or name | `workspace.yaml`. Say that it applies to every clone |
| Tools | `workspace.yaml`, for every clone, and the links in [Other tools](#other-tools) |
| Destination of this clone, with data that already exists there | `checkout.yaml` and the [data link](#rules). Check the identity first. The previous data stays where it is |
| Destination of this clone, without data there | The same, plus a new independent workspace with another id, created as in step 5 of [init](#init). Say that it starts empty and that the previous data stays where it is, without being moved or copied |
| From local to shared | The next section |
| From shared to local | Not provided. Say so, and move or copy nothing: other clones may use that data |

## From local to shared

From the clone that has the data, or from another one that was given its path. **Always ask before moving.**

**1. Look at the two sides.** The destination is `<base>/<id>/workspace/`, unless the user gives another path.

- **It does not exist or it is empty:** go on.
- **It has any content:** do not move or merge anything. Show what each side has, with its path, identity and
  number of units per category, and ask which one to use. Then change only the configuration and the links of
  the clones. The other side stays intact where it is, without use. If the clone keeps its own `data/` folder,
  there is no room for the link: `status` reports `link-wrong` and Dossier works with the chosen data.

**2. Find the affected clones.** There is no list of clones, and the disk must not be searched. Take:

- the current clone and the one whose path the user gave
- the worktrees of both that have their own `checkout.yaml` with that data (`git worktree list`)
- the clones that `sdd-lite/by-clone/` leads to, if that folder exists

In the proposal, name them and ask whether any other clone uses that data. One that is left out keeps working,
but through the link that replaces `data/` in the clone of origin, and `status` does not report that dependency:
it gives `data-missing` only when that clone or its link is gone. If one appears later, offer to change its
destination with [configure](#configure).

**3. Propose** the full list: the move with origin and destination, the `checkout.yaml` and the link of each
clone, and the `config.yaml` entry if the old path is declared in `workspaces`. Accepting it authorizes the
changes in those clones, and only those.

**4. Apply**, in this order:

1. Create the parent of the destination. If the destination is an empty folder, remove it with `rmdir`: moving
   onto it would leave the data one level too deep.
2. Move the data folder with `mv`. If it fails, stop, change no configuration and say what is on each side.
3. In each clone, write `mode: shared` and `data`, and create the [data link](#rules).
4. Update `config.yaml` if it was in the proposal.

**5. Verify** by running `status.mjs` from every affected clone: the same `data.path` in all of them. Report
the result of each one.
