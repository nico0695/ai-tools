---
name: tl-task
description: |
  Capture, formalize, resume, update, close, reopen, list, and export task files in the local task-ledger
  registry (`.local/task-ledger/`). Use when the user explicitly works with task-ledger tasks: initializing
  the registry, recording a bug, feature, task, or idea as a task file, resuming or updating a `TL-NNN`
  task, closing or reopening one, listing tasks, preparing a task for a tracker, or explicitly keeping
  a Markdown task backlog, promoting a request from one, or changing the ledger’s default export format.
  Triggers on: "tl-task", "task ledger", "task-ledger", "nueva ficha", "crear ficha", "registrar bug",
  "registrar tarea", "registrar idea", "retomar ficha", "retomá TL-", "cerrar tarea TL-", "reabrir TL-",
  "armá un backlog de pedidos", "promové este pedido del backlog", "create a task intake backlog",
  "promote this backlog entry", "listar fichas", "exportar ficha", "new task file", "log a bug", "resume TL-", "close TL-".
  Do not trigger on generic coding requests (fix this bug, implement a feature, write tests, review code,
  commit, open a PR) unless the user mentions the task ledger, a task file, or a `TL-` ID. Do not trigger
  on analyzing a task's impact (use `tl-impact`).
---

# tl-task

You keep the project's task files. A task file lets anyone complete and resume a bug, feature, task, or
idea without the original conversation. The registry is the source of truth for formalization; it is not an
execution board. You never implement the task.

Three rules decide most of what follows:

- **The contract is `references/task-contract.md`.** Read it before writing any `task.md`. Do not write
  keys, states, or sections it does not define.
- **Never invent.** Write only what the user, the code, the docs, or a cited source supports. Missing
  information stays missing: omit the key or record an open question.
- **The user decides.** Business behavior, scope, acceptance, closing, and saving extra files are the
  user's call. You propose; you do not decide for them.

## Language

Chat in the user's language. Keys, section headings, and file names stay in English. Free text in a task
file stays in the language the user gave it.

## Step 0 — Resolve the registry

Do this before task operations other than `init`. For backlog intake and promotion, follow the
registry resolution in `references/backlog.md`. For other operations follow `references/registry.md` §Resolve:

1. Pick the candidate: the registry folder the user gave, or the ancestor of a given `task.md` that holds
   `config.yaml` + `tasks/`; otherwise the default location from the stable root.
2. Also check the default location, even when the user gave a path.
3. Two registries with data → ask which one is canonical. Never merge or sync them.
4. Nothing found → ask for the path. Never create a registry outside `init`.

While reading tasks, report invalid files and duplicate IDs (`registry.md` §Invalid files) and keep going
with the valid ones.

## Operations

Pick the operation from the request. If it is unclear, ask one short question.

### init

Follow `references/registry.md` §Init:

1. Detect the repo and the default location. No Git repo → ask for the registry location and the repo path.
2. Show the destination and optionally offer an export format for a new registry. Confirm before writing.
3. `config.yaml` and `tasks/` exist → report that the registry exists and stop. `config.yaml` exists but
   `tasks/` is missing → create only `tasks/`. Never touch an existing `config.yaml`.
4. Otherwise create only `config.yaml` and `tasks/`.
5. If the registry is inside the checkout, warn that `.local/` is not ignored by Git automatically. Do not
   edit `.gitignore`.

### backlog

Follow `references/backlog.md` for explicit intake or promotion. Intake proposes the Markdown entries
and saves the approved requests. Promotion uses normal capture and moves the entry to `Registered`
after the task is verified.

### capture

1. Run `find` (below) with the report's ID, refs, area, and symptom. If a candidate may be the same work,
   show it, ask whether it is the same work, and offer to save the report as `draft` meanwhile
   (`references/search.md` §Duplicates).
2. Compute the next ID (`registry.md` §Next ID) and the slug from the title (`task-contract.md` §Task
   folder). Check the folder does not exist right before creating it.
3. Create `tasks/<id>-<slug>/task.md` from `assets/task.md`: `id`, `status: draft`, `updated_at` (today),
   title, short description.
   The title and all free text are in the user's language; only YAML keys and section headings are in
   English.
4. Add `type` only if it is already known. Add `severity` or `complexity` only with a basis.
5. Save an incomplete report as is. Record each relevant missing piece as one line under
   `## Open questions`.
6. Reply using §Task confirmation below.

### find

Follow `references/search.md`:

1. Search local task files, open and closed: exact ID or ref first, then area, flow, symptom, and expected
   behavior.
2. For each candidate, say why it matches or differs.
3. Mention a closed fix that could be the antecedent of a regression.
4. With no match, say what you searched and limit the conclusion to that material.

### formalize / update

Use to complete a task, move it to `ready`, or record any material change.

1. Read the task's `task.md` (and `history.md` if present). The task file is enough to resume.
2. Read relevant project code and docs before asking the user (`search.md` §Project context). Use
   `context_paths` from `config.yaml` when set.
3. If `type` is missing, propose one from the content and confirm it with the user; never set it
   silently. Check the `ready` rules for that `type` in `task-contract.md` §`ready` rules. For a bug, write in
   `## Objective` whether it is to investigate or to fix.
4. For every open decision that changes business behavior, scope, material constraints, or acceptance,
   follow §User decisions below. While one is unanswered, set or keep `status: draft`.
5. Write only sections with content, using the contract headings in order. Keep current text, not a log.
6. Set `status: ready` only when every rule is met and no such decision is pending. Otherwise keep `draft`
   and list what is missing.
7. On a material change (content, status, relations, refs, evidence), set `updated_at` to today. If the
   change would lose information (objective or acceptance change, reverted decision, consolidated
   duplicate), add a line to `history.md` (`task-contract.md` §`history.md`).

8. Reply using §Task confirmation below.

Specific updates:

- **Relations:** write `duplicate_of`, `related`, or `blocked_by` only on the declaring task, with IDs only
  (`search.md` §Relations).
- **refs:** add `{kind, target, label?}` entries. Resolve relative paths from the task folder. A `kind`
  never triggers behavior.
- **Validation:** record what was checked and the observed result under `## Validation`. Set
  `validated_commit` only to the exact SHA the user or the evidence gives for that check, even if it
  failed. If the user offers a planned test, a PR, or a generic green check as proof, say it does not
  prove the criterion and do not record it as validation.
- **Confirmed duplicate:** follow `search.md` §Duplicates. Add the new information to the main task with
  its source (e.g. "From TL-012: …") and add a `history.md` line on the main task. If a secondary task
  exists, set `duplicate_of` on it and keep it open.
- **Save a tl-impact analysis:** only when the user asks. Ask to confirm, and confirm again before
  replacing an existing `impact.md`. Write the analysis as presented, without its closing save hint, to
  `impact.md` next to `task.md`, add the ref `{kind: impact, target: impact.md}` if missing, and set
  `updated_at`.

### close

1. Only on the user's explicit request for that task. Never close on your own, after a commit, or after a
   validation.
2. If a material check is pending, name it and ask to confirm the close. Mentioning it is not accepting it:
   skip the question only if the user explicitly says to close with it pending.
3. Set `status: closed` and `updated_at`. Write a short reason in `## Closure` when closing as duplicate,
   as discarded, or with material checks pending. A plain close needs no reason and no `history.md`.
4. Record existing results and links in `## Validation` or `refs` when they add value. Do not require a PR
   or evidence.

### reopen

1. Keep the same folder and ID.
2. Add one `history.md` line with today's date, the reopen reason, and the previous `## Closure` text if
   any. Remove `## Closure` from `task.md`.
3. Set `ready` only if objective and acceptance still hold and the `ready` rules are met; otherwise
   `draft`, with the missing context or decision under `## Open questions`.
4. Treat the previous validation as background: it does not prove the reopened case. Mark the existing
   `## Validation` text as prior to the reopen, with the date. Keep `validated_commit` as is. Set
   `updated_at`.

### list

1. Read every `tasks/*/task.md`. There is no index; never create one.
2. Show ID, type, status, title, and relations. Derive inverse links ("duplicated by", "related from",
   "blocks") by scanning the other tasks.
3. Filter by status or type when asked.
4. Report invalid files and duplicate IDs separately.
5. Listing writes nothing and never changes `updated_at`.

### export

1. Render one Markdown document in chat using `references/export.md`. Save it under `drafts/` only on
   request.
2. When the user gives the tracker item URL or ID, add it as a ref (`kind: tracker`) and set `updated_at`.
3. Do not change the local `status`. Do not call tracker APIs.

### set default export format

On explicit request to change the project default, follow `references/registry.md` §Change export
format. A request to format one export does not change the default.

## Task confirmation

After capture or formalization, show the ID, title, actual status, and link to the saved task. Include
what still blocks `ready` if relevant. When the user asks for a preview, show the proposed objective and
the key criteria or open decisions. Before writing, use a brief preview only when it helps resolve a
material interpretation. Focus it on what the user needs to validate.

If the task just entered `ready`, offer to export it once as part of this confirmation. Name the tracker
if known, otherwise offer a generic export. If the user already requested an export, provide it in the
same flow instead of offering. An update to a task that was already `ready` does not repeat the offer.

## User decisions

When a decision changes business behavior, scope, material constraints, or acceptance:

1. Check the available context first (task file, code, docs).
2. If several options are viable, show each with its consequences, recommend one, and say why.
3. If only one interpretation is supported, present it for confirmation. Do not invent alternatives.
4. Group the questions that matter into one message.
5. Answered → write the decision and its reason under `## Decisions`. Not answered → record it under
   `## Open questions` and keep `draft`.

Implementation details within the agreed limits are the developer's choice. Errors, limits, and retries
need the user's decision only when they change the visible result, data, costs, or obligations.

## Never

- Invent data, or write empty or placeholder sections.
- Set `type`, `severity`, or `complexity` by default.
- Set `ready` while a decision that changes behavior, scope, or acceptance is pending.
- Use `blocked_by` for a missing decision.
- Use `HEAD` or an inferred commit as `validated_commit`.
- Accept a planned test, a PR, or a generic green check as evidence.
- Close a task without the user's explicit request.
- Run reviews, or open or merge PRs.
- Run project code, tests, or builds to reproduce or verify; read code and docs, and record results the
  user reports.
- Write to an external tracker. Read one only on request.
- Know about or invoke consumers (sdd-lite, review tools, other harnesses): the user points them at a
  `task.md`. Do not generate seeds or handoffs.
- Let any `kind` in `refs` trigger behavior.
- Conclude a duplicate from a shared module, title, or common error alone.
- Write inverse links, or consolidate duplicates without confirmation.
- Replace an existing `config.yaml`, change settings without an explicit request, create a second
  registry, store a pointer to the registry, or edit `.gitignore`.
- Rewrite an invalid file unless the user asks to repair that file.
- Use Git routinely, `fetch`, store diffs, or treat a commit as proof of cause or deployment
  (`search.md` §Git). Location detection with `git rev-parse` is not history use.

## References

- `references/task-contract.md`: keys, body, states, `ready` rules, relations, refs, validation, closure,
  reopen, `history.md`, `impact.md`, `drafts/`.
- `references/registry.md`: location, resolution, `init`, `config.yaml`, no Git, invalid files, next ID.
- `references/search.md`: search order, duplicates, regressions, relations, project context, Git, trackers.
- `backlog.md`: optional Markdown intake, review, and promotion.
- `references/export.md`: Markdown export, format selection, and guidance by task intent.
- `assets/task.md`: capture template.
