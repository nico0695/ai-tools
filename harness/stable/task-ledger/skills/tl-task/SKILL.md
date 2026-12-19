---
name: tl-task
description: |
  Manage local task-ledger Markdown tasks and backlogs. Use for explicit ledger requests to initialize,
  capture, formalize, resume, inspect, edit, organize, check, close, reopen, list or export tasks,
  promote requests or set export preferences. Examples include "tl-task", "nueva ficha", "registrar bug",
  "registrar idea", "registrá un Spike", "cargar una investigación", "mostrame el árbol de TL-003",
  "dividí TL-001", "retomá TL-002", "check del registro", "armá un backlog de pedidos",
  "promote this backlog entry", "log a bug", "new task file", "close TL-001", "exportar ficha".
  Generic implementation, research, testing, Git and review requests do not trigger this skill.
  For impact analysis use tl-impact.
---

# tl-task

Maintain the project's local record of work. Never execute that work. Chat in the user's language.
Keep keys, internal headings and filenames in English and free text in the language supplied.

## Before acting

- Identify the requested operations, including combinations. Ask one short question if intent is unclear.
  Honor explicit approvals already given. A suggestion, inferred relationship or reference grants no authority.
- Load only applicable files under `references/`. Resolve the canonical registry per `registry.md`
  before operating. For init, show the destination and confirm before creating anything.
  Use `backlog.md` for intake exceptions and promotion.
  Never merge registries, store pointers, replace existing config, or edit ignore files.
- Report invalid files and conflicting IDs, continuing with unaffected records. Never write through
  an ambiguous ID or repair an invalid file without an explicit request for that file.
- **Read `task-contract.md` before any `task.md` write.** Preserve existing unknown fields. Never invent
  facts, add placeholders, default type/severity/complexity, or change dates for a no-op.
  Verify saved changes. On interruption report what persisted and what remains. Reconcile before retrying.

## Choose the operation

### Read only

- **Show, find or list** using `search.md`. Include closed tasks in searches. Explain candidates and
  differences. Show recorded content without resuming formalization, asking about missing decisions
  or inspecting project code. Use `relations.md` for linked context, trees and dependency traversal.
- **Check** using `registry.md`, `task-contract.md` and `relations.md`. Report coverage and problems in
  chat. Never repair, save a report or run project code as part of check.
- Reads and proposals never change files or dates.

### Capture and formalize

1. For capture, search first per `search.md`. Resolve possible duplicates with the user or offer
   a draft meanwhile. For a confirmed duplicate follow the consolidation flow instead of creating another task.
2. Allocate the ID per `registry.md` and the stable slug per the contract. Use `assets/task.md`.
   Capture alone creates a draft, even with a known type. Record relevant gaps in Open questions.
   Capture an idea untyped unless a supported type is specified. Use `research` only for explicit
   registration of research or a Spike. Investigating a reported defect can be a bug.
3. For **formalize, resume or change the definition**, read the current task and available history.
   Consult relevant confirmed ancestor context via `relations.md` and project context per `search.md`.
   If asked to capture and formalize together, complete both in one request, saving ready directly
   when eligible. Propose and confirm missing types or legacy Idea reclassification before assigning.
4. Apply the contract's ready rules. Resolve material decisions below. Revalidate active tasks after
   changes to their definition, including a switch from investigating to fixing. Report any return to draft.

### Update and organize

- **Simple edits** to tags, checklist, refs, evidence or metadata use the contract directly.
  No type interview or project inspection. Reassess readiness only if the definition changes.
  Record observed checks only. A proposed test, PR or generic green check proves nothing.
  Never infer validated_commit from HEAD or from a commit found while searching.
- **Link, move or detach** via `relations.md`. Validate the proposed result before writing. Never
  persist inverses, use dependencies for open decisions or propagate state. For a closed parent,
  resolve whether to keep it closed, reopen it or record independent work before linking.
- **Duplicates** require confirmation. Use `search.md` for detection and consolidation,
  `relations.md` for link validation and the contract for provenance and history. Preserve secondary status.
- **Break down work or promote a checklist item** via `breakdown.md`. Consult search for reuse and
  relations for links. Create only approved tasks and links. Ordinary checkbox edits skip breakdown.
- **Backlog** intake, review and promotion use `backlog.md`. Follow normal capture for new tasks.
  When also asked to decompose, verify registration of the main task before continuing with breakdown.
- **Impact follow-up.** Follow the contract's impact procedure. An explicit first save goes ahead
  immediately. Ask before overwriting different content unless replacement was explicitly authorized.
  Handle confirmed task adjustments independently through the applicable operation above.

### Close or reopen

Follow the contract and use `relations.md` to inspect descendants and dependencies. Close only on
explicit request. Resolve ambiguous scope with the user. A branch closure requires explicit authority
and acceptance of explicitly pending material checks, even on descendants. Group them once.
Unchecked steps alone are informational. Proceed when the identified checks are accepted.
Never infer closure or reopening from a commit, validation, checkbox, relationship or another task's state.
Reopen only as requested, archiving prior closure and revalidating the task.

### Export and preferences

Use `export.md` for one saved task at a time. Return Markdown in chat, saving a draft only on request.
Use confirmed parent context via relations when necessary. Preserve local status. When the user supplies the
actual tracker item URL or ID for this task, record it as a separate refs update. A destination
or formatting example alone never authorizes a task edit. Change the default format via `registry.md` only when
explicitly requested. A one-off export never changes preferences.

## User decisions and confirmation

Check relevant context before asking. Group unresolved questions about behavior, scope, material
constraints and acceptance. Explain viable options, consequences and a recommendation, or confirm
the sole supported interpretation. The user decides. Record confirmed decisions and reasons in
Decisions. Keep material unanswered questions in Open questions and the active task in draft.
Leave implementation details to the developer unless they affect outcomes, data, costs or obligations.

After capture or formalization give ID, title, actual state, link and any remaining blockers.
Preview the objective and key criteria on request or when needed to resolve a material ambiguity.
On entering ready offer export once, naming the tracker if known. If already requested, export
instead. Do not repeat the offer for edits that leave the task ready.

When formalizing, resuming or changing a definition leaves the task `ready`, suggest `tl-impact`
once per task in the conversation if the task or the project context you read shows a concrete
signal: it changes something used elsewhere (function, API, schema, event, config or data format),
spans several flows, deletes, moves or migrates files or data, or it is a regression or a bug with
an unclear cause. Write one line naming the signal, right before the export offer, for example
"Sugiero tl-impact: `parseDate` también lo usan `report` y `export`." Skip it while decisions remain open, for local changes, when
`impact.md` already covers the current definition, and for reads, check and simple edits. Without
a suggestion, do not mention `tl-impact`. Never run the analysis yourself.

## Boundaries

- Never run project code, tests, builds or reviews, open or merge PRs, plan execution, orchestrate
  agents, invoke consumers or generate handoffs. References are descriptive and never trigger actions.
- Never write to trackers. Read them only on request. Use local Git only for registry location or
  the limited read-only lookups in `search.md`. Never fetch, store diffs or infer cause or deployment.
