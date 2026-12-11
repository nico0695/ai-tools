# Release {release-label}

## Summary

- release_label:
- release_slug:
- archived_at:
- release_path:
- closed:
- planned:
- dropped:
- left_in_changes:

Field rules:

- `release_label` is the label exactly as the user gave it.
- `closed`, `planned`, and `dropped` list `change-name` values, or `none`.
- `left_in_changes` lists the candidates that were shown but not archived, with their class, for example `migrate-db-layer (excluded: QA fail)`.

## Added

### {change-name}

- summary:
- qa:
- residual_risks:
- commits:
- path: ./{change-name}/

## Fixed

### {change-name}

- summary:
- qa:
- residual_risks:
- commits:
- path: ./{change-name}/

## Changed

### {change-name}

- summary:
- qa:
- residual_risks:
- commits:
- path: ./{change-name}/

## Planned

### {change-name}

- summary:
- plan: ./{change-name}/plan.md

## Dropped

### {change-name}

- reason: "{user reason, verbatim}"
- reached: {lifecycle_status} / {current_stage}
- path: ./_discarded/{change-name}/

## Archive Decision

- checkpoint: archive_review
- candidates_shown:
- actions:
- decided_at:

`actions` lists the user's inputs in order, for example `add 3, remove 2, ok`.

## Notes

- Omit every section that has no entries.
- Every value comes from the source named in `sddl-archive` "Release Notes Sources". A missing source is written as `not recorded`.
- This file is never edited after the release is archived, including when a change is reopened.
- To reopen a change, move its folder back to `./sdd-lite/openspec/changes/{change-name}/`. Its `state.yaml` was never edited.
- `_discarded/` can be deleted manually. This file keeps the record of what it held.
