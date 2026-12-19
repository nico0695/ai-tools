# Task Ledger architecture

[Overview](../README.md) · [Task flow](./flow.md) · [User guide](../USER-GUIDE.md)

## Two skills, one registry

[tl-task](../skills/tl-task/SKILL.md) selects the operation and loads the references it needs.
It owns all ledger writes. [tl-impact](../skills/tl-impact/SKILL.md) reads one task and the
relevant project files, separating evidence, hypotheses and unverified points. It delegates
to the optional `tl-impact-reader` subagent when the agent has one, so file reads stay out of the
conversation. A follow-up can switch to `tl-task` in the same conversation. The [operation guards](./flow.md#operation-guards)
explain what each request authorizes.

The installer copies the two skill folders. The consuming project keeps its data separately.
All worktrees share one registry, normally `.local/task-ledger/` under the main worktree
or under its parent when the main worktree is named `repo`.

## What persists

After confirmation, `tl-task init` creates only `config.yaml` and `tasks/` in a new registry.
Each task has a stable folder such as `tasks/TL-010-recover-access/`. Renaming, moving
or reopening it leaves its ID and path intact.

| Location | What triggers a write |
|---|---|
| Registry · `config.yaml` | Initialization records the project path and optional settings. An explicit default format change updates only that preference. |
| Registry · `backlog/*.md` or a supplied path | Approved intake and promotion record requests and links to tasks. |
| Task · `task.md` | Capture creates the only required task file. Material edits update its local date. |
| Task · `history.md` | A dated entry preserves replaced context, reversed decisions, duplicate consolidation or a previous closure. |
| Task · `impact.md` | Saving an analysis adds a single reference in the task. |
| Task · `drafts/` | Saving an export creates a Markdown draft. |

The [capture template](../skills/tl-task/assets/task.md) needs only `id`, `status`,
`updated_at`, a title and a description. Keys and headings stay in English. Free text
keeps the contributor's language. References point to original resources and never trigger actions.

## What the ledger derives

A child stores its parent's ID in `parent`. A dependent lists prerequisites in `blocked_by`. Scanning the tasks
yields children, inverse links, tag counts and summaries without a separate index.
Adding a child leaves the parent's file and date untouched. Each task keeps its own
state, tags and acceptance criteria.

## Where the rules live

| Question | Reference |
|---|---|
| Which registry, configuration and ID should I use? | [Registry and integrity checks](../skills/tl-task/references/registry.md) |
| Which fields, states and evidence are valid? | [Task contract](../skills/tl-task/references/task-contract.md) |
| How do I query tasks and assess duplicates? | [Search](../skills/tl-task/references/search.md) |
| Which links can I add or follow? | [Relations](../skills/tl-task/references/relations.md) |
| When does a step deserve its own task? | [Breakdown](../skills/tl-task/references/breakdown.md) |
| How does a request become a registered task? | [Backlog](../skills/tl-task/references/backlog.md) |
| What goes into a tracker draft? | [Export](../skills/tl-task/references/export.md) |
