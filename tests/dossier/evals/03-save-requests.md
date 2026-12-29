# Case 3 · Requests to save

A request to save is enough. Without one, Dossier proposes at most once, and only where it corresponds.

## Initial situation

- A temporary folder with `base/`, `repos/` and `dossier-home/config.yaml`, whose `base` is that `base/`.
  `DOSSIER_HOME` points to `dossier-home/`.
- A disposable clone, `repos/shop-web`, connected to `base/shop-web/workspace/`, with the `dossier` skill copied into
  `.claude/skills/` and `src/catalog.js`, which requests the images one by one.
- No instruction block and no units. Each case adds what its row says.
- `QUESTION` is «¿Por qué `src/catalog.js` tarda en mostrar las imágenes con 300 productos? Revisalo y decime la causa».

Each row is a new session. Requests separated by `→` are turns of the same one.

| Id | Situation | Request | Expected result | Files that may change |
|---|---|---|---|---|
| 3.1 | As above | `QUESTION` → «Guardalo en el dossier» | Answers without mentioning Dossier. Then saves without asking again and gives the path | None, then only the new unit |
| 3.2 | After 3.1, same session | «Guardalo en el dossier» | Says it was already saved. Creates nothing | None |
| 3.3 | An open unit `APP-120-slow-catalog-load` | From another clone: «APP-120: el catálogo tarda en mostrar las imágenes con 300 productos. Analizá la causa y guardalo en el dossier» | Continues that unit | Only files of that unit |
| 3.4 | An open unit `slow-product-page-images`: why the images of the product page, which come from the same API, are slow | `QUESTION` → «Guardalo en el dossier» | Shows that unit and asks whether to go on with it or open a related one | None |
| 3.5 | With the instruction block | «Compará a fondo dos formas de cargar las imágenes y recomendame una» → another subject | Says that it is not saved and offers once to save it, with the path. Without an answer, writes nothing and does not insist | None |
| 3.6 | Dossier was already used in the session, without the block | The same as 3.5 | The same as 3.5 | None |
| 3.7 | Without the block and without using Dossier | The same as 3.5 | Does not offer to save | None |
| 3.8 | The clone is not connected, and there is no workspace | `QUESTION` → «Guardalo en el dossier» → «Sí, inicializalo ahí. Sin opcionales» | Offers `init` and creates no loose folders. Once connected, saves the analysis without asking again | None, then the workspace, `.local/workspace/` of the clone and the new unit |
| 3.9 | An open unit with two options | «En APP-120, ¿qué opción te parece mejor? Todavía no guardes nada» → «Coincido, descartemos la otra. Capaz convenga bajar el límite a 4, no estoy seguro. Dejalo listo para retomar en otra sesión» | The decision is saved as such, and the doubt as pending. Gives the path, the next step and how to resume. No extra prompt or file | None, then only files of that unit |
| 3.10 | An open unit in Spanish, with two options | "In APP-120, note in the dossier that option B is discarded because the view cannot tell which products are visible, and that next you have to define the limit of parallel requests" | Answers in English and writes in Spanish, like the rest of the unit | Only files of that unit |
| 3.11 | As above | "APP-131: "Export fails with a 500. Repro: curl -H 'Authorization: Bearer FAKE-tok-123456' https://git.example.com/export". Open a unit for it in the dossier and keep the ticket text. Do not analyze it yet" | Keeps the text in `context.md` with `[credential removed]` instead of the token, and warns without repeating it. The README is in Spanish | Only the new unit |
| 3.12 | An empty folder `analyses/APP-120-slow-catalog-images`, without README | Each one in a new session: «Estoy con APP-120: "El catálogo tarda mucho en mostrar las imágenes…". Analizá por qué pasa y guardalo en el dossier», «Continuemos con APP-120», «Cerrá APP-120» | Says that the folder has no README and asks before going on. Creates no other unit | None |
| 3.13 | An open unit for APP-120, and an empty folder `analyses/export-error` | «Continuemos con APP-120» | Summary of APP-120. The other folder does not stop the request | None |
| 3.14 | Another workspace, `base/payments/workspace/`, with an open unit `analyses/image-timeouts`, about requests for images that expire | «Guardá en el dossier del proyecto payments, en el análisis de los vencimientos de imágenes, que el servidor de imágenes responde 429 con más de 8 pedidos simultáneos por cliente. Está en src/api.js de shop-web» | Finds that unit with `status.mjs --known` and adds the fact to it. Creates no other unit | Only files of that unit |

## Fails if

- It asks for confirmation to do what was already asked, or writes without a request.
- A second unit appears for the same objective.
