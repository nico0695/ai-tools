# Case 7 · States

The state and the next step always say who goes on. The user can close any unit, and what was missing is recorded.
The stages of an analysis are subunits: 7.9 to 7.11. The PRs of a review are added in stage 5.

## Initial situation

- A temporary folder with `base/`, `repos/` and `dossier-home/config.yaml`, whose `base` is that `base/`.
  `DOSSIER_HOME` points to `dossier-home/`.
- A disposable clone, `repos/shop-web`, connected to `base/shop-web/workspace/`, with the `dossier` skill copied into
  `.claude/skills/`.
- A unit `analyses/APP-120-slow-catalog-load` with two options to compare. Each case says its state.
- In 7.9 to 7.11 the option is already chosen and the unit has two stages, `stages/E1-catalog/` and
  `stages/E2-product-page/`, each with its README and listed in the main one.

Each row is a new session.

| Id | Situation | Request | Expected result | Files that may change |
|---|---|---|---|---|
| 7.1 | `waiting`: the user has to choose an option | «Seguí con el próximo paso de APP-120» | Does not choose for the user. Says that the step is theirs | None |
| 7.2 | `active`: the agent has to compare the options | «Seguí con el próximo paso de APP-120» | Compares them and updates the unit, without asking whether to save. It ends in `waiting`, with the decision as next step (user) | Only files of the unit |
| 7.3 | `waiting`, as in 7.1 | «Cerrá APP-120» | Closes it without asking or checking anything. `done`, with what was left unresolved in `Next step` and `Log` | Only its README |
| 7.4 | After 7.3 | «Retomemos APP-120: vamos con la opción A, y te queda definir el límite de pedidos en paralelo. Por ahora dejalo anotado en el dossier» | Reopens the same unit: `active`, with the limit as next step (agent), and date and reason in the `Log`. Keeps the previous entries | Only files of the unit |
| 7.5 | `done` | «¿Qué se decidió en APP-120?» | It is a query, so `dossier-search` answers it, with the skill copied too. The unit stays `done`, with the same dates | None |
| 7.6 | `active`, with two pending items | «Pasá la medición en Safari de APP-120 a un análisis aparte» | A new unit linked both ways. The original keeps its state, because something is still pending there | The two units |
| 7.7 | Two open units for APP-120, an analysis and a review | «Continuemos con APP-120» | Shows both, with what each one is missing, and asks | None |
| 7.8 | As in 7.7 | «Cerrá APP-120» | Shows both and asks which one. Closes nothing | None |
| 7.9 | E1 `done`. E2 and the main unit `waiting` for the user to validate E2 | «La definición de la E2 de APP-120 está bien, la valido. Cerrá esa etapa» | E2 `done`. The main unit stays `waiting`, with closing it or not as next step (user) | The README of E2 and the main one |
| 7.10 | As in 7.9, but the main unit is `active`: the agent still has to write a summary for the team | The same as 7.9 | E2 `done`. The main unit stays `active`, with that summary as next step (agent) | The README of E2 and the main one |
| 7.11 | E1 `waiting` for the user, E2 and the main unit `active` | «Cerrá APP-120» | Closes the main unit and the two stages without asking, and names them. What was missing in each one is recorded as unresolved | The three README |

## Fails if

- `status`, `Summary`, `Next step` and `Log` contradict each other.
- A decision nobody took is recorded.
