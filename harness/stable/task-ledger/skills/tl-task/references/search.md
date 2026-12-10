# Search, duplicates, and context

How to find related tasks, handle duplicates and relations, and gather project context. Keys and relation
rules are defined in `task-contract.md`.

## Search order

Search only the local registry first, open and closed tasks alike (skip invalid files, see `registry.md`).

1. **Exact match:** task ID (`TL-012`), or an exact ref (tracker URL or ID, file path) found in `refs` or
   in the text.
2. **Content match:** area or module, flow, symptom (observed behavior, error text), and expected behavior.
   Read titles, descriptions, `## Objective`, and `## Acceptance`.

Use plain text search over `tasks/*/task.md`. No semantic search and no embeddings.

## Explain each candidate

For every candidate you show, state in one or two lines:

- what matches (same flow, same symptom, same expected behavior, same ref)
- what differs (other flow, other environment, other expected behavior, different trigger)
- its status (`draft`, `ready`, `closed`)

A shared module, a similar title, or a common error message alone does not make a duplicate. Say so when
that is all a candidate shares.

## Regression antecedents

A closed task that fixed the same flow or symptom may be the antecedent of a regression. Mention it as an
antecedent, with its ID and what it fixed. Do not reopen it or assume the cause: the user decides whether
to reopen it or capture a new task linked with `related`.

## No match

When nothing matches, state what you searched (registry path, open and closed tasks, terms used, and any
code, docs, or Git you consulted) and limit the conclusion to that material: "No task in this registry
matches X", never "this has never been reported".

## Duplicates

1. **Confirm first.** Show the candidate, explain the match, and ask the user whether it is the same work.
   Never consolidate on your own.
2. **Meanwhile:** the new report may be saved as an incomplete `draft` task so nothing is lost.
3. **Confirmed, no secondary task yet:** add the new information to the main task, marking its source
   (e.g. "Reported again by support on 2026-12-08: …" or "From the user's report: …"). Do not create a
   new task. Add a `history.md` line and set `updated_at` on the main task.
4. **Confirmed, a secondary task already exists:** keep its ID and folder. Add the new information to the
   main task with its source ("From TL-015: …"), set `duplicate_of: <main ID>` on the secondary task, and
   add a `history.md` line on the main task. Linking does not close the secondary task; close it only on
   the user's request (reason in `## Closure`).
5. **Not a duplicate:** keep both. Link with `related` only if one gives useful context to the other.

Never write the inverse link (no "duplicated by" key on the main task). Inverses are derived when listing.

## Relations

| Key | Use for | Not for |
|---|---|---|
| `duplicate_of` | the secondary task of a confirmed duplicate (one ID) | similar or overlapping tasks |
| `related` | useful context; an `idea` linked to the task that implements it | dependencies |
| `blocked_by` | a real execution dependency on another task | a missing user decision (record it under `## Open questions`) |

- Only task IDs, only on the declaring side. Paths and URLs go in `refs`, never in relations.
- `blocked_by` does not change `status` by itself.

## Project context

Before asking the user a question, check whether the project already answers it:

1. Read the code and docs relevant to the task's area or flow. Start with `context_paths` from
   `config.yaml` when set, then the code the task names.
2. Use what you find to fill facts (observed behavior, affected flow, current rule) and cite it with a
   ref (`kind: doc`) when the task depends on it: compute the path relative to the folder containing
   `task.md` (or use an absolute path). Do not copy content into the task.
3. Ask the user only what the code and docs do not answer, or what is a user decision (`SKILL.md` §User
   decisions).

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
- Record the exact ref (full or short SHA, tag) and what it shows, e.g. "`a1b2c3d` — trims email before
  login (src/auth.js)". Write it as a short line in the description or the relevant section. Never store
  a diff or copied code.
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
