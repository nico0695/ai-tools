# Changelog — task-ledger

## Unreleased

### 0.2 in preparation

- `tl-impact` delegates to an optional `tl-impact-reader` subagent. Templates for Claude Code,
  opencode and Codex live in `agents/`, are copied by hand and inherit the session model.
- A task that becomes `ready` gets a one-line `tl-impact` suggestion when a concrete signal shows
  wider impact. Without a signal it is not mentioned.
- `refs` hold sources the code does not show by itself (designs, trackers, backlog, `impact.md`, docs
  or ADRs). Formalization names code files in the body, keeps labels to a few words and writes new
  entries on one line. Existing entries are left as they are.
- Evals: added the `compat` suite (C1–C5) across the three agents with script checks. The index is
  now `evals/README.md`, the regression rules are in `evals/protocol.md` and approved results are in
  `evals/results.md`.

- Group pending material checks when closing a branch. Unchecked steps alone stay informational.
- Support explicit first saves and confirmed ledger adjustments during impact analysis via tl-task.
  Protect existing reports from unintended replacement and cite task facts by heading.

- Added optional parent, tags, closure reason, Scope and Checklist. Capture stays minimal.
- Explicit Research and Spike requests use research. Existing ideas remain compatible without migration.
- Added assisted breakdown, recoverable checklist promotion, partial backlog promotion, branch closure
  and relationship validation. Reopening archives the previous outcome.
- Added read-only queries, filters, tree and dependency views and registry integrity checks.
  Individual exports support scope, research, essential parent context and optional checklists.

### Earlier changes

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
