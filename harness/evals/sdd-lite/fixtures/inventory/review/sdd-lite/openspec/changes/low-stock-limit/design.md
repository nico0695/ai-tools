# Design

## Routing Digest

- change_name: low-stock-limit
- objective: new-feature
- route: continue-lite
- digest_summary: Slice the sorted list when a limit is given.
- affected_areas_digest: `src/report.js` (`lowStock`), `test/report.test.js`.
- interfaces_digest: `lowStock(items, threshold, { limit } = {})`; the third argument is optional.

## Summary

- change_name: low-stock-limit
- objective: new-feature
- route: continue-lite

## Design Overview

`lowStock` already filters and sorts. Keep that result in a local and return it whole when `limit` is
`undefined`, or its first `limit` entries otherwise. `summary` calls `lowStock` with two arguments and is
not touched.

## Affected Areas

| Path Or Module | Planned Change | Risk |
|---|---|---|
| `src/report.js` | options argument on `lowStock`, slice on the sorted list | low |
| `test/report.test.js` | two tests: capped and uncapped | low |

## Interfaces, Data, And State

- New optional argument: `{ limit }`. No state, no new export.

## Alternatives And Trade-Offs

| Option | Decision | Why |
|---|---|---|
| Positional `limit` argument | rejected | an options object leaves room for later options |
| Validate `limit` | rejected | out of scope in the spec |

## Open Technical Questions

| Item | Why It Matters | Needed Before | Status |
|---|---|---|---|
| none |  |  |  |

## Approval Notes

- Approved by the user to continue to plan.
