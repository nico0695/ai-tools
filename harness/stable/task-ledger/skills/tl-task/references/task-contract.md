# Task contract

Read this contract before writing any `task.md`. Use [registry.md](registry.md) for the canonical shared
registry, configuration, structural validation, and ID allocation. Use [search.md](search.md) for project
context and duplicate consolidation and [relations.md](relations.md) for link validation and traversal.

## Task folder

```text
tasks/<id>-<slug>/
  task.md      # the only required file
  history.md   # only for the events specified below
  impact.md    # only when the user asked to keep a tl-impact analysis
  drafts/      # only when the user asked to keep a draft (e.g. an export text)
```

- Use `TL-` plus a sequential number padded to at least three digits (`TL-001`, `TL-1000`). Include
  invalid TL folders when finding the highest number. Recheck the ID immediately before creation and
  recompute on collision. This check does not reserve the ID across worktrees.
- Generate the slug from the initial title in kebab-case ASCII, up to 40 characters. Keep the ID and
  folder path through title changes, moves in the hierarchy, closure, and reopening.
- Derive lists and inverse links from task files. Keep the canonical registry shared across worktrees.

## `task.md` frontmatter

| Key | Required | Values |
|---|---|---|
| `id` | yes | `TL-` followed by at least three digits, matching the folder prefix |
| `type` | for `ready` | `task` · `feature` · `bug` · `research` · `idea` (legacy only) |
| `status` | yes | `draft` · `ready` · `closed` |
| `severity` | no | `low` · `medium` · `high` |
| `complexity` | no | `low` · `medium` · `high` |
| `updated_at` | yes | local date `YYYY-MM-DD` |
| `parent` | no | one task ID in the same registry, stored on the child |
| `duplicate_of` | no | one main task ID |
| `related` | no | list of task IDs |
| `blocked_by` | no | list of task IDs |
| `tags` | no | list of unique lowercase strings with no leading `#` |
| `refs` | no | list of `{kind, target, label?}` |
| `validated_commit` | no | exact SHA of the last check tied to a commit |
| `closure_reason` | no | `completed` · `cancelled` · `duplicate` · `superseded`, only when `closed` |

- Omit empty optional keys. Preserve unknown keys already present and only add keys defined here.
  Set `type`, `severity`, and `complexity` only when supported by the available information.
  A requirement can define a feature or an acceptance condition. Use `parent` for hierarchy,
  without adding requirement, epic or subtask types.
- Store task relations as IDs on the declaring task and derive their inverses. Keep paths and URLs in
  `refs`. Use [relations.md](relations.md) to create, validate, remove, and read links.
- Add or remove tags on request. Normalize requested tags to lowercase, strip the leading `#`, and
  deduplicate (`#Auth` and `auth` both map to `auth`). Omit `tags` when the last tag is removed.
  Assign tags only as requested, independently of backlog text, parents, and affected files.
  Quote YAML strings such as `"true"` or `"123"` that could otherwise parse as other types.

A draft child of an existing `TL-003` can have tags before it has a type.

```markdown
---
id: TL-007
status: draft
updated_at: 2026-12-13
parent: TL-003
tags: [auth, users]
---

# Account recovery

Let users recover access from the sign-in form.

## Open questions

- How long should the recovery link remain valid?
```

## Body

Start with a `#` title and a short description. Include only the `##` sections with content, in this order.
Use the English headings and keys below. Keep free text in the language the user supplied.

| Heading | Content |
|---|---|
| `Objective` | Concrete goal. State whether a bug is being investigated or fixed. |
| `Scope` | Relevant limits and exclusions. Keep the structure as simple as the content allows. |
| `Acceptance` | Additional observable outcomes, without repeating an already checkable result. |
| `Checklist` | Internal steps as Markdown checkboxes. |
| `Open questions` | Missing information and decisions. |
| `Decisions` | Confirmed decisions and their reasons. |
| `Validation` | Checks performed and observed results. |
| `Closure` | Context for the current closure. |

Keep the current definition in the task body and use history when replacing information that still matters.

### Checklist

Use `- [ ]` and `- [x]` for internal steps. Apply requested or approved additions, edits, removals, moves,
checks, and unchecks. Omit the section when empty. Checkboxes have no task IDs or dependencies, and checking
them does not validate acceptance or change task status. For promotion to a child, follow
[breakdown.md](breakdown.md).

## Capture

Simple capture uses [assets/task.md](../assets/task.md) with `id`, `status: draft`, `updated_at`, a title,
and a short description. Add a type if already known. Save incomplete reports as provided and record
relevant open questions. A request to record an idea can create an untyped draft.

When the user requests capture and formalization together, apply the ready rules before saving. Create the
task directly in `ready` when those rules are met. When a type is missing during formalization, propose it
and confirm before assigning it. Review relevant known context and group material questions before asking.

## States

- `draft` records a new or incomplete definition, including unresolved decisions under `## Open questions`.
- `ready` records a defined, checkable task. Evidence and execution dependencies remain separate.
- `closed` marks the work inactive on explicit request. Record validation separately.

Each task has its own state. A parent's readiness is independent of its children's states. Report
completion of the last child without automatically closing the parent. If a child's open question affects
the parent's scope, propose reviewing the parent. Use `blocked_by` for execution dependencies and
`## Open questions` for decisions.

### `ready` rules

Require a supported type, a concrete objective, an observable check, and any limits that affect acceptance.
Keep the task in `draft` while a decision about behavior, scope, material constraints, or acceptance is
pending.

| Type | Additionally needs |
|---|---|
| `task` | Technical or operational deliverable, reason, verification, and behavior to preserve when relevant. |
| `feature` | Capability or outcome, affected user or flow, and observable acceptance. |
| `bug` (investigate) | Observed defect, what to clarify, and what to deliver. |
| `bug` (fix) | Observed and expected behavior and how to verify. Include environment, version, or reproduction if needed to distinguish or verify the case. Root cause is optional. |
| `research` | Question or objective, bounded scope, expected result, and observable evidence or completion criterion. Record any supplied timebox, alternatives, or constraints. |

Use `research` only on an explicit request to record a research task, investigation, or Spike.
Investigating an observed defect can be the objective of a `bug`. When a bug moves from investigation to
fixing, update the objective and acceptance and revalidate.

Legacy `idea` records remain readable, searchable, listable, exportable, and eligible for closure with
their existing type. Confirm reclassification before formalizing an Idea again. Reopening an Idea without
reclassification returns it to `draft`. Preserve existing Idea records without bulk conversion.

### Updates and `updated_at`

Apply simple metadata, tag, reference, link, or checklist edits without starting formalization. When an
edit changes the definition of active work, reapply the ready rules. If it loses readiness, return it to
`draft`, record what needs to be resolved, and report the change. Checklist promotion requires revalidation
only if it changes the definition of the work.

Set the local date on creation and on material changes to the edited task's content, metadata, state, links,
references, or evidence. Derived links require no edits to other task files. Reads, rejected edits, and
retries that make no material change leave dates unchanged.

## `refs`

- Each entry has a descriptive `kind`, the original path, URL or supplied tracker ID as `target`, and an optional `label`.
- Resolve relative paths from the folder containing `task.md`. For example, `target: impact.md` points to
  the file next to the task. Keep URLs as supplied.
- Point to originals in `refs` without copying sources or saving diffs. A `kind` such as `tracker`,
  `impact`, or `doc` is descriptive and never triggers actions.
- A ref is a source the task depends on that the code does not show by itself: a design, tracker
  item, backlog entry, `impact.md`, or a doc or ADR holding a rule or decision the task relies on.
  Name code files, functions and flows in the body where they matter, not in `refs`; cite a code folder
  only when the task depends on that area as a whole. Never add a ref to a file the task deletes,
  moves or renames.
- Keep a label to a few words (at most eight) that name the source; a backlog entry keeps its title.
  Facts, values and current behavior go in the body.
- Write each entry you add on one line, such as `- {kind: doc, target: ../../docs/adr/0003-cents.md, label: ADR 0003}`,
  even when other entries or tasks use the multi-line layout; leave those entries as they are. Quote a
  value that contains a comma, `#`, brackets or braces.

## Validation

- Record what was checked and the observed result in `## Validation`. Add method, version, source, or
  limits when relevant. A planned test, PR, generic green check, or commit found in Git does not prove a
  criterion. Record evidence already available without running the project, tests, builds, or reviews.
- Set `validated_commit` to the exact SHA of the last performed check tied to a commit, even if it failed.
  Never use an inferred SHA or default to `HEAD`.
- Preserve previous evidence as background when criteria or relevant code change.

## Closure

1. Close tasks in `draft` or `ready` only on explicit request. For a parent, use
   [relations.md](relations.md) to identify all open descendants at any depth, including under closed
   descendants. Report gaps in traversal. If the scope is ambiguous, resolve whether to close just the
   parent or the branch, detach or reassign children, or cancel. Closing the branch requires explicit
   authorization.
2. Report open dependencies and unchecked steps without blocking closure. Preserve links and checkboxes.
   Treat a check as material and pending only when the record or user explicitly establishes both facts,
   in any section. An unchecked “Review contrast”, an acceptance criterion or missing evidence alone
   does not establish this. Never infer successful validation from closure.
   Group all such checks across the selected branch into one request, separate from informational
   items. Ask only about checks the user has not already accepted leaving pending. A mention alone
   is insufficient. A clear yes to the grouped question covers the named checks. Once accepted, proceed
   without asking about the same items again unless new material information changes the scope.
3. Validate the authorized scope before writing. Set `status: closed` and the date for each task actually
   closed. Verify each saved task and report any partial results. On retry, reconcile observed results
   before writing and only apply outstanding authorized changes.
4. Record existing results and links when useful. Closing needs neither a PR nor evidence and triggers
   no tests, reviews, PR operations, or changes to an external tracker.

Write `closure_reason` only when the user reports a clear outcome. Use `completed` for an achieved
objective, `cancelled` for abandoned work, `duplicate` for work represented in another record, or
`superseded` for work replaced by another requirement or task. Explain cancellations, duplicates,
replacements, and material checks left pending in `## Closure`. A plain close may omit the reason and
section without creating history or asking for a reason.

For links under a closed parent follow [relations.md](relations.md) §Hierarchy.

## Reopen

1. Reopen a closed task on explicit request. Keep its ID, path, relations, tags, and checklist. Leave other
   records in their current states.
2. Record the reopening in `history.md` with the date, any supplied reason, and the previous
   `closure_reason` and `## Closure` text when present. Verify the history entry before removing the old
   closure metadata and section from `task.md`. If interrupted, check the saved entry and task before
   retrying. Reconcile an ambiguous history entry before appending another.
3. Revalidate using the ready rules. Set `ready` if the objective and acceptance still hold and all
   conditions are met. Otherwise set `draft` and record the missing context or decision. Reopening a legacy
   Idea without a confirmed reclassification leaves it in `draft`.
4. Mark existing validation as prior to reopening with the reopen date. Retain the evidence, its dates,
   links, and `validated_commit`. Update `updated_at` and verify the saved task.

## `history.md`

Add a dated line on reopening, reversal of a decision, consolidation of a confirmed duplicate, or a
material change that replaces relevant context, objective, or acceptance. Keep entries in chronological
order in the user's language.

```markdown
- YYYY-MM-DD — <change> — <reason>
```

Keep the information that would otherwise be lost and avoid copying earlier versions of the task.

## `impact.md` and `drafts/`

For an explicit save request, identify the task and the presented analysis. Resolve any ambiguity
before writing. Keep only the report from `tl-impact` Step 4, excluding offers and proposed edits.

1. Check the destination immediately before writing. A first save is already authorized, including
   “analyze and save”. An identical report needs no rewrite. If different content exists, keep both
   files unchanged and ask before replacing unless the user explicitly authorized replacement.
   Recheck if the file changed after approval. A new analysis alone never authorizes a save.
2. Write and verify the authorized report beside the task. Maintain a single
   `{kind: impact, target: impact.md}` in `refs`. Preserve unrelated references and status.
   Update `updated_at` only for material changes to the report or reference. Verify both files.
   On partial failure report what persisted and reconcile the reference on retry.
3. Saving the report never approves separate task edits. Apply only requested or confirmed ledger
   changes through the ordinary update rules, including readiness and history when appropriate.

- `drafts/` exists only when the user asks to keep a draft, such as an export text.

## `severity` and `complexity`

- Independent; omit when they add nothing or there is no basis to estimate them.
- `severity`: impact of the problem, mainly for bugs (who is affected, what it prevents, whether data is at
  risk).
- `complexity`: estimated difficulty of the defined work, not hours. May be revised. For an investigation it
  measures investigating, not the eventual fix.
- No automatic mapping to tracker fields.
