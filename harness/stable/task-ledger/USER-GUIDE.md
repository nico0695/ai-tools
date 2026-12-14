# task-ledger — User Guide

`task-ledger` keeps one Markdown file per bug, feature, task, or idea in a local registry, so the work can be
completed and resumed without the original conversation. It formalizes work; it does not run it.

Spanish quick guide: [USER_GUIDE_ES.md](./USER_GUIDE_ES.md). Rules and layout: [README.md](./README.md).
The full task contract: [task-contract.md](./skills/tl-task/references/task-contract.md).

## Skills

| Skill | Use it to |
|---|---|
| `tl-task` | init the registry, capture, find, formalize/update, close, reopen, list, export |
| `tl-impact` | get a read-only impact analysis of one task in chat (writes nothing) |

## Install

From this repo, with the installer (project only):

```bash
./install.sh harness --project ~/app --items task-ledger
./install.sh harness --project ~/app --items task-ledger --providers claude,agents -y
```

It copies `tl-task` and `tl-impact` into `.claude/skills/` (Claude Code) and/or `.agents/skills/` (agents that
read that folder). It does not copy the package and never touches `.local/task-ledger/`. A re-run updates the
skills; `./install.sh --status --project ~/app` shows what is installed.

Alternative, by hand: copy both skill folders, side by side, into the project's skills folder.

```bash
mkdir -p ~/app/.claude/skills
cp -R harness/stable/task-ledger/skills/tl-task harness/stable/task-ledger/skills/tl-impact ~/app/.claude/skills/
```

Always install both: `tl-impact` reads `../tl-task/references/registry.md`.

## First run

> "tl-task init"

The agent shows the destination (default `<repo>/.local/task-ledger/`, or `<workspace>/.local/task-ledger/`
when the repo lives in a `repo/` folder) and waits for you to confirm or pick another folder. It creates only
`config.yaml` and `tasks/` and never overwrites an existing config. When the registry is inside the checkout,
it warns that `.local/` is not ignored by Git automatically. It does not edit `.gitignore`. All worktrees of the project share this one registry.

## Typical flows

### Optional backlog

Ask “Put these requests in `backlog-invoices.md` and check which ones already have a task.” Review
the proposed wording and next steps before saving. Named lists and the general `backlog.md` go under
`backlog/` next to `tasks/`. With an explicit path, you can capture the list before initializing a registry.

Ask “Promote Download an issued invoice from `backlog-invoices.md`” when you want a task file.
A saved draft or a confirmed existing task moves the entry from `Pending` to `Registered` with its TL
link and approved wording. Covered requests and requests you reject go under `Resolved`.

### Capture → formalize → close

> "New task file: login fails on Safari with a correct password, Chrome works. Not sure if iOS too."

`tl-task` searches existing tasks first, then saves a `draft` with only what you said:

```markdown
---
id: TL-001
status: draft
updated_at: 2026-12-08
---

# Login fails on Safari

Users on Safari get "invalid credentials" with a correct password; Chrome works.

## Open questions
- Does it also happen on iOS Safari?
```

`type` is omitted because nobody classified it yet. Later:

> "Formalize TL-001 to fix it. Severity high, complexity low. Tracker item is
> https://tracker.example.com/browse/APP-123."

The agent reads the code before asking, proposes `type: bug` for you to confirm, and asks any decision that
changes behavior or acceptance. Once you answer, it sets `ready`. After you validate a fix and say "close
TL-001; checked at 3f9c2ab1e4d5: valid login works on Safari 17.4 and Chrome, wrong password rejected", the
file reads:

```markdown
---
id: TL-001
type: bug
status: closed
severity: high
complexity: low
updated_at: 2026-12-10
refs:
  - kind: tracker
    target: https://tracker.example.com/browse/APP-123
validated_commit: 3f9c2ab1e4d5
---

# Login fails on Safari

Users on Safari get "invalid credentials" with a correct password; Chrome works.

## Objective
Fix: users with valid credentials can log in on Safari.

## Acceptance
- A valid login succeeds on Safari 17 and still succeeds on Chrome.
- A wrong password is still rejected.

## Decisions
- Trim the email before login: Safari autofill adds a trailing space. Confirmed by the user.

## Validation
- Checked at `3f9c2ab1e4d5`: valid login succeeds on Safari 17.4 and Chrome; wrong password rejected.
```

A plain close needs no `## Closure` and no `history.md`. A PR is never required.

### Resume a draft

> "Resume TL-001."

The task file alone is enough. The agent reads it, checks code and docs, and asks only what is still open.

### Duplicate

When a new report looks like an existing task, the agent explains what matches and what differs and asks.
It never merges on its own. Once you confirm, the new information goes into the main task with its source,
and an existing secondary task gets `duplicate_of: TL-001` without being closed. Inverse links are never
written; `list` derives them.

### Impact analysis

> "tl-impact TL-001"

You get `Evidence`, `Hypotheses`, and `Not verified` in chat; no file changes. To keep it:

> "Save that analysis for TL-001."

`tl-task` confirms, writes `impact.md` next to `task.md`, and adds this entry to `refs`:

```yaml
  - kind: impact
    target: impact.md
```

### Export

> "Export TL-001 for the tracker."

You get one Markdown document with Title, Main objective, and Description starting with an Overview.
Additions such as reproduction steps or acceptance criteria depend on what makes the task actionable.
For Jira, paste the title into Title/Summary and the objective plus description into Description.

When a task reaches `ready`, `tl-task` offers to export it once. Choose `generic` or `jira` during
`init` if you want to save a preference in `export_format`. You can also say “Use Jira as the default
export format” later, or “Export TL-001 for Jira” for a one-off export. The default is `generic`.

The document is saved under `drafts/` only if you ask. Give the created item's URL and it is added
as a `kind: tracker` ref. The local `status` does not change.

## Statuses

| Status | Meaning |
|---|---|
| `draft` | captured, missing information, or waiting on your decision |
| `ready` | `type` set, concrete objective, observable check; no pending decision that changes behavior, scope, or acceptance. Not "validated" |
| `closed` | no longer active, closed only when you ask; not "every check passed" |

Per-type `ready` rules (bug to investigate vs to fix, feature, task, idea) are in
[task-contract.md](./skills/tl-task/references/task-contract.md#ready-rules). `blocked_by` never changes the
status. Reopening keeps the same ID and moves the previous closure to `history.md`.

## What it does not do

- Write to or sync with trackers; export is manual text.
- Run tests or reviews, or open or merge PRs.
- Invoke other harnesses; point them at a `task.md` instead.
- Semantic search, automatic duplicate merging, or `priority`.
- Use Git beyond local, read-only lookups when they help; never `fetch`.
