# Task Ledger

[0.2 in development](./CHANGELOG.md) · [User guide](./USER-GUIDE.md) · [Guía rápida en español](./USER_GUIDE_ES.md)

Task Ledger keeps project work in local Markdown files. Capture a short request now and
resume it later by ID. Each task carries its current scope, decisions and evidence across
conversations and worktrees.

- **`tl-task`** records and organizes work. Ask it to formalize a bug, split a feature,
  find dependencies or prepare a Markdown export for a tracker.
- **`tl-impact`** examines one task against the project and reports likely effects in chat.
  You can ask `tl-task` to save the analysis or apply an agreed change to the task.

Both skills leave project code untouched. They do not execute tasks, run tests or reviews,
write to Git, manage PRs or update external trackers.

## Supported agents

| Agent | Skills folder | Optional `tl-impact-reader` subagent | Read-only enforced by the agent |
|---|---|---|---|
| Claude Code | `.claude/skills/` | `agents/claude/` → `.claude/agents/` | Yes |
| opencode | `.agents/skills/` or `.claude/skills/` | `agents/opencode/` → `.opencode/agents/` | Yes |
| Codex | `.agents/skills/` | `agents/codex/` → `.codex/agents/` | No, skill rules only |

The subagent runs `tl-impact` in its own context and inherits the session model unless you set one.
Without it, the analysis runs in the conversation. Tested combinations are in
[evals/results.md](./evals/results.md).

## Where to start

| I want to… | Read |
|---|---|
| Install the skills and create my first task | [First run and examples](./USER-GUIDE.md#install) |
| Run impact analysis in its own context or with another model | [Impact subagent](./USER-GUIDE.md#impact-subagent) |
| Understand the registry and who writes each file | [Architecture](./docs/architecture.md) |
| Follow a request through capture, breakdown and closure | [Task flow](./docs/flow.md) |
| Check when the agent asks, stops or writes | [Operation guards](./docs/flow.md#operation-guards) |
| Validate a change to the harness | [Evals](./evals/README.md) |
