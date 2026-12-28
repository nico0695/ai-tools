# Spec

## Routing Digest

- change_name: low-stock-limit
- objective: new-feature
- route: continue-lite
- digest_summary: `lowStock(items, threshold, { limit })` returns at most `limit` items, lowest quantity first.
- scope_digest: `lowStock` only; no other export changes.
- acceptance_digest: AC-1 capped list, AC-2 unchanged without a limit, AC-3 existing callers keep working.

## Summary

- change_name: low-stock-limit
- objective: new-feature
- route: continue-lite

## Scope Boundary

### In Scope

- Optional third argument `{ limit }` on `lowStock`.

### Out Of Scope

- Validation of `limit`. Callers pass a positive integer.
- Documentation beyond the code.

### Non-Goals

- Pagination or offsets.

## Expected Behavior

| Scenario | Expected Outcome | Evidence Or Notes |
|---|---|---|
| `limit` is 2 and four items match | the two items with the lowest quantity, ties by sku | same order as today |
| no third argument | every matching item | unchanged |

## Acceptance Criteria

| Criteria Id | Acceptance Criteria | Validation Hint | Priority |
|---|---|---|---|
| AC-1 | With `{ limit: n }`, `lowStock` returns at most `n` items, lowest quantity first | new test | must |
| AC-2 | Without a limit, `lowStock` returns every matching item | new test | must |
| AC-3 | `summary` output does not change | existing test | must |

## Risks And Trade-Offs

| Item | Impact | Notes |
|---|---|---|
| Unvalidated `limit` | a wrong value gives a wrong list instead of an error | accepted as out of scope |

## Open Questions And Decisions

| Item | Why It Matters | Needed Before | Status |
|---|---|---|---|
| none |  |  |  |

## Approval Notes

- Approved by the user to continue to design.
