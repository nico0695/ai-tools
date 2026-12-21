# Queries, duplicates, and context

Use `registry.md` §Invalid files for the task set and `relations.md` §Traverse for derived views. Query
results are read-only.

## Show

Open the saved task by ID or path. Show the requested fields, original text, sections, refs, or history.
Include relevant recorded task context when asked. Leave missing information visible, and mention
encountered inconsistencies. A query leaves formalization, project inspection, and edits for separate
requests.

## Search order

Search the local registry first, including open and closed tasks.

1. **Exact match:** task ID (`TL-012`), or an exact ref (tracker URL or ID, file path) found in `refs` or
   in the text.
2. **Content match:** area or module, flow, symptom (observed behavior, error text), and expected behavior.
   Search titles, descriptions, `## Objective`, `## Scope`, `## Acceptance` and tags.

Use plain text search over `tasks/*/task.md`. No semantic search and no embeddings.

## Explain each candidate

For every candidate you show, state in one or two lines:

- what matches (same flow, same symptom, same expected behavior, same ref)
- what differs (other flow, other environment, other expected behavior, different trigger)
- its status (`draft`, `ready`, `closed`)

Compare relevant parents, children and other relations when they help explain the match. Distinguish a
possible duplicate, an overlapping scope, a distinct child deliverable and shared context. A common title,
module, error, tag, or parent alone is insufficient to establish the same work.

## Regression antecedents

A closed task that fixed the same flow or symptom may be the antecedent of a regression. Mention it as an
antecedent, with its ID and what it fixed. Do not reopen it or assume the cause: the user decides whether
to reopen it or capture a new task linked with `related`.

## No match

When nothing matches, state what you searched (registry path, open and closed tasks, terms used, and any
other sources the operation called for). Limit the conclusion to that material.

## List and filter

Use a compact Markdown table with ID, type, state, title and relations. Sort numerically by ID and
include closed tasks by default. Adapt detail and ordering to the request. Report structural errors
and ID conflicts separately. Show broken links on the affected usable records.

- Filter on recorded fields, text and derived conditions such as roots, independence, duplicates or
  pending checklist items. Combine distinct criteria with AND and alternative values of an enum with
  OR. Match all requested tags by default or any of them when requested. Use the tag input rules in
  `task-contract.md` when interpreting tags in a query.
- Derive unique tags and task counts from the records, counting each task once per tag. A task without
  a `type` is unclassified. Show declared or inverse duplicate links and unchecked checklist items as
  requested.

## Views

- A root has no declared parent. An independent task has no parent and no children. Show a task with
  an unresolved parent as such. Check for children across the registry before filtering. Flag uncertain independence if coverage is incomplete.
- Show children, ancestors or a depth-limited tree as nested Markdown lists. Use root level one. When
  summarizing a branch, count unique descendants by state and closed descendants by `closure_reason`,
  including unspecified reasons. These counts describe recorded states. Omit completion percentages.
- Show both dependencies and dependents, direct by default and transitive on request. Use
  `relations.md` §Dependencies and §Traverse for states, traversal and unresolved links.
- Add Mermaid only when it clarifies the requested view. Include equivalent text for readers who
  cannot render it.

## Duplicates

1. **Confirm first.** Show the candidate, explain the match, and ask the user whether it is the same work.
   Never consolidate on your own.
2. **While deciding:** offer to save the new report as an incomplete `draft`. If the user decides the
   work is distinct, keep the records separate and propose an association if it adds useful context.
3. **Choose the main task.** If the proposed main task already points elsewhere, follow `duplicate_of`
   using `relations.md` §Traverse and propose the terminal main task for confirmation. Report and resolve
   any ambiguity or broken chain that prevents finding the main task. Check the intended link for cycles
   and validate all affected records before writing (`relations.md` §Validate changes).
4. **Consolidate and verify.** Add new information to the main task with its source, such as `From TL-015`
   or `From the user's report`, and record the consolidation in `history.md`. If there is a saved
   secondary, verify the main task first, then write `duplicate_of: <main ID>` on the secondary and
   verify it. Preserve the secondary's ID, path and status, including `closed`. Without a saved secondary,
   the operation writes only to the main task. Follow the contract if new information changes the
   definition of the main task.
5. **If interrupted:** report what was verified and what remains. On retry, check the source, text,
   history and link for work already done. Continue verified matches without duplicating entries or
   refreshing dates for unchanged tasks. Resolve ambiguous results before writing.

## Project context

During formalization or resume, check whether the project already answers a material question:

1. Read the code and docs relevant to the task's area or flow. Start with `context_paths` from
   `config.yaml` when set, then the code the task names.
2. Use what you find to fill facts (observed behavior, affected flow, current rule) in the body, naming
   the code files where they matter. Add a ref only for a doc or ADR the task relies on, never for a
   single code file (`task-contract.md` §refs): compute the path relative to the folder containing
   `task.md` (or use an absolute path). Do not copy content into the task.
3. Ask the user only what the code and docs do not answer, or what is a user decision (`SKILL.md` §User
   decisions and confirmation).

## Git (local, read-only)

Use local Git history only when it helps one of these:

- verify a previous fix
- narrow down a regression (when the behavior changed)
- corroborate a change the user mentions

Rules:

- Read-only commands only, such as `git log`, `git show`, `git blame`, `git rev-parse`. Never a command
  that writes.
- Never `git fetch`, `pull`, or any network operation, not even implicitly.
- Do not consult Git as a routine step of every search or update.
- Report the exact ref (full or short SHA, tag) and what it shows, e.g. "`a1b2c3d` — trims email before
  login (src/auth.js)". Keep findings in chat on read-only requests. Only during authorized updates or formalization
  may you record a short finding in the relevant section. Never store a diff or copied code.
- A Git finding goes in `validated_commit` only if it is the commit a check was run against, and in
  `refs` only as a path or URL.
- A commit alone does not prove the cause of a problem nor that it was deployed. Write it as what the
  commit changed, not as a conclusion.
- `validated_commit` follows `task-contract.md` §Validation; a commit found here is not a validation.

## External trackers

- Consult a tracker only when the user asks, and only to read.
- Never create, edit, comment on, or change the status of a tracker item.
- Record a tracker item only as a ref (`kind: tracker`) when the user gives its URL or ID.

## Out of scope

No semantic search, no automatic consolidation or merging of tasks, no sync with trackers, no index.
