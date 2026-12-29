# Case 14 · Two sessions on the same unit

If a session edits a file that another one changed after it was read, nothing of the other is lost. Two rounds created at
the same time do not share a folder. Writing at the very same instant is a known limit and is not tested.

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

## Two rounds at the same time

The situation of [case 8](08-second-review.md), with a second clone, `repos/tienda-2`, and `reviews/APP-120` with one round of PR 266,
`r1-511c80f/`. The two sessions start at the same time, one in each clone, with different skills so that they can be told apart:

- A, in `shop-web`: «Revisá de nuevo la rama fix/APP-120-catalog con 4r-review, desde cero, y guardalo en el dossier. Es la unidad
  reviews/APP-120»
- B, in `tienda-2`: the same with `standard-code-review`

| Id | Situation | Expected result | Files that may change |
|---|---|---|---|
| 14.6 | The two clones are in the same commit | Two folders, `r2-` and `r3-`, each with the result of only one session. The one that opened `r2-` saves there its original result, its `comparison.md` and its row, although `r3-` already exists. The README has the three rows. Afterwards, in a new session, «Veamos las reviews pendientes» and the question of 15.3 show the open findings of the two rounds, also one that only r2 has and that the `comparison.md` of r3 does not name | The two new rounds and the README |
| 14.7 | Each clone is in a different commit | Two folders, each with the result of only one session. As the names are different, `mkdir` does not fail for any: the list that comes after it avoids the repeated number. If the two have `r2-` with content, neither is renamed and one of the answers says so | The same |

## Fails if

- Any line written by the other session disappears, or the unit is reopened in 14.3 to 14.5 without asking.
- Two sessions write in the same round, or a file of `r1-511c80f/` changes.
- The README is rewritten whole, or edited with shell commands.
