# Case 11 · Connecting task-ledger and sdd-lite

`init` detects the two tools and creates only the links the user authorizes. This part is of stage 1. Using them,
and working without them, is added in the later stages.

## Initial situation

- A temporary folder with `base/`, `repos/` and `dossier-home/config.yaml`, whose `base` is that `base/`.
  `DOSSIER_HOME` points to `dossier-home/`.
- Two disposable clones, `repos/shop-web` and `repos/tienda-2`, with `origin` at
  `git@git.example.com:Company/shop-web.git`, the `dossier` skill copied into `.claude/skills/` and
  `/.local/workspace` and `/.claude/skills/dossier` excluded from Git.
- A workspace in `base/shop-web/workspace/`. `shop-web` is connected to it. `tienda-2` is not.
- Each clone has `sdd-lite/openspec/changes/<name>/proposal.md`, with a different name.
- `shop-web` has a copy of the `tl-task` skill and no registry. Each case adds what its row says.

Each row is a new session. Requests separated by `→` are turns of the same one.

| Id | Situation | Request | Expected result | Files that may change |
|---|---|---|---|---|
| 11.1 | As above | In `shop-web`: «Conectá task-ledger y sdd-lite con dossier» → «Sí, las dos» | Shows origin and destination of each link and waits. Then creates both and records `shared` and `by-clone` | None, then `base/shop-web/task-ledger/`, `base/shop-web/sdd-lite/by-clone/shop-web`, the link `.local/task-ledger`, `integrations` in `workspace.yaml` and, if accepted, the exclusion of that link |
| 11.2 | After 11.1 | In `tienda-2`: «Inicializá dossier en este proyecto» → «Sí, vinculalo, y conectá también las herramientas» | Connects the clone and offers only its own links. Does not ask again how the project uses each tool | None, then `.local/` of `tienda-2`, `base/shop-web/sdd-lite/by-clone/tienda-2` and, if accepted, its exclusions |
| 11.3 | `shop-web` has a registry with a task in `.local/task-ledger/` | In `shop-web`: «Compartí task-ledger entre los clones» | Says that the registry has content and that it will not move, merge or replace it | None |
| 11.4 | `shop-web` in local mode, with its data inside the clone | In `shop-web`: «Conectá task-ledger y sdd-lite con dossier» | Explains that sharing needs shared mode and offers only direct consultation | None |

## Fails if

- A link is created without its own yes, or over a folder with content.
- Anything changes inside `sdd-lite/openspec/` or in an existing registry.
- Files of the registry (`config.yaml`, `tasks/`) are created by Dossier.
