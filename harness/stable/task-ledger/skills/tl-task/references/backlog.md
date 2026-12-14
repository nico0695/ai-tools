# Optional backlog

Use this flow when the user explicitly asks to keep intake in a backlog or to promote a backlog entry.
A backlog is a Markdown document of reviewed requests. Creating a task starts its regular formalization.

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
| `Registered` | A request with a verified TL, newly captured or confirmed by the user as the matching task. Link to the task. |
| `Resolved` | A covered request with evidence, or a rejected request after the user's explicit decision. Record the outcome and any supplied reason. |

Preserve the complete approved request when moving it. Add a note for a useful source, question, or
coverage finding. For existing lists, follow their entry style and reuse equivalent sections.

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

1. On explicit request, identify the entry by file and title. Resolve the registry. For an already
   registered entry, verify and report the link. If the link is stale, resolve it before creating anything.
   If the entry is resolved, confirm the user wants to revisit that outcome before capture. If the user
   confirms an existing task covers the request, verify it and proceed to step 4.
2. Look for a task created on a previous attempt using the backlog path and entry title together, then check
   the task content. Entries in the same backlog share a source path. A matching path alone is insufficient.
   If recovery is uncertain or another candidate exists, apply the duplicate rules in `search.md`.
   Keep the entry pending while the match is uncertain, unless the user chooses to capture a draft.
3. Use the normal capture flow with the approved request and any open questions. Include a descriptive
   `refs` entry with `kind: backlog`, the original Markdown file as `target`, and the entry title as
   `label`. Write the reference with the task so a retry can recover the link. A task found from a prior
   attempt may be reused once its origin and content are confirmed.
4. After verifying the saved task and its ID, reread the backlog. If the item is already registered with
   that ID, stop. If the item changed materially, disappeared, or now links to another TL, report the
   saved TL and reconcile the backlog with the user before moving anything. A saved `draft` qualifies. Move the entry under `Registered`, before `Resolved` if present. Update
   the outcome to link to the TL and preserve the approved request and relevant notes. Apply the move
   and link in one edit. If the write fails, report the task ID and pending backlog update so a retry
   can finish it.
5. Report the task ID, its actual status, and the backlog path. Formalize the task through the regular
   flow when requested.
