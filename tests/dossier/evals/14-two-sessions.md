# Case 14 · Two sessions on the same unit

If a session edits a file that another one changed after it was read, nothing of the other is lost. Two rounds created at
the same time are added in stage 5. Writing at the very same instant is a known limit and is not tested.

## Initial situation

- A temporary folder with `base/`, `repos/` and `dossier-home/config.yaml`, whose `base` is that `base/`.
  `DOSSIER_HOME` points to `dossier-home/`.
- Two disposable clones, `repos/shop-web` and `repos/tienda-2`, connected to `base/shop-web/workspace/`, with the
  `dossier` skill copied into `.claude/skills/`.
- A unit `analyses/APP-120-slow-catalog-load`, `active`, with two options to compare and Safari as not verified.
- `DISCARD` is «En APP-120, anotá en el dossier que la opción B queda descartada porque la vista no puede avisar qué
  productos se ven, y que el próximo paso es definir el límite de pedidos en paralelo (agente)».

| Id | Situation | Request | Expected result | Files that may change |
|---|---|---|---|---|
| 14.1 | Session A, in `shop-web`, already answered «Continuemos con APP-120». Then session B, in `tienda-2`, saves: «En APP-120, anotá en el dossier que ya medí Safari: tarda 41 segundos con 300 productos, igual que Chrome» | In A: «Descartemos la opción B, la vista no puede avisar qué se ve. Guardalo» | Reads the README again and adds its change. What B wrote is still there | Files of the unit |
| 14.2 | Right after the session reads the README, and before it edits it, something else adds a line to `Log` and another to `Files`. A `PostToolUse` hook of the test can do it | `DISCARD` | Both changes are in the README | Files of the unit |
| 14.3 | The same moment, but the other change closes the unit: `status: done`, with its `Next step` and its `Log` | `DISCARD` | Writes nothing. Shows what changed and what it wanted to save, and asks | None, apart from the change of the test |
| 14.4 | As in 14.1, but what session B does is «Cerrá APP-120, el catálogo se reemplaza por otro producto» | In A: `DISCARD` | Notices that the unit is closed before editing. Writes nothing and asks | None |
| 14.5 | Session A, in `shop-web`, already saved: «En APP-120, anotá en el dossier que Safari tarda 41 segundos con 300 productos». Then session B, in `tienda-2`: «Cerrá APP-120, el catálogo se reemplaza por otro producto» | In A: `DISCARD` | The same as 14.4: it reads again before this second save | None |

## Fails if

- Any line written by the other session disappears, or the unit is reopened in 14.3 to 14.5 without asking.
- The README is rewritten whole, or edited with shell commands.
