# Task relations

| Key | Declaring task | Derived view |
|---|---|---|
| `parent` | Child | Children of the parent |
| `related` | Either endpoint | One association visible from both tasks |
| `blocked_by` | Task that needs another task's result | Tasks blocked by the prerequisite |
| `duplicate_of` | Secondary task | Duplicates of the main task |

Resolve all relation IDs within the canonical registry. Links to other resources belong in `refs`.
Derive inverse views by scanning task files. Store only the declaring fields above. Use `search.md`
§Duplicates to confirm and consolidate duplicates.

## Validate changes

1. Apply `registry.md` §Invalid files and read `task-contract.md` before editing. Use uniquely
   resolved, structurally valid records and check every affected file. Apply links that the user has
   authorized. Propose inferred links for approval.
2. Check the proposed result, including the combined effect of a batch. Reject multiple parents,
   self-links, and additions whose IDs are missing, ambiguous, structurally invalid, or in a different
   registry. A well-identified declaration with a broken destination may be removed explicitly from its
   declaring file. Keep each edited list free of duplicate IDs and omit it when empty.
3. Check cycles independently for `parent`, `blocked_by`, and `duplicate_of`. Follow the proposed
   directed links from each destination to see whether the source is reachable. Allow cycles among
   `related` associations. Flag existing problems in the affected traversal and stop if they prevent
   verification. Unrelated broken links and conflicts leave other operations available.
4. Warn when an edit creates a direct dependency between a parent and child, including when a hierarchy
   change makes an existing dependency direct. Write and verify only material changes. Repeating an
   edit whose result is already present leaves files and dates alone. If a batch is interrupted, report
   verified changes and remaining work. On retry, reread the affected records and reconcile ambiguous
   results before writing.

## Hierarchy

- **Create or link.** Create a child with `parent`, attach existing tasks, or create a parent to group
  existing tasks. For a new parent, validate the planned links and verify the saved parent before adding
  its ID to the children. Inspect relevant matches before creating a parent again after an interruption.
- **Move or detach.** Replace `parent` on the root of the moving branch, or remove it to make the task
  a root. A descendant cannot become its ancestor. Preserve the branch's existing IDs, folders,
  descendants, metadata, dependencies and other relations. Flag potentially stale internal references
  without rewriting them automatically.
- Any type or unclassified draft can be a parent or child. A new child leaves the parent file intact.
  Each task keeps its own state, tags, dependencies and acceptance. Read relevant confirmed objectives,
  scope, decisions and constraints from ancestors as needed.
- Count the root as level one. Warn when a new or moved branch reaches level four or deeper, including
  through its existing descendants. The warning leaves the operation authorized.
- Before creating or moving a child under a `closed` parent, point out the closure. Use the user's
  decision to keep the parent closed, explicitly reopen it, or keep the work independent. State changes
  stay local to the selected tasks.

## Associations

For an addition, resolve both endpoints and look for a declaration in either file. If absent, add it to
the declaring task only. A repeated request from either side is already satisfied. If both tasks
already declare the pair, show one association and report the redundancy in `check`. On explicit
unlink, verify the affected files and remove the pair from every file that declares it. Other edits
leave reciprocal declarations alone.

## Dependencies

Add a prerequisite ID to `blocked_by` only for an actual execution dependency. A suggested order or
an unanswered decision does not create one. Allow dependencies between branches. In views, show the
linked task's state, including `closed`. Closure alone says nothing about whether the required result
was delivered. Keep the link until explicitly removed. Dependencies alone leave status and eligibility
for `ready` unchanged.

## Traverse

Build the requested view from structurally valid, unambiguous task files. Use outgoing `parent` for
ancestors, its inverse for children and descendants, `blocked_by` and its inverse for dependencies,
and `duplicate_of` and its inverse for duplicate chains or groups. Treat `related` as undirected and
show each pair once.

Start from the requested task and respect any depth limit. Follow only uniquely resolved IDs. When an
edge points to a missing, invalid, ambiguous, or uninspected destination, show that edge and stop that
path. For directed walks, report a cycle when a task repeats on the current path and stop that path.
A task reached through two separate paths is counted once in a summary. Use visited IDs to keep an
undirected walk finite. Note incomplete coverage and continue through unaffected paths.

## Closing a branch

Traverse children through every level, including through closed intermediates. Return all open
descendants, their paths, direct prerequisites and any limits to coverage. If traversal is incomplete,
report the unresolved branches before applying a branch-wide change. Use `task-contract.md` §Closure
for scope, authorization and pending checks.
