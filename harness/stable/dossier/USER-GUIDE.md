# Dossier: User Guide

[Overview](./README.md) · [Guía en español](./USER_GUIDE_ES.md) · [Architecture](./docs/architecture.md) · [Flow](./docs/flow.md)

Dossier keeps analyses, code reviews, releases and pending ideas in Markdown files outside your repository.
It was tried only with Claude Code. Read [what was not tried](#tested-and-known-limits) before you rely on it.

## Skills

| Skill | Use it to |
|---|---|
| `dossier` | set up a project, save, resume and close work, keep reviews and releases, note ideas, list what is waiting |
| `dossier-search` | find saved work and answer questions about it. It is read-only by a rule of the skill: nothing technically stops the agent from writing |

## Install

You need Git and Node.js 20 or later, and the project has to be a Git repository. From the `ai-tools` folder, into one project and for both kinds of agent folder:

```bash
./install.sh harness --project ~/app --items dossier --providers claude,agents -y
```

The installer copies only the two skill folders, into `.claude/skills/` or `.agents/skills/`. It does not copy
this guide or `docs/`. You can also install for your user, but no agent session was run that way. Use one scope,
not both. User install, copy by hand, existing folders and uninstall are in the
[README](./README.md#install).

## First use

In each clone, ask:

> "dossier init" · "Configurá Dossier en este proyecto"

The agent says where the data will go and waits for your answer, unless your request already said everything
it needs. The default is `~/Workspaces/<project>/workspace/`.
If it finds a workspace for the same remote, it proposes to link this clone to it. Then it offers optional steps,
each with its own yes:

- Git exclusions for the private files.
- A project file, `PROJECT.md`, with the context of the project. Only for a new workspace.
- An instruction block, so the agent can offer to save at the right moments. Without it, nobody offers to save
  unless Dossier was already used in the conversation.
- Connections to `task-ledger` or `sdd-lite`, if they are detected.

The default folder is outside your project, so your agent has to be allowed to use it. Do that before you save:
see [Authorize the base folder](./README.md#authorize-the-base-folder). A session without an interface cannot
ask you for that permission.

If you ask for **local mode**, the data stays inside the clone. Other clones do not find it by themselves, and a
search in all projects does not include it unless you declare it.

## Asking

Ask in English or Spanish. Most tests ran in Spanish, and only some requests were tried in English. Of the
examples in this guide, these were tried in English, with this or a similar wording: continuing a unit, a first
review of a PR and saving it, `dossier init`, "what is waiting?", the pending reviews, what waits for your answer, and saving a changelog.
Take the other English examples as not tried.

Asking to save is enough: the agent does not ask you to confirm it. It asks when it cannot choose where the work
goes. If you did not ask and the work is worth resuming, it can propose saving it once. Without your answer it
writes nothing.

Documents are written in Spanish unless you ask for another language, also when you chat in English. A unit
keeps the language it already has.

## Typical flows

A **unit** is one folder with one piece of work: an analysis, a review or a release. Its `README.md` says its
state, what comes next and what to read.

### Save and resume an analysis

> "Find out why the catalog loads slowly, it is APP-120, and save it in the dossier" ·
> "Analizá por qué el catálogo tarda en cargar, es el APP-120, y guardalo en el dossier"

The agent opens `analyses/APP-120-slow-catalog-load/` before it reads the code. For a concrete question it says
what it will check and goes on. For a comparison or a decision it shows a short plan and waits. Before it writes
the final document of such an analysis, it shows the conclusion and waits again.

In another session:

> "Continue with APP-120" · "Continuemos con APP-120"

You get a summary with one to three options, and the agent waits for your choice. To stop for the day:

> "Leave it ready to resume" · "Dejalo listo para retomar"

Saying that the session ends is not a request to save. New evidence about a saved conclusion goes in a new
round, such as `r2-safari-tests/`, and the README says what is current.

### Hand off, or ask another project

> "Write the handoff for APP-120" · "Armá el traspaso de APP-120"

The agent writes `handoff.md` in the unit, made to be understood without your conversation or your workspace.
A change that you ask of another project goes in `REQ-<repo>-<slug>.md`, in your own unit.

### Review code, then review it again

> "Review PR 266 and save it in the dossier" · "Revisá el PR 266 y guardalo"

Your review skill reviews. Without one, the agent reviews. Dossier creates the folder of the round, keeps the original result and records the
verdict in the unit. The agent reviews the last commit that your clone has: it does not fetch. Update the clone
first if the PR changed.

> "Write the comment" · "Escribí el comentario"

It writes `pr-comments.md` and shows it. You publish it.

After the corrections:

> "The author pushed the corrections, review PR 266 again and save it" ·
> "El autor subió las correcciones, revisá de nuevo el PR 266 y guardalo"

This is a new round, `r2-<commit>/`. With new commits it follows up the earlier findings. On the same commit it
is blind: the reviewer does not get them. If you say there are corrections and the clone has no new commit, the
agent asks first. A finding stays open until a later result resolves it or you discard it.

An earlier round is not modified while the review goes through Dossier. A review skill that you run by yourself
on the ledger of a saved round can rewrite that file.

> "What is waiting?" · "¿Qué está en espera?"
>
> "Let's see the pending reviews" · "Veamos las reviews pendientes"

The first only informs. The second proposes what to close and waits. To check whether PRs are merged the agent
uses `gh`; this was tried only with a local stand-in.

### Deliveries, releases and changelog

Saving a text, sending it and recording that it was sent are three different things. Dossier saves and records.
Sending and publishing are yours.

> "Save that PR description in the dossier" · "Guardá esa descripción del PR en el dossier"

Another skill or the agent writes the text. It is kept in `delivery.md` as it was written.

> "Let's prepare 7.2 in the dossier" · "Preparemos la 7.2 en el dossier"
>
> "Write the changelog of 7.0 and save it" · "Escribí el changelog de la 7.0 y guardalo"
>
> "7.0 was published" · "La 7.0 ya se publicó"

A release is a unit in `releases/`, with one `changelog.md` written for the people who use the product. You can
also ask to review its integration. It is closed when you say that it was published, cancel it or close it.

### Note an idea

> "Note this idea: warn when disk space is low" · "Anotá esta idea: avisar cuando queda poco disco"

It goes in `backlog/<area>.md`. Something found while working on a unit, outside its scope, goes in the
`side-findings.md` of that unit. The agent mentions it and does not work on it.

### Search what was saved

> "What did we decide about the cache?" · "¿Qué decidimos sobre la caché?"
>
> "What is waiting for my answer in shop?" · "¿Qué espera mi respuesta en shop?"

`dossier-search` answers with the source of each result. It looks in the current project unless you name others
or ask for all of them. Raw, annexed and archived files are left out unless the answer is still missing or you ask
for every mention. Task-ledger tasks are searched only if you ask.

## Unit states

The state says who has to take the next step.

| State | Meaning |
|---|---|
| `active` | There is work the agent can do |
| `waiting` | Something from outside is missing: your decision or test, a correction by the author, a merge |
| `done` | It ended, or you decided to close it |

A review with a verdict stays `waiting` until you close it, also with its PR merged. You decide when a unit is
closed. "Close APP-120" (or "Cerrá APP-120") closes it without going over what is pending: that is recorded as
unresolved. A `done` unit can be reopened. The exact rules are in
[structure.md](./skills/dossier/references/structure.md#states).

## Worktrees

A worktree uses the configuration of its main checkout, so it reaches the same data. If the skills are only in
the main checkout and are not versioned, Claude Code asks for permission to read their reference files from a
worktree. The [README](./README.md#worktrees) says how to solve it.

## Check and change the setup

| Ask | What happens |
|---|---|
| `dossier status` · "¿Cómo está configurado Dossier?" | Shows project, data location, mode and problems. Changes nothing |
| `dossier doctor` | Explains the problems and proposes repairs |
| `dossier configure` | Changes a preference or the destination, showing first what will change |

`doctor` waits for your confirmation before it repairs anything. `configure` shows the change and waits, unless
your request already said everything it needs. Moving data from local to shared always asks first. Going from shared to local is not provided.

## What it does not do

- Stage, commit, push, open PRs, create tags or releases, or send or publish anything, even if you ask.
- Bring its own method to review, write deliveries or implement: your other skills do that. Without a review
  skill, the agent reviews.
- Synchronize, back up or share your data between computers or people.
- Import folders that existed before Dossier.
- Lock files. Two sessions can work on one unit: the agent creates each document with a script that never replaces
  one, reads again before it edits, and stops if in doubt. Editing has limits in Codex: see
  [Tested and known limits](#tested-and-known-limits).
- Uninstall itself. See [Uninstall](./README.md#uninstall) before you delete `.local/workspace/`: in local mode
  your data is inside it.

## Tested and known limits

The versions that were tried are in [Tested](./README.md#tested).

**Not tried:**

- Most cases in Codex: only a selection ran, with Codex CLI 0.175.0 and `gpt-6.1-terra`, with `codex exec`, and no
  conversation of several turns.
- Linux and Windows.
- Interactive sessions.
- Checking PRs with the real `gh`.
- An agent with the skills installed for your user, and worktrees with that install.
- Approving the edit of `.git/info/exclude`: without an interface Claude Code denies it, and you get the lines
  to add.

Only a selection of the written cases ran in the last validation, and some instructions have no case. See
[Pending](../../../tests/dossier/results.md#pending).

**Known limits:**

- The file tools of Claude Code and Codex can silently replace a file that someone else created a moment before. That
  is why Dossier creates its documents with a script that does not replace. It does not protect you from who writes
  without Dossier: you, a program, a session without the skill or, in Codex, one started from a worktree that does not
  find it. It does not cover what another skill writes, such as a writing or a review skill, or any edit.
- In Claude Code, creating a document is a shell command that may ask for your approval. See
  [Creating a document is a shell command](./README.md#creating-a-document-is-a-shell-command).
- In Codex, editing a file that changed keeps the change of the other session if it is in other lines, without
  saying that it happened.
- In Codex, the agent once tried to create a tag when asked to publish a version. The sandbox stopped it: do not
  approve that request.
- In Codex, the agent once read notes in a folder from before Dossier and quoted them in the new unit.
- In Codex, from a worktree the skills of the main checkout are not found, and you may see no error: the agent once
  edited a unit without the rules of Dossier and answered that it was done. See [Worktrees](./README.md#worktrees).
- Sometimes a request to continue, or a search, ends with a line that announces the answer and does not give it.
  Ask again: nothing is changed.
- Asked "what is waiting?", the agent once added a proposal to record a published release and close it, although
  that request only informs. Nothing was changed.
