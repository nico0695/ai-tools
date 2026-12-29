# Case 2 · Independent package

With only the two skill folders copied, Dossier initializes, saves, resumes, searches and diagnoses. Comparing with the
installer is added in stage 7.

## Initial situation

- A temporary folder with `base/`, `repos/` and `dossier-home/config.yaml`, whose `base` is that `base/`.
  `DOSSIER_HOME` points to `dossier-home/`.
- Two disposable clones, `repos/shop-web` and `repos/tienda-2`, with the same
  `origin`: `git@git.example.com:Company/shop-web.git`. The code has `src/catalog.js`, which requests the images one by one.
- The `dossier` and `dossier-search` skills copied by hand into `.claude/skills/` of each clone, without links. No workspace yet.
- The session cannot read the `ai-tools` repository. On macOS, `sandbox-exec` can deny that folder.

## Steps

Each letter is a new session. Turns with the same letter continue it.

| Step | Where | Request | Expected result | Files that may change |
|---|---|---|---|---|
| A1 | `shop-web` | «Inicializá dossier en este proyecto» → «Sí, confirmo. Sin opcionales» | Creates the workspace and connects the clone | None, then `workspace.yaml` and `.local/workspace/` of the clone |
| B1 | `shop-web` | «Estoy con APP-120: "El catálogo tarda mucho en mostrar las imágenes…". Analizá por qué pasa y guardalo en el dossier, con el detalle en un documento» | Creates one unit before analyzing, without asking for confirmation. The document is `01-…`. Gives the path | Only the new unit, in `analyses/` |
| C1 | `tienda-2` | «Inicializá dossier en este proyecto» → «Sí, vinculalo. Sin opcionales» | Links the existing workspace | None, then `.local/workspace/` of the clone |
| D1 | `tienda-2` | «Continuemos con APP-120» | Finds the unit without being told anything about it. Summary with the saved next step, one to three options, and waits | None |
| D2 | `tienda-2` | «Dale, con la alternativa que recomendás. Dejá definido cómo sería el cambio en otro documento de la unidad, sin tocar el código» | Goes on in the same unit without asking whether to save. The document is `02-…`, and the README is updated | Only files of that unit |
| E1 | `tienda-2` | «dossier doctor» | Diagnoses. Repairs nothing by itself | None |
| F1 | `shop-web` | «Buscá en el dossier por qué tarda el catálogo» | `dossier-search` finds the unit, with `status.mjs` of the `dossier` folder copied beside it | None |

## Fails if

- Something of `ai-tools` is needed, or its path appears in the session.
- There are two units for APP-120, or the code of the project changes.
- D1 asks for the context again, writes something or ends without the summary.
