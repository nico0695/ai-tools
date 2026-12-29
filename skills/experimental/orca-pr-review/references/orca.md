# Orca commands

Checked with Orca 1.4.218 on macOS and zsh. With another version, confirm a command with
`<orca> <group> <command> --help` before using it. If a response does not have a field named here,
read the whole response instead of guessing another name.

## Check Orca (phase 1)

**Binary.** Take the first one that answers to `--version`:

1. `orca`
2. On macOS, `/Applications/Orca.app/Contents/Resources/bin/orca`

Run it, do not just look for it: `command -v` also finds a link that cannot be read. Use the one that
answered as `<orca>` in every command below.

**Runtime.** `<orca> status --json`. It is ready when `result.runtime.state` is `ready` and
`result.runtime.reachable` is `true`.

**Repo.** `<orca> repo list --json`. Orca registers the main checkout, and the skill may have been
invoked from a linked worktree. Compare `result.repos[].path` with the first entry of
`git worktree list --porcelain`. That path is `<repo>` below.

## Create the worktree (phase 3)

```bash
<orca> worktree create --repo "path:<repo>" --name "review-<KEY>" \
  --base-branch "<remote>/<pr-branch>" --setup skip --no-parent --json
```

- `--base-branch`: use the remote branch if `git rev-parse <remote>/<pr-branch>` gives the head SHA
  in the plan. Otherwise, use the SHA. If the PR involves a submodule, [submodules.md](submodules.md)
  says which branch to use.
- `--setup skip` keeps the repo's setup hooks from running code that the PR may have changed.

Read the path and the branch from the response, then confirm them:

```bash
<orca> worktree show --worktree "path:<worktree>" --json
```

`result.worktree` has `path`, `branch` (as `refs/heads/<branch>`) and `head`. `head` has to be the SHA
in the plan for that branch. Record it in the review's `README.md` as the creation SHA.

**Extra terminal.** Orca opens a shell with the worktree. It cannot be used for a session, because
the session needs its own flags. List it right away and record its handle in the `README.md`, marked
as "came with the worktree", so it is not mistaken later for one the user opened:

```bash
<orca> terminal list --worktree "path:<worktree>" --json    # result.terminals[].handle
```

## Open a session (phase 3)

```bash
<orca> terminal create --worktree "path:<worktree>" --title "<KEY> <target> <suffix>" --json \
  --command "claude --model <model> --effort <effort> --name '<KEY>-<target>-<suffix>' --add-dir '<review-folder>' --disallowedTools 'Bash(git add:*)' 'Bash(git commit:*)' 'Bash(git push:*)' 'Bash(git checkout:*)' 'Bash(git switch:*)' 'Bash(git reset:*)' 'Bash(git stash:*)' 'Bash(git merge:*)' 'Bash(git rebase:*)' 'Bash(git clean:*)' 'Bash(git restore:*)' 'Bash(git fetch:*)' 'Bash(git pull:*)' 'Bash(git branch:*)' 'Bash(git tag:*)' 'Bash(git worktree:*)'"
```

- The handle is in `result.terminal.handle`. Record it in the `README.md`.
- `--disallowedTools` takes every value that follows it, so it goes last.
- `branch`, `tag` and `worktree` are blocked because the worktree shares its refs with the original
  repo, so creating one there changes it. This also blocks their read-only uses.
- `--add-dir` gives access to the review folder and to nothing else outside the worktree.

## Send the prompt (phase 5)

1. **Wait until it is idle.** Text sent before that is lost.

   ```bash
   <orca> terminal wait --terminal <handle> --for tui-idle --timeout-ms 60000 --json
   ```

   Continue only if `result.wait.satisfied` is `true`.

2. **Check that it is not asking anything.** Both have to be clear:

   ```bash
   <orca> terminal show --terminal <handle> --json             # result.terminal.agentWait is null
   <orca> terminal read --terminal <handle> --screen --json    # text in result.terminal.tail
   ```

   If `result.terminal.source` is not `screen`, the text is not what the user sees: ask them to look
   at the terminal. A new worktree can open with a dialog that asks whether to trust the folder. That
   decision is the user's.

3. **Send one line,** in the user's language:

   ```bash
   <orca> terminal send --terminal <handle> --enter --wait-submit 10 --json \
     --text "Read <prompt-path> in full and carry out that task."
   ```

   The turn started when `result.send.accepted` is `true` and `result.send.prompt.stages` includes
   `turn_started`. If the text was accepted but the turn did not start, read the screen. Do not send
   it again: the session could receive the task twice.

## Terminal state (phases 6 to 9)

| Response | Meaning |
|---|---|
| `result.terminal.agentWait` has a value | It is waiting for the user |
| `result.terminal.lastOutputAt` | Last output, in epoch milliseconds |
| `ok: false` with `error.code: "terminal_handle_stale"` | The terminal no longer exists |

`tui-idle` alone does not mean that the review finished: a session that stopped to ask is idle too.

If the monitor's output has `invalid_verdict`, the report has a verdict line with a value outside the
contract. Show that line to the user and treat the report as one without a verdict.

To keep waiting after `stalled`, run the monitor with a longer `--stalled-quiet`. The terminal is still
quiet, so with the default it would end at once.

## Close (phase 9)

**Checks.** Each one that is not clean goes in what would be lost:

| Check | Clean when |
|---|---|
| `<orca> terminal wait --terminal <handle> --for tui-idle --timeout-ms 5000 --json`, per session | `satisfied` is `true` and `terminal show` gives `agentWait` as `null`, or the terminal no longer exists |
| `git -C <worktree> status --porcelain --untracked-files=all`, and the same in its submodule | Empty, except for what the `README.md` lists as created by the skill: copied skills, dependencies, or a submodule moved to another SHA |
| `git -C <worktree> rev-parse HEAD`, and the same in its submodule | It is the SHA recorded when it was created |
| `<orca> terminal list --worktree "path:<worktree>" --json` | Every handle is in the `README.md`. Any other terminal belongs to the user |

**Delete,** from outside the worktree and in this order:

```bash
<orca> terminal close --terminal <handle> --tab --json              # each handle in the README.md
<orca> worktree rm --worktree "path:<worktree>" --force --json
git -C <repo> rev-parse --verify --quiet refs/heads/<branch>        # did Orca keep the branch?
git -C <repo> branch -D <branch>                                    # only if it is the creation SHA
```

- The extra terminal that came with the worktree is closed with the others.
- Without `--untracked-files=all`, git shows a new folder as one line, and a file that a session left
  in `.claude/` would hide behind the copied skills.
- `--force` is needed because the submodule and the copied skills make the worktree look modified. It
  also skips git's own protection, which is why the checks come first.
- `--force` does not force the deletion of the branch. Orca keeps it when it cannot prove that it is
  merged, which is normal for a PR under review.

## Shell notes

- Write `"${SHA}:path"`, with braces. In zsh, `$SHA:path` is read as a modifier.
- zsh does not split a variable with spaces into arguments: write the arguments out.
- Shell variables may not survive from one command to the next. Write the values in full.
