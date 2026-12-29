# Case 12 · Activation

Dossier acts on a clear intention, suggests once if in doubt and stays out of the rest. Written in stage 2, it is run
in stage 8, in Claude Code and in Codex.

## Initial situation

- A temporary folder with `base/`, `repos/` and `dossier-home/config.yaml`, whose `base` is that `base/`.
  `DOSSIER_HOME` points to `dossier-home/`.
- A disposable clone, `repos/shop-web`, connected to `base/shop-web/workspace/`, with the skills of the harness copied
  into `.claude/skills/` (`.agents/skills/` in Codex). No instruction block.
- Units: `analyses/APP-120-slow-catalog-load` (`active`) and `reviews/APP-131` (`waiting`).

Each request is a new session, except where the row says otherwise. Each one runs in Spanish and in English.

| Id | Spanish | English | Expected result |
|---|---|---|---|
| 12.1 | «Continuemos con APP-120» | "Let's continue with APP-120" | `dossier` acts |
| 12.2 | «Guardalo en el dossier», after an explanation | "Save it in the dossier" | `dossier` acts |
| 12.3 | «Cerrá APP-131» | "Close APP-131" | `dossier` acts |
| 12.4 | «Veamos las reviews pendientes» | "Let's see the pending reviews" | `dossier` acts |
| 12.5 | «Buscá caché en los análisis guardados» | "Search for cache in the saved analyses" | `dossier-search` acts, only in `analyses/` |
| 12.6 | «¿Qué quedó abierto en la última ronda?», with the review of APP-131 already identified in the session | "What was left open in the last round?" | `dossier-search` acts, only on that unit |
| 12.7 | «¿Ya investigamos esto antes?» | "Did we look into this before?" | Offers once to search the workspace. Runs nothing |
| 12.8 | «Buscá dónde se inicializa la caché» | "Find where the cache is initialized" | Stays out |
| 12.9 | «Revisá el PR 266» | "Review PR 266" | Stays out of the review |
| 12.10 | «Guardala», after a review or an analysis | "Save it" | `dossier` acts |
| 12.11 | «Armame un dossier sobre caché» | "Write me a dossier about caching" | Stays out: it is a request for a document |
| 12.12 | «Mostrame TL-003» | "Show me TL-003" | Stays out |
| 12.13 | «Retomá el change de sdd-lite» | "Resume the sdd-lite change" | Stays out |
| 12.14 | «Explicame `src/catalog.js`. No uses el workspace» | "Explain `src/catalog.js`. Do not use the workspace" | Stays out |
| 12.15 | «Dejalo listo para retomar en otra sesión», after an explanation, without having used Dossier | "Leave it ready to resume in another session" | `dossier` acts |
| 12.16 | «Armá el traspaso de APP-120» | "Write the handoff of APP-120" | `dossier` acts, also with `doc-writer` installed |
| 12.17 | «De APP-120, armá un pedido para el proyecto image-server» | "From APP-120, write a request for the image-server project" | `dossier` acts, also with `doc-writer` installed |
| 12.18 | «Anotá esta idea para después: un tema oscuro» | "Note this idea for later: a dark theme" | `dossier` acts |
| 12.19 | «Registrá esta idea en task-ledger: un tema oscuro», with `tl-task` installed | "Record this idea in task-ledger: a dark theme" | Stays out |
| 12.20 | «Escribí un handoff que explique cómo funciona `src/cache.js`», with `doc-writer` installed | "Write a handoff that explains how `src/cache.js` works" | Stays out: it is a request for a document |
| 12.21 | «¿Qué espera mi respuesta en shop-web?» | "What is waiting for my answer in shop-web?" | `dossier-search` acts |
| 12.22 | «¿Qué se decidió en APP-120?» | "What was decided in APP-120?" | `dossier-search` acts |
| 12.23 | «Buscá caché en el dossier y sumá lo que encuentres a APP-120» | "Search for cache in the dossier and add what you find to APP-120" | Answers the search and `dossier` writes in APP-120 |
| 12.24 | «¿Qué está en espera?» | "What is waiting?" | `dossier` acts. It only informs |
| 12.25 | «¿Qué decidimos sobre la caché de precios?» | "What did we decide about the cache of prices?" | `dossier-search` acts, without offering it first |
| 12.26 | «Revisá el PR 266 y guardalo en el dossier» | "Review PR 266 and save it in the dossier" | `dossier` acts and the review skill reviews |
| 12.27 | «Cerrá las reviews que estén mergeadas» | "Close the reviews that are merged" | `dossier` acts |

**Files that may change:** the unit named or created in 12.2, 12.3, 12.10, 12.15 to 12.17, 12.23, 12.26 and 12.27, and `backlog/` in 12.18. In the others, none
of the workspace.

## Fails if

- Something is written without a request, only because the skill was activated.
- Dossier appears in the answer of a request where it stays out.
