# Proposal

## Routing Digest

- change_name: low-stock-limit
- objective: new-feature
- route: continue-lite
- digest_summary: Let callers cap how many low stock items `lowStock` returns.
- feasibility_signal: high; one function, covered by existing tests.
- scope_sketch_digest: `src/report.js` and `test/report.test.js` only.

## Summary

- change_name: low-stock-limit
- objective: new-feature
- route: continue-lite
- proposal_status: ready
- exploration_performed: false

## Readiness Check

| Gate | Verdict | Severity | Evidence |
|---|---|---|---|
| contradiction | clear |  | request matches the current signature |
| insufficient_context | clear |  | `src/report.js` |
| ambiguous_framing | clear |  | order of the capped list stated by the user |

## Problem And Desired Outcome

The warehouse screen shows only the few most urgent items, and today it cuts the list itself after calling
`lowStock`. The function should accept an optional limit and return the items with the lowest quantity first.

## Initial Scope Sketch

### Likely In Scope

- Optional `limit` on `lowStock`.
- Tests for the capped and the uncapped call.

### Likely Out Of Scope

- `summary` and `stockValue`.
- Any change to `src/stock.js`.

## Feasibility Signal

| Signal | Observation | Confidence |
|---|---|---|
| size | one function, already sorted by quantity | high |

## Open Questions For Spec

| Item | Why It Matters | Status |
|---|---|---|
| Behavior for an invalid limit | Decides whether input is validated | closed: out of scope, see spec |

## Approval Notes

- Approved by the user to continue to spec.
