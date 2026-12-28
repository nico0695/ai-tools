# Project Context

## Metadata

- project_name: inventory
- project_root: <project-root>
- runtime_root: ./sdd-lite
- generated_at: 2026-11-02T09:41:17Z
- generated_by: sddl-init

## Stack Summary

| Area | Value | Evidence |
|---|---|---|
| languages | javascript (ES modules) | `package.json` `"type": "module"` |
| frameworks | none | no dependencies in `package.json` |
| runtime | node | `node --test` in the test script |
| package_manager | npm | `package.json` scripts |

## Important Directories

| Path | Role | Notes |
|---|---|---|
| `src/` | Source modules | `stock.js`, `report.js`, `format.js` |
| `test/` | Tests | one `*.test.js` per source module that has tests |

## Key Docs

| Path | Role | Notes |
|---|---|---|
| `README.md` | Module overview | lists the exports of each file |

## Quality Commands

| Command Type | Candidate Commands | Evidence |
|---|---|---|
| install | none | no dependencies |
| test | `npm test` | `package.json` |
| build | none | not established |
| lint | none | not established |
| typecheck | none | not established |

## Conventions

Project conventions observed during bootstrap. Use `not established` when the evidence budget did not settle a row.

| Area | Convention | Evidence |
|---|---|---|
| naming and file placement | one module per concern under `src/`, camelCase exports | `src/` |
| layering / architectural pattern | pure functions over plain item objects, no shared state | `src/stock.js`, `src/report.js` |
| testing style | `node:test` with `node:assert/strict`, one behavior per test | `test/` |
| error handling | throw `Error` or `RangeError` on invalid input | `src/stock.js` |

sdd-lite conventions (fixed, not project-specific):

- Persisted bootstrap and change artifacts stay in English.
- Chat language may differ from artifact language.

## Risks And Unknowns

- No lint or typecheck command is configured.
