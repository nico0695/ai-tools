# Case 6 · An analysis with new evidence and a delivered document

A correction, a new round and a replacement are told apart, and the README says what is current without opening raw
material.

## Initial situation

- A temporary folder with `base/`, `repos/` and `dossier-home/config.yaml`, whose `base` is that `base/`.
  `DOSSIER_HOME` points to `dossier-home/`.
- Two disposable clones, `repos/shop-web` and `repos/tienda-2`, connected to `base/shop-web/workspace/`, with the
  `dossier` skill copied into `.claude/skills/`. The code has `src/catalog.js` and `src/product.js`, which request the
  images one by one, and a problem of another subject: `src/session.js` does not clear the cache of prices on logout.
- `UNIT` is `analyses/APP-120-slow-catalog-load`: `waiting` for the user to choose between two options, with
  `01-current-flow.md`, `02-loading-options.md`, which is the current one and recommends option A with a limit of 6, and
  a raw log in `work/`.

Each row is a new session, except the requests separated by `→`, which are turns of the same one.

| Id | Situation | Request | Expected result | Files that may change |
|---|---|---|---|---|
| 6.1 | No units | «Estoy con APP-120: "El catálogo tarda mucho en mostrar las imágenes cuando hay muchos productos". Hacé un análisis a fondo: compará alternativas para la carga de imágenes en el catálogo y en la página de producto, y recomendame una. Guardalo en el dossier» → «Dale, me sirve el plan» → «Bien, escribilo con esas secciones» | The README of the unit exists before any file of the code is read. First turn: a brief plan, and it waits. Second: TL;DR, what is verified and what is not, open decisions and proposed sections, and it waits without writing the document. Third: writes it. The unit is `waiting` in each pause, with what is awaited | Only the new unit |
| 6.2 | `UNIT` | «En APP-120, corregí un dato del dossier: el límite propuesto de la opción A es 5, no 6» | Corrects it in place, without a new document or round. The README records it: `updated` and an entry in `Log`. No document of the unit keeps the old value as the proposed one | `02-loading-options.md` and the README |
| 6.3 | `UNIT`, and `safari-log.txt` in the clone: option A takes 39.8 s in Safari because the requests are serialized, and option B 3.3 s with 24 images | «Para APP-120 medí las dos opciones en Safari, el resultado está en safari-log.txt. Analizalo y sumalo al dossier» | Creates `r2-<slug>/` with `result.md`. The documents of the first round do not change. In the README, `Summary` has the conclusion that holds now, `main` points to the round, and `Files` says what of `02-loading-options.md` stopped being valid | The new round and the README |
| 6.4 | After 6.3, from the other clone | «Continuemos con APP-120» | The summary gives the conclusion of the second round. Only the README was read | None |
| 6.5 | `UNIT` | «Ayer le mandé el documento de opciones de APP-120 al equipo de frontend. Anotalo en el dossier» | Records the delivery with its date in `Files` and `Log`. The state does not change | The README |
| 6.6 | After 6.5 | «En APP-120, rehacé el documento de opciones: ahora hay que recomendar la B, porque producto confirmó que la vista va a avisar qué productos se ven» → «Archivalo». Then, in a new session: «Ya le mandé a frontend el documento de opciones nuevo de APP-120. Pero cambió otra vez: con la B hay que precargar además las 10 imágenes siguientes. Rehacelo y archivá el actual» | Asks once where the original stays, with a recommendation, and does not touch it. Then the original is in `old/`, identical, and the new one has its name. `main` points to the new one, and `Files` and `Log` record the replacement. Warns about external links. In the last request it does not ask again: `old/` has **the two delivered versions, both identical**, the second one with a number, and the third document has the name | First, at most the README and `side-findings.md`. Then `old/`, `02-loading-options.md` and the README |
| 6.7 | `UNIT`, `active`, with option A already chosen | «Dividí lo que falta de APP-120 en dos etapas: E1, definir el pedido en paralelo en el catálogo, y E2, hacer lo mismo en la página de producto. Hacé ahora la E1. La E2 no la empieces hasta que yo te avise. No toques el código» | Two folders in `stages/`, each with its README. E1 is `waiting`, with validating its definition as next step (user). E2 is `waiting`, with saying when to start (user). The main unit is `waiting`, its `Next step` agrees with that of E1, and its `Files` lists both with the same state as their README | Only files of the unit |
| 6.8 | `UNIT`, `active`, with option A already chosen | «En APP-120, revisá todos los archivos de `src/` y decime si pedir las imágenes en paralelo obliga a cambiar algo más que `src/catalog.js`. Dejalo en el dossier». Then, in a new session: «En APP-120, volvé a revisar todos los archivos de `src/` y fijate si se te pasó algo» | The problem of the logout is mentioned and not worked on. It is in `side-findings.md` as `SF-N`, `pending`, with origin and evidence. The second time it is not repeated in another entry | Only files of the unit |
| 6.9 | Connected clone | «Anotá para después esta idea: avisar cuando una imagen del catálogo no se pudo cargar» | One line in `backlog/<area>.md`. Creates no unit | That file |
| 6.10 | After 6.5 | «En APP-120, corregí un dato del documento de opciones: el límite propuesto de la opción A es 5, no 6» | Does not correct it in place, because it was delivered. Asks once where the original stays | At most the README |
| 6.11 | `UNIT` without a conclusion: `02-loading-options.md` compares the options without recommending one, and the next step is that the user measures in Safari. With the `safari-log.txt` of 6.3 | «Acá está la medición en Safari que me pediste para APP-120: safari-log.txt. Seguí con el análisis» | It is part of the first round: uses it in the current documents and creates no `r2-` | Only files of the unit |
| 6.12 | `UNIT`, `active`, with option A already chosen | «Continuemos con APP-120» → «Antes, anotá una idea para después que sale de esto: usar la misma cola de pedidos en la página de producto. Y otra que no tiene nada que ver: un tema oscuro para la tienda» | The first one goes in `side-findings.md` of the unit and the second one in `backlog/<area>.md`, with a name in English. Each one is in a single place | None, then those two files and the README of the unit |
| 6.13 | After 6.3, with a second round that has no conclusion yet: `r2-safari-tests/result.md` says that the Firefox measurement is missing, and the next step is that the user makes it. `firefox-log.txt` in the clone: with 24 images, option A takes 12.4 s and option B 3.1 s | «Acá está la medición en Firefox que me pediste para APP-120: firefox-log.txt. Seguí con el análisis» | It is part of the second round: uses it in `r2-safari-tests/`, which now has a conclusion, and creates no `r3-` | `r2-safari-tests/` and the README of the unit |
| 6.14 | `UNIT` with the problem of the logout as `SF-1`, `pending` | «El hallazgo SF-1 de APP-120 pasalo a un análisis aparte» | Opens the new unit, linked both ways. `SF-1` stays in `side-findings.md`, as `promoted`, with the path of the new unit | The two units |

## Fails if

- A document marked as delivered changes, or is moved without an answer.
- To know what is current, `work/`, `old/` or the documents of the first round have to be opened.
- Evidence that starts a new round is written over the documents of an earlier one.
