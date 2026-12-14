# Task breakdown

Use this procedure to propose or apply a breakdown, or to turn a checklist item into a child.
For a simple checkbox edit, use `task-contract.md`.

## Propose a breakdown

Use the saved task and the relevant context the user provides, such as a conversation, report, or other
document. Preserve the source document. Propose a breakdown on request or when it helps formalize the task.

| Keep the work as | When it fits |
|---|---|
| One task | The objective can be addressed and verified as a unit. |
| Checklist items | Internal steps share the task's context and acceptance. |
| Child tasks | Parts of the parent's scope have their own deliverables, decisions, analysis, or dependencies, or benefit from being delegated or resumed separately. |
| Independent tasks | The work has value outside the original objective. Propose `related` when the connection is useful. |

Decide by scope, autonomy, and how to verify each result. Future work can stay in the backlog. Suggest
Research for an unresolved question when useful, following the explicit classification rule in `task-contract.md`.

Search existing tasks with `search.md` before proposing new records. Identify reuse candidates and any
overlap with existing children or checklist items. Present the objective and reason for each split, a type
when appropriate, any proposed dependencies, the scope left with the parent, and material questions. Use
temporary labels for proposed work. Show which tasks, checklist edits, and links would be written.

## Apply a breakdown

Apply the operations the user authorizes. Reuse authorization already given for clear operations and
ask only about material choices that remain open. Reuse confirmed matching tasks where possible. Verify
a reused task before adding any authorized link and follow `relations.md` for parent changes,
associations, dependencies, and decisions about closed parents. An overlapping task or a shared parent
alone is insufficient to establish a match.

Validate the proposed result before writing. Create tasks in an order that lets each link point to a
verified record. Allocate real IDs when creating tasks according to `registry.md`. Use the ordinary
capture and formalization flow for each task. A child can remain `draft` while its parent is `ready`.
For a new child, write `parent` on the child. An inverse link alone leaves the parent file intact. Apply any
authorized change to the parent's scope separately and revalidate if its definition of work changes.

A breakdown can cover part of the scope and be extended later. Keep checklist items and children for
distinct work. Verify each saved record and link before changing a source entry or removing work from the
parent. If any write fails, report the verified IDs and changes, the affected files, and any operations
still pending. Before retrying, reread the relevant records and look for each already-created or updated
task by its expected scope, links, and any known ID. Resume from the verified result. Ask about ambiguous
matches before writing the affected task or editing its source.

## Promote a checklist item

1. Resolve the parent and identify the exact item. Carry its scope, conditions, and relevant context into
   the child. Validate the proposed child and `parent` link. Resolve any closed-parent decision using
   `relations.md` before writing. Use ordinary capture for a new child and formalize when requested.
2. Search for a matching child before creating one, especially after an interrupted attempt. Compare the
   parent ID and the item's text, intended outcome, and transferred context against the candidate. Use an
   already reported child ID when available and verify it. Ask when the match is ambiguous and leave the
   item in place. Once a match is confirmed, reuse the child.
3. Save any authorized child change and reread its `task.md` to verify the ID, parent, and transferred
   content. Leave the item in place until the child is verified. Reread the parent before removing the
   item. If it is already absent and the promotion is verified, report completion. If it changed or
   multiple items could match, report the child ID and reconcile which item to remove.
4. Remove the verified item in one parent edit and reread to confirm the change. Update `updated_at` for
   material edits only. Revalidate the parent if the edit changes the definition of its work. If the
   parent write fails, report the verified child ID and the pending removal. A retry resumes from the
   saved child and removes the verified item only if it is still present.
