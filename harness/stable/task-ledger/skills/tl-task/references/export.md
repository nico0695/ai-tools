# Tracker export

Use the saved task as the source. Summarize and reorganize confirmed content while preserving its meaning.
Return one Markdown document for one task per operation, including when exporting a parent. Export
children individually by ID. Use the user's language for headings and content. Note unresolved decisions,
proposals, contradictions, and material gaps outside the copyable document.

Save the same document under the task's `drafts/` only on request. Use `export.md` unless the user names
another file. If the destination exists, use the first available numbered suffix, such as `export-2.md`.
Replace an existing file only when the user explicitly asks. Verify the saved document and report its path.
Export leaves the task and its state untouched. Record a tracker URL or ID supplied for the task through a separate
`refs` update. Export makes no tracker API calls.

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
what is requested. Include confirmed scope limits and exclusions when they affect the work. Add sections
only when they help someone understand, implement, or verify the work. If the expected behavior already
makes the result verifiable, avoid repeating it as acceptance criteria. Use additional criteria for
distinct outcomes, constraints, or alternatives that matter.

| Task intent | Content to consider |
|---|---|
| Fix a bug | Affected flow, observed and expected behavior, known reproduction steps or environment that materially helps verification |
| Investigate a bug | Observation, question to resolve, and the evidence or deliverable expected from the investigation |
| Deliver a feature or improvement | Affected user or flow, desired change, and observable outcomes |
| Complete a technical or operational task | Deliverable, verification, and constraints that affect execution |
| Research | Question, scope, and expected outcome, such as evidence, a recommendation, or a decision |
| Legacy Idea | Recorded opportunity, question, and evidence needed to decide |

Use the common structure with the available facts when the type is unknown. Keep agreed restrictions
and material edge cases. Leave out speculative steps and empty subsections. Omit internal IDs,
frontmatter, history, and impact analysis by default. Include the checklist only when requested.

For a child task, use `relations.md` to read its parent and include only the confirmed context essential
to understanding the child's objective, decisions, or constraints. Report conflicting or unavailable
parent context outside the document. For a parent task, include a brief summary of its direct children
in Description only when requested, deriving the list through `relations.md`. A Mermaid block can help
when a flow, hierarchy, or dependency needs a diagram. Include enough text for the document to make
sense without rendering the diagram.

If the user exports an incomplete task, give a useful draft from the facts available. Keep the three
main headings and Overview when there is meaningful content for them. Omit Main objective if the saved
material gives no purpose for the work.
