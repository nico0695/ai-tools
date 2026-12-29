# Structure

How a unit is named, how its files are created, what its README says, what its state means and how it is linked. Also
how side findings and ideas are written.

- [Names](#names)
- [New documents](#new-documents)
- [The README of a unit](#the-readme-of-a-unit)
- [States](#states)
- [Side findings and ideas](#side-findings-and-ideas)
- [Links](#links)

## Names

| Category | What goes there | Name of the unit, in order of preference | Example |
|---|---|---|---|
| `analyses/` | Understand or decide something. Reviewing a proposal or a document is also an analysis | `<TICKET>-<slug>`, or `<slug>` without a ticket | `APP-120-slow-catalog-load` |
| `reviews/` | Review code, own or of someone else | `<TICKET>`, `pr-<n>`, the normalized branch, or a descriptive name agreed with the user | `APP-120` |
| `releases/` | Prepare a version | The final version, which is the number the user gives, as they say it and without a `v`: `7.0`. Without a number, the normalized release branch if it is unequivocal, the version line, or an agreed name | `7.0.2` |

Inside a unit:

| What | Name | Example |
|---|---|---|
| Working document | `NN-<slug>.md`, in reading order | `02-loading-options.md` |
| Round of an analysis | `rN-<slug>`, starting at `r2-` | `r2-safari-tests` |
| Stage of an analysis | `<id>-<slug>` | `E1-preload` |
| Round of a review | `rN-<commit>`, with 7 characters. Without a commit, `rN-wip` | `r2-01ddfe2` |
| PR inside a review | `pr-<n>`. Without a PR, the normalized branch | `pr-266` |
| PR of a submodule | `<submodule>-pr-<n>` | `plugin-pr-32` |
| Group of reviews | `group-<slug>`. The prefix is reserved | `group-new-checkout` |

- Lowercase and kebab-case, keeping the ticket as it is written. Working documents may have a name in Spanish.
- **Normalized branch:** lowercase, with everything that is not a letter or a number replaced by a hyphen.
  `fix/Login-Error` becomes `fix-login-error`.
- If `preferences.analysis_date_prefix` is `true` in `workspace.yaml`, the name of an analysis starts with its
  creation date: `2026-12-20-APP-120-slow-catalog-load`.
- **Do not rename on your own.** If the PR, the commit of an `rN-wip` or the final version appears later, record it in the `Log` and keep the
  path. You may offer to rename a provisional release. After renaming, correct the references.
- **Numbers.** Read the existing ones and take the next.
  - Documents: list the folder right before creating one, to take the number, and create it as
    [New documents](#new-documents) says.
  - Folders: create them with `mkdir` without `-p`, after the folder that contains them, such as `stages/` or
    `handoff/`. Run only this, with the whole paths written in it, and see its result before the next step:
    `mkdir "<unit>/r2-01ddfe2" && ls "<unit>"`. **The folder is yours only if that command worked.** If it fails because the
    folder exists, take another number. If it was denied, it created nothing: one that is there now is of another session,
    even if it is empty.
  - If that list, or another one right before saving the first file, shows that another round took the same number, yours,
    still empty, moves to the next. If both already have content, do not rename: say so, and tell them apart by the commit.

## New documents

A new file in a unit or in `backlog/` is created **only** with the script of this skill, with the content on standard input:

```sh
node <this skill's folder>/scripts/new-file.mjs "<absolute path>" <<'DOSSIER_EOF'
<content>
DOSSIER_EOF
```

**Never with the tool of your agent that creates or edits files, or with a shell redirection:** they can replace, without
saying so, a file that another session has just created. The script creates only what does not exist. It creates no
folders: make the one that is missing first. Once created, the file is edited as any saved file.

| `result` | What to do |
|---|---|
| `created` | Go on |
| `exists` | The file is of someone else. Read it and follow the rule for that kind of file, such as taking the next number, or reading `side-findings.md` or an area of `backlog/` and adding to it. If there is no rule for that kind, write nothing and ask. Never replace it |
| `error` | Say why (`reason`). Without `partial`, nothing was created. With `partial`, the file was created and is incomplete: do not run the command again, which would answer `exists`. Say which file it is and ask |

If the command cannot be run or is denied, do not create the file in another way: say so.

This does not cover folders, what `init` and `configure` write, what another tool writes, such as `doc-writer` or a review
skill, a copy or a move with `cp -n` or `mv -n`, or any edit.

## The README of a unit

The first thing that is read. Every unit and subunit has one.

```markdown
---
status: active
created: 2026-12-20
updated: 2026-12-22
ticket: [APP-120]
branch: fix/APP-120-catalog
main: [02-loading-options.md]
related: [reviews/APP-120]
---

# Slow catalog load

## Summary
The delay comes from requesting the images only when the list ends.
There are two possible solutions and they have not been compared.

## Next step
Compare the two solutions (agent).

## Files
- [01-current-flow.md](01-current-flow.md): how it works today
- [02-loading-options.md](02-loading-options.md): options. **Current**

## Log
- 2026-12-20: the unit is opened.
- 2026-12-22: the network logs confirm the cause.

## To resume
1. Read `02-loading-options.md`.
2. Not verified: how it behaves in Safari.
```

| Field | Required | Content |
|---|---|---|
| `status` | Yes | `active`, `waiting` or `done` |
| `created`, `updated` | Yes | `YYYY-MM-DD`. `updated` changes with every step forward |
| `ticket` | If there is one | A list |
| `branch`, `base` | If they apply | The working branch, and the branch or commit it starts from |
| `main` | Optional | One or two current documents: the ones that are enough to understand the unit. Omit it if the README is enough |
| `related` | If there are any | Other units. See [Links](#links) |
| `tags` | Optional | Only if they help to search. Reuse existing ones |

Do not repeat what is already known from elsewhere: the category is in the path, the project in `workspace.yaml` and
the title in the heading. Inner documents need no metadata.

| Section | Content |
|---|---|
| `Summary` | The current state of the work, in 10 lines at most |
| `Next step` | What is missing and **who does it**, in one line. In `done`: «Sin pendientes», or «Cerrada. Sin resolver: …» if the user closed it with something open, in the language of the unit |
| `Rounds` | Only if there were code reviews. See `reviews.md` |
| `Files` | The documents, one line each, and which one is current («Vigente» in Spanish) |
| `Log` | A brief history. New entries go at the end |
| `To resume` | Optional: reading order and what was not verified |

Update `status`, `Summary`, `Next step`, `Files`, `Log` and `updated` **together**, so that the README does not
contradict itself.

## States

The state answers one question: **who has to take the next step?**

| State | When |
|---|---|
| `active` | There is work the agent can do |
| `waiting` | Something from outside is missing: a decision, a validation or a test by the user, a correction by the author, a merge |
| `done` | It ended: it was confirmed, it was cancelled, all of it continued in another unit, or the user decided to close it. The `Log` says which, and what was left unresolved |

If there is work the agent can do without waiting and something from outside is also missing, it is `active`, and
`Next step` is that work. The state does not depend on whether a text or a comment was published, except in releases.

| Case | Rule |
|---|---|
| Review with a verdict | `waiting` until the user closes it. A merged PR allows recommending it, nothing more |
| Release | `active` while it is prepared. `waiting` if it depends on corrections, validation or publication. `done` when the user confirms the publication, cancels it or closes it. A tag, a merge or a branch proves the publication only if the project says so |
| Unit with subunits | Combine their states with the work of the main unit itself: `active` if there is work left for the agent in any of them, the main one included. `waiting` if only waits are left. If everything ended, also the work of the main unit itself, it is `waiting` for the user to confirm or close it, and `done` when they do |
| The work goes on in another unit | The original is `done` only if the new one took **everything** pending. Otherwise it stays `active` or `waiting` |
| A `done` unit is reopened | Back to `active`, with date and reason in the `Log`. Keep the numbering, the deliveries and the closed rounds |
| A `done` unit is consulted | No change |
| A different objective appears for the same ticket | A related unit, or a subunit if it is another PR |

## Side findings and ideas

**`side-findings.md`**, in the root of the unit where they appeared: what was found and is outside its scope.

```markdown
## SF-1 · The cache is not cleared on logout
- Status: pending
- Origin: [02-loading-options.md](02-loading-options.md)
- Evidence: `src/cache.js:120`
- Impact: data of another user is visible until the page is reloaded
```

Take the next `SF-N` of the file. What appears in a stage goes in the file of the main unit, with the stage in `Origin`.

| `Status` | Meaning | Example |
|---|---|---|
| `pending` | Unresolved. It does not prevent closing the unit, and it can stay like this in `done` | `Status: pending` |
| `promoted` | Moved to another destination, only on request, with the reference to it already verified | `Status: promoted to analyses/logout-cache` |
| `discarded` | Discarded, with the reason | `Status: discarded: the cache is removed in APP-140` |

**`backlog/<area>.md`**, in the root of the data: ideas, one file per area. Reuse an area that exists. A new one is named
in English, in lowercase and kebab-case: `image-loading.md`.

```markdown
- [ ] Warn when disk space is low
- [x] Group repeated warnings: moved to APP-131
- [-] Sound when it ends: discarded, it is annoying in offices
```

No summary table, identifiers or estimates.

## Links

- **Between documents of a unit:** relative Markdown links.
- **Between units:** the `related` field, with the path from the root of the data: `analyses/APP-120-slow-catalog-load`.
- **Between projects:** the same path after the project id: `payments:analyses/retry-policy`.
- Write the relation **in both units**. If the other one is in another project and there is no permission to change
  it, write it only in your own.
- Never use absolute paths of a computer.
