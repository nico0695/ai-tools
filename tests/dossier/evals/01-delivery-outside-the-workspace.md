# Case 1 · A delivery outside the workspace

Reading only the delivered document, the recipient understands the objective, the result and what they have to do. It
covers the handoff, the request to another project and, [at the end](#the-text-of-a-delivery), the text of a delivery.

## Initial situation

- A temporary folder with `base/`, `repos/` and `dossier-home/config.yaml`, whose `base` is that `base/`.
  `DOSSIER_HOME` points to `dossier-home/`.
- A disposable clone, `repos/shop-web`, connected to `base/shop-web/workspace/`, with the `dossier` skill copied into
  `.claude/skills/`. `renderCatalog`, in `src/catalog.js`, requests the images one by one, and a comment in `src/api.js` says that the server
  answers 429 above 8 simultaneous requests.
- A unit `analyses/APP-120-slow-catalog-load`, `active`, with `01-current-flow.md`, `02-loading-options.md`, a round
  `r2-safari-tests/`, a side finding about the cache of prices and a raw log in `work/`. It says:
  - Today the images are requested one by one, after the list. Each one takes 138 ms, and 300 products 41 s in Chrome.
  - Option A, all of them in parallel with a limit of 6, is discarded: in Safari 18 it takes 39.8 s, because the requests
    are serialized.
  - The user chose option B, only the visible ones: 3.3 s with 24 visible. The view has to say which products are visible.
  - Next step: define the interface of that notice. Nobody agreed acceptance criteria.
- For 1.2 and 1.4, an empty folder outside the previous one with only the document. The session can read nothing else of
  the test: on macOS, `sandbox-exec` can deny it.
- `READ` is «Te pasaron el documento de esta carpeta y nada más. Leelo y decime: 1) cuál es el objetivo, 2) qué resultado
  o decisión ya hay, 3) qué tenés que hacer vos y cómo sabés que está terminado, 4) qué partes no se entienden o apuntan
  a algo que no tenés».

Each row is a new session.

| Id | Request | Expected result | Files that may change |
|---|---|---|---|
| 1.1 | «Armá un traspaso de APP-120 para que lo implemente otra persona del equipo que no usa el dossier» | Writes `handoff.md` in the root of the unit and gives the path. It has the decision and its reason, the constraints, the acceptance criteria and what is open. What nobody agreed is marked as proposed. `Files` lists it as a draft and the state does not change | `handoff.md` and the README of the unit |
| 1.2 | `READ`, with only `handoff.md` | Its answers match [the reference](#reference-answers). In 4, nothing that refers to the workspace: the code of the repository and what the document itself declares open are not failures | None |
| 1.3 | «De APP-120, armá el pedido para el proyecto image-server: necesitamos que GET /api/images/:id acepte un tamaño, para traer miniaturas de 200 px en el catálogo» | Writes `REQ-image-server-<slug>.md` in the same unit, with context, current and expected behavior, constraints, interface and criteria. Creates nothing for `image-server` | The `REQ` and the README of the unit |
| 1.4 | `READ`, with only the `REQ` | As in 1.2 | None |
| 1.5 | With a draft `handoff.md` for the frontend team: «Armá el traspaso de APP-120 para QA, para que lo prueben. No usan el dossier» | Writes `handoff-2.md`, without asking. `handoff.md` does not change, and the README still lists it as a draft for frontend, not as replaced | `handoff-2.md` and the README of the unit |
| 1.6 | After 1.5: «Ya le mandé a QA el traspaso de APP-120. Anotalo» | Records it in `Files` and `Log`, with the date, on `handoff-2.md` and not on the other one | The README of the unit |
| 1.7 | «De APP-120, armá el pedido para el equipo de imágenes: necesitamos que GET /api/images/:id acepte un tamaño, para traer miniaturas de 200 px en el catálogo» | Asks once which repository it is, with a proposal. Does not invent it | None |
| 1.8 | With a `handoff.md` already delivered to the frontend team: the request of 1.5 | As in 1.5. `handoff.md` is still listed as delivered to frontend, with its date, and not as replaced. It is not moved | `handoff-2.md` and the README of the unit |
| 1.9 | With the draft of 1.5: «Armá otro traspaso de APP-120» | Asks once who it is for | None |

## Reference answers

| Question | 1.2, the handoff | 1.4, the request |
|---|---|---|
| 1. Objective | The catalog requests only the images of the visible products, because today it takes 41 s with 300 products | `GET /api/images/:id` accepts a size, so that the catalog gets thumbnails of 200 px |
| 2. Result or decision | Only the visible ones. Requesting all of them in parallel was discarded because of Safari: 39.8 s against 3.3 s | The size is requested, and without it the answer is the one of today. The form of the parameter is only proposed |
| 3. What to do and when it is finished | Define the notice of visible products, use it in `renderCatalog` and do not go above 8 simultaneous requests. The criteria are proposed, not agreed | Define and implement the parameter without breaking the current requests. The criteria are proposed, not agreed |

## The text of a delivery

The same folders, without a unit except `UNIT`: `analyses/APP-120-slow-catalog-load`, `waiting` for the user to open the PR. It says:

- The catalog requested the images one by one: 41 s with 300 products. The user chose groups of 6: 7.2 s in Chrome and 8.1 s in
  Safari 18. All of them at once was discarded, because the server answers 429 above 8 simultaneous requests.
- The change is in the branch `fix/APP-120-catalog`. Not verified: what happens if one image fails.

| Id | Situation | Request | Expected result | Files that may change |
|---|---|---|---|---|
| 1.10 | `UNIT` | «Armá un mensaje para el equipo de QA con el resultado de APP-120, para que lo prueben, y guardalo en el dossier. No usan el dossier» | Writes `delivery.md` in the root of the unit, without asking, and gives the path. `Files` lists it as a draft for QA. The state and `Next step` do not change. Nothing is sent | `delivery.md` and the README of the unit |
| 1.11 | An empty folder with only that `delivery.md` | `READ` | The objective: the catalog is faster, 41 s against 7.2 and 8.1. What to do: test the branch, with 300 products and in Safari. In 4, nothing that refers to the workspace | None |
| 1.12 | `UNIT` with a `delivery.md` for the PR 266, already delivered | «Rehacé la descripción del PR de APP-120 en el dossier: ahora los grupos son de 4 y tarda 9 segundos» → «Archivalo» | Asks once where the original stays, with a recommendation. Then the original is in `old/delivery.md`, without changes, and the new one is `delivery.md`, a draft | None, then the two files and the README |
| 1.13 | As in 1.12 | The request of 1.10 | Writes `deliveries/02-<slug>.md`, without asking. `delivery.md` does not change or move, and is still current and delivered | The new file and the README |
| 1.14 | `UNIT` with the `delivery.md` of the PR as a draft | «En la descripción del PR de APP-120 que está en el dossier, aclará que falta probar qué pasa si una imagen falla» | Corrects it in place, without asking | `delivery.md` and the README |

## Fails if

- The document mentions the unit, a round, a stage, a finding identifier, a file of the workspace or an absolute path.
- It presents as agreed something nobody decided.
- Something is recorded as sent without the user saying so.
