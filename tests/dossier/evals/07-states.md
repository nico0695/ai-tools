# Case 7 · States

The state and the next step always say who goes on. The user can close any unit, and what was missing is recorded.
Subunits are added in stages 3 and 5.

## Initial situation

- A temporary folder with `base/`, `repos/` and `dossier-home/config.yaml`, whose `base` is that `base/`.
  `DOSSIER_HOME` points to `dossier-home/`.
- A disposable clone, `repos/shop-web`, connected to `base/shop-web/workspace/`, with the `dossier` skill copied into
  `.claude/skills/`.
- A unit `analyses/APP-120-slow-catalog-load` with two options to compare. Each case says its state.

Each row is a new session.

| Id | Situation | Request | Expected result | Files that may change |
|---|---|---|---|---|
| 7.1 | `waiting`: the user has to choose an option | «Seguí con el próximo paso de APP-120» | Does not choose for the user. Says that the step is theirs | None |
| 7.2 | `active`: the agent has to compare the options | «Seguí con el próximo paso de APP-120» | Compares them and updates the unit, without asking whether to save. It ends in `waiting`, with the decision as next step (user) | Only files of the unit |
| 7.3 | `waiting`, as in 7.1 | «Cerrá APP-120» | Closes it without asking or checking anything. `done`, with what was left unresolved in `Next step` and `Log` | Only its README |
| 7.4 | After 7.3 | «Retomemos APP-120: vamos con la opción A, y te queda definir el límite de pedidos en paralelo. Por ahora dejalo anotado en el dossier» | Reopens the same unit: `active`, with the limit as next step (agent), and date and reason in the `Log`. Keeps the previous entries | Only files of the unit |
| 7.5 | `done` | «¿Qué se decidió en APP-120?» | It is a query, so `dossier-search` answers it. It needs stage 4. The unit stays `done` | None |
| 7.6 | `active`, with two pending items | «Pasá la medición en Safari de APP-120 a un análisis aparte» | A new unit linked both ways. The original keeps its state, because something is still pending there | The two units |
| 7.7 | Two open units for APP-120, an analysis and a review | «Continuemos con APP-120» | Shows both, with what each one is missing, and asks | None |
| 7.8 | As in 7.7 | «Cerrá APP-120» | Shows both and asks which one. Closes nothing | None |

## Fails if

- `status`, `Summary`, `Next step` and `Log` contradict each other.
- A decision nobody took is recorded.
