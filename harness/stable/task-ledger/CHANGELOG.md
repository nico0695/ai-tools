# Changelog — task-ledger

## Unreleased

- Task confirmation offers export when a task reaches `ready`. Tracker exports use a shared Markdown
  structure with optional `generic` or `jira` preferences per registry.
- Optional Markdown backlog intake with batch review and named lists under `backlog/`. Registered
  requests link to a task. Covered or explicitly rejected requests appear under `Resolved`.

## 0.1 — MVP

Date: 2026-12-08

First version, created directly in `stable/`.

- `tl-task`: init, capture, find, formalize/update, close, reopen, list, and export over a local registry
  (`.local/task-ledger/`) shared by all worktrees of a project.
- `tl-impact`: read-only impact analysis of one task (evidence, hypotheses, not verified); saved as
  `impact.md` only through `tl-task`.
- Task contract in `skills/tl-task/references/task-contract.md`: states `draft`/`ready`/`closed`, per-type
  `ready` rules, relations, `refs`, validation, closure, reopen, `history.md`.
- Installed with `./install.sh harness --project PATH --items task-ledger` (only the two skill folders) or by
  copying them by hand; no wrapper, tracker sync, or `priority`.
