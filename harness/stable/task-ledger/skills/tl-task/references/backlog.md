# Optional backlog

Use this flow when the user explicitly asks to keep intake in a backlog or to promote a backlog entry.
A backlog is a Markdown document of reviewed requests. Promote through ordinary capture and formalize
when requested.

## Destination

- Use an explicit path as given, resolving relative paths such as `./backlog-invoices.md` from the
  working directory. Keep an existing list in place when the user identifies it.
- For a new list, put bare names under `backlog/` in the resolved registry, alongside `tasks/`. Use
  `backlog.md` for the general list and `backlog-<slug>.md` for a named list, such as `backlog-invoices.md`.
- Resolve the registry using `registry.md`. If the backlog is already inside a registry's `backlog/`
  directory, use that registry as the candidate and still check the default. A standalone backlog path
  does not select a registry. Clarify any conflict before looking up or writing tasks.
- Intake to an explicit path can proceed without a registry. State that task coverage could not be
  checked. Otherwise, ask for the missing destination. Create the document and its directory as needed
  on the first approved write. Preserve the existing layout and unrelated content.

## Intake

1. Read the requests and the destination if present. Propose a short title and a faithful description per
   request. Preserve every requested outcome, condition, and exception. Include the source when available.
   Ask before combining or splitting requests if doing so changes their meaning.
2. Check the destination for repeated requests. With a registry, follow `search.md` to check open and
   closed tasks. For a partial match, state which part remains. A closed task is an antecedent. Use
   specific evidence from scoped code, docs, or the user to confirm current coverage.
3. Propose the text and section for each affected entry. Group questions and accept a single approval
   for the batch. A clearly understood request can be approved for storage with a question still open.
   If the user already supplied and explicitly approved the text as written, use that approval.
4. Save only agreed additions and edits. Preserve unmatched existing entries and record any new detail
   on an existing entry only as agreed. Report the file and a brief summary of next steps.

## Document format

Use the following sections in order, creating each when it first has an entry. Use a distinct title per
entry, the approved request, and a short line in the user's language indicating its next step or outcome.

| Section | What belongs there |
|---|---|
| `Pending` | A request to capture as a task, clarify with a concrete question, or check for coverage. Record any candidate TL and the uncovered part. |
| `Registered` | A request with one verified main task, newly captured or confirmed by the user as the match. Link to that task. |
| `Resolved` | A covered request with evidence, or a rejected request after the user's explicit decision. Record the outcome and any supplied reason. |

Preserve the complete approved request when moving it. Add a note for a useful source, question, or
coverage finding. For existing lists, follow their entry style and reuse equivalent sections. Backlog
entries are plain Markdown. A list name or hashtag does not assign tags to a task. Apply task tags on
explicit request using `task-contract.md`.

```markdown
# Invoice backlog

## Pending

### Email an invoice
From the invoice history, the account holder wants to send an issued invoice by email.

- **Next step** — Clarify.
- **Note** — Can the account holder specify any address?

## Registered

### Download an issued invoice
From the invoice history, the account holder wants to download the PDF of an issued invoice for their account.

- **Outcome** — Registered in [TL-042](../tasks/TL-042-download-issued-invoice/task.md).

## Resolved

### Show the invoice number in the history
The account holder wants to see the invoice number on each row in the history.

- **Outcome** — Covered. The history already shows that number in the Invoice column.
```

The example is under the registry's `backlog/` directory. Resolve task links relative to the backlog file.

## Promote

1. On explicit request, identify the entry by file and title and resolve the registry. If the entry is
   registered and its link verifies, go to step 6. Resolve a stale link before creating anything. If the
   entry is resolved, confirm the user wants to revisit it before capture.
2. For independent requests in one entry, agree on the split and distinct entry titles before promotion.
   Preserve the approved wording, conditions, exceptions, sources, and relevant notes for each portion.
   Keep the unpromoted remainder in `Pending`. For a compound objective, promote the main task first
   and break it down after registering it, when requested.
3. Check for a prior attempt using the backlog path and entry title together, then verify the task's
   content. For a split, use the agreed title and content of the portion being promoted. Use any known
   ID as a lead. When recovery is uncertain or another candidate exists, use the duplicate rules in
   `search.md`. Keep the affected entry pending while the match is uncertain, unless the user chooses
   to capture a draft.
4. Reuse a verified matching task confirmed by the user, or capture the approved request and open
   questions. For a new task, save a descriptive `refs` entry with `kind: backlog`,
   the source Markdown file as `target` (resolved from the task folder), and the approved entry title as
   `label`. Include it in the initial save for recovery. Several entries may point to the same task.
   Registering another entry against an existing task requires no task edit.
5. Verify the saved task and its ID, then reread the backlog. A saved `draft` qualifies. If the entry is
   already registered with the verified ID, skip the edit. If the source changed materially, disappeared,
   or now links to another TL, report the saved ID and reconcile it with the user before editing. Move
   the verified portion to `Registered` with a relative link to its main task and preserve any pending
   remainder. Apply the move, link, and any agreed split of that entry in one edit. Reread to verify the
   result. If the write fails, report the verified task ID and pending backlog update. On retry, reconcile
   the saved task and current entry before creating or moving anything.
6. Report the task ID, its actual status, and the backlog path. If breakdown was requested, continue
   through `breakdown.md` after verifying the main task's backlog link. Keep that entry linked only to
   the main task. Later changes to task status or hierarchy require no backlog sync.
