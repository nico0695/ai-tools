# task-ledger — User Guide

[Overview](./README.md) · [Guía rápida](./USER_GUIDE_ES.md) · [Architecture](./docs/architecture.md) · [Flow and guards](./docs/flow.md)

## Skills

| Skill | Use it to |
|---|---|
| `tl-task` | init the registry, capture, find, formalize, organize, check, close, reopen, list, export |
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

### Impact subagent

Optional. Copy the template for your agent so `tl-impact` runs in its own context and only its
report reaches the conversation. The installer does not copy it.

```bash
mkdir -p ~/app/.claude/agents && cp harness/stable/task-ledger/agents/claude/tl-impact-reader.md ~/app/.claude/agents/
mkdir -p ~/app/.opencode/agents && cp harness/stable/task-ledger/agents/opencode/tl-impact-reader.md ~/app/.opencode/agents/
mkdir -p ~/app/.codex/agents && cp harness/stable/task-ledger/agents/codex/tl-impact-reader.toml ~/app/.codex/agents/
```

It uses the session model. To pick another one, set it in your copy or in the agent's default for
subagents. The skill never names a model.

| Agent | In the copied template | Default for all subagents |
|---|---|---|
| Claude Code | `model: sonnet` (also `effort`) | `CLAUDE_CODE_SUBAGENT_MODEL` in settings `env` |
| opencode | `model: provider/model` | — |
| Codex | `model = "…"`, `model_reasoning_effort = "…"` | `agents.default_subagent_model` in `config.toml` |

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

For independent requests, agree on a split and leave the rest pending. For a compound objective,
ask “Register this entry and propose a breakdown.” Only the verified parent is linked from the entry.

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

### Classify and organize work

Ask “Capture and formalize a Spike comparing two login providers for mobile users. Deliver a table
of supported flows backed by provider documentation.” Explicit research requests use `research`.
Investigating a defect can remain a `bug`. Capture alone saves a draft. New ideas start untyped
unless you specify a supported type. You can still read, find, export or close an old `idea`.
Confirm a new type to formalize it again. Reopening it without reclassification yields a draft.

| Ask | Result |
|---|---|
| “Add #Auth and mobile to TL-002.” | Stores lowercase tags once, without starting formalization. |
| “Propose a breakdown of TL-002.” | Suggests internal checklist steps, child deliverables or independent tasks for review. |
| “Promote the accessibility checklist item to a child.” | Saves and verifies the child before removing the step. |
| “Move TL-003 under TL-002.” | Changes the root of that branch only. Descendants keep their IDs, routes and states. |
| “TL-003 requires TL-004.” | Records a dependency. Closing TL-004 keeps the link. |
| “Show the decisions on TL-003.” | Reads the saved section without inspecting project code or resuming. |
| “List bugs or features tagged auth and mobile.” | Matches either type and both tags, including closed tasks. |
| “Show the tree under TL-002 and summarize its descendants.” | Shows nested tasks and counts by state and closure reason. |
| “Check the task-ledger registry.” | Reports coverage, invalid files, conflicts, broken links, cycles and legacy entries without repairs. |

Use Scope to record boundaries. Checkboxes record steps and never prove acceptance.
A parent keeps its own state. Ask to close just the parent or the whole branch. Identify any pending
material checks you explicitly accept. The agent groups pending material checks into a single
question. Unchecked steps alone do not require acceptance. You can report completion, cancellation, duplication or
replacement when closing. A plain close needs no outcome.

### Resume a draft

> "Resume TL-001."

The task file alone is enough. The agent reads it, checks code and docs, and asks only what is still open.

### Duplicate

When a new report looks like an existing task, the agent explains what matches and what differs and asks.
It never merges on its own. Once you confirm, the new information goes into the main task with its source,
and an existing secondary task gets `duplicate_of: TL-001` and retains its original state. Inverse links are never
written; `list` derives them.

### Impact analysis

> "tl-impact TL-001"

You get `Evidence`, `Hypotheses`, and `Not verified` in chat; no file changes. With the
[impact subagent](#impact-subagent) installed, the analysis runs there and you get the same report.
When a task becomes `ready` and touches something used elsewhere, several flows or a migration,
`tl-task` suggests `tl-impact` in one line with the reason. It never runs it on its own. To keep a report:

> "Save that analysis for TL-001."

An explicit first save writes `impact.md` immediately through `tl-task`. You can also ask to
analyze and save together. Reanalysis alone preserves the old report. Saving different content
requires confirmation unless you explicitly request replacement. Confirm proposed ledger changes
separately in the same conversation. Project files remain untouched. The task keeps one reference:

```yaml
  - kind: impact
    target: impact.md
```

### Export

> "Export TL-001 for the tracker."

You get one Markdown document with Title, Main objective, and Description starting with an Overview.
Additions such as reproduction steps or acceptance criteria depend on what makes the task actionable.
For Jira, paste the title into Title/Summary and the objective plus description into Description.

Export one task at a time. Relevant scope and essential confirmed parent context travel with the
task. Ask explicitly for a checklist or a brief summary of a parent’s children.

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

Per-type `ready` rules (bug to investigate vs to fix, feature, task, research) are in
[task-contract.md](./skills/tl-task/references/task-contract.md#ready-rules). `blocked_by` never changes the
status. Reopening keeps the same ID and moves the previous closure to `history.md`.

## What it does not do

- Write to or sync with trackers; export is manual text.
- Run tests or reviews, or open or merge PRs.
- Invoke other harnesses; point them at a `task.md` instead.
- Semantic search, automatic duplicate merging, or `priority`.
- Use Git beyond local, read-only lookups when they help; never `fetch`.
