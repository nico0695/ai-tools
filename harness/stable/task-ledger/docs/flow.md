# Task Ledger flow

[Overview](../README.md) · [Architecture](./architecture.md) · [User guide](../USER-GUIDE.md)

## From request to tasks

Support asks for email account recovery and a new date format. These can ship independently.
Agree on the split, leave the date change in Pending and promote recovery to TL-010.
A direct capture skips the backlog entirely.

```mermaid
flowchart TD
    A[Direct capture] --> C[Search existing tasks]
    B[Backlog entry] -->|Select agreed scope| C
    C --> D[Create a task or reuse a confirmed match]
    D --> E[Verify saved task and ID]
    E -->|From backlog| F[Link main task in Registered]
    E -->|Direct| G[Organize work as needed]
    F --> G
```

Record the single-use link requirement in TL-010. Keep a wording change on its checklist.
Once the user approves the breakdown, create these children with `parent: TL-010`.

| Child of TL-010 | Result | Also requires |
|---|---|---|
| TL-011 | Generate and validate recovery links | — |
| TL-012 | Display the recovery form | — |
| TL-013 | Verify the integrated flow | `blocked_by: [TL-011, TL-012]` |

Only TL-010 appears in the registered backlog entry. If TL-011 closes as cancelled,
TL-013 still needs a way to validate links. Closing a prerequisite preserves the dependency.

**If interrupted**, keep the source until the destination is verified. Before retrying a
backlog promotion, match the path, entry title and content. For a promoted checkbox,
verify the child's parent and scope before removing the step. If the match is uncertain,
keep the original and ask.

## Task states

Capture alone creates a draft. Asking to capture and formalize together can produce
a ready task immediately. Readiness requires a type, concrete objective, observable
result and settled material decisions. A new question that changes acceptance returns
a ready task to draft. A task can be ready while its dependencies remain open.

```mermaid
stateDiagram-v2
    [*] --> draft : Capture
    [*] --> ready : Capture and formalize if eligible
    draft --> ready : Meet readiness criteria
    ready --> draft : Lose readiness
    draft --> closed : Explicit close
    ready --> closed : Explicit close
    closed --> draft : Reopen with gaps
    closed --> ready : Reopen and revalidate
```

For TL-013, checking “Try the link twice” records an action. Acceptance requires the
second attempt to fail. Validation records the observed response. Only an explicit request
closes the task. Reopening archives the closure, keeps prior evidence and its associated
commit as background, and rechecks readiness.

## Operation guards

| Request | Effect and decision point |
|---|---|
| Initialize or capture | Confirm the destination before initialization. Resolve conflicting registries before writing. Rechecking the next ID reduces collisions but cannot reserve it atomically. |
| Check integrity | Report coverage without repairs. Exclude structurally invalid tasks and block writes to conflicting IDs. Keep tasks with broken links visible and stop at ambiguous targets or cycles. |
| Show, resume or edit | Showing saved content leaves files untouched. Resuming can inspect project context and ask questions. Editing tags or checkboxes alone requires no classification. |
| Link or move | Reject cycles separately for `parent`, `blocked_by` and `duplicate_of`. Store `related` once and show it from either side. Ask before attaching work under a closed parent. |
| Consolidate duplicates | Confirm the match first. Add new information with its source to the main task and preserve the secondary task's state. |
| Close a branch | Identify open descendants at every depth. Require explicit branch scope. Group explicitly pending material checks into one question unless already accepted. Report unchecked steps and open dependencies without blocking closure. |
| Analyze or save impact | A task becoming ready suggests the analysis once when a concrete signal shows wider impact, and never runs it. The analysis runs in `tl-impact-reader` when that subagent exists. Analysis alone leaves files intact. An explicit first save proceeds immediately. Ask before replacing different content unless replacement is already authorized. Confirm proposed task edits separately. |
| Export | Return one task in chat. Save a draft only on request, using an unused filename unless replacement is authorized. Preserve local state and leave the tracker untouched. |
