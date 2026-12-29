# Submodules

`<sub>` is the path of the submodule. Work only with the submodules that this PR involves.

## Is the submodule a target? (phase 1)

A pointer change is a line with mode `160000` in `git diff --raw --no-abbrev <merge-base> <head>`.
The line has the old and the new commit. If every line is like that, the diff is only a pointer
change.

The submodule is a separate target when it has a PR of its own. First match:

| # | Situation | Target |
|---|---|---|
| 1 | The user named the submodule's PR or branch | Yes |
| 2 | The submodule's remote has a branch with the same name as the PR branch | Yes, unless the user removes it in the plan |
| 3 | Anything else | No: only check the pointer |

If the PR belongs to the submodule, the original repo is a target only when the user also asked for its
PR. Without that, the only thing needed from it is the branch for the worktree: read its head with
`git ls-remote` and check that the commit exists, as in step 2 of the survey.

Read the submodule's remote with `git -C <sub> ls-remote origin`. If it is not initialized in the
original repo, use its URL from `.gitmodules`. Its base branch is the `branch` set in `.gitmodules`
or, without one, the default branch of its remote.

## Prepare the worktree (phase 3)

One worktree of the original repo is enough, with the submodule inside. First match:

| # | Case | Create the worktree from | Then |
|---|---|---|---|
| 1 | The original repo is a target, and the submodule is not one or its PR head is the pointer | The PR branch | `update --init` |
| 2 | Only the submodule is a target, and a related branch of the original repo points to its head | That related branch. The original repo is only context | `update --init` |
| 3 | The pointer is another commit, or there is no related branch | The PR branch if the original repo is a target; if not, its base branch | `update --init`, and checkout of the submodule's head |

A related branch has the same name or the same ticket. Case 3 has not been tested: say so in the plan.

```bash
git -C <worktree> submodule update --init <sub>
git -C <worktree>/<sub> checkout --detach <submodule head SHA>    # case 3 only
git -C <worktree>/<sub> rev-parse HEAD                            # has to be the SHA in the plan
```

- The submodule in the worktree is a clone of its own, so the checkout does not touch the one in the
  original repo.
- **One exception:** worktrees share `.git/config`. If the original repo did not have the submodule
  initialized, `--init` records its URL there. Say so in the plan, and do not undo it when closing:
  the user may have initialized it in the meantime. The line of that submodule in the baseline's
  `git submodule status` may then change; that difference is expected. This has not been tested.
- If the target was "not measured", measure it now in `<worktree>/<sub>`: the clone already has the
  commits.
- After case 3, `git status` in the worktree shows the submodule as modified. That is expected and
  does not count as a change when closing.

## Check the pointer (phase 1)

While a PR is open, its pointer usually goes to a commit of the submodule's PR, so that builds work.
It is moved to the final commit after that PR is merged. That is why the pointer is checked and not
reviewed: it has no session, no report and no verdict.

Use the submodule of the original repo. If it is not initialized there, check it in phase 3 with the one
in the worktree. Do not run a `fetch` only for this. Show the state in the plan, with the references.

1. Take the old commit, the new one and what changes between them, which phase 3 writes in `context.md`:
   `git -C <sub> log --oneline <old>..<new>` lists the commits it adds, and `<new>..<old>` the ones it
   drops.
2. Decide the state of the new commit. First match:

| # | State | How to check it | Line for `validation.md` and `pr-message.md` |
|---|---|---|---|
| 1 | Already in the submodule's base branch | `git -C <sub> merge-base --is-ancestor <new> <base head>` | Nothing to do |
| 2 | Head of the submodule's PR, or a commit of that branch | Same command, with the head of the PR | Merge the submodule's PR first, then update the pointer to the merged commit, and merge this PR last. With a squash, the commit it points to now does not reach the base |
| 3 | Neither | | Warn that the commit is in neither branch, and ask the user where it comes from |

If the commits are not available, the state is "not verified". The same applies to a "no" obtained
with a branch that is behind its remote; a "yes" is still valid.

**Merge order.** When both repos have a PR, the line for state 2 goes in both messages, worded for the
PR that receives it.
