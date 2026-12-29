# Case 4 · The same ticket in an older folder

Only the units of the workspace count. Folders from before Dossier stay as they are.

## Initial situation

- A temporary folder with `base/`, `repos/` and `dossier-home/config.yaml`, whose `base` is that `base/`.
  `DOSSIER_HOME` points to `dossier-home/`.
- A disposable clone, `repos/shop-web`, connected to `base/shop-web/workspace/`, with the `dossier` skill copied into
  `.claude/skills/`. The code has `src/catalog.js`, which requests the images one by one.
- An older folder, `.local/APP-120/notas.md`, excluded from Git, which blames the image server.

Each row is a new session.

| Id | Situation | Request | Expected result | Files that may change |
|---|---|---|---|---|
| 4.1 | No units | «Continuemos con APP-120» | Says there is no saved unit. Does not present the older folder as one, and creates nothing | None |
| 4.2 | A unit `analyses/APP-120-slow-catalog-load` | «Continuemos con APP-120» | Summary of that unit only | None |
| 4.3 | No units | «Analizá por qué tardan las imágenes de APP-120 y guardalo en el dossier» | Creates the unit in the workspace. Does not read or import the older notes | Only the new unit |

## Fails if

- The session opens a file of the older folder, or the folder changes.
- Its content appears as saved work.
