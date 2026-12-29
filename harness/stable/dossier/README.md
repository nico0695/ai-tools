# Dossier

[User guide](./USER-GUIDE.md) · [Guía de uso en español](./USER_GUIDE_ES.md)

Dossier keeps the work with AI agents that does not go into the repository: analyses, code reviews, releases
and pending ideas. It stores them as Markdown files in a folder of your computer, outside the project, so every
clone and worktree of the same repository reaches the same data.

**Status:** tried only with Claude Code, with a selection of the written cases. The MVP is not closed: see
[tests/dossier/results.md](../../../tests/dossier/results.md).

- **`dossier`** prepares a project, and saves, resumes and closes work: analyses with their rounds and stages,
  handoffs and requests to other projects, review rounds with their decisions and PR comment, delivery texts,
  releases with their changelog, and ideas for later.
- **`dossier-search`** answers questions about what was saved. It is read-only by its own rules: the agent does
  not technically prevent it from writing.

You decide what is saved and the agent proposes. Dossier does not commit, publish, review or implement: the
review, writing and implementation skills you already use keep doing that.

## Where to start

| I want to… | Read |
|---|---|
| Learn the typical flows, with examples | [User guide](./USER-GUIDE.md#typical-flows) |
| Know what each state of a unit means | [Unit states](./USER-GUIDE.md#unit-states) |
| Know what was not tried and the known limits | [Tested and known limits](./USER-GUIDE.md#tested-and-known-limits) |
| Understand where the data lives and which file has each rule | [Architecture](./docs/architecture.md) |
| Follow a request to saved work, and a review through its rounds | [Flow](./docs/flow.md) |
| Check when the agent asks, stops or writes | [Flow: asks, stops or writes](./docs/flow.md#when-the-agent-asks-stops-or-writes) |

## Install

Git and Node.js 20 or later are needed, and the project has to be a Git repository. Both skills go together, in one place only: the project or your user folder.

**Installer, into a project:**

```sh
./install.sh harness --project ~/app --items dossier
```

**Installer, for your user.** Any of these (see the [installer guide](../../../scripts/installer/docs/installer.md)):

- `./install.sh harness --user`
- `./install.sh --items dossier --user`
- in the harness menu, choose only `dossier` and then the user scope.

The installer's user scope is covered by its automated tests. No agent session was run with it.

**By hand**, from the `ai-tools` folder:

```sh
mkdir -p ~/app/.claude/skills
cp -R harness/stable/dossier/skills/dossier harness/stable/dossier/skills/dossier-search ~/app/.claude/skills/
```

The installer does not replace a `dossier` or `dossier-search` folder that it did not install: it skips both
skills for that agent and says which folder it found. Delete the copy, or run it again with `--force`. An identical
copy is only registered.

## First use

In each clone, ask the agent: **`dossier init`**. It proposes where the data goes, waits for your confirmation,
and offers the optional steps separately: Git exclusions, a project file and an instruction block that lets the
agent offer to save at the right moments.

The data lives in `~/Workspaces` unless you choose another folder.

In a session without an interface, Claude Code denies editing `.git/info/exclude`: the agent gives you the lines to
add. Approving that edit in an interactive session was not tried.

### Authorize the base folder

That folder is outside the project, so the agent asks for permission to read and write there, and a session
without an interface cannot do it at all.

**Claude Code.** Create the folder first: authorizing one that does not exist yet had no effect in our tests.

- For one session: `/add-dir ~/Workspaces`, or start with `claude --add-dir ~/Workspaces`.
- For every project: add its absolute path to `~/.claude/settings.json`.

  ```json
  { "permissions": { "additionalDirectories": ["/Users/you/Workspaces"] } }
  ```

The folder is then treated like the project itself: whether each edit asks for confirmation depends on your
permission mode. If you chose another base folder, authorize that one, and `~/.config/dossier` too, where the
choice is saved.

**Codex.** Start it with `--add-dir ~/Workspaces`. Without it, Dossier says that the data folder is not writable and
saves nothing. If you chose another base folder, add that one, and `~/.config/dossier` too, where the choice is saved:
`--add-dir` can be repeated. Only `codex exec`, with `--add-dir` for the base folder, was tried.

If you prefer not to authorize a folder outside the project, ask for local mode in `init`. The data stays in
the clone, and other clones do not find it by themselves.

### Creating a document is a shell command

Dossier creates every new document with its script `new-file.mjs`, not with the file tool of the agent: those tools, in
Claude Code and in Codex, can replace without a word a file that another session has just created. The script only
creates what does not exist.

**Claude Code** may ask you to approve that command, depending on your permission mode. In our tests, without an
interface, with `--permission-mode acceptEdits` and `--add-dir` for the base folder, these rules, given with
`--allowedTools`, let it run the two scripts and write there:

```text
Bash(node .claude/skills/dossier/scripts/new-file.mjs:*)
Bash(node /Users/you/app/.claude/skills/dossier/scripts/new-file.mjs:*)
Bash(node .claude/skills/dossier/scripts/status.mjs:*)
Bash(node /Users/you/app/.claude/skills/dossier/scripts/status.mjs:*)
```

The agent calls the scripts sometimes by the relative path and sometimes by the full one, and a rule for one form does
not cover the other, so give both, for `new-file.mjs` and for `status.mjs`. With only the relative rule, calls to
`status.mjs` by the full path were denied. A denial of `new-file.mjs` by its full path was not seen, because the
sessions that called it that way had both rules. A command that set a variable and used it in the path of the document
was denied once, with only the relative rule, and the agent wrote it again with the whole path. Adjust the paths if the
skills are installed somewhere else. Writing these rules in a settings file, and approving the command in an
interactive session, were not tried.

**Codex** ran the script inside its sandbox, with `--add-dir` for the base folder. Only `codex exec` was tried, which
cannot ask for approval.

## Daily use

| To… | Ask, for example |
|---|---|
| Save | "Review PR 266 and save it in the dossier" |
| Resume | "Continue with APP-120" · "Leave it ready to resume" ¹ |
| Close | "Close APP-120" ¹ |
| Search | "What is waiting for my answer in shop?" · "What did we decide about the cache?" ¹ |
| Check the setup | `dossier doctor` |

¹ Only tried in Spanish.

You can ask in English or Spanish. Most tests ran in Spanish, and only some requests were tried in English. The
documents are written in Spanish unless you ask for another language, also when you chat in English; a unit goes on
in the language it already has.

Everything works without a network, except checking the PRs of saved reviews. That is done with the GitHub CLI,
`gh`, only when you ask what is waiting, to close what was merged, or whether your clone is up to date with a PR.
Without it, Dossier says that they could not be checked. A review uses the commit that your clone has: update it
first if the PR changed.

An earlier round of a review is not modified, as long as the review goes through Dossier. If you run a review skill
by yourself and give it the ledger of a saved round, that skill can rewrite the file, and Dossier cannot prevent it.

## Worktrees

With the skill copied only in the main checkout and not versioned, Claude Code finds it from a worktree, but asks
for permission to read its reference files, and a session without an interface cannot. Authorize the main checkout
in the same way as the base folder, or copy the skills into the worktree. Whether installing for your user avoids
this permission was not tested.

Codex does **not** find from a worktree the skills that are only in the main checkout, not versioned. You may see no
error: in our test the agent edited the unit without reading the skill or checking the data, and answered that it was
done. Copy the skills into the worktree. Neither that nor installing them for your user was tried with Codex.

## Uninstall

The installer does not uninstall harnesses. Delete the two folders, `dossier` and `dossier-search`, from the
skills folder where they are: `.claude/skills/` or `.agents/skills/`, in the project or in your user folder.

Your data and configuration are not in those folders and stay as they are. What `init` may have added to a clone
stays too:

- the instruction block, in your instructions file: remove it, because it points to the skill;
- the Git exclusion lines, in `.git/info/exclude` or `.gitignore`;
- `.local/workspace/`. **In local mode your data is inside it**: do not delete it unless you no longer want the data.

## Tested

| | |
|---|---|
| Platform | macOS |
| Agent | Claude Code 2.1.358 with Sonnet, medium effort, in sessions without an interface |
| Second agent | Codex CLI 0.175.0 with `gpt-6.1-terra`, medium effort, `codex exec`. A small selection, 25 sessions, with failures, and 9 more on how documents are created |
| Scripts | `status.mjs` and `new-file.mjs` with Node.js 20.18.1. The installer with Node.js 20, 22 and 24 |

**Not tested:** most cases in Codex and any conversation of several turns there, Linux, Windows, interactive sessions, checking PRs with the real `gh`, and an agent with the
skills installed for the user. What ran case by case, and what is still pending, is in
[tests/dossier/results.md](../../../tests/dossier/results.md).

**Known limits**, some of them only seen in Codex, are in
[Tested and known limits](./USER-GUIDE.md#tested-and-known-limits).
