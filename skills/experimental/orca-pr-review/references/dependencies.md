# Dependencies

Only when the user asks for them, in the plan or during the validation. Reading the code is enough
for most findings, and a test suite that does not exercise the change proves nothing about it.

You prepare them, only inside the worktree. The sessions still do not install, build or run tests.

## Approval

Ask once the worktree exists, because the command needs its path: at the end of phase 3 if the user
asked for them in the plan, or when they ask. It is a question of its own, not part of any of the three
confirmations or of another question. Show:

- the exact command and the folder where it runs;
- whether the PR changes the manifest or the lockfile;
- the test command you will run afterwards;
- this warning: installing and testing run code that the PR defines. Skipping the install scripts
  does not remove that risk, because the package manager also reads configuration from the worktree.

## Method

First match:

| # | Condition | Method |
|---|---|---|
| 1 | The lockfile in the worktree is identical to the one in the original repo's working tree (`cmp`), and the dependencies folder exists there | Clone the folder |
| 2 | Anything else | Install |

**Clone.** No network and no scripts. Copy-on-write means that later writes do not reach the original:

```bash
cp -cR <original>/<folder> <worktree>/<folder>                   # macOS
cp -R --reflink=auto <original>/<folder> <worktree>/<folder>     # Linux
```

- The destination must not exist: otherwise `cp` puts the folder inside it.
- In a monorepo, clone each dependencies folder to the same relative path.
- If the folder stores absolute paths, as a Python virtual environment does, use method 2: a clone
  would keep using the original.

**Install.** Use the project's package manager, in the form that does not rewrite the lockfile and
does not run install scripts:

| Manager | Command |
|---|---|
| npm | `npm ci --ignore-scripts` |
| pnpm | `pnpm install --frozen-lockfile --ignore-scripts` |
| Yarn 1 | `yarn install --frozen-lockfile --ignore-scripts` |
| Yarn 2 or later | `yarn install --immutable --mode=skip-build` |
| Any other | The one the project documents, in its equivalent form. If it cannot skip the scripts, say so in the approval |

If the tests turn out to need the install scripts, stop and say so. If the user wants to go on, show
the full new command and ask for approval again.

## Tests

Run them in the validation (phase 7), with commands that do not write: no snapshot updates, no
`--fix`, no coverage reports. Prefer the tests of the changed code to the whole suite.

Then run `git -C <worktree> status --porcelain`. If the tests left changes, tell the user now, so
they are not mistaken for work of a session when closing.

Report each run in `validation.md` as a check: the command, the result, and whether it exercises the
changed code. If a test fails, find out whether it also fails without the PR before blaming it; if you
cannot, say it is not verified.
