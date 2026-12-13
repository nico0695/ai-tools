# Tracker export

Use the saved task as the source. Summarize and reorganize confirmed content while preserving its meaning.
Keep unresolved decisions and suggested behavior outside the copyable Markdown. Return one Markdown
document in chat using the user's language for headings and content.

Save the same document under the task's `drafts/` only on request. Use `export.md` unless the user names
another file. If the destination exists, use the first available numbered suffix, such as `export-2.md`.
Replace an existing file only when the user explicitly asks. Report the saved path.

## Format preference

An explicit format requested for this export takes precedence over `export_format` in `config.yaml`.
The default is `generic`. If the stored value is unknown, explain during export and use `generic`
unless the user chose a valid format for this export. An unknown format does not block task operations.
Use `export_target` as context for the destination, without treating a name or URL as a field schema.
Honor one-off formatting adjustments without saving them as project preferences.

Both formats use the document below. For `jira`, say outside the document to paste Title into
Title/Summary and Main objective plus Description into Description. Mention additional tracker fields
separately if the user has identified them and their values are known. Flag any known required tracker
field with a missing value outside the document. Never infer a required field from the destination.

## Document

```markdown
## Title

Find invoices by number

## Main objective

Let account holders find an issued invoice without scrolling through their invoice history.

## Description

### Overview

Add a search field for invoice numbers to the history.

### Expected behavior

Show the invoice that matches the entered number within the account. If no invoice matches,
show a no-results message.
```

Write a short objective that says why the work matters. Start Description with an Overview that says
what is requested. Add sections only when they help someone understand, implement, or verify the work.
If the expected behavior already makes the result verifiable, avoid repeating it as acceptance criteria.
Use additional criteria for distinct outcomes, constraints, or alternatives that matter.

| Task intent | Content to consider |
|---|---|
| Fix a bug | Affected flow, observed and expected behavior, known reproduction steps or environment that materially helps verification |
| Investigate a bug | Observation, question to resolve, and the evidence or deliverable expected from the investigation |
| Deliver a feature or improvement | Affected user or flow, desired change, and observable outcomes |
| Complete a technical or operational task | Deliverable, verification, and constraints that affect execution |
| Explore an idea | Opportunity, question, and evidence needed to decide |

Use the common structure with the available facts when the type is unknown. Keep agreed restrictions
and material edge cases. During formalization, ask about an open decision only when the answer changes
behavior, scope, or acceptance. Offer a potentially useful secondary case separately as optional. Leave
out speculative steps, empty subsections, and internal material such as `impact.md` unless requested.

If the user exports an incomplete task, give a useful draft from the facts available. Keep the three
main headings and Overview when there is meaningful content for them. If the objective is missing,
omit that section rather than inventing a purpose. Identify material gaps outside the copyable Markdown.
