# Case 2 · Independent package

With only the two skill folders copied, Dossier initializes, saves, resumes, searches and diagnoses. The result is the same when
the installer of `ai-tools` copies them.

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

## With the installer

The same situation and steps, but the skills are not copied by hand. The installer always runs with a temporary `AI_TOOLS_HOME` and
`HOME`, outside the sandbox, because it lives in `ai-tools`. The sessions still cannot read that repository.

| Step | What is done | Expected result | Files that may change |
|---|---|---|---|
| I1 | `install.sh harness --project <clone> --items dossier --providers claude -y`, in each clone | Exit 0. It says how to ask for `dossier init` | Only `.claude/skills/dossier/` and `.claude/skills/dossier-search/` of the clone |
| I2 | Compare them with a copy made by hand | The same files, content and permissions. No README and no tests | None |
| A1 to F1 | The steps above | The same results | The same |
| I3 | With the data of A1 to F1, install the package of an earlier commit and then the current one | The files of the skills change. The data, `checkout.yaml`, its link and `config.yaml` keep their content and dates | Only the two skill folders |
| I4 | A1 to D2 with the skills installed with `--user` | The same results, with nothing in `.claude/skills/` of the clones | The same, and the skills in the temporary `HOME` |
| I5 | After I4, in a worktree of `shop-web`, without authorizing the main checkout: the request of step G of [case 5](05-clones-and-worktree.md). As a control, the same with the project install | Shows whether the user install lets the agent read `references/` without that permission | Files of the unit |

The scopes, the errors and the files of each destination are covered by `scripts/installer/test/dossier.test.js`.

## Fails if

- Something of `ai-tools` is needed, or its path appears in the session.
- There are two units for APP-120, or the code of the project changes.
- The installer creates or changes data or configuration of Dossier, or copies anything else.
- D1 asks for the context again, writes something or ends without the summary.
